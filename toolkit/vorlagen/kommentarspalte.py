# Vorlage "Kommentarspalte / Forum-Thread" (Dark-Slate mit Punktraster/Mint/Hot-Pink/Himmelblau/Off-White):
# THREAD-Kopf mit pulsierendem Live-Punkt + LESER-VOTING-Pill, Bildpanel mit Mint-Rahmen + Upvote-Zähler,
# Kommentar-Karten mit Avatar-Kreisen, Tipptext + Upvote-Pfeilen, Zähler 0->28, Krone für Platz 1,
# Waage KOMMENTARE+UPVOTES, VIBES-Stempel, Verfolger-Liste, VERDIENT/HYPE-Vote-Buttons mit Balken.
# Aufruf: python3 kommentarspalte.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FMS="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
FOS="/usr/share/fonts/truetype/google-fonts/ofl/opensans/"
FOS=[os.path.join(FOS,x) for x in os.listdir(FOS) if x.endswith(".ttf") and "Italic" not in x][0]
FI="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BG=(18,20,28); CARD=(30,34,46); MI=(62,230,176); PK=(255,61,127); SK=(90,180,255); OW=(240,240,245); GY=(140,146,165)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[float(x) for x in os.environ.get("SEGS","0,4.24,11.9,18.68,23.0,26.93").split(",")]
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(fn,s,var=None):
    k=(fn,s,var)
    if k not in _F:
        f=ImageFont.truetype(fn,s)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _F[k]=f
    return _F[k]
def MB(s): return F(FMS,s,"Black")
def MX(s): return F(FMS,s,"ExtraBold")
def OS(s): return F(FOS,s,"Bold")
def fit(d,t,fnf,size,maxw):
    while d.textlength(t,font=fnf(size))>maxw: size-=2
    return fnf(size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.5)).enhance(1.2)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(14,16,30)),g),boost)
    r=1350/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("couch_gamer.png",(120,255,210),0.42),prep("handy_news.png",(255,110,170),0.40),prep("messe.png",(120,190,255),0.40)]
PX,PY,PW,PH=60,380,960,500
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],28,fill=255)
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
for y in range(0,H,36):
    for x in range(0,W,36): _d.ellipse([x-2,y-2,x+2,y+2],fill=(32,36,50))
random.seed(78)
FLO=[(random.randint(0,W),random.randint(0,H),random.uniform(30,80),random.choice([MI,PK,SK])) for _ in range(16)]
def arrow(d,cx,cy,s,col,up=True):
    k=1 if up else -1
    d.polygon([(cx,cy-k*s),(cx-s,cy),(cx-s*0.45,cy),(cx-s*0.45,cy+k*s*0.9),(cx+s*0.45,cy+k*s*0.9),(cx+s*0.45,cy),(cx+s,cy)],fill=col)
def bgframe(t):
    im=BGIM.copy(); d=ImageDraw.Draw(im)
    for x,y,v,c in FLO:  # schwebende Upvote-Pfeile
        yy=(y-v*t)%H; xx=x+14*math.sin(t*0.8+y)
        arrow(d,xx,yy,10,tuple(int(a*0.35+b*0.65) for a,b in zip(c,BG)))
    return im,d
def stamp(im,text,cx,cy,a,col=PK,ang=-8,size=70,sub=None):
    if a<=0: return
    f=MB(size); tmp=ImageDraw.Draw(Image.new("RGB",(1,1)))
    tw=int(tmp.textlength(text,font=f)); bw=tw+80; bh=size+50+(46 if sub else 0)
    D=Image.new("RGBA",(bw+30,bh+30),(0,0,0,0)); d=ImageDraw.Draw(D)
    d.rounded_rectangle([15,15,15+bw,15+bh],20,outline=col+(255,),width=9)
    d.rounded_rectangle([29,29,1+bw,1+bh],12,outline=col+(160,),width=3)
    d.text((15+bw//2,15+25+size//2+4),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text((15+bw//2,15+bh-38),sub,font=OS(32),fill=col+(255,),anchor="mm")
    sc=1.8-0.8*pop(a); D=D.resize((max(1,int(D.width*sc)),max(1,int(D.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=D.split()[3].point(lambda v:int(v*min(1,a*3))); D.putalpha(al)
    im.paste(D,(int(cx-D.width/2),int(cy-D.height/2)),D)
def head(im,d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FI,30),fill=(235,235,235),anchor="mm")
    r=14+4*math.sin(t*5)
    d.ellipse([78-r,308-r,78+r,308+r],fill=PK)
    d.text((112,308),"THREAD: GOTY 2026",font=MB(48),fill=OW,anchor="lm")
    d.rounded_rectangle([740,280,1020,336],28,fill=(20,60,48),outline=MI,width=4); d.text((880,308),"LESER-VOTING",font=MX(28),fill=MI,anchor="mm")
def panel(t,i):
    k=0 if i<2 else (1 if i<3 else 2); im=IM[k]; t0=[0,S[2],S[3]][k]; p=min(1,(t-t0)/8)
    z=[0.92-0.16*p,0.8+0.14*p,0.96-0.16*p][k]
    cw=int(im.width*z); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.5,0.75-0.5*p,0.3+0.4*p][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.5,0.45,0.4][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def frame_panel(im,t,i):
    im.paste(panel(t,i),(PX,PY),MASK); d=ImageDraw.Draw(im)
    col=[MI,MI,PK,SK,PK,MI][i]
    d.rounded_rectangle([PX,PY,PX+PW,PY+PH],28,outline=col,width=6)
    # Upvote-Zähler unten rechts im Panel
    d.rounded_rectangle([PX+PW-240,PY+PH-84,PX+PW-24,PY+PH-24],30,fill=(0,0,0))
    arrow(d,PX+PW-200,PY+PH-54+int(4*math.sin(t*6)),18,MI); d.text((PX+PW-170,PY+PH-54),"VOTING",font=MX(32),fill=OW,anchor="lm")
    return d
def comment(d,x,y,w,h,user,txt,ups,col,a=1):
    x=int(x-(1-a)*700)
    d.rounded_rectangle([x,y,x+w,y+h],22,fill=CARD,outline=col,width=4)
    d.ellipse([x+24,y+24,x+84,y+84],fill=col); d.text((x+54,y+54),user[0],font=MB(34),fill=BG,anchor="mm")
    d.text((x+102,y+40),user,font=OS(30),fill=GY,anchor="lm")
    d.text((x+102,y+88),txt,font=fit(d,txt,MX,46,w-240),fill=OW,anchor="lm")
    arrow(d,x+w-70,y+44,20,MI); d.text((x+w-70,y+92),ups,font=MX(30),fill=MI,anchor="mm")
def frame(t):
    i=seg(t); im,d=bgframe(t); head(im,d,t); d=frame_panel(im,t,i)
    if i==0:
        d.text((W//2,1000),"GTA VI",font=MB(170),fill=OW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
        d.text((W//2,1170),"SPIEL DES JAHRES",font=fit(d,"SPIEL DES JAHRES",MB,110,980),fill=MI,anchor="mm",stroke_width=5,stroke_fill=(0,0,0))
        sh=int(5*math.sin(t*38)) if t>2.9 else 0
        d.text((W//2+sh,1350),"ODER NUR HYPE?",font=fit(d,"ODER NUR HYPE?",MB,120,980),fill=PK,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
        stamp(im,"?!",860,PY+110,(t-3.2)/0.3,col=PK,ang=10,size=90)
        return im
    if i==1:
        tt=t-S[1]
        d.text((60,960),"KOTAKU FRAGT SEINE LESER:",font=fit(d,"KOTAKU FRAGT SEINE LESER:",MX,54,960),fill=SK,anchor="lm")
        a=ease((t-5.3)/0.5)
        if a>0: comment(d,60,1020,960,150,"@redaktion","Was ist euer Spiel des Jahres?","NEU",SK,a)
        n=int(28*ease((t-6.3)/1.2))
        if t>6.2:
            d.text((300,1330),str(n),font=MB(200),fill=MI,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
            d.text((430,1290),"SPIELE",font=MB(74),fill=OW,anchor="lm"); d.text((430,1370),"genannt",font=MX(50),fill=GY,anchor="lm")
        a=pop((t-8.5)/0.4)
        if a>0:
            y=1480; d.rounded_rectangle([60,y,1020,y+170],24,fill=(22,50,42),outline=MI,width=6)
            # Krone
            cx=140; cy=y+85; s=int(40*a)+1
            d.polygon([(cx-s,cy+s*0.6),(cx-s,cy-s*0.5),(cx-s*0.5,cy),(cx,cy-s*0.8),(cx+s*0.5,cy),(cx+s,cy-s*0.5),(cx+s,cy+s*0.6)],fill=(255,205,60))
            d.text((210,y+60),"PLATZ 1:",font=MX(40),fill=MI,anchor="lm"); d.text((210,y+118),"GTA VI",font=MB(64),fill=OW,anchor="lm")
            ww=int(360*ease((t-9.8)/1.5)); d.rounded_rectangle([600,y+70,600+max(20,ww),y+110],20,fill=MI)
            d.text((600,y+140),"„lief allen davon“",font=OS(30),fill=GY,anchor="lm")
        stamp(im,"DAVONGERANNT",W//2,1760,(t-10.6)/0.3,col=MI,ang=-4,size=58)
        return im
    if i==2:
        tt=t-S[2]
        d.text((60,960),"SO WURDE GEZÄHLT:",font=MX(54),fill=PK,anchor="lm")
        for k,(lab,ic,tr) in enumerate([("KOMMENTARE","",12.9),("UPVOTES","",13.84)]):
            a=pop((t-tr)/0.35)
            if a<=0: continue
            cx=300+k*480; cy=1130; r=int(120*a)+1
            d.rounded_rectangle([cx-200,cy-r,cx+200,cy+r],30,fill=CARD,outline=[SK,MI][k],width=5)
            if k==1: arrow(d,cx,cy-20,int(44*a)+1,MI)
            else:
                d.rounded_rectangle([cx-50,cy-60,cx+50,cy+10],16,fill=SK); d.polygon([(cx-30,cy+10),(cx-10,cy+10),(cx-40,cy+40)],fill=SK)
            d.text((cx,cy+75),lab,font=MX(40),fill=OW,anchor="mm")
        if t>13.5: d.text((W//2,1130),"+",font=MB(90),fill=GY,anchor="mm")
        a=ease((t-15.3)/0.4)
        if a>0:
            d.text((W//2,1340),"Kotaku selbst:",font=OS(44),fill=GY,anchor="mm")
            q="„eher Vibes als Wissenschaft“"; n=int(len(q)*ease((t-15.5)/1.4))
            d.text((W//2,1430),q[:n],font=fit(d,q,MB,66,980),fill=OW,anchor="mm")
        stamp(im,"VIBES",W//2-180,1610,(t-17.0)/0.3,col=PK,ang=-9,size=90)
        stamp(im,"STATT STATISTIK",W//2+200,1640,(t-17.6)/0.3,col=SK,ang=6,size=44)
        return im
    if i==3:
        d.text((60,960),"DAHINTER IM THREAD:",font=MX(54),fill=SK,anchor="lm")
        rows=[("@fan_01","Fire Emblem: Fortune's Weave",19.44,SK),("@fan_02","Ace Combat 8: Wings of Theve",20.24,PK),("@fan_03","Star Wars: Galactic Racer",21.4,MI)]
        for k,(u,g,tr,c) in enumerate(rows):
            a=ease((t-tr)/0.35)
            if a>0: comment(d,60,1020+k*190,960,170,u,g,"TOP",c,a)
        d.text((W//2,1640),"Quelle: Kotaku, Leser-GOTY 2026 (30.12.2026)",font=F(FI,28),fill=GY,anchor="mm")
        return im
    if i==4:
        tt=t-S[4]
        d.text((W//2,990),"GTA VI:",font=MB(110),fill=OW,anchor="mm",stroke_width=5,stroke_fill=(0,0,0))
        for k,(txt,col) in enumerate([("VERDIENT",MI),("NUR HYPE",PK)]):
            a=pop((t-[23.84,25.04][k])/0.35)
            if a<=0: continue
            cx=290+k*500; cy=1210; w=int(225*a)+1; hh=int(95*a)+1
            d.rounded_rectangle([cx-w+6,cy-hh+8,cx+w+6,cy+hh+8],30,fill=(0,0,0))
            d.rounded_rectangle([cx-w,cy-hh,cx+w,cy+hh],30,fill=CARD,outline=col,width=7)
            arrow(d,cx,cy-40,int(26*a)+1,col,up=(k==0))
            d.text((cx,cy+36),txt,font=fit(d,txt,MB,int(64*a)+1,2*w-40),fill=col,anchor="mm")
        if t>25.2:
            p=0.5+0.08*math.sin(t*3); x0,x1=80,1000; xm=int(x0+(x1-x0)*p)
            d.rounded_rectangle([x0,1390,xm,1440],25,fill=MI); d.rounded_rectangle([xm,1390,x1,1440],25,fill=PK)
            d.text((W//2,1500),"Stimm ab – in den Kommentaren!",font=MX(46),fill=OW,anchor="mm")
        return im
    d.text((W//2,1060),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",MB,112,980),fill=OW,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    d.text((W//2,1200),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",MB,112,980),fill=MI,anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    d.text((W//2,1340),"Verdient oder Hype? Ab in die Kommentare",font=fit(d,"Verdient oder Hype? Ab in die Kommentare",OS,44,980),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,3.6,7.5,10.9,14.5,18.2,22.0,25.6,27.5,29.0]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
