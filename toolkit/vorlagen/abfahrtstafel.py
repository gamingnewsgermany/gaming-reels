# Vorlage "Bahnhof-Abfahrtstafel / Fallblatt-Anzeiger" (Bahnsteig-Beton-Grün/Tafel-Schwarz/Fallblatt-Gelb/Signal-Grün/Ausfall-Rot/Weiß):
# ABFAHRT-Kopf mit tickender Bahnhofsuhr + GLEIS-Pill, Bildpanel mit Gleis-Schild + Fahrleitungs-Linien,
# Fallblatt-Texte (Buchstaben rattern durch), Abfahrtstafel mit Zeilen DATUM/ZIEL/STATUS, großer Fallblatt-Zähler,
# Zugausfall-Zeile mit blinkendem FÄLLT AUS + Durchstreichen, Bahnsteig-Schild-Stempel, ABO/KAUFEN-Fahrkartenbuttons.
# Schrift: Archivo Black + Anonymous Pro Bold + Inter.
# Aufruf: python3 abfahrtstafel.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S kommagetrennt> <Zeilenzeiten kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
GF="/usr/share/fonts/truetype/google-fonts/ofl/"
FH=GF+"archivoblack/ArchivoBlack-Regular.ttf"; FM=GF+"anonymouspro/AnonymousPro-Bold.ttf"
FD="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
BG0=(44,58,56); BG1=(18,24,24); BK=(14,15,17); TILE=(30,32,36); LN=(70,80,80)
YE=(255,204,0); GN=(0,196,120); RD=(236,52,52); WH=(246,246,240); GY=(160,170,165)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
RT=[float(x) for x in sys.argv[5].split(",")]
PREV=sys.argv[6] if len(sys.argv)>6 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.9
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(kind,s):
    s=max(1,int(s)); p={"H":FH,"M":FM,"D":FD}[kind]
    if (p,s) not in _F: _F[(p,s)]=ImageFont.truetype(p,s)
    return _F[(p,s)]
def fit(d,t,kind,size,maxw):
    while d.textlength(t,font=F(kind,size))>maxw: size-=2
    return F(kind,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,amt,dark=(8,14,14)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.35)).enhance(1.3)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"g":prep("geldregen.png",(255,210,60),0.55),"r":prep("spieleregal.png",(120,255,190),0.5),
    "c":prep("couch_gamer.png",(255,110,100),0.55)}
PX,PY,PW,PH=60,410,960,480
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],14,fill=255)
# Hintergrund: Bahnsteig-Beton mit Verlauf, Fliesenfugen, gelbe Sicherheitslinie unten
BGIM=Image.new("RGB",(W,H)); _d=ImageDraw.Draw(BGIM)
for y in range(H):
    u=y/H; _d.line([(0,y),(W,y)],fill=tuple(int(BG0[j]*(1-u)+BG1[j]*u) for j in range(3)))
for x in range(0,W,135): _d.line([(x,0),(x,H)],fill=(36,48,46),width=2)
for y in range(0,H,135): _d.line([(0,y),(W,y)],fill=(36,48,46),width=2)
_d.rectangle([0,1640,W,1660],fill=YE)
for x in range(0,W,40): _d.rectangle([x,1664,x+20,1680],fill=(210,210,200))
random.seed(3)
def clock(d,cx,cy,r,t):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=WH,outline=BK,width=4)
    for i in range(12):
        a=i/12*2*math.pi; d.line([(cx+math.sin(a)*r*0.75,cy-math.cos(a)*r*0.75),(cx+math.sin(a)*r*0.92,cy-math.cos(a)*r*0.92)],fill=BK,width=3)
    a=(t*0.5)%(2*math.pi); d.line([(cx,cy),(cx+math.sin(a)*r*0.5,cy-math.cos(a)*r*0.5)],fill=BK,width=5)
    s=(int(t)%60)/60*2*math.pi; d.line([(cx,cy),(cx+math.sin(s)*r*0.8,cy-math.cos(s)*r*0.8)],fill=RD,width=3)
    d.ellipse([cx-5,cy-5,cx+5,cy+5],fill=RD)
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F("D",30),fill=(235,235,235),anchor="mm")
    d.rounded_rectangle([60,262,1020,362],12,fill=BK,outline=LN,width=3)
    clock(d,112,312,36,t)
    d.text((166,312),"ABFAHRT 2027",font=F("H",54),fill=WH,anchor="lm")
    d.rounded_rectangle([700,286,996,338],8,fill=YE)
    d.text((848,312),"GAME PASS · GLEIS 1",font=F("D",27),fill=BK,anchor="mm")
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45,sign="GLEIS 1"):
    src=IM[key]; u=ease((t-t0)/4.0); z=z0+(z1-z0)*u; ox=ox0+(ox1-ox0)*u
    cw,ch=int(PW/z),int(PH/z); cw=min(cw,src.width); ch=min(ch,src.height)
    x0=int((src.width-cw)*ox); y0=int((src.height-ch)*oy)
    c=src.crop((x0,y0,x0+cw,y0+ch)).resize((PW,PH),Image.BILINEAR)
    im.paste(c,(PX,PY),MASK)
    d=ImageDraw.Draw(im); d.rounded_rectangle([PX,PY,PX+PW,PY+PH],14,outline=YE,width=5)
    # Fahrleitung oben im Bild
    for k,yy in enumerate([PY+40,PY+70]):
        d.line([(PX+6,yy),(PX+PW-6,yy+10*k)],fill=(20,20,20),width=3)
    # Gleis-Schild
    d.rectangle([PX+PW-230,PY+PH-96,PX+PW-24,PY+PH-24],fill=(20,60,150),outline=WH,width=4)
    d.text((PX+PW-127,PY+PH-60),sign,font=F("H",34),fill=WH,anchor="mm")
    return d
CH="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
def flap(im,txt,x,y,size,col,t0,t,cw=None,per=0.045,anchor="l",tile=True):
    # Fallblatt-Text: jedes Zeichen rattert kurz, bis es steht
    d=ImageDraw.Draw(im); f=F("M",size); cw=cw or int(size*0.62); chh=int(size*1.2)
    n=len(txt); tw=n*cw
    if anchor=="m": x=x-tw//2
    for i,c in enumerate(txt):
        tt=t-t0-i*per
        if tt<0:
            if tile and c!=" ": d.rounded_rectangle([x+i*cw+2,y,x+(i+1)*cw-2,y+chh],4,fill=TILE)
            continue
        if tile and c!=" ":
            d.rounded_rectangle([x+i*cw+2,y,x+(i+1)*cw-2,y+chh],4,fill=TILE)
        show=c if (tt>0.28 or c==" ") else CH[int((t*40+i*7))%len(CH)]
        d.text((x+i*cw+cw//2,y+chh//2),show,font=f,fill=col,anchor="mm")
        if tile and c!=" ": d.line([(x+i*cw+2,y+chh//2),(x+(i+1)*cw-2,y+chh//2)],fill=(0,0,0),width=2)
    return tw
def stamp(im,text,cx,cy,a,ang=-8,col=RD,size=72):
    # Bahnsteig-Schild als Stempel
    if a<=0: return
    f=F("H",size); tw=int(ImageDraw.Draw(im).textlength(text,font=f))+80; th=size+64
    Lr=Image.new("RGBA",(tw,th),(0,0,0,0)); d=ImageDraw.Draw(Lr)
    d.rectangle([4,4,tw-4,th-4],fill=col+(255,))
    d.rectangle([14,14,tw-14,th-14],outline=(255,255,255,230),width=5)
    d.text((tw//2,th//2-6),text,font=f,fill=(255,255,255,255) if col!=YE else BK+(255,),anchor="mm")
    s=2.2-1.2*pop(a); Lr=Lr.resize((max(1,int(tw*s)),max(1,int(th*s))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    if a<1: Lr.putalpha(Lr.getchannel("A").point(lambda v:int(v*min(1,a*1.6))))
    im.paste(Lr,(int(cx-Lr.width/2),int(cy-Lr.height/2)),Lr)
def board(d,y0,y1): d.rounded_rectangle([50,y0,1030,y1],16,fill=BK,outline=LN,width=4)
ROWS=[("15.01","STRANGER THAN HEAVEN"),("18.02","PERSONA 4 REVIVAL"),("23.02","FABLE"),("04.03","WO LONG 2"),("2027 ","CLOCKWORK REVOLUTION")]
def src(d,txt): d.text((W//2,1605),txt,font=F("D",26),fill=GY,anchor="mm")
def frame(t):
    im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t); k=seg(t); lt=t-S[k]
    if k==0:  # Hook – ab Frame 0 komplett sichtbar
        d=panel(im,t,"g",0,1.05,1.3,0.3,0.6,sign="KASSE")
        board(d,930,1580)
        d.text((W//2,990),"NÄCHSTER HALT:",font=F("D",36),fill=GY,anchor="mm")
        z=1+0.03*math.sin(t*6)
        d.text((W//2,1120),"VOLLPREIS 2027?",font=fit(d,"VOLLPREIS 2027?","H",int(112*z),920),fill=WH,anchor="mm")
        d.text((W//2,1290),"SELBST SCHULD?!",font=fit(d,"SELBST SCHULD?!","H",int(118*z),920),fill=RD,anchor="mm")
        d.text((W//2,1450),"Day-One im Abo statt Vollpreis an der Kasse",font=fit(d,"Day-One im Abo statt Vollpreis an der Kasse","D",40,900),fill=YE,anchor="mm")
        stamp(im,"ZUG VERPASST?!",W//2+150,560,pop((t-1.3)/0.35),ang=8)
        return im
    if k==1:
        d=panel(im,t,"r",S[1],1.3,1.05,0.7,0.3)
        board(d,930,1580)
        d.text((W//2,990),"XBOX BESTÄTIGT",font=F("H",56),fill=WH,anchor="mm")
        flap(im,"5",W//2,1060,260,YE,S[1]+0.1,t,cw=200,anchor="m")
        d=ImageDraw.Draw(im)
        d.text((W//2,1430),"DAY-ONE-SPIELE FÜR 2027",font=fit(d,"DAY-ONE-SPIELE FÜR 2027","H",58,900),fill=GN,anchor="mm")
        src(d,"Xbox Game Pass auf X, 30.12.2026 · lt. VICE 01.01.2027")
        stamp(im,"BESTÄTIGT",W//2,620,pop((lt-1.6)/0.35),ang=-7,col=GN)
        return im
    if k==2:
        d=panel(im,t,"r",S[2],1.05,1.35,0.2,0.8)
        board(d,920,1590)
        d.text((90,960),"DATUM",font=F("D",28),fill=GY,anchor="lm"); d.text((260,960),"ZIEL",font=F("D",28),fill=GY,anchor="lm")
        d.text((990,960),"STATUS",font=F("D",28),fill=GY,anchor="rm")
        d.line([(70,985),(1010,985)],fill=LN,width=2)
        for i,(dt,nm) in enumerate(ROWS):
            y=1000+i*112
            if t<RT[i]-0.05:
                flap(im,"     ",76,y,46,YE,99,t,cw=32); flap(im," "*20,250,y,46,WH,99,t,cw=34)
                continue
            flap(im,dt,76,y,46,YE,RT[i],t,cw=32)
            flap(im,nm,250,y,46,WH,RT[i]+0.1,t,cw=34,per=0.03)
            d=ImageDraw.Draw(im)
            a=ease((t-RT[i]-0.6)/0.25)
            if a>0:
                d.rounded_rectangle([830,y+54,1010,y+96],8,fill=GN if i<4 else (40,110,200))
                d.text((920,y+75),"DAY ONE" if i<4 else "2027 TBA",font=F("D",26),fill=BK if i<4 else WH,anchor="mm")
            if i==0 or True:
                pass
        d=ImageDraw.Draw(im)
        src(d,"Termine lt. Xbox/VICE · Game Pass Ultimate + PC Game Pass")
        return im
    if k==3:
        d=panel(im,t,"r",S[3],1.35,1.1,0.8,0.4,sign="GLEIS 37")
        board(d,930,1580)
        d.text((W//2,990),"GAME-PASS-SPIELE 2027",font=F("H",52),fill=WH,anchor="mm")
        u=ease((lt-0.1)/1.6); n=int(round(37*u))
        flap(im,f"{n:02d}",W//2,1050,240,YE,-9,t,cw=180,anchor="m")
        d=ImageDraw.Draw(im)
        d.text((W//2,1420),"schon angekündigt – Stand 29.12.2026",font=F("D",40),fill=WH,anchor="mm")
        src(d,"Zählung: Xboxygen, 29.12.2026")
        stamp(im,"VOLLER FAHRPLAN",W//2,620,pop((lt-1.8)/0.35),ang=6,col=YE,size=62)
        return im
    if k==4:
        d=panel(im,t,"c",S[4],1.05,1.3,0.3,0.6,sign="GLEIS ?")
        board(d,930,1580)
        d.text((90,990),"ZUGAUSFALL",font=F("H",56),fill=RD,anchor="lm")
        flap(im,"CALL OF DUTY",90,1060,64,WH,S[4]+0.9,t,cw=50)
        d=ImageDraw.Draw(im)
        on=int(t*3)%2==0
        a=ease((lt-1.5)/0.3)
        if a>0:
            d.rounded_rectangle([90,1200,520,1290],10,fill=RD if on else (120,20,20))
            d.text((305,1245),"FÄLLT AUS",font=F("H",50),fill=WH,anchor="mm")
            xe=90+int(600*ease((lt-1.7)/0.4)); d.line([(84,1098),(xe,1098)],fill=RD,width=10)
        d.text((90,1360),"kommt nicht mehr zum",font=F("D",44),fill=WH,anchor="lm")
        d.text((90,1420),"Release in den Game Pass",font=F("D",44),fill=WH,anchor="lm")
        src(d,"lt. VICE 01.01.2027")
        stamp(im,"ABER!",820,600,pop((lt-0.1)/0.3),ang=-10)
        return im
    if k==5:
        d=panel(im,t,"g",S[5],1.2,1.4,0.5,0.4,sign="KASSE")
        board(d,930,1580)
        d.text((W//2,1030),"ABO ODER",font=fit(d,"ABO ODER","H",140,920),fill=WH,anchor="mm")
        d.text((W//2,1190),"KAUFEN?",font=fit(d,"KAUFEN?","H",140,920),fill=YE,anchor="mm")
        for i,(txt,col) in enumerate([("ABO",GN),("KAUFEN",YE)]):
            a=pop((lt-0.3-0.3*i)/0.35)
            if a>0:
                cx=300+i*480; w2=int(200*a)
                d.rounded_rectangle([cx-w2,1320,cx+w2,1480],14,fill=col)
                d.rectangle([cx-w2+14,1334,cx+w2-14,1466],outline=BK,width=3)
                if a>0.8: d.text((cx,1400),txt,font=F("H",70),fill=BK,anchor="mm")
        return im
    d=panel(im,t,"r",S[6],1.3,1.15,0.4,0.5)
    board(d,930,1580)
    d.text((W//2,1080),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL","H",112,920),fill=WH,anchor="mm")
    d.text((W//2,1230),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!","H",112,920),fill=YE,anchor="mm")
    d.text((W//2,1390),"Abo oder kaufen? Ab in die Kommentare!",font=fit(d,"Abo oder kaufen? Ab in die Kommentare!","D",42,900),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,1.8,S[1]+2.2,RT[2]+0.5,S[3]-0.3,S[3]+2.5,S[4]+2.6,S[5]+1.2,S[6]+1.2,TOTAL-0.5]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
