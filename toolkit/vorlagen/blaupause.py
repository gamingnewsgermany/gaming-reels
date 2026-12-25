# Vorlage "Blaupause / Patentzeichnung" (Blueprint-Blau/Linien-Weiß/Cyan/Signalgelb/Magenta):
# Raster-Hintergrund mit Mess-Ticks, Schriftfeld-Kopf PATENTAMT-AKTE mit blinkender LED + PATENT-Pill,
# Bildpanel mit Bemaßungspfeilen + Eck-Kreuzen, Patentschrift-Deckblatt (Nummer tippt sich auf),
# Schnittzeichnung einer Taste mit Magnet/Sensor/Feld-Linien (Taste wippt), Tastenweg-Kurve mit
# KI-Vorhersage-Linie, Lag-Tacho mit Nadel Richtung 0, PS6-Fragezeichen-Karte, Skill-Meinungstafel,
# Ingenieurs-Stempel (rechteckig mit Doppelrahmen), GENIAL/CHEAT-Schalter.
# Aufruf: python3 blaupause.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FT="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BP=(13,46,102); BP2=(22,64,132); LN=(232,240,255); CY=(96,222,255); YE=(255,212,40); MG=(255,72,140); DK=(6,24,58)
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
BGIM=Image.new("RGB",(W,H),BP); _d=ImageDraw.Draw(BGIM)
for x in range(0,W,30): _d.line([(x,0),(x,H)],fill=BP2 if x%150 else (34,84,160),width=1 if x%150 else 2)
for y in range(0,H,30): _d.line([(0,y),(W,y)],fill=BP2 if y%150 else (34,84,160),width=1 if y%150 else 2)
_d.rectangle([24,24,W-25,H-25],outline=LN,width=3); _d.rectangle([36,36,W-37,H-37],outline=(120,160,220),width=1)
for y in range(60,H-60,60): _d.line([(24,y),(40 if y%300 else 52,y)],fill=LN,width=2)
def prep(n,tint,amt,dark=(4,20,52)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.3)).enhance(1.25)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"a":prep("controller.png",(120,220,255),0.55),"b":prep("headset.png",(255,90,160),0.5),"c":prep("arcade.png",(255,215,80),0.5)}
PX,PY,PW,PH=90,420,900,480
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=DK,outline=(90,130,200),width=2); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,238,245),anchor="mm")
    d.rectangle([60,270,1020,360],outline=LN,width=3); d.line([(660,270),(660,360)],fill=LN,width=3)
    a=int(t*2)%2==0
    d.ellipse([84,300,114,330],fill=MG if a else (110,40,70))
    d.text((134,315),"PATENTAMT-AKTE",font=F(FN,58),fill=LN,anchor="lm")
    d.text((840,300),"BLATT 1/1",font=F(FT,26),fill=CY,anchor="mm")
    d.rounded_rectangle([700,320,980,352],16,fill=YE); d.text((840,336),"PATENT · US",font=F(FB,24),fill=DK,anchor="mm")
def corner(d,x,y,s=22):
    d.line([(x-s,y),(x+s,y)],fill=CY,width=3); d.line([(x,y-s),(x,y+s)],fill=CY,width=3)
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45):
    src=IM[key]; p=ease((t-t0)/6)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    im.paste(c,(PX,PY)); d=ImageDraw.Draw(im)
    d.rectangle([PX,PY,PX+PW,PY+PH],outline=LN,width=4)
    for (cx,cy) in [(PX,PY),(PX+PW,PY),(PX,PY+PH),(PX+PW,PY+PH)]: corner(d,cx,cy)
    # Bemaßung
    y=PY+PH+34; d.line([(PX,y),(PX+PW,y)],fill=CY,width=2)
    d.polygon([(PX,y),(PX+16,y-8),(PX+16,y+8)],fill=CY); d.polygon([(PX+PW,y),(PX+PW-16,y-8),(PX+PW-16,y+8)],fill=CY)
    d.rectangle([W//2-90,y-16,W//2+90,y+16],fill=BP); d.text((W//2,y),"ABB. 1",font=F(FT,26),fill=CY,anchor="mm")
    return d
def stamp(im,text,cx,cy,a,col=MG,size=60,ang=-10):
    if a<=0: return
    f=F(FN,size); tw=int(ImageDraw.Draw(Image.new("RGB",(1,1))).textlength(text,font=f))
    bw,bh=tw+90,size+70
    s=Image.new("RGBA",(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rectangle([4,4,bw-5,bh-5],outline=col+(255,),width=8); d.rectangle([18,18,bw-19,bh-19],outline=col+(255,),width=3)
    d.text((bw//2,bh//2),text,font=f,fill=col+(255,),anchor="mm")
    random.seed(len(text)*11)
    for _ in range(55):
        x,y=random.randint(0,bw),random.randint(0,bh); d.ellipse([x,y,x+5,y+5],fill=(0,0,0,0))
    sc=1.7-0.7*pop(a); s=s.resize((max(1,int(bw*sc)),max(1,int(bh*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*0.93*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def typed(d,x,y,txt,t,t0,font,col=LN,cps=30,anchor="lm"):
    n=int(max(0,(t-t0)*cps)); s=txt[:n]
    d.text((x,y),s,font=font,fill=col,anchor=anchor)
    if n<len(txt) and n>0 and int(t*4)%2==0: d.text((x+d.textlength(s,font=font)+4,y),"▌",font=font,fill=YE,anchor="lm")
def sheet(d,y0,y1):
    d.rectangle([70,y0+10,1030,y1+10],fill=DK); d.rectangle([60,y0,1020,y1],fill=(18,58,124),outline=LN,width=3)
def switch(d,cx,cy,txt,col,a,on=False):
    if a<=0: return
    s=max(0.3,min(1,a)); w=int(400*s); h=int(170*s)
    d.rounded_rectangle([cx-w//2,cy-h//2,cx+w//2,cy+h//2],22,fill=DK,outline=col,width=7)
    k=int(60*s); kx=cx-w//2+30+(w-60-2*k if on else 0)
    d.rounded_rectangle([cx-w//2+24,cy+h//2-52,cx+w//2-24,cy+h//2-20],16,fill=(30,60,110))
    d.ellipse([kx,cy+h//2-36-k//2+4,kx+k,cy+h//2-36+k//2+4],fill=col if on else LN)
    d.text((cx,cy-int(22*s)),txt,font=F(FN,int(80*max(0.2,s))),fill=col,anchor="mm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im)
    head(d,t)
    if i==0:
        d=panel(im,t,"a",0,0.62,0.5,0.3,0.55)
        d.text((W//2,1110),"DEIN CONTROLLER",font=fit(d,"DEIN CONTROLLER",FN,150,940),fill=LN,anchor="mm")
        d.text((W//2,1290),"DRÜCKT FÜR DICH?!",font=fit(d,"DRÜCKT FÜR DICH?!",FN,170,940),fill=YE,anchor="mm")
        d.text((W//2,1430),"Sonys neues Patent",font=F(FM,52),fill=CY,anchor="mm")
        stamp(im,"?!",900,PY+70,1.0,col=YE,size=80,ang=8)
        if t>1.3: stamp(im,"KI AN BORD",300,PY+PH-60,(t-1.3)/0.3,col=MG,size=56,ang=-9)
        return im
    if i==1:
        sheet(d,420,1500); t0=S[1]
        d.text((110,480),"PATENTSCHRIFT",font=F(FN,96),fill=LN,anchor="lm")
        d.line([(110,560),(970,560)],fill=CY,width=3)
        f=F(FT,40)
        typed(d,110,640,"Nr.  US 2026/0402569 A1",t,t0+0.1,f,col=YE,cps=40)
        typed(d,110,710,"Anmelder: Sony Interactive Ent.",t,t0+0.6,F(FT,34),cps=50)
        typed(d,110,770,"Eingereicht: Juni 2025",t,t0+1.0,F(FT,34),cps=50)
        typed(d,110,830,"Veröffentlicht: Dezember 2026",t,t0+1.3,F(FT,34),cps=50)
        a=ease((t-t0-0.8)/0.4)
        if a>0:
            d.text((540,975),"Titel:",font=F(FM,34),fill=CY,anchor="mm")
            d.rectangle([110,920,970,1180],outline=LN,width=3)
            d.text((540,1040),"„Multi-Sensor Controller",font=fit(d,"„Multi-Sensor Controller",FB,52,820),fill=LN,anchor="mm")
            d.text((540,1115),"Button System“",font=F(FB,52),fill=LN,anchor="mm")
        stamp(im,"VERÖFFENTLICHT",560,1360,(t-t0-1.2)/0.3,col=MG,size=56,ang=-8)
        return im
    if i==2:
        t0=S[2]
        d.text((W//2,470),"SCHNITT A–A: EINE TASTE",font=fit(d,"SCHNITT A–A: EINE TASTE",FN,84,940),fill=LN,anchor="mm")
        cx=W//2; press=0.5+0.5*math.sin((t-t0)*3.2)
        dy=int(70*max(0,press))
        # Gehäuse
        d.rectangle([200,1100,880,1400],outline=LN,width=4)
        d.line([(200,1250),(880,1250)],fill=(120,160,220),width=2)
        # Taste
        a=ease((t-t0)/0.4)
        d.rounded_rectangle([cx-170,700+dy,cx+170,840+dy],30,outline=LN,width=6,fill=(26,70,140))
        d.rectangle([cx-50,840+dy,cx+50,1080+dy//2],outline=LN,width=4)
        # Magnet
        if t>t0+0.5:
            d.rectangle([cx-50,980+dy//2,cx+50,1060+dy//2],fill=MG); d.text((cx,1020+dy//2),"N S",font=F(FB,34),fill=LN,anchor="mm")
            d.line([(cx+60,1020+dy//2),(860,900)],fill=MG,width=3); d.text((1000,880),"MAGNET",font=F(FT,34),fill=MG,anchor="rm")
        # Sensor + Feldlinien
        if t>t0+1.0:
            d.rectangle([cx-110,1270,cx+110,1330],fill=CY); d.text((cx,1300),"SENSOR",font=F(FB,32),fill=DK,anchor="mm")
            for k in range(3):
                r=60+k*40+int(20*((t*2)%1)); d.arc([cx-r,1150-r//2,cx+r,1150+r//2],200,340,fill=YE,width=3)
            d.line([(cx-120,1300),(170,1500)],fill=CY,width=3); d.text((80,1540),"MISST POSITION",font=F(FT,34),fill=CY,anchor="lm")
        d.text((W//2,1660),"Magnet in jeder Taste",font=F(FB,58),fill=YE,anchor="mm")
        d.text((W//2,1740),"Sensor liest den Tastenweg mit",font=F(FM,40),fill=LN,anchor="mm")
        return im
    if i==3:
        t0=S[3]
        d.text((W//2,470),"DIAGRAMM: TASTENWEG",font=fit(d,"DIAGRAMM: TASTENWEG",FN,90,940),fill=LN,anchor="mm")
        gx0,gy0,gx1,gy1=140,620,960,1180
        d.rectangle([gx0,gy0,gx1,gy1],fill=(10,38,88),outline=LN,width=3)
        d.text((gx0,gy1+40),"ZEIT →",font=F(FT,30),fill=CY,anchor="lm"); d.text((gx0-10,gy0-30),"GEDRÜCKT",font=F(FT,30),fill=CY,anchor="lm")
        ty=gy0+120; d.line([(gx0,ty),(gx1,ty)],fill=(140,170,220),width=2); d.text((gx1-10,ty-22),"KLICK",font=F(FT,26),fill=LN,anchor="rm")
        p=ease((t-t0-0.2)/3.0); n=int(60*p)
        pts=[]
        for k in range(n+1):
            x=k/60; yv=1/(1+math.exp(-(x-0.55)*12))
            pts.append((gx0+20+x*(gx1-gx0-40),gy1-20-yv*(gy1-gy0-60)))
        if len(pts)>1: d.line(pts,fill=LN,width=6)
        # KI-Vorhersage
        if t>t0+1.6:
            q=ease((t-t0-1.6)/0.5); xk=gx0+20+0.42*(gx1-gx0-40)
            d.line([(xk,gy0+10),(xk,gy1-10)],fill=MG,width=5)
            d.rounded_rectangle([xk-150,gy0+180,xk+150,gy0+250],14,fill=MG); d.text((xk,gy0+215),"KI: GLEICH!",font=F(FB,36),fill=LN,anchor="mm")
        d.text((W//2,1320),"KI SAGT DEN DRUCK",font=fit(d,"KI SAGT DEN DRUCK",FN,120,940),fill=LN,anchor="mm")
        d.text((W//2,1460),"VORHER",font=F(FN,150),fill=YE,anchor="mm")
        stamp(im,"BEVOR DU DRÜCKST",W//2,1660,(t-t0-2.6)/0.3,col=MG,size=56,ang=-6)
        return im
    if i==4:
        t0=S[4]
        d.text((W//2,480),"ZIEL: INPUT-LAG",font=fit(d,"ZIEL: INPUT-LAG",FN,120,940),fill=LN,anchor="mm")
        cx,cy,r=W//2,1060,340
        d.arc([cx-r,cy-r,cx+r,cy+r],180,360,fill=LN,width=8)
        for k in range(11):
            ang=math.radians(180+18*k); x1,y1=cx+r*math.cos(ang),cy+r*math.sin(ang); x2,y2=cx+(r-40)*math.cos(ang),cy+(r-40)*math.sin(ang)
            d.line([(x1,y1),(x2,y2)],fill=CY,width=4)
        d.text((cx-r+30,cy+40),"0",font=F(FN,70),fill=YE,anchor="mm"); d.text((cx+r-30,cy+40),"LAG",font=F(FN,56),fill=MG,anchor="mm")
        p=ease((t-t0-0.2)/1.8); ang=math.radians(320-130*p+3*math.sin(t*20)*(1-p))
        d.line([(cx,cy),(cx+(r-60)*math.cos(ang),cy+(r-60)*math.sin(ang))],fill=YE,width=12); d.ellipse([cx-24,cy-24,cx+24,cy+24],fill=YE)
        d.text((W//2,1260),"FAST NULL",font=F(FN,190),fill=YE,anchor="mm")
        d.text((W//2,1420),"Konkrete Zahl nennt das Patent nicht",font=fit(d,"Konkrete Zahl nennt das Patent nicht",FM,42,940),fill=CY,anchor="mm")
        stamp(im,"THEORIE",800,1600,(t-t0-1.4)/0.3,col=MG,size=60,ang=-10)
        return im
    if i==5:
        t0=S[5]; d=panel(im,t,"a",t0,0.45,0.38,0.75,0.5)
        a=pop((t-t0-0.1)/0.4)
        if a>0:
            d.text((W//2,1090),"KOMMT DAS IN DIE",font=fit(d,"KOMMT DAS IN DIE",FN,110,940),fill=LN,anchor="mm")
            d.text((W//2,1250),"PS6?",font=F(FN,int(190*max(0.2,a))),fill=YE,anchor="mm")
        d.text((W//2,1400),"Völlig offen – erstmal nur ein Patent",font=fit(d,"Völlig offen – erstmal nur ein Patent",FM,44,940),fill=CY,anchor="mm")
        stamp(im,"UNBESTÄTIGT",W//2,1590,(t-t0-1.6)/0.3,col=MG,size=64,ang=-7)
        return im
    if i==6:
        t0=S[6]; d=panel(im,t,"b",t0,0.6,0.45,0.2,0.6)
        lines=[("DIE KI WEISS,",LN),("DASS DU SPRINGST –",LN),("IST DAS NOCH",LN),("DEIN SKILL?",YE)]
        for k,(l,c) in enumerate(lines):
            a=ease((t-t0-1.3-1.1*k)/0.3)
            if a<=0: continue
            d.text((90+int(40*(1-a)),1020+k*140),l,font=fit(d,l,FN,120 if k<3 else 150,900),fill=c,anchor="lm")
        stamp(im,"MEINUNG",850,PY+70,(t-t0-0.6)/0.3,col=YE,size=52,ang=9)
        return im
    if i==7:
        t0=S[7]; d=panel(im,t,"c",t0,0.55,0.45,0.4,0.5)
        d.text((W//2,1060),"GENIAL ODER CHEAT?",font=fit(d,"GENIAL ODER CHEAT?",FN,130,940),fill=LN,anchor="mm")
        switch(d,300,1290,"GENIAL",CY,pop((t-t0-0.2)/0.35),on=t>t0+0.9)
        switch(d,780,1290,"CHEAT",MG,pop((t-t0-0.5)/0.35),on=t>t0+1.2)
        d.text((W//2,1460),"Ab in die Kommentare!",font=F(FM,48),fill=YE,anchor="mm")
        return im
    t0=S[8]; d=panel(im,t,"c",t0,0.42,0.36,0.75,0.5)
    d.text((W//2,1090),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FN,140,940),fill=LN,anchor="mm")
    d.text((W//2,1250),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FN,140,940),fill=YE,anchor="mm")
    d.text((W//2,1390),"KI-Controller: Genial oder Cheat?",font=fit(d,"KI-Controller: Genial oder Cheat?",FM,46,940),fill=CY,anchor="mm")
    return im
if PREV:
    ts=[0.0,2.0]+[S[k]+min(3.0,(S[k+1]-S[k])*0.9) if k+1<len(S) else S[k]+1.5 for k in range(1,len(S))]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet_=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet_.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet_.save(PREV); frame(2.0).save(PREV.replace(".png","_hook.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
