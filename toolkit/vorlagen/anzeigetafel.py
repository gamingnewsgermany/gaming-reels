# Vorlage "Stadion-Anzeigetafel / LED-Scoreboard" (Nachtblau mit Flutlicht-Kegeln/LED-Amber/Rasen-Grün/Trikot-Rot/Flutlicht-Weiß):
# LIVE-ANZEIGETAFEL-Kopf mit blinkendem LIVE-Punkt + Pill, Bildpanel mit LED-Rahmen + Lauflicht,
# Scoreboard HEIM vs GAST mit LED-Punktraster-Ziffern, Zuschauer-Balken, Multiplikator-Zähler, gestapelte Balken,
# Rekord-Zähler, Schiedsrichter-Karten-Stempel, JA/NEIN-Flutlicht-Buttons.
# Schrift: Anton + Fira Sans.
# Aufruf: python3 anzeigetafel.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S kommagetrennt> [preview.png]
import sys, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FS=[p for p in [os.path.join(dp,f) for dp,_,fs in os.walk("/usr/share/fonts/truetype/google-fonts/ofl/firasans") for f in fs] if p.endswith("FiraSans-Bold.ttf")]
FS=FS[0] if FS else FA
BG0=(10,16,38); BG1=(3,6,16); CARD=(16,24,52); CARD2=(26,36,72); LN=(60,74,120)
AM=(255,176,0); GR=(46,212,122); RD=(255,59,92); WH=(244,246,255); GY=(150,160,190); BK=(4,6,14)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
PREV=sys.argv[5] if len(sys.argv)>5 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(kind,s):
    s=max(1,int(s))
    if (kind,s) not in _F: _F[(kind,s)]=ImageFont.truetype(FA if kind=="H" else FS,s)
    return _F[(kind,s)]
def fit(d,t,kind,size,maxw):
    while d.textlength(t,font=F(kind,size))>maxw: size-=2
    return F(kind,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,amt,dark=(6,10,30)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.4)).enhance(1.25)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"c":prep("couch_gamer.png",(255,120,140),0.5),"p":prep("pokal.png",(255,200,80),0.5),
    "g":prep("geldregen.png",(120,255,170),0.45),"k":prep("controller.png",(140,170,255),0.5)}
PX,PY,PW,PH=60,410,960,480
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],24,fill=255)
# Hintergrund: Nachthimmel + Flutlicht-Kegel + Rasen-Streifen unten
BGIM=Image.new("RGB",(W,H)); _d=ImageDraw.Draw(BGIM)
for y in range(H):
    u=y/H; _d.line([(0,y),(W,y)],fill=tuple(int(BG0[j]*(1-u)+BG1[j]*u) for j in range(3)))
L=Image.new("L",(W,H),0); ld=ImageDraw.Draw(L)
ld.polygon([(0,0),(140,0),(620,1900),(-300,1900)],fill=40); ld.polygon([(W-140,0),(W,0),(W+300,1900),(W-620,1900)],fill=40)
L=L.filter(ImageFilter.GaussianBlur(40)); BGIM=Image.composite(Image.new("RGB",(W,H),(90,110,170)),BGIM,L)
_d=ImageDraw.Draw(BGIM)
for i in range(10):
    y0=1640+i*30; _d.rectangle([0,y0,W,y0+30],fill=(10,40,26) if i%2 else (8,32,22))
for x in range(16,W,32):
    for y in range(16,240,32): _d.ellipse([x-2,y-2,x+2,y+2],fill=(20,28,58))
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F("D",30),fill=(235,235,235),anchor="mm")
    d.rounded_rectangle([60,262,1020,362],18,fill=BK,outline=AM,width=3)
    on=int(t*2.5)%2==0
    d.ellipse([90,296,122,328],fill=RD if on else (90,20,30))
    d.text((140,312),"LIVE-ANZEIGETAFEL",font=F("H",58),fill=WH,anchor="lm")
    d.rounded_rectangle([690,286,996,338],26,fill=AM)
    d.text((843,312),"WEIHNACHTSWOCHE",font=F("D",28),fill=BK,anchor="mm")
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45):
    src=IM[key]; u=ease((t-t0)/4.0); z=z0+(z1-z0)*u; ox=ox0+(ox1-ox0)*u
    cw,ch=int(PW/z),int(PH/z); cw=min(cw,src.width); ch=min(ch,src.height)
    x0=int((src.width-cw)*ox); y0=int((src.height-ch)*oy)
    c=src.crop((x0,y0,x0+cw,y0+ch)).resize((PW,PH),Image.BILINEAR)
    im.paste(c,(PX,PY),MASK)
    d=ImageDraw.Draw(im); d.rounded_rectangle([PX,PY,PX+PW,PY+PH],24,outline=AM,width=6)
    # Lauflicht am Rahmen unten
    for i in range(24):
        x=PX+20+i*40; on=(i+int(t*10))%6==0
        d.ellipse([x-6,PY+PH-6,x+6,PY+PH+6],fill=AM if on else (90,64,10))
    return d
def ledtext(im,txt,cx,cy,size,col):
    # LED-Look: Text als Maske, gerastert in Punkte
    f=F("H",size); d0=ImageDraw.Draw(im); tw=int(d0.textlength(txt,font=f))+20; th=int(size*1.35)
    M=Image.new("L",(tw,th),0); ImageDraw.Draw(M).text((10,th//2),txt,font=f,fill=255,anchor="lm")
    st=max(5,size//18); G=Image.new("L",(tw,th),0); gd=ImageDraw.Draw(G)
    for x in range(0,tw,st):
        for y in range(0,th,st): gd.ellipse([x,y,x+st-2,y+st-2],fill=255)
    from PIL import ImageChops
    A=ImageChops.multiply(M,G)
    glow=A.filter(ImageFilter.GaussianBlur(st))
    im.paste(Image.new("RGB",(tw,th),tuple(int(c*0.5) for c in col)),(int(cx-tw/2),int(cy-th/2)),glow)
    im.paste(Image.new("RGB",(tw,th),col),(int(cx-tw/2),int(cy-th/2)),A)
def board(d,y0,y1): d.rounded_rectangle([60,y0,1020,y1],20,fill=BK,outline=LN,width=4)
def card_stamp(im,text,cx,cy,a,ang=-8,col=RD,size=78):
    # Schiedsrichter-Karte als Stempel
    if a<=0: return
    f=F("H",size); tw=int(ImageDraw.Draw(im).textlength(text,font=f))+90; th=size+70
    Lr=Image.new("RGBA",(tw,th),(0,0,0,0)); d=ImageDraw.Draw(Lr)
    d.rounded_rectangle([4,4,tw-4,th-4],16,fill=col+(255,))
    d.rounded_rectangle([14,14,tw-14,th-14],10,outline=(255,255,255,200),width=4)
    d.text((tw//2,th//2-4),text,font=f,fill=(255,255,255,255) if col!=AM else BK+(255,),anchor="mm")
    s=2.2-1.2*pop(a); Lr=Lr.resize((max(1,int(tw*s)),max(1,int(th*s))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    if a<1: Lr.putalpha(Lr.getchannel("A").point(lambda v:int(v*min(1,a*1.6))))
    im.paste(Lr,(int(cx-Lr.width/2),int(cy-Lr.height/2)),Lr)
def bar(d,x0,y0,x1,frac,col,lab,h=60):
    d.rounded_rectangle([x0,y0,x1,y0+h],h//2,fill=CARD2)
    xe=x0+max(h,int((x1-x0)*frac)); d.rounded_rectangle([x0,y0,xe,y0+h],h//2,fill=col)
    d.text((x0+26,y0+h//2),lab,font=F("D",30),fill=BK,anchor="lm")
def score(im,d,gta,fn,y=1000,hl=None):
    board(d,y-60,y+250)
    d.text((290,y-20),"HEIM",font=F("D",30),fill=GY,anchor="mm"); d.text((790,y-20),"GAST",font=F("D",30),fill=GY,anchor="mm")
    d.text((290,y+30),"GTA VI",font=F("H",64),fill=WH,anchor="mm"); d.text((790,y+30),"FORTNITE",font=F("H",64),fill=WH,anchor="mm")
    ledtext(im,gta,290,y+150,130,GR if hl!="fn" else AM)
    ledtext(im,fn,790,y+150,130,RD if hl!="gta" else AM)
    d.text((540,y+150),":",font=F("H",110),fill=AM,anchor="mm")
def src_line(d,txt="Schätzung: Alinea Analytics · 22.–28.12.2026"):
    d.text((W//2,1590),txt,font=F("D",28),fill=GY,anchor="mm")
def frame(t):
    im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t); k=seg(t); lt=t-S[k]
    if k==0:  # Hook – ab Frame 0 komplett sichtbar
        d=panel(im,t,"c",0,1.05,1.3,0.3,0.6)
        score(im,d,"17,4","9,2",y=990)
        z=1+0.035*math.sin(t*6)
        d.text((W//2,1390),"FORTNITE",font=F("H",int(150*z)),fill=WH,anchor="mm")
        d.text((W//2,1530),"ERLEDIGT?!",font=fit(d,"ERLEDIGT?!","H",int(150*z),960),fill=RD,anchor="mm")
        card_stamp(im,"K.O.?!",830,560,pop((t-1.2)/0.35),ang=10)
        return im
    if k==1:
        d=panel(im,t,"c",S[1],1.25,1.05,0.7,0.3)
        u=ease((lt-0.3)/3.0); v=17.4*u
        board(d,940,1560)
        d.text((100,990),"HEIM: GTA VI",font=F("H",64),fill=WH,anchor="lm")
        d.text((100,1050),"Ø Spieler pro Tag · Weihnachtswoche",font=F("D",34),fill=GY,anchor="lm")
        ledtext(im,f"{v:4.1f}".replace(".",",")+" MIO",W//2,1190,150,GR)
        bar(d,100,1320,980,0.05+0.9*u,GR,"Zuschauer-Ränge voll")
        d.text((100,1430),"pro Tag – im Schnitt!",font=F("D",40),fill=WH,anchor="lm")
        src_line(d,"Schätzung: Alinea Analytics")
        return im
    if k==2:
        d=panel(im,t,"k",S[2],1.0,1.2,0.3,0.7)
        u=ease((lt-0.2)/1.4)
        board(d,940,1560)
        d.text((100,990),"GAST: FORTNITE",font=F("H",64),fill=WH,anchor="lm")
        ledtext(im,f"{9.2*u:3.1f}".replace(".",",")+" MIO",W//2,1150,140,RD)
        bar(d,100,1270,980,0.95,GR,"GTA VI  17,4 Mio.")
        bar(d,100,1360,980,0.95*9.2/17.4*u,RD,"FORTNITE  9,2 Mio.")
        src_line(d)
        card_stamp(im,"NUR 9,2!",W//2,620,pop((lt-0.9)/0.35),ang=-7,col=AM)
        return im
    if k==3:
        d=panel(im,t,"g",S[3],1.1,1.35,0.6,0.3)
        u=ease((lt-0.2)/1.8)
        board(d,940,1560)
        d.text((W//2,1000),"UMSATZ · 22.–28.12.",font=F("H",62),fill=AM,anchor="mm")
        ledtext(im,f"{3.6*u:3.1f}".replace(".",",")+"X",W//2,1200,230,GR)
        d.text((W//2,1400),"in nur einer Woche",font=F("D",42),fill=WH,anchor="mm")
        src_line(d)
        return im
    if k==4:
        d=panel(im,t,"g",S[4],1.35,1.15,0.2,0.5)
        board(d,940,1580)
        d.text((100,990),"GTA VI vs. DIE NÄCHSTEN 4",font=F("H",58),fill=WH,anchor="lm")
        names=["EA SPORTS FC 27","MADDEN NFL 27","NBA 2K27","COLLEGE FOOTBALL 27"]
        cols=[(90,150,255),(255,140,60),(200,90,255),(80,220,230)]
        # gestapelter Balken der 4 (je 1/4 von 1/3,6) vs GTA-Balken
        x0,x1=100,980; full=x1-x0; tot=full/3.6
        for i,(n,c) in enumerate(zip(names,cols)):
            a=ease((lt-0.15-0.45*i)/0.35)
            if a>0:
                y=1050+i*62
                d.text((100,y+24),n,font=F("D",40),fill=c,anchor="lm")
                xs=x0+int(tot*i/4); d.rectangle([xs,1340,xs+int(tot/4*a),1400],fill=c)
        d.text((100,1312),"alle 4 zusammen",font=F("D",30),fill=GY,anchor="lm")
        g=ease((lt-2.2)/0.8)
        if g>0:
            d.rectangle([x0,1440,x0+int(full*g),1500],fill=GR)
            d.text((x0+20,1470),"GTA VI  =  ×3,6",font=F("D",32),fill=BK,anchor="lm")
        card_stamp(im,"ZUSAMMEN!",W//2,620,pop((lt-2.6)/0.35),ang=8,col=RD)
        return im
    if k==5:
        d=panel(im,t,"p",S[5],1.0,1.25,0.5,0.5)
        u=ease((lt-0.1)/1.8)
        board(d,940,1560)
        d.text((W//2,1000),"KOPIEN INSGESAMT (PS5 + XBOX)",font=F("H",50),fill=WH,anchor="mm")
        ledtext(im,f"{int(65*u)} MIO",W//2,1190,190,AM)
        d.text((W//2,1360),"seit Release am 19.11.2026",font=F("D",38),fill=GY,anchor="mm")
        src_line(d,"Schätzung: Alinea Analytics · Stand 28.12.2026")
        card_stamp(im,"SCHÄTZUNG",W//2,620,pop((lt-1.4)/0.35),ang=-6,col=AM,size=66)
        return im
    if k==6:
        d=panel(im,t,"c",S[6],1.15,1.35,0.6,0.3)
        d.text((W//2,1010),"IST FORTNITE",font=fit(d,"IST FORTNITE","H",150,960),fill=WH,anchor="mm")
        d.text((W//2,1170),"JETZT GESCHICHTE?",font=fit(d,"JETZT GESCHICHTE?","H",130,960),fill=RD,anchor="mm")
        for i,(txt,col) in enumerate([("JA",GR),("NEIN",RD)]):
            a=pop((lt-0.4-0.3*i)/0.35)
            if a>0:
                cx=300+i*480; w2=int(200*a)
                d.rounded_rectangle([cx-w2,1290,cx+w2,1450],30,fill=BK,outline=col,width=6)
                if a>0.8: ledtext(im,txt,cx,1370,100,col)
        if lt>1.4: d.text((W//2,1550),"Ab in die Kommentare!",font=F("D",44),fill=GY,anchor="mm")
        return im
    d=panel(im,t,"p",S[7],1.3,1.15,0.4,0.5)
    d.text((W//2,1080),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL","H",140,960),fill=WH,anchor="mm")
    d.text((W//2,1240),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!","H",140,960),fill=AM,anchor="mm")
    d.text((W//2,1380),"Fortnite = Geschichte? Ja oder nein?",font=fit(d,"Fortnite = Geschichte? Ja oder nein?","D",44,960),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(3.2,(S[k+1]-S[k])*0.85) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
