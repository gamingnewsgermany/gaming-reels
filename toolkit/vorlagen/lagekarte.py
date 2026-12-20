# Vorlage "Lagekarte / RTS-Taktik-HUD" (Oliv-Dunkel/Khaki/Signalrot/Funk-Grün): Koordinatengitter mit Planquadraten,
# Kopfzeile mit Funk-LED + Einsatz-Pill, Bildpanel als Aufklärungsbild mit Fadenkreuz + Koordinaten, wandernde Einheiten-Marker,
# Minimap, hochzählende Lage-Zähler mit Balken, Zwei-Fronten-Liste (KI vs. MENSCH) mit Häkchen, Funkspruch-Zitatkarte,
# Schablonen-Stempel, Entweder-oder-Buttons.
# Aufruf: python3 lagekarte.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(26,31,20); OL=(52,62,38); KH=(222,203,146); RD=(232,64,42); GR=(120,235,110); WH=(240,236,222); GY=(150,150,124)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,5.32,10.96,15.83,21.5,25.74,29.19]; S3B=18.75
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
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.45)).enhance(1.25)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(14,18,10)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("zimmer.png",(230,210,150),0.5),prep("pokal.png",(240,200,90),0.35),prep("rechenzentrum.png",(140,240,120),0.5)]
PX,PY,PW,PH=60,390,960,540
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM); random.seed(7)
for y in range(H):
    c=int(8*y/H); _d.line([(0,y),(W,y)],fill=(26+c,31+c,20+c//2))
for gx in range(0,W,120): _d.line([(gx,0),(gx,H)],fill=(38,46,30),width=2)
for gy in range(0,H,120): _d.line([(0,gy),(W,gy)],fill=(38,46,30),width=2)
for k,gx in enumerate(range(0,W,120)): _d.text((gx+6,1890),"ABCDEFGHI"[k],font=F(FM,20),fill=(70,82,56))
for k,gy in enumerate(range(120,H-60,120)): _d.text((6,gy+4),str(k+1),font=F(FM,20),fill=(70,82,56))
# Höhenlinien
for k in range(7):
    cx,cy=random.randint(100,980),random.randint(1000,1800)
    for r in range(40,220,45): _d.ellipse([cx-r*1.4,cy-r,cx+r*1.4,cy+r],outline=(40,49,31),width=2)
UNITS=[(random.uniform(0,6.28),random.uniform(0.2,0.6),random.randint(0,1)) for _ in range(9)]
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((60,312),"LAGEKARTE",font=F(FA,84),fill=KH,anchor="lm")
    blink=GR if int(t*2)%2==0 else OL; d.ellipse([500,298,526,324],fill=blink)
    d.rectangle([560,278,1020,346],fill=OL,outline=KH,width=4); d.text((790,312),"STEAM · RTS",font=F(FB,40),fill=KH,anchor="mm")
def panel(t,i):
    k=0 if i<1 else (1 if i<3 else 2); im=IM[k]; t0=[0,S[1],S[3]][k]; p=min(1,(t-t0)/7)
    z=[0.95-0.2*p,0.8+0.15*p,1.0-0.2*p][k]
    cw=int(im.width*z*0.85); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.55+0.35*p,0.5,0.3+0.4*p][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.5,0.3,0.5][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def crosshair(d,t):
    cx=PX+PW//2+int(180*math.sin(t*0.7)); cy=PY+PH//2+int(90*math.cos(t*0.9))
    d.ellipse([cx-50,cy-50,cx+50,cy+50],outline=RD,width=4); d.line([(cx-80,cy),(cx-20,cy)],fill=RD,width=4); d.line([(cx+20,cy),(cx+80,cy)],fill=RD,width=4)
    d.line([(cx,cy-80),(cx,cy-20)],fill=RD,width=4); d.line([(cx,cy+20),(cx,cy+80)],fill=RD,width=4)
    d.rectangle([PX,PY,PX+PW,PY+PH],outline=KH,width=6)
    d.rectangle([PX+16,PY+16,PX+300,PY+60],fill=(0,0,0)); d.text((PX+26,PY+38),f"AUFKLÄRUNG · {t:05.1f}s",font=F(FM,28),fill=GR,anchor="lm")
    d.text((PX+PW-20,PY+PH-30),f"N {48+t*0.01:.3f}  O {11+t*0.013:.3f}",font=F(FM,26),fill=KH,anchor="rm")
def units(d,t):
    for k,(ph,sp,side) in enumerate(UNITS):
        x=int(100+880*(0.5+0.45*math.sin(t*sp+ph))); y=int(1600+200*(0.5+0.45*math.cos(t*sp*1.3+ph)))
        col=RD if side else GR
        if side: d.polygon([(x,y-14),(x+14,y+10),(x-14,y+10)],outline=col,width=3)
        else: d.rectangle([x-12,y-9,x+12,y+9],outline=col,width=3)
def stamp(im,text,cx,cy,a,ang=-10,col=RD,size=80,sub=None):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    sw=0 if not sub else int(tmp.textlength(sub,font=F(FB,int(size*0.34))))
    bw=max(tw,sw)+70; bh=size+46+(int(size*0.5) if sub else 0)
    s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rectangle([10,10,bw+9,bh+9],fill=(20,24,14,200),outline=col+(255,),width=7)
    for k in range(10,bw+10,26): d.line([(k,10),(k+8,10)],fill=(20,24,14,255),width=7)  # Schablonen-Lücken
    d.text(((bw+20)//2,28+size//2+4),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text(((bw+20)//2,bh-12-int(size*0.2)),sub,font=F(FB,int(size*0.34)),fill=col+(255,),anchor="mm")
    sc=1.7-0.7*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t)
    im.paste(panel(t,i),(PX,PY)); crosshair(d,t)
    if i in (2,6): units(d,t)
    if i==0:
        d.text((W//2,1090),"1 TYP + KI",font=fit(d,"1 TYP + KI",FA,190,960),fill=KH,anchor="mm")
        d.text((W//2,1265),"SCHLÄGT DIE STUDIOS?!",font=fit(d,"SCHLÄGT DIE STUDIOS?!",FA,120,960),fill=WH,anchor="mm")
        d.text((W//2,1395),"Platz 1 der Steam-Topseller",font=F(FM,46),fill=GY,anchor="mm")
        stamp(im,"?!",900,PY+PH-110,1 if t<0.05 else pop(0.6+t/0.5),ang=-12,col=RD,size=120)
        return im
    if i==1:
        a=pop((t-S[1])/0.4)
        d.text((60,1010),"DEFILADE · ECHTZEIT-STRATEGIE",font=F(FB,44),fill=GR,anchor="lm")
        d.text((W//2,1190),"PLATZ 1",font=F(FA,int(230*max(0.3,a))),fill=KH,anchor="mm")
        d.text((W//2,1370),"Steam-Topseller weltweit (Early Access)",font=F(FM,42),fill=WH,anchor="mm")
        b=pop((t-S[1]-2.2)/0.4)
        if b>0:
            for k,txt in enumerate(["1 ENTWICKLER","SEIT 15.12."]):
                x=60+k*500; d.rectangle([x,1450,x+460,1530],fill=KH if k==0 else OL,outline=KH,width=4)
                d.text((x+230,1490),txt,font=F(FB,40),fill=BG if k==0 else KH,anchor="mm")
        stamp(im,"SOLO",830,PY+PH//2,(t-S[1]-3.0)/0.35,ang=9,col=RD,size=110)
        return im
    if i==2:
        d.text((60,1000),"LAGEBERICHT",font=F(FA,72),fill=GR,anchor="lm")
        rows=[("SPIELER GLEICHZEITIG",16195,"Peak Launch-Nacht (SteamDB)",0.3,"über "),("VERKÄUFE",60000,"Schätzung lt. Tracking-Seiten",2.4,"über ")]
        for k,(lab,val,src,dl,pre) in enumerate(rows):
            p=ease((t-S[2]-dl)/1.6)
            if t<S[2]+dl: continue
            y=1080+k*250
            d.text((60,y+20),lab,font=F(FB,38),fill=KH,anchor="lm")
            v=val*p if k==0 else 60000*p
            txt=(de(16000*p)+"+") if k==0 else (de(v)+"+")
            d.text((1020,y+20),txt,font=F(FA,96),fill=WH,anchor="rm")
            d.rectangle([60,y+90,1020,y+122],fill=OL); d.rectangle([60,y+90,60+int(960*p*(0.6 if k==0 else 1)),y+122],fill=GR if k==0 else KH)
            d.text((60,y+160),src,font=F(FM,32),fill=GY,anchor="lm")
        stamp(im,"GESCHÄTZT",800,1440,(t-S[2]-3.6)/0.35,ang=-8,col=KH,size=64)
        return im
    if i==3:
        d.text((60,1000),"WER HAT'S GEBAUT?",font=F(FA,72),fill=KH,anchor="lm")
        cols=[("KI (TEILS)",RD,["Texte","Gebäude","Effekte"],S[3]),("MENSCHEN",GR,["Soldaten","Sound","Musik"],S3B)]
        for c,(hd,col,items,t0) in enumerate(cols):
            x=60+c*500
            if t<t0: continue
            d.rectangle([x,1080,x+460,1160],fill=col); d.text((x+230,1120),hd,font=F(FA,56),fill=BG,anchor="mm")
            for k,it in enumerate(items):
                a=ease((t-t0-0.5-0.6*k)/0.3)
                if a<=0: continue
                y=1200+k*110; d.rectangle([x,y,x+460,y+90],outline=col,width=4)
                d.text((x+30,y+45),"✓" if False else ("■" if c else "▲"),font=F(FM,40),fill=col,anchor="lm")
                d.text((x+90+int(30*(1-a)),y+45),it,font=F(FB,46),fill=WH,anchor="lm")
        d.text((W//2,1560),"laut Offenlegung des Entwicklers auf Steam",font=F(FM,34),fill=GY,anchor="mm")
        stamp(im,"OFFENGELEGT",620,PY+PH//2,(t-S[3]-1.6)/0.35,ang=-9,col=RD,size=90)
        return im
    if i==4:
        a=ease((t-S[4])/0.5); y0=1020+int(40*(1-a))
        d.text((60,y0-20),"FUNKSPRUCH",font=F(FA,64),fill=GR,anchor="lm")
        d.rectangle([60,y0+30,1020,y0+420],fill=OL,outline=GR,width=5)
        d.text((100,y0+90),"„Bald ist KI den",font=F(FA,92),fill=WH,anchor="lm")
        d.text((100,y0+200),"Spielern egal.“",font=F(FA,92),fill=KH,anchor="lm")
        d.text((100,y0+300),"sinngemäß · Cliff Bleszinski",font=F(FB,38),fill=WH,anchor="lm")
        d.text((100,y0+355),"Erfinder von Gears of War, auf X",font=F(FM,32),fill=GY,anchor="lm")
        stamp(im,"EGAL?!",820,PY+PH//2,(t-S[4]-2.4)/0.35,ang=10,col=RD,size=110)
        return im
    if i==5:
        d.text((W//2,1040),"KI IM SPIEL:",font=fit(d,"KI IM SPIEL:",FA,130,960),fill=WH,anchor="mm")
        d.text((W//2,1190),"DEALBREAKER ODER EGAL?",font=fit(d,"DEALBREAKER ODER EGAL?",FA,120,960),fill=KH,anchor="mm")
        for k,(txt,col) in enumerate([("DEALBREAKER",RD),("EGAL",GR)]):
            a=pop((t-S[5]-1.4-0.3*k)/0.35)
            if a>0:
                cxb=290+k*500; w2=int(220*a)
                d.rectangle([cxb-w2,1320,cxb+w2,1470],fill=col); d.text((cxb,1395),txt,font=F(FA,max(1,int(70*min(1,a)))),fill=BG,anchor="mm")
        return im
    d.text((W//2,1080),"FOLGE DEM KANAL",font=F(FA,118),fill=WH,anchor="mm")
    d.text((W//2,1210),"FÜR MEHR INFOS!",font=F(FA,118),fill=KH,anchor="mm")
    d.text((W//2,1330),"Dealbreaker oder egal? Ab in die Kommentare",font=F(FM,38),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,3.0,8.5,14.5,17.5,20.5,24.0,28.0,30.0,31.0]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
