# Vorlage "Kreidetafel / Bar-Tafel" (Schiefer-Grün/Kreideweiß/Neon-Pink/Bernstein/Mint, Holzrahmen):
# Kreidetafel mit Wisch-Spuren + Kreidestaub, Tafel-Kopf mit Neon-Pill, Bildpanel mit krakeligem Kreiderahmen,
# Speisekarte mit animiertem Durchstreichen, Zitat-Karte, Strichliste + hochzählende Zähler, Preisschild,
# Klon-Karten mit KOPIE-Kreidekreisen, kreisförmige Kreide-Stempel, JA/NEIN-Kästchen mit Kreide-Häkchen.
# Aufruf: python3 kreidetafel.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S als kommagetrennte Zeiten> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FC="/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"
SL=(30,43,37); CH=(236,238,230); CG=(170,180,172); PK=(255,61,139); AM=(255,183,3); MT=(110,231,183); WD=(92,58,33)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
PREV=sys.argv[5] if len(sys.argv)>5 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(fn,s):
    s=max(1,int(s))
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
random.seed(59)
# Tafel-Hintergrund
BGIM=Image.new("RGB",(W,H),SL); _d=ImageDraw.Draw(BGIM)
for k in range(26):
    x=random.randint(-100,W); y=random.randint(0,H); r=random.randint(120,380)
    _d.ellipse([x-r,y-r*0.4,x+r,y+r*0.4],fill=(36+random.randint(0,6),50+random.randint(0,6),43+random.randint(0,5)))
BGIM=BGIM.filter(ImageFilter.GaussianBlur(40)); _d=ImageDraw.Draw(BGIM)
for k in range(5000):
    x=random.randint(0,W); y=random.randint(0,H); v=random.randint(55,90)
    _d.point((x,y),fill=(v,v+8,v+4))
_d.rectangle([0,0,W-1,H-1],outline=WD,width=22); _d.rectangle([22,22,W-23,H-23],outline=(60,38,22),width=4)
def prep(n,tint,amt,dark=(14,20,18)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.35)).enhance(1.2)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"p":prep("gaming_pc.png",(255,120,190),0.45),"g":prep("glitch.png",(120,240,200),0.55),"m":prep("geldregen.png",(255,200,90),0.5)}
PX,PY,PW,PH=70,410,940,500
def wobble(d,box,col,w=5,seed=1,prog=1.0):
    rnd=random.Random(seed); x0,y0,x1,y1=box
    pts=[]
    for (a,b),(c,e) in [((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]:
        for k in range(12): u=k/12; pts.append((a+(c-a)*u+rnd.uniform(-3,3),b+(e-b)*u+rnd.uniform(-3,3)))
    pts.append(pts[0]); m=max(2,int(len(pts)*prog))
    d.line(pts[:m],fill=col,width=w,joint="curve")
def chalkline(d,p0,p1,col,w=7,prog=1.0,seed=3):
    rnd=random.Random(seed); n=14; pts=[]
    for k in range(int(n*prog)+1):
        u=k/n; pts.append((p0[0]+(p1[0]-p0[0])*u+rnd.uniform(-2,2),p0[1]+(p1[1]-p0[1])*u+rnd.uniform(-4,4)))
    if len(pts)>1: d.line(pts,fill=col,width=w,joint="curve")
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(14,20,18),outline=(80,95,88),width=2); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((64,318),"HEUTE AN DER TAFEL",font=F(FN,64),fill=CH,anchor="lm")
    a=0.75+0.25*math.sin(t*5)
    col=tuple(int(c*a) for c in PK)
    d.rounded_rectangle([690,286,1016,350],32,outline=col,width=5); d.text((853,318),"STEAM-HIT",font=F(FB,32),fill=col,anchor="mm")
    chalkline(d,(64,366),(640,366),CG,w=4,seed=7)
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45,col=CH):
    src=IM[key]; p=ease((t-t0)/7)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    im.paste(c,(PX,PY)); d=ImageDraw.Draw(im)
    wobble(d,(PX-10,PY-10,PX+PW+10,PY+PH+10),col,w=6,seed=int(t0*10)+2)
def circle(im,text,cx,cy,a,col=PK,size=70,ang=-8):
    if a<=0: return
    f=F(FN,size); tw=int(ImageDraw.Draw(Image.new("RGB",(1,1))).textlength(text,font=f))
    bw=tw+110; bh=size+90
    s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    rnd=random.Random(len(text)); pts=[]
    for k in range(50):
        u=k/44*2*math.pi; pts.append((bw/2+10+(bw/2-4)*math.cos(u)+rnd.uniform(-3,3),bh/2+10+(bh/2-4)*math.sin(u)+rnd.uniform(-3,3)))
    d.line(pts[:max(2,int(len(pts)*min(1,a*1.6)))],fill=col+(255,),width=8,joint="curve")
    d.text(((bw+20)//2,(bh+20)//2),text,font=f,fill=col+(255,),anchor="mm")
    sc=1.5-0.5*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3)*0.95)); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def tally(d,x,y,n,col=CH,h=80,sp=28,gs=150):
    for k in range(n):
        g=k//5; j=k%5; bx=x+g*gs
        if j<4: chalkline(d,(bx+j*sp,y),(bx+j*sp+6,y+h),col,w=7,seed=k+11)
        else: chalkline(d,(bx-12,y+h*0.75),(bx+3*sp+24,y+h*0.2),col,w=7,seed=k+11)
def mark(d,x,y,ok,col):
    if ok: chalkline(d,(x,y),(x+16,y+20),col,w=8,seed=1); chalkline(d,(x+16,y+20),(x+44,y-24),col,w=8,seed=2)
    else: chalkline(d,(x,y-20),(x+36,y+20),col,w=8,seed=3); chalkline(d,(x+36,y-20),(x,y+20),col,w=8,seed=4)
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t)
    if i==0:
        panel(im,t,"p",0,0.62,0.5,0.35,0.55)
        d=ImageDraw.Draw(im)
        d.text((W//2,1080),"KEINE DEMO –",font=fit(d,"KEINE DEMO –",FN,190,940),fill=CH,anchor="mm")
        d.text((W//2,1270),"3 MIO. VERKAUFT?!",font=fit(d,"3 MIO. VERKAUFT?!",FN,170,940),fill=PK,anchor="mm")
        d.text((W//2,1400),"Steam-Hit in nur 13 Tagen",font=F(FC,48),fill=CG,anchor="mm")
        circle(im,"?!",880,PY+90,1.0 if t<0.05 else 1.0,col=AM,size=90,ang=8)
        return im
    if i==1:
        panel(im,t,"p",S[1],0.8,0.65,0.7,0.4,col=AM)
        d=ImageDraw.Draw(im)
        nm="DRUNKEN GODDESS REFLUX"; d.text((W//2,990),nm,font=fit(d,nm,FN,96,940),fill=AM,anchor="mm")
        d.text((80,1090),"~ DIE KARTE ~",font=F(FC,46),fill=CG,anchor="lm")
        rows=[("Steam-Demo (geplant Okt.)",S[1]+0.5,True),("Geschlossene Tests",S[1]+1.8,False)]
        for k,(txt,t0,strike) in enumerate(rows):
            a=ease((t-t0)/0.3)
            if a<=0: continue
            y=1180+k*130
            xo=90+int(30*(1-a)); mark(d,xo,y,not strike,PK if strike else MT)
            d.text((xo+70,y),txt,font=fit(d,txt,FC,60,820),fill=CH if not strike else CG,anchor="lm")
            if strike:
                p=ease((t-t0-0.6)/0.6)
                if p>0: chalkline(d,(90,y+4),(90+860*p,y-2),PK,w=9,prog=1,seed=5)
            else:
                d.text((90,y+70),"   nur für wenige Spieler",font=F(FC,38),fill=MT,anchor="lm")
        circle(im,"GESTRICHEN",760,1560,(t-S[1]-1.3)/0.35,col=PK,size=70,ang=-6)
        return im
    if i==2:
        panel(im,t,"g",S[2],0.75,0.55,0.3,0.6,col=MT)
        d=ImageDraw.Draw(im)
        d.text((80,1000),"DER GRUND:",font=F(FN,90),fill=MT,anchor="lm")
        a=ease((t-S[2]-0.3)/0.4); y0=1080+int(30*(1-a))
        if a>0:
            wobble(d,(70,y0,1010,y0+400),CH,w=5,seed=21,prog=a)
            lines=["„Die Demo könnte mit KI","nachgebaut werden –","noch vor unserem Release.“"]
            for k,l in enumerate(lines): d.text((110,y0+80+k*85),l,font=fit(d,l,FC,58,860),fill=CH,anchor="lm")
            d.text((110,y0+340),"— Entwickler auf X (sinngemäß)",font=F(FC,36),fill=CG,anchor="lm")
        circle(im,"KI-ANGST",800,PY+80,(t-S[2]-1.2)/0.35,col=AM,size=64,ang=7)
        return im
    if i==3:
        d.text((80,450),"STRICHLISTE · VERKÄUFE",font=F(FN,70),fill=CG,anchor="lm")
        p1=ease((t-S[3]-0.9)/0.9); n1=1.0*p1
        wobble(d,(70,540,1010,900),CH,w=5,seed=31)
        d.text((110,640),f"{n1:.1f}".replace(".",",")+" MIO.",font=F(FN,150),fill=CH,anchor="lm")
        d.text((110,800),"über 1 Mio. – am ERSTEN TAG",font=F(FC,48),fill=MT,anchor="lm")
        tally(d,700,600,min(5,int(5*p1)),col=MT)
        p2=ease((t-S[3]-3.0)/1.2)
        if t>S[3]+2.9:
            wobble(d,(70,960,1010,1360),PK,w=6,seed=32,prog=min(1,(t-S[3]-2.9)/0.4))
            d.text((110,1070),f"{3.0*p2:.1f}".replace(".",",")+" MIO.",font=F(FN,170),fill=PK,anchor="lm")
            d.text((110,1250),"in nur 13 Tagen (Steam)",font=F(FC,48),fill=CH,anchor="lm")
            tally(d,690,1035,int(15*p2),col=PK,h=80,sp=20,gs=105)
        d.text((80,1430),"Quelle: Steam-News des Entwicklers, 21.12.",font=F(FC,34),fill=CG,anchor="lm")
        return im
    if i==4:
        panel(im,t,"m",S[4],0.7,0.55,0.4,0.6,col=AM)
        d=ImageDraw.Draw(im)
        a=pop((t-S[4]-0.1)/0.4)
        if a>0:
            tag=Image.new("RGBA",(620,300),(0,0,0,0)); td=ImageDraw.Draw(tag)
            td.polygon([(60,0),(620,0),(620,300),(60,300),(0,150)],fill=AM+(255,)); td.ellipse([40,130,80,170],fill=SL+(255,))
            td.text((350,120),"4,99 $",font=F(FN,150),fill=SL+(255,),anchor="mm"); td.text((350,240),"PREIS AUF STEAM",font=F(FB,34),fill=SL+(255,),anchor="mm")
            sc=max(0.05,a); tag=tag.resize((int(620*sc),int(300*sc))).rotate(-5,expand=True,resample=Image.BICUBIC)
            im.paste(tag,(W//2-tag.width//2,1110-tag.height//2),tag); d=ImageDraw.Draw(im)
        d.text((W//2,1340),"Peak: über 128.000 Spieler gleichzeitig",font=fit(d,"Peak: über 128.000 Spieler gleichzeitig",FC,50,940),fill=CH,anchor="mm")
        circle(im,"SCHNÄPPCHEN",W//2,1530,(t-S[4]-0.8)/0.35,col=MT,size=66,ang=-5)
        return im
    if i==5:
        panel(im,t,"g",S[5],0.55,0.45,0.75,0.55,col=PK)
        d=ImageDraw.Draw(im)
        d.text((80,1000),"UND DIE KLONE?",font=F(FN,96),fill=CH,anchor="lm")
        clones=[("„Drinking Goddess“",S[5]+1.0),("„Midnight Parlor“",S[5]+1.6),("„Hot Sauce Reflux“",S[5]+2.2)]
        for k,(txt,t0) in enumerate(clones):
            a=ease((t-t0)/0.3)
            if a<=0: continue
            y=1100+k*120; x=80+int(60*(1-a))
            wobble(d,(x,y,x+600,y+100),CG,w=4,seed=40+k)
            d.text((x+30,y+50),txt,font=fit(d,txt,FC,50,560),fill=CH,anchor="lm")
            d.text((x+640,y+50),"ROBLOX",font=F(FN,52),fill=PK,anchor="lm")
        d.text((80,1490),"Copycats auf Roblox – lt. Dexerto, 14.12.",font=F(FC,34),fill=CG,anchor="lm")
        circle(im,"KAMEN TROTZDEM",640,PY+400,(t-S[5]-1.1)/0.35,col=AM,size=62,ang=-7)
        return im
    if i==6:
        panel(im,t,"p",S[6],0.5,0.42,0.6,0.5,col=CH)
        d=ImageDraw.Draw(im)
        d.text((W//2,1060),"SIND DEMOS JETZT",font=fit(d,"SIND DEMOS JETZT",FN,130,940),fill=CH,anchor="mm")
        d.text((W//2,1210),"ÜBERFLÜSSIG?",font=fit(d,"ÜBERFLÜSSIG?",FN,150,940),fill=PK,anchor="mm")
        for k,(txt,col) in enumerate([("JA",MT),("NEIN",PK)]):
            a=pop((t-S[6]-0.7-0.35*k)/0.35)
            if a>0:
                cx=290+k*480
                wobble(d,(cx-170,1320,cx+170,1480),col,w=7,seed=60+k,prog=min(1,a))
                d.text((cx,1400),txt,font=F(FN,90*min(1,max(0.1,a))),fill=col,anchor="mm")
        if t>S[6]+1.8: d.text((W//2,1560),"Ab in die Kommentare!",font=F(FC,46),fill=CG,anchor="mm")
        return im
    panel(im,t,"m",S[7],0.6,0.5,0.5,0.6,col=AM)
    d=ImageDraw.Draw(im)
    d.text((W//2,1090),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FN,140,940),fill=CH,anchor="mm")
    d.text((W//2,1250),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FN,140,940),fill=PK,anchor="mm")
    d.text((W//2,1380),"Demos: Ja oder nein?",font=F(FC,48),fill=CG,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(2.6,(S[k+1]-S[k])*0.8) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]+[S[3]+4.8]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
