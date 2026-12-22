# Vorlage "Wunschzettel / Weihnachtskarte" (Tannengrün/Weihnachtsrot/Gold/Pergament/Schneeweiß):
# fallender Schnee, Geschenk-Bildpanel mit Schleifenband, Social-Post-Karte (ohne Logos), Kalenderblatt,
# Wunschzettel mit Durchstreichen, Zitat-Karte, Herz-Like-Zähler, GELÖSCHT-Zustand, Geschenkanhänger-Buttons JA/NEIN.
# Aufruf: python3 wunschzettel.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S-Liste kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(14,38,30); RD=(206,32,44); GO=(232,188,84); PA=(246,238,222); WH=(250,250,248); BK=(20,20,22); GY=(140,150,145); DG=(30,70,55)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]; PREV=sys.argv[5] if len(sys.argv)>5 else None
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
def prep(n,warm=1.0,sat=1.1,br=1.0):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Brightness(im).enhance(br)
    r,g,b=im.split(); r=r.point(lambda v:min(255,int(v*warm))); b=b.point(lambda v:int(v/warm))
    im=Image.merge("RGB",(r,g,b)); s=1300/im.width; return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
IM=[prep("spieleregal.png",1.12,1.2),prep("paar_sofa.png",1.08,1.1),prep("handy_news.png",0.9,0.6,0.9)]
PX,PY,PW,PH=80,300,920,560
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
for y in range(H): c=int(22*y/H); _d.line([(0,y),(W,y)],fill=(14+c//3,38+c//2,30+c//3))
random.seed(3)
for k in range(40):  # Tannenzweig-Muster dezent
    x=random.randint(0,W); y=random.randint(0,H); _d.line([(x,y),(x+30,y+18)],fill=(22,52,40),width=3)
FLAKES=[(random.uniform(0,W),random.uniform(0,H),random.uniform(2,6),random.uniform(40,110)) for _ in range(90)]
def snow(d,t):
    for x,y,r,v in FLAKES:
        yy=(y+v*t)%H; xx=x+18*math.sin(t*1.3+y)
        d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(235,240,238))
def head(d):
    d.rounded_rectangle([80,186,282,234],24,fill=(0,0,0)); d.text((181,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
def panel(im,d,t,i):
    k=0 if i in (0,2) else (1 if i in (1,3,4) else 2); src=IM[k]; t0={0:0,1:S[1],2:S[5]}[k]; p=min(1,(t-t0)/8)
    z=[0.72-0.14*p,0.78-0.1*p,0.7-0.12*p][k]
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    ox=[0.15+0.25*p,0.6-0.2*p,0.5][k]; oy=[0.4,0.5,0.45][k]
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    im.paste(src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR),(PX,PY))
    d.rectangle([PX-12,PY-12,PX+PW+12,PY+PH+12],outline=GO,width=12)
    # Geschenkband: vertikal + horizontal am Rand, Schleife oben
    d.rectangle([PX+PW-120,PY-12,PX+PW-90,PY+PH+12],fill=RD)
    d.polygon([(PX+PW-105,PY-10),(PX+PW-190,PY-70),(PX+PW-175,PY+10)],fill=RD)
    d.polygon([(PX+PW-105,PY-10),(PX+PW-20,PY-70),(PX+PW-35,PY+10)],fill=RD)
    d.ellipse([PX+PW-125,PY-32,PX+PW-85,PY+8],fill=(170,20,32))
def stamp(im,text,cx,cy,a,ang=-12,col=RD,size=80):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    bw=tw+70; bh=size+50; s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([10,10,bw+9,bh+9],18,outline=col+(245,),width=10); d.text(((bw+20)//2,(bh+20)//2+2),text,font=f,fill=col+(245,),anchor="mm")
    sc=1.8-0.8*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    s.putalpha(s.split()[3].point(lambda v:int(v*min(1,a*3))))
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def heart(d,cx,cy,r,col):
    d.ellipse([cx-r,cy-r,cx,cy],fill=col); d.ellipse([cx,cy-r,cx+r,cy],fill=col)
    d.polygon([(cx-r,cy-r//2),(cx+r,cy-r//2),(cx,cy+r)],fill=col)
def post(d,y0,deleted=False,a=1.0):
    d.rounded_rectangle([80,y0,1000,y0+400],30,fill=WH if not deleted else (200,205,202))
    d.ellipse([110,y0+30,190,y0+110],fill=(60,90,200) if not deleted else GY)
    d.text((210,y0+50),"Offizieller PlayStation-DE-Account",font=fit(d,"Offizieller PlayStation-DE-Account",FB,36,760),fill=BK,anchor="lm")
    d.text((210,y0+92),"X-Post · 16.12.2026",font=F(FM,30),fill=GY if not deleted else (110,115,112),anchor="lm")
    if not deleted:
        d.text((120,y0+190),"„Welches Spiel lag früher",font=F(FB,56),fill=BK,anchor="lm")
        d.text((120,y0+265),"unterm Weihnachtsbaum?“",font=F(FB,56),fill=BK,anchor="lm")
        d.text((120,y0+345),"sinngemäß",font=F(FM,28),fill=GY,anchor="lm")
    else:
        d.text((540,y0+230),"Dieser Post ist nicht mehr verfügbar.",font=F(FM,42),fill=(90,95,92),anchor="mm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); panel(im,d,t,i)
    if i==0:
        d.text((W//2,1010),"DISCS SIND TOT",font=fit(d,"DISCS SIND TOT",FA,210,940),fill=WH,anchor="mm")
        d.text((W//2,1190),"…UND PLAYSTATION FEIERT SIE?!",font=fit(d,"…UND PLAYSTATION FEIERT SIE?!",FA,110,940),fill=GO,anchor="mm")
        d.text((W//2,1300),"Weihnachts-Post sorgt für Ärger",font=F(FM,46),fill=PA,anchor="mm")
        stamp(im,"?!",PX+150,PY+PH-90,1 if t<0.05 else pop(0.6+t/0.5),ang=-12,col=RD,size=130)
    elif i==1:
        a=ease((t-S[1])/0.4); post(d,980+int(80*(1-a)))
        stamp(im,"FROHES FEST?",PX+PW//2,PY+PH//2,(t-S[1]-2.0)/0.35,ang=-8,col=GO,size=96)
    elif i==2:
        # Kalenderblatt + Wunschzettel
        d.rounded_rectangle([80,960,420,1340],24,fill=PA); d.rectangle([80,960,420,1050],fill=RD)
        d.text((250,1005),"JANUAR",font=F(FB,50),fill=WH,anchor="mm")
        d.text((250,1200),"2028",font=F(FA,150),fill=BK,anchor="mm")
        for x in (150,350): d.rounded_rectangle([x-10,935,x+10,985],8,fill=GO)
        d.rounded_rectangle([460,960,1000,1340],24,fill=PA)
        d.text((490,1000),"WUNSCHZETTEL",font=F(FB,40),fill=RD,anchor="lm")
        rows=["Neue Spiele","auf Disc","ab 2028"]
        for k,r in enumerate(rows): d.text((490,1090+k*75),r,font=F(FB,54),fill=BK,anchor="lm")
        p=ease((t-S[2]-1.6)/0.9)
        if p>0:
            for k in range(3):
                y=1090+k*75; x1=490+int(470*min(1,max(0,p*3-k)))
                if x1>490: d.line([(485,y),(x1,y)],fill=RD,width=9)
        d.text((W//2,1410),"Sony stoppt Disc-Produktion für neue Spiele",font=fit(d,"Sony stoppt Disc-Produktion für neue Spiele",FM,42,940),fill=PA,anchor="mm")
        stamp(im,"OFFIZIELL",PX+PW//2-60,PY+PH//2,(t-S[2]-2.6)/0.35,ang=-10,col=RD,size=110)
    elif i==3:
        a=ease((t-S[3])/0.4); y0=980+int(60*(1-a))
        d.text((100,y0),"DIE ANTWORT EINES NUTZERS:",font=F(FB,44),fill=GO,anchor="lm")
        d.rounded_rectangle([80,y0+50,1000,y0+380],30,fill=PA)
        d.text((120,y0+150),"„Ihr zerstört genau",font=F(FB,70),fill=BK,anchor="lm")
        d.text((120,y0+250),"dieses Erlebnis!“",font=F(FB,70),fill=RD,anchor="lm")
        d.text((120,y0+335),"sinngemäß übersetzt",font=F(FM,30),fill=GY,anchor="lm")
        d.polygon([(170,y0+380),(240,y0+380),(160,y0+440)],fill=PA)
        stamp(im,"AUTSCH",PX+PW//2,PY+PH//2,(t-S[3]-1.6)/0.35,ang=8,col=RD,size=110)
    elif i==4:
        p=ease((t-S[4]-0.1)/1.3); n=int(130000*p)
        hb=1+0.12*math.sin(t*10)*(1 if p>=1 else 0)
        heart(d,W//2,1050,int(80*hb),RD)
        s=f"{n:,}".replace(",",".")
        d.text((W//2,1250),"ÜBER "+s,font=fit(d,"ÜBER 130.000",FA,190,940),fill=WH,anchor="mm")
        d.text((W//2,1400),"LIKES",font=F(FA,100),fill=GO,anchor="mm")
        d.rectangle([140,1480,940,1520],outline=GO,width=4); d.rectangle([148,1488,148+int(784*p),1512],fill=RD)
        stamp(im,"VIRAL",PX+PW//2,PY+PH//2,(t-S[4]-1.5)/0.35,ang=-6,col=GO,size=120)
    elif i==5:
        post(d,980,deleted=True)
        stamp(im,"GELÖSCHT",W//2,1300,(t-S[5]-0.9)/0.35,ang=-12,col=RD,size=130)
    elif i==6:
        d.text((W//2,1000),"BRAUCHT IHR",font=F(FA,130),fill=WH,anchor="mm")
        d.text((W//2,1150),"NOCH DISCS?",font=F(FA,150),fill=GO,anchor="mm")
        for k,(txt,col) in enumerate([("JA",RD),("NEIN",DG)]):
            a=pop((t-S[6]-0.9-0.3*k)/0.35)
            if a>0:
                cx=300+k*480; w2=int(190*a); yb=1300; hh=int(200*a)
                d.polygon([(cx-w2,yb+40),(cx-w2+50,yb),(cx+w2,yb),(cx+w2,yb+hh+40),(cx-w2+50,yb+hh+40),(cx-w2,yb+hh)],fill=col)
                d.ellipse([cx-w2+30,yb+hh//2+5,cx-w2+60,yb+hh//2+35],fill=PA)
                d.text((cx+20,yb+hh//2+20),txt,font=F(FA,int(100*min(1,a))),fill=WH,anchor="mm")
    else:
        d.text((W//2,1030),"FOLGE DEM KANAL",font=F(FA,118),fill=WH,anchor="mm")
        d.text((W//2,1170),"FÜR MEHR INFOS!",font=F(FA,118),fill=GO,anchor="mm")
        d.text((W//2,1300),"Discs – ja oder nein? Ab in die Kommentare",font=fit(d,"Discs – ja oder nein? Ab in die Kommentare",FM,40,940),fill=PA,anchor="mm")
        stamp(im,"FROHE FESTE",W//2,1470,(t-S[7]-0.4)/0.35,ang=-6,col=RD,size=90)
    snow(d,t); head(d)
    return im
if PREV:
    ts=[0.0]+[S[k]+min(2.6,(S[k+1]-S[k])*0.85) for k in range(len(S)-1)]+[S[-1]+1.5]
    th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
