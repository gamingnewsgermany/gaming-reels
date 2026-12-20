# Vorlage "Mission-Log / Raumfahrt-HUD" (Weltraum-Navy/Bernstein/Türkis/Off-White): Sternenhimmel, HUD-Kopf mit Missions-Pill,
# Bildpanel mit Eck-Klammern + Scanline, hochzählender Geldzähler, Jahres-Zeitstrahl mit Zähler, Starttermin-Karte,
# durchgestrichenes Jahr -> neues Jahr, Prozent-Ring + drehende Münze, eckige HUD-Stempel, JA/NEIN-Buttons.
# Aufruf: python3 mission_log.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(9,13,34); NV=(22,30,66); AM=(255,176,32); TQ=(46,230,200); WH=(244,244,236); GY=(140,150,180); RD=(255,72,88)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,4.9,9.85,13.55,19.15,24.55,27.4]
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(fn,s):
    if (fn,s) not in _F: _F[(fn,s)]=ImageFont.truetype(fn,s)
    return _F[(fn,s)]
def fit(d,t,fn,size,maxw):
    while d.textlength(t,font=F(fn,size))>maxw: size-=2
    return F(fn,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def de(n): return f"{int(round(n)):,}".replace(",",".")
def prep(n,tint,boost):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.5)).enhance(1.2)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(6,8,24)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("neon_geld.png",(255,190,60),0.45),prep("countdown.png",(60,230,210),0.4),prep("gaming_pc.png",(255,170,40),0.42)]
PX,PY,PW,PH=60,400,960,520
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rectangle([0,0,PW-1,PH-1],fill=255)
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM); random.seed(42)
for y in range(H):
    c=int(10*y/H); _d.line([(0,y),(W,y)],fill=(9+c,13+c,34+c*2))
STARS=[(random.randint(0,W),random.randint(0,H),random.choice([1,1,2,2,3]),random.random()*6.28) for _ in range(220)]
for gx in range(0,W,90): _d.line([(gx,0),(gx,H)],fill=(16,22,50))
def stars(d,t):
    for x,y,r,ph in STARS:
        a=0.55+0.45*math.sin(t*2+ph); c=int(120+120*a); d.ellipse([x-r,y-r,x+r,y+r],fill=(c,c,min(255,c+20)))
def panel(t,i):
    k=0 if i<2 else (1 if i<4 else 2); im=IM[k]; t0=[0,S[2],S[4]][k]; p=min(1,(t-t0)/8)
    z=[1.0-0.18*p,0.82+0.16*p,1.0-0.14*p][k]
    cw=int(im.width*z*0.9); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.3+0.35*p,0.55-0.25*p,0.6-0.2*p][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.4,0.55,0.35][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def brackets(d,x0,y0,x1,y1,col,L=60,w=8):
    for (x,y,sx,sy) in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([(x,y),(x+sx*L,y)],fill=col,width=w); d.line([(x,y),(x,y+sy*L)],fill=col,width=w)
def stamp(im,text,cx,cy,a,ang=-10,col=AM,size=70,sub=None):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    sw=0 if not sub else int(tmp.textlength(sub,font=F(FB,int(size*0.36))))
    bw=max(tw,sw)+70; bh=size+50+(int(size*0.5) if sub else 0)
    s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rectangle([10,10,bw+9,bh+9],fill=BG+(215,),outline=col+(255,),width=8); d.rectangle([22,22,bw-3,bh-3],outline=col+(255,),width=2)
    d.text(((bw+20)//2,30+size//2+4),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text(((bw+20)//2,bh-14-int(size*0.2)),sub,font=F(FB,int(size*0.36)),fill=col+(255,),anchor="mm")
    sc=1.7-0.7*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((60,312),"MISSION LOG",font=F(FA,84),fill=WH,anchor="lm")
    blink=TQ if int(t*2)%2==0 else NV; d.ellipse([560,296,588,324],fill=blink)
    d.rectangle([610,278,1020,346],fill=NV,outline=TQ,width=4); d.text((815,312),"SQUADRON 42",font=F(FB,40),fill=TQ,anchor="mm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); stars(d,t); head(d,t)
    pim=panel(t,i); im.paste(pim,(PX,PY),MASK)
    sy=PY+int((t*180)%PH); d.line([(PX,sy),(PX+PW,sy)],fill=TQ,width=3)
    brackets(d,PX-12,PY-12,PX+PW+12,PY+PH+12,AM)
    d.text((PX+20,PY+PH-36),f"REC · T+{t:05.1f}s",font=F(FM,30),fill=WH)
    if i==0:
        d.text((W//2,1065),"ÜBER 1 MRD. $",font=fit(d,"ÜBER 1 MRD. $",FA,170,960),fill=AM,anchor="mm")
        d.text((W//2,1235),"– UND KEIN SPIEL?!",font=fit(d,"– UND KEIN SPIEL?!",FA,130,960),fill=WH,anchor="mm")
        d.text((W//2,1370),"Crowdfunding für Star Citizen + Squadron 42",font=F(FM,44),fill=GY,anchor="mm")
        stamp(im,"?!",880,PY+PH-120,1 if t<0.05 else pop(0.6+t/0.5),ang=-12,col=RD,size=120)
        return im
    if i==1:
        p=ease((t-S[1]-0.3)/3.6); yr=2012+14*p
        d.text((60,1000),"ANGEKÜNDIGT",font=F(FA,72),fill=GY,anchor="lm")
        d.text((W//2,1170),str(int(yr)),font=F(FA,220),fill=AM,anchor="mm")
        d.rectangle([60,1320,1020,1360],fill=NV,outline=GY,width=3)
        d.rectangle([60,1320,60+int(960*p),1360],fill=TQ)
        d.text((60,1405),"2012",font=F(FB,44),fill=WH,anchor="lm"); d.text((1020,1405),"2026",font=F(FB,44),fill=WH,anchor="rm")
        d.text((W//2,1470),"mit Star Citizen angekündigt",font=F(FM,40),fill=GY,anchor="mm")
        stamp(im,"14 JAHRE",800,PY+PH//2,(t-S[1]-3.4)/0.35,ang=-8,col=AM,size=90,sub="UND KEIN RELEASE")
        return im
    if i==2:
        a=ease((t-S[2])/0.5)
        d.text((60,1000),"STARTTERMIN",font=F(FA,72),fill=TQ,anchor="lm")
        y0=1060+int(40*(1-a))
        d.rectangle([60,y0,1020,y0+300],fill=NV,outline=TQ,width=5)
        d.text((W//2,y0+130),"30.06.2027",font=F(FA,170),fill=WH,anchor="mm")
        d.text((W//2,y0+250),"Squadron 42 · Einzelspieler",font=F(FM,40),fill=GY,anchor="mm")
        b=pop((t-S[2]-2.2)/0.4)
        if b>0:
            for k,txt in enumerate(["NUR PC","STEAM + RSI"]):
                x=60+k*330; d.rounded_rectangle([x,1420,x+300,1490],35,fill=AM if k==0 else NV,outline=AM,width=4)
                d.text((x+150,1455),txt,font=F(FB,38),fill=BG if k==0 else AM,anchor="mm")
        stamp(im,"OFFIZIELL",820,PY+PH//2,(t-S[2]-1.0)/0.35,ang=8,col=TQ,size=90)
        return im
    if i==3:
        d.text((60,1000),"EIGENTLICH GEPLANT",font=F(FA,72),fill=GY,anchor="lm")
        d.text((300,1180),"2026",font=F(FA,190),fill=WH,anchor="mm")
        p=ease((t-S[3]-1.6)/0.6)
        if p>0: d.line([(130,1190),(130+340*p,1170)],fill=RD,width=18)
        q=ease((t-S[3]-2.4)/0.6)
        if q>0:
            ax=520; d.line([(ax,1180),(ax+90*q,1180)],fill=AM,width=12); d.polygon([(ax+90*q,1150),(ax+90*q+40,1180),(ax+90*q,1210)],fill=AM)
            d.text((830,1180),"2027",font=F(FA,190),fill=AM,anchor="mm")
        r=pop((t-S[3]-3.0)/0.4)
        if r>0:
            d.rectangle([60,1350,1020,1480],fill=NV,outline=AM,width=4)
            d.text((W//2,1390),"Grund laut Chris Roberts u. a.:",font=F(FM,38),fill=GY,anchor="mm")
            d.text((W//2,1445),"GTA VI",font=F(FA,64),fill=AM,anchor="mm")
        stamp(im,"VERSCHOBEN",780,PY+PH//2,(t-S[3]-2.0)/0.35,ang=-10,col=RD,size=96)
        return im
    if i==4:
        p=ease((t-S[4]-0.6)/2.0); cx,cy,R=300,1250,200
        d.text((60,1000),"PROGNOSEMARKT",font=F(FA,72),fill=TQ,anchor="lm")
        d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=NV,width=34)
        if p>0: d.arc([cx-R,cy-R,cx+R,cy+R],-90,-90+360*0.52*p,fill=TQ,width=34)
        d.text((cx,cy-10),f"{int(round(52*p))} %",font=F(FA,120),fill=WH,anchor="mm")
        d.text((cx,cy+80),"Chance",font=F(FM,36),fill=GY,anchor="mm")
        # drehende Münze
        mx,my,mr=800,1250,150; sp=abs(math.cos((t-S[4])*5)) if t<S[4]+3.6 else 1.0
        w=max(8,int(mr*sp)); d.ellipse([mx-w,my-mr,mx+w,my+mr],fill=AM,outline=(200,120,10),width=8)
        if sp>0.5: d.text((mx,my),"?",font=F(FA,int(150*sp)),fill=BG,anchor="mm")
        d.text((W//2,1530),"für Release bis 30.06.2027 (Stand 15.12.)",font=F(FM,36),fill=GY,anchor="mm")
        stamp(im,"MÜNZWURF",800,PY+PH//2,(t-S[4]-3.7)/0.35,ang=10,col=AM,size=96)
        return im
    if i==5:
        d.text((W//2,1040),"GLAUBT IHR AN DEN",font=fit(d,"GLAUBT IHR AN DEN",FA,110,960),fill=WH,anchor="mm")
        d.text((W//2,1190),"30. JUNI 2027?",font=fit(d,"30. JUNI 2027?",FA,150,960),fill=AM,anchor="mm")
        for k,(txt,col) in enumerate([("JA",TQ),("NEIN",RD)]):
            a=pop((t-S[5]-1.6-0.25*k)/0.35)
            if a>0:
                x=110+k*460; s=a; w2=int(200*s); cxb=x+200
                d.rectangle([cxb-w2,1330,cxb+w2,1480],fill=col); d.text((cxb,1405),txt,font=F(FA,int(90*min(1,s))+1),fill=BG,anchor="mm")
        return im
    d.text((W//2,1080),"FOLGE DEM KANAL",font=F(FA,118),fill=WH,anchor="mm")
    d.text((W//2,1210),"FÜR MEHR INFOS!",font=F(FA,118),fill=AM,anchor="mm")
    d.text((W//2,1330),"Schreib JA oder NEIN in die Kommentare",font=F(FM,42),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,3.0,8.5,12.5,18.5,22.0,24.4,27.0,28.5,29.8]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
