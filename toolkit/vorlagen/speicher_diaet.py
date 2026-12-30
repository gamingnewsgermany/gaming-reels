# Vorlage "Speicher-Diät / Abnehm-Tracker" (Fichtengrün mit Pulsraster/Fitness-Lime/Koralle/Creme/Himmelblau):
# DIÄT-TRACKER-Kopf mit schlagendem Herz + Pill, Bildpanel mit Lime-Rahmen + Waagen-Display (GB statt kg),
# Speicher-Balken, Abnehm-Kurve, Ursachen-Karte mit Tipptext + Textmarker, RAM-/Absturz-Meter,
# Checkliste, Vorher/Nachher-Säulen, Maßband-Stempel, JA/NEIN-Buttons.
# Schrift: Roboto Condensed Black (Variable) + DM Sans Bold.
# Aufruf: python3 speicher_diaet.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FR="/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
FD="/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
BG0=(9,40,37); BG1=(3,17,18); CARD=(15,56,52); CARD2=(22,74,68); LN=(48,110,100)
LI=(190,242,60); CO=(255,108,88); CR=(250,246,232); SK=(120,200,255); GY=(150,180,172); BK=(5,20,20)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
PREV=sys.argv[5] if len(sys.argv)>5 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(kind,s):
    s=max(1,int(s))
    if (kind,s) not in _F:
        if kind=="H": f=ImageFont.truetype(FR,s); f.set_variation_by_axes([900,75])
        else: f=ImageFont.truetype(FD,s); f.set_variation_by_axes([14,700])
        _F[(kind,s)]=f
    return _F[(kind,s)]
def fit(d,t,kind,size,maxw):
    while d.textlength(t,font=F(kind,size))>maxw: size-=2
    return F(kind,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,amt,dark=(4,22,20)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.35)).enhance(1.25)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"r":prep("spieleregal.png",(200,250,120),0.5),"z":prep("rechenzentrum.png",(130,210,255),0.55),
    "g":prep("glitch.png",(255,140,120),0.5),"c":prep("couch_gamer.png",(210,250,140),0.45)}
PX,PY,PW,PH=60,420,960,500
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],30,fill=255)
BGIM=Image.new("RGB",(W,H)); _d=ImageDraw.Draw(BGIM)
for y in range(H):
    u=y/H; _d.line([(0,y),(W,y)],fill=tuple(int(BG0[j]*(1-u)+BG1[j]*u) for j in range(3)))
for x in range(0,W,60): _d.line([(x,0),(x,H)],fill=(14,50,46))
for y in range(0,H,60): _d.line([(0,y),(W,y)],fill=(14,50,46))
def pulse_line(d,t):
    # wandernde EKG-Linie im Hintergrund unten
    pts=[]
    for x in range(0,W+1,8):
        p=((x+t*260)%540)
        y=1800
        if 200<p<230: y-=60*math.sin((p-200)/30*math.pi)
        elif 230<p<250: y+=40*math.sin((p-230)/20*math.pi)
        pts.append((x,y))
    d.line(pts,fill=(30,90,80),width=4)
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F("D",30),fill=(235,235,235),anchor="mm")
    d.rounded_rectangle([60,270,1020,370],24,fill=CARD,outline=LN,width=3)
    b=1+0.18*max(0,math.sin(t*7))**8
    cx,cy=112,320; r=20*b
    d.ellipse([cx-r,cy-r*0.9,cx,cy+r*0.1],fill=CO); d.ellipse([cx,cy-r*0.9,cx+r,cy+r*0.1],fill=CO)
    d.polygon([(cx-r,cy-r*0.35),(cx+r,cy-r*0.35),(cx,cy+r)],fill=CO)
    d.text((158,322),"SPEICHER-DIÄT",font=F("H",56),fill=CR,anchor="lm")
    d.rounded_rectangle([700,292,996,348],28,fill=LI)
    d.text((848,320),"XBOX-TRACKER",font=F("H",36),fill=BK,anchor="mm")
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45,glitch=False):
    src=IM[key]; u=ease((t-t0)/4.0); z=z0+(z1-z0)*u; ox=ox0+(ox1-ox0)*u
    cw,ch=int(PW/z),int(PH/z); cw=min(cw,src.width); ch=min(ch,src.height)
    x0=int((src.width-cw)*ox); y0=int((src.height-ch)*oy)
    c=src.crop((x0,y0,x0+cw,y0+ch)).resize((PW,PH),Image.BILINEAR)
    if glitch and int(t*12)%5==0:
        sh=random.Random(int(t*12)).randint(-30,30); band=c.crop((0,200,PW,280)); c.paste(band,(sh,200))
    im.paste(c,(PX,PY),MASK)
    d=ImageDraw.Draw(im); d.rounded_rectangle([PX,PY,PX+PW,PY+PH],30,outline=LI,width=6)
    return d
def scale(d,val,cx,cy,col=LI,lab="GB",w=420):
    d.rounded_rectangle([cx-w//2,cy-80,cx+w//2,cy+80],22,fill=BK,outline=col,width=5)
    d.text((cx+30,cy+4),f"{val:d}",font=F("H",120),fill=col,anchor="rm")
    d.text((cx+50,cy+30),lab,font=F("H",56),fill=col,anchor="lm")
def sbar(d,x0,y0,x1,frac,col,lab):
    d.rounded_rectangle([x0,y0,x1,y0+56],28,fill=CARD2)
    xe=x0+max(56,int((x1-x0)*frac)); d.rounded_rectangle([x0,y0,xe,y0+56],28,fill=col)
    d.text((x0+24,y0+28),lab,font=F("D",30),fill=BK,anchor="lm")
def stamp(im,text,cx,cy,a,ang=-8,col=CO,size=84):
    if a<=0: return
    f=F("H",size); tw=int(ImageDraw.Draw(im).textlength(text,font=f))+80; th=size+60
    L=Image.new("RGBA",(tw,th),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([6,6,tw-6,th-6],14,outline=col+(255,),width=8)
    for k in range(0,tw,22): d.line([(k,th-20),(k,th-8)],fill=col+(255,),width=4)  # Maßband-Striche
    d.text((tw//2,th//2-6),text,font=f,fill=col+(255,),anchor="mm")
    s=2.2-1.2*pop(a); L=L.resize((max(1,int(tw*s)),max(1,int(th*s))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    if a<1: L.putalpha(L.getchannel("A").point(lambda v:int(v*min(1,a*1.6))))
    im.paste(L,(int(cx-L.width/2),int(cy-L.height/2)),L)
def card(d,y0,y1,col=CARD): d.rounded_rectangle([60,y0,1020,y1],28,fill=col,outline=LN,width=3)
def frame(t):
    im=BGIM.copy(); d=ImageDraw.Draw(im); pulse_line(d,t); head(d,t); k=seg(t); lt=t-S[k]
    if k==0:  # Hook – ab Frame 0 komplett sichtbar
        d=panel(im,t,"r",0,1.05,1.35,0.2,0.6)
        z=1+0.04*math.sin(t*6)
        d.rounded_rectangle([PX+30,PY+PH-110,PX+PW-30,PY+PH-30],20,fill=BK)
        sbar(d,PX+50,PY+PH-98,PX+PW-50,0.97,CO,"SPEICHER VOLL")
        d.text((W//2,1060),"82 GB",font=F("H",int(260*z)),fill=CO,anchor="mm")
        d.text((W//2,1250),"DATENMÜLL?!",font=fit(d,"DATENMÜLL?!","H",170,960),fill=CR,anchor="mm")
        d.text((W//2,1390),"AUF DEINER XBOX",font=fit(d,"AUF DEINER XBOX","H",110,960),fill=LI,anchor="mm")
        stamp(im,"UNNÖTIG!",820,560,pop((t-1.4)/0.35),ang=10)
        return im
    if k==1:
        d=panel(im,t,"r",S[1],1.2,1.0,0.8,0.4)
        u=ease(lt/2.2); v=int(100*u)
        card(d,960,1520)
        d.text((100,1010),"PATIENT: WARHOUNDS",font=F("H",62),fill=CR,anchor="lm")
        d.text((100,1072),"Taktikspiel · Xbox Series X|S · seit 23.12.",font=F("D",36),fill=GY,anchor="lm")
        d.text((100,1170),"STARTGEWICHT",font=F("H",50),fill=GY,anchor="lm")
        scale(d,v,800,1180,CO)
        sbar(d,100,1320,980,0.08+0.9*u,CO,f"rund {v} GB")
        d.text((100,1430),"Laut Entwickler „ca. 100 GB“",font=F("D",34),fill=GY,anchor="lm")
        return im
    if k==2:
        d=panel(im,t,"z",S[2],1.0,1.25,0.3,0.7)
        u=ease((lt-0.3)/1.6); v=int(round(100-82*u))
        card(d,960,1560)
        d.text((W//2,1010),"UPDATE · 28.12.2026",font=F("H",56),fill=LI,anchor="mm")
        scale(d,v,W//2,1160,LI if v<40 else CO,w=520)
        # Abnehmkurve
        pts=[(140+i*8,1300+int(160*(1-math.exp(-i/14)))) for i in range(int(100*max(0.02,u))+1)]
        if len(pts)>1: d.line(pts,fill=LI,width=8)
        d.text((940,1300),"−82 %",font=F("H",90),fill=LI,anchor="rm")
        stamp(im,"NUR NOCH 18!",W//2,640,pop((t-S[2]-1.8)/0.35),ang=-7,col=LI)
        return im
    if k==3:
        d=panel(im,t,"z",S[3],1.3,1.5,0.7,0.4)
        card(d,960,1500)
        d.text((100,1010),"DIAGNOSE (LAUT ENTWICKLER):",font=F("H",50),fill=SK,anchor="lm")
        txt=["„unnötige Batching-","Konfiguration“ im","Xbox-Build"]
        n=int(lt*26); y=1110
        for i,line in enumerate(txt):
            s=line[:max(0,n)]; n-=len(line)
            if i==0 and lt>1.0:
                w=d.textlength(line,font=F("H",86)); d.rectangle([96,y-46,96+w*ease((lt-1.0)/0.6),y+46],fill=(110,140,30))
            d.text((100,y),s,font=F("H",86),fill=CR,anchor="lm"); y+=110
        stamp(im,"FEHLER GEFUNDEN",W//2,640,pop((t-S[3]-2.2)/0.35),ang=6,col=SK,size=70)
        return im
    if k==4:
        d=panel(im,t,"g",S[4],1.1,1.3,0.3,0.6,glitch=lt<2.0)
        card(d,960,1520)
        d.text((100,1010),"NEBENWIRKUNGEN",font=F("H",60),fill=CO,anchor="lm")
        u=ease(lt/0.9)
        d.text((100,1110),"SPEICHER-HUNGER",font=F("D",38),fill=CR,anchor="lm")
        sbar(d,100,1140,980,0.95*u,CO,"RAM: zu hoch")
        d.text((100,1270),"ABSTÜRZE",font=F("D",38),fill=CR,anchor="lm")
        for i in range(6):
            a=pop((lt-0.3-0.15*i)/0.3)
            if a>0:
                cx=150+i*150; r=int(46*a)
                d.ellipse([cx-r,1350-r,cx+r,1350+r],fill=CO)
                if a>0.8: d.line([(cx-16,1334),(cx+16,1366)],fill=BK,width=9); d.line([(cx-16,1366),(cx+16,1334)],fill=BK,width=9)
        stamp(im,"GEFIXT!",W//2,1450,pop((lt-1.8)/0.35),ang=-6,col=LI)
        return im
    if k==5:
        d=panel(im,t,"r",S[5],1.4,1.2,0.1,0.3)
        card(d,960,1460)
        d.text((100,1010),"MUSKELMASSE-CHECK",font=F("H",60),fill=LI,anchor="lm")
        for i,txt in enumerate(["Inhalte: alles noch drin","Kein Content gestrichen","Laut Entwickler: kein Downgrade"]):
            a=ease((lt-0.15-0.35*i)/0.3)
            if a>0:
                y=1110+i*110
                d.rounded_rectangle([100,y-36,172,y+36],14,fill=LI if a>0.9 else CARD2)
                if a>0.9: d.line([(116,y),(132,y+18),(160,y-20)],fill=BK,width=10)
                d.text((200,y),txt,font=F("D",44),fill=CR,anchor="lm")
        stamp(im,"NIX GEKÜRZT",W//2,640,pop((lt-1.0)/0.35),ang=8,col=LI)
        return im
    if k==6:
        d=panel(im,t,"c",S[6],1.0,1.15,0.5,0.6)
        card(d,960,1560)
        d.text((W//2,1010),"VORHER / NACHHER",font=F("H",66),fill=CR,anchor="mm")
        u=ease(lt/0.9)
        for i,(v,col,lab) in enumerate([(100,CO,"VORHER"),(18,LI,"NACHHER")]):
            cx=330+i*420; hgt=int(300*v/100*u); base=1480
            d.rounded_rectangle([cx-110,base-hgt,cx+110,base],18,fill=col)
            d.text((cx,base-hgt-50),f"{v} GB",font=F("H",72),fill=col,anchor="mm")
            d.text((cx,base+36),lab,font=F("D",34),fill=GY,anchor="mm")
        stamp(im,"18 STATT 100",W//2,640,pop((lt-0.8)/0.35),ang=-9)
        return im
    if k==7:
        d=panel(im,t,"c",S[7],1.15,1.35,0.6,0.3)
        d.text((W//2,1030),"RIESEN-DOWNLOADS",font=fit(d,"RIESEN-DOWNLOADS","H",140,960),fill=CR,anchor="mm")
        d.text((W//2,1180),"= FAULHEIT?",font=fit(d,"= FAULHEIT?","H",150,960),fill=CO,anchor="mm")
        for i,(txt,col) in enumerate([("JA",LI),("NEIN",CO)]):
            a=pop((lt-0.6-0.3*i)/0.35)
            if a>0:
                cx=300+i*480; w2=int(200*a)
                d.rounded_rectangle([cx-w2,1300,cx+w2,1460],80,fill=CARD2,outline=col,width=6)
                if a>0.8: d.text((cx,1384),txt,font=F("H",90),fill=col,anchor="mm")
        if lt>1.6: d.text((W//2,1560),"Ab in die Kommentare!",font=F("D",44),fill=GY,anchor="mm")
        return im
    d=panel(im,t,"c",S[8],1.35,1.2,0.3,0.5)
    d.text((W//2,1090),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL","H",140,960),fill=CR,anchor="mm")
    d.text((W//2,1240),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!","H",140,960),fill=LI,anchor="mm")
    d.text((W//2,1370),"Riesen-Downloads = Faulheit? Ja oder nein?",font=fit(d,"Riesen-Downloads = Faulheit? Ja oder nein?","D",44,960),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(3.2,(S[k+1]-S[k])*0.85) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
