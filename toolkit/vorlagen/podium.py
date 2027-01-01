# Vorlage "Siegerpodest / Rangliste" (Tarn-Oliv mit Flecktarn + Scheinwerfer-Kegel/Gold/Silber/Bronze/Signal-Orange/Knochenweiß):
# RANGLISTE-Kopf mit blinkender Rang-LED + Zeitraum-Pill, Bildpanel mit Fadenkreuz-Ecken + Stacheldraht-Lauflinie,
# Siegertreppchen 1-2-3 mit Medaillen + Plätze 4/5 als Zeilen (Platz 5 blinkt orange), Zitat-Karten mit Tipptext,
# leere Zahlen-Box mit wackelnden Fragezeichen, Hundemarken-Stempel (Dog-Tag), JA/NEIN-Hundemarken.
# Aufruf: python3 podium.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FH="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FR="/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BG=(26,31,22); OL=(58,66,44); GO=(255,196,40); SI=(200,206,214); BR=(205,127,50); OR=(255,112,28); BW=(242,236,220); GY=(150,156,134); RD=(230,50,40)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[float(x) for x in os.environ.get("SEGS","0,2.47,4.24,16.29,21.72,23.93,27.17").split(",")]
RK=[float(x) for x in os.environ.get("RANKS","8.29,9.6,10.69,12.58,14.98").split(",")]  # MW4(5), GTA, NBA, RE, Zelda
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(fn,s,var=None):
    k=(fn,s,var)
    if k not in _F:
        f=ImageFont.truetype(fn,s)
        if var: f.set_variation_by_name(var)
        _F[k]=f
    return _F[k]
def RB(s): return F(FR,s,"Condensed Black")
def RM(s): return F(FR,s,"Condensed Bold")
def fit(d,t,fnf,size,maxw):
    while d.textlength(t,font=fnf(size))>maxw: size-=2
    return fnf(size)
def AN(s): return F(FH,s)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.45)).enhance(1.25)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(18,20,12)),g),boost)
    r=1350/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("pokal.png",(255,190,60),0.40),prep("spieleregal.png",(210,200,150),0.38),prep("headset.png",(255,120,40),0.42)]
PX,PY,PW,PH=60,380,960,500
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],18,fill=255)
random.seed(77)
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
for k in range(60):  # Flecktarn
    x=random.randint(-100,W); y=random.randint(-100,H); r=random.randint(50,150); col=random.choice([(34,40,28),(44,50,34),(22,26,18),(52,56,38)])
    _d.ellipse([x-r,y-r*0.6,x+r,y+r*0.6],fill=col)
BGIM=BGIM.filter(ImageFilter.GaussianBlur(18))
SPOT=Image.new("L",(W,H),0); _s=ImageDraw.Draw(SPOT)
_s.polygon([(W//2-90,0),(W//2+90,0),(W//2+520,H),(W//2-520,H)],fill=60); SPOT=SPOT.filter(ImageFilter.GaussianBlur(60))
DUST=[(random.randint(0,W),random.randint(0,H),random.uniform(20,60),random.randint(2,4)) for _ in range(50)]
def bgframe(t):
    im=BGIM.copy(); a=0.75+0.25*math.sin(t*1.3)
    im.paste(Image.new("RGB",(W,H),(255,230,170)),(0,0),SPOT.point(lambda v:int(v*a)))
    d=ImageDraw.Draw(im)
    for x,y,v,r in DUST:
        yy=(y-v*t)%H; xx=x+12*math.sin(t+y)
        d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(120,118,92))
    return im,d
def dogtag(im,text,cx,cy,a,col=OR,ang=-8,size=64,sub=None):
    if a<=0: return
    f=AN(size); tmp=ImageDraw.Draw(Image.new("RGB",(1,1)))
    tw=int(tmp.textlength(text,font=f)); bw=tw+130; bh=size+64+(44 if sub else 0)
    D=Image.new("RGBA",(bw+40,bh+40),(0,0,0,0)); d=ImageDraw.Draw(D)
    d.rounded_rectangle([24,24,24+bw,24+bh],bh//2,fill=(0,0,0,120))
    d.rounded_rectangle([20,20,20+bw,20+bh],bh//2,fill=(196,200,190,255),outline=(110,114,104,255),width=5)
    d.rounded_rectangle([34,34,6+bw,6+bh],bh//2-14,outline=(150,154,144,255),width=3)
    d.ellipse([46,20+bh//2-12,70,20+bh//2+12],fill=(40,42,36,255))  # Kettenloch
    d.text((20+bw//2+14,20+34+size//2),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text((20+bw//2+14,20+bh-38),sub,font=RM(34),fill=(40,42,36,255),anchor="mm")
    sc=1.7-0.7*pop(a); D=D.resize((max(1,int(D.width*sc)),max(1,int(D.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=D.split()[3].point(lambda v:int(v*min(1,a*3))); D.putalpha(al)
    im.paste(D,(int(cx-D.width/2),int(cy-D.height/2)),D)
def panel(t,i):
    k=0 if i<2 else (1 if i<3 else 2); im=IM[k]; t0=[0,S[2],S[3]][k]; p=min(1,(t-t0)/9)
    z=[0.95-0.18*p,0.78+0.16*p,0.98-0.14*p][k]
    cw=int(im.width*z); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.5,0.2+0.6*p,0.7-0.4*p][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.45,0.5,0.4][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def head(im,d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    on=int(t*2.5)%2==0
    d.ellipse([60,290,96,326],fill=OR if on else (90,60,30))
    d.text((116,308),"RANGLISTE 2026",font=AN(66),fill=BW,anchor="lm")
    d.rounded_rectangle([660,278,1020,338],30,fill=(40,46,32),outline=GO,width=4); d.text((840,308),"USA · JAN–NOV",font=RB(34),fill=GO,anchor="mm")
    return d
def frame_panel(im,d,t,i):
    pim=panel(t,i); im.paste(pim,(PX,PY),MASK); d=ImageDraw.Draw(im)
    d.rounded_rectangle([PX,PY,PX+PW,PY+PH],18,outline=(20,22,16),width=10)
    col=OR if i<2 else (GO if i<3 else BW)
    L=60
    for (x,y,sx,sy) in [(PX+20,PY+20,1,1),(PX+PW-20,PY+20,-1,1),(PX+20,PY+PH-20,1,-1),(PX+PW-20,PY+PH-20,-1,-1)]:
        d.line([(x,y),(x+sx*L,y)],fill=col,width=7); d.line([(x,y),(x,y+sy*L)],fill=col,width=7)
    # Fadenkreuz wandert
    cx=PX+PW//2+int(120*math.sin(t*0.9)); cy=PY+PH//2+int(60*math.sin(t*1.3+1))
    d.ellipse([cx-46,cy-46,cx+46,cy+46],outline=col,width=4)
    for a,b in [((cx-70,cy),(cx-20,cy)),((cx+20,cy),(cx+70,cy)),((cx,cy-70),(cx,cy-20)),((cx,cy+20),(cx,cy+70))]: d.line([a,b],fill=col,width=4)
    # Stacheldraht-Lauflinie
    y=PY+PH+26; d.line([(PX,y),(PX+PW,y)],fill=GY,width=3)
    off=(t*60)%80
    for k in range(14):
        x=PX+off+k*80
        if x>PX+PW: continue
        d.line([(x-10,y-10),(x+10,y+10)],fill=GY,width=3); d.line([(x-10,y+10),(x+10,y-10)],fill=GY,width=3)
    return d
def medal(d,cx,cy,r,col,n):
    d.polygon([(cx-r*0.7,cy-r*2.2),(cx-r*0.1,cy-r*2.2),(cx+r*0.35,cy-r*0.8),(cx-r*0.25,cy-r*0.8)],fill=(50,90,160))
    d.polygon([(cx+r*0.7,cy-r*2.2),(cx+r*0.1,cy-r*2.2),(cx-r*0.35,cy-r*0.8),(cx+r*0.25,cy-r*0.8)],fill=(170,40,40))
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col,outline=tuple(int(c*0.6) for c in col),width=5)
    d.text((cx,cy),str(n),font=AN(int(r*1.2)),fill=tuple(int(c*0.45) for c in col),anchor="mm")
def frame(t):
    i=seg(t); im,d=bgframe(t); d=head(im,d,t); d=frame_panel(im,d,t,i)
    if i==0:
        d.text((W//2,1000),"CALL OF DUTY",font=fit(d,"CALL OF DUTY",AN,130,960),fill=BW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
        d.text((W//2,1120),"NUR AUF",font=AN(84),fill=GY,anchor="mm")
        sc=1+0.05*math.sin(t*6)
        d.text((W//2,1350),"PLATZ 5",font=AN(int(230*sc)),fill=OR,anchor="mm",stroke_width=8,stroke_fill=(0,0,0))
        d.text((W//2,1530),"der US-Verkaufscharts 2026",font=RM(50),fill=BW,anchor="mm")
        dogtag(im,"NUR?!",820,PY+110,(t-1.2)/0.35,col=RD,ang=9,size=72)
        return im
    if i==1:
        tt=t-S[1]
        d.text((W//2,1060),"IST COD",font=AN(150),fill=BW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
        sh=int(6*math.sin(t*40)) if tt>0.8 else 0
        d.text((W//2+sh,1250),"AM ENDE?",font=AN(170),fill=OR,anchor="mm",stroke_width=8,stroke_fill=(0,0,0))
        dogtag(im,"ABGESTÜRZT?",W//2,1480,(tt-0.7)/0.35,col=RD,ang=-5,size=66)
        return im
    if i==2:
        tt=t-S[2]
        d.text((W//2,950),"US-VERKAUFSCHARTS 2026",font=fit(d,"US-VERKAUFSCHARTS 2026",RB,60,960),fill=GO,anchor="mm")
        # Treppchen
        steps=[(1,W//2,220,GO,"GTA VI",RK[1]),(2,W//2-310,165,SI,"NBA 2K27",RK[2]),(3,W//2+310,125,BR,"RE REQUIEM",RK[3])]
        base=1440
        for n,cx,hh,col,name,tr in steps:
            p=ease((t-tr+0.3)/0.6); h=int(hh*p)
            d.rectangle([cx-150,base-h,cx+150,base],fill=tuple(int(c*0.55) for c in col),outline=col,width=5)
            if h>60: d.text((cx,base-h+50),str(n),font=AN(70),fill=col,anchor="mm")
            a=pop((t-tr)/0.4)
            if a>0:
                medal(d,cx,base-h-118,int(44*a)+1,col,n)
                d.text((cx,base-h-38),name,font=fit(d,name,RB,52,290),fill=BW,anchor="mm")
        d.line([(80,base),(1000,base)],fill=BW,width=4)
        rows=[(4,"ZELDA: OCARINA-REMAKE",RK[4],SI),(5,"CALL OF DUTY: MW4",RK[0],OR)]
        for k,(n,name,tr,col) in enumerate(rows):
            a=ease((t-tr)/0.4)
            if a<=0: continue
            y=1465+k*108; x0=int(80-(1-a)*600)
            hl=(n==5 and int(t*3)%2==0)
            d.rounded_rectangle([x0,y,x0+920,y+92],16,fill=(60,34,14) if hl else (36,42,30),outline=col,width=5 if n==5 else 3)
            d.text((x0+50,y+46),f"{n}.",font=AN(58),fill=col,anchor="mm")
            d.text((x0+100,y+46),name,font=fit(d,name,RB,52,780),fill=BW if n==4 else OR,anchor="lm")
        if t>RK[0]+0.3: dogtag(im,"NUR PLATZ 5",800,PY+120,(t-RK[4]-0.6)/0.35,col=OR,ang=8,size=62)
        d=ImageDraw.Draw(im)
        d.text((W//2,1700),"Circana, US-Umsatz Jan.–Nov. 2026 (via GGRecon/Pure Xbox, 24.12.)",font=F(FM,27),fill=GY,anchor="mm")
        return im
    if i==3:
        tt=t-S[3]
        d.text((60,970),"ACTIVISION SAGT:",font=AN(76),fill=GO,anchor="lm")
        quotes=["„Bedeutendes Wachstum",
                "  für Call of Duty“",
                "„Meistgelobter Release",
                "  seit über 10 Jahren“"]
        starts=[0.4,1.0,2.4,3.2]
        for k,(q,st) in enumerate(zip(quotes,starts)):
            card=k//2; y0=1060+card*250
            if k%2==0 and tt>st-0.2:
                d.rounded_rectangle([60,y0,1020,y0+220],22,fill=(236,230,210),outline=GO,width=5)
                d.polygon([(140,y0+220),(200,y0+220),(150,y0+262)],fill=(236,230,210))
            n=int(len(q)*max(0,min(1,(tt-st)/0.7)))
            if n>0: d.text((100,y0+60+(k%2)*90),q[:n],font=RB(64),fill=(30,32,24),anchor="lm")
        dogtag(im,"ZITAT",820,PY+110,(tt-4.2)/0.35,col=(40,42,36),ang=-7,size=60,sub="ohne Zahlen")
        d=ImageDraw.Draw(im)
        d.text((W//2,1640),"Activision-Statement via IGN/Pure Xbox (24.12.2026)",font=F(FM,28),fill=GY,anchor="mm")
        return im
    if i==4:
        tt=t-S[4]
        d.text((W//2,990),"VERKAUFSZAHLEN?",font=fit(d,"VERKAUFSZAHLEN?",AN,130,980),fill=BW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
        d.rounded_rectangle([190,1090,890,1400],24,fill=(20,22,16),outline=GY,width=5)
        for k in range(3):
            x=330+k*210; y=1245+int(22*math.sin(t*7+k*1.7))
            d.text((x,y),"?",font=AN(170),fill=OR,anchor="mm")
        d.text((W//2,1460),"Einheiten: –   Umsatz: –",font=RM(48),fill=GY,anchor="mm")
        dogtag(im,"KEINE EINZIGE",W//2,1590,(t-(22.76)-0.0)/0.3,col=RD,ang=-4,size=64)
        return im
    if i==5:
        tt=t-S[5]
        d.text((W//2,990),"IST CALL OF DUTY",font=fit(d,"IST CALL OF DUTY",AN,124,980),fill=BW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
        d.text((W//2,1150),"AM ENDE?",font=AN(170),fill=OR,anchor="mm",stroke_width=8,stroke_fill=(0,0,0))
        for k,(txt,col) in enumerate([("JA",RD),("NEIN",GO)]):
            a=pop((tt-1.2-0.3*k)/0.35)
            if a<=0: continue
            cx=300+k*480; cy=1430; w=int(200*a); hh=int(80*a)
            d.rounded_rectangle([cx-w+6,cy-hh+8,cx+w+6,cy+hh+8],hh,fill=(0,0,0))
            d.rounded_rectangle([cx-w,cy-hh,cx+w,cy+hh],hh,fill=(196,200,190),outline=col,width=7)
            d.ellipse([cx-w+22,cy-12,cx-w+46,cy+12],fill=(40,42,36))
            d.text((cx+14,cy),txt,font=AN(int(96*a)+1),fill=col,anchor="mm")
        d.text((W//2,1580),"Schreib's in die Kommentare!",font=RM(46),fill=GY,anchor="mm")
        return im
    d.text((W//2,1080),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",AN,120,980),fill=BW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    d.text((W//2,1230),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",AN,120,980),fill=OR,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    d.text((W//2,1370),"JA oder NEIN? Ab in die Kommentare",font=RM(44),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,1.6,3.3,11.0,15.6,19.5,22.2,23.3,25.5,28.0]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
