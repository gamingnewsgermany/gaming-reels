# Vorlage "Laborbefund / Teststreifen" (Klinik-Weiß/Mint/Koralle/Tinte/Lavendel, helles Theme):
# Laborbefund-Kopf mit PROBE-Pill + Blink-LED, Mess-Raster, gezeichneter digitaler Teststab mit Mini-LCD
# (echtes Niedrigauflösungs-Bild 160x80 mit Ruckel-Bildrate), Pixel-Vergleich mit Zählern, Signal-Kette
# mit wandernden Datenpaketen, FPS-Tacho 0,5 -> 12, Ergebnis-Fenster mit Teststrichen, Befund-Stempel, JA/NEIN.
# Aufruf: python3 laborbefund.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FX="/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Bold.ttf"
PA=(243,246,245); INK=(29,36,51); MT=(31,184,154); CO=(255,90,78); LV=(124,108,242); GR=(140,150,160); WH=(255,255,255)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
PREV=sys.argv[5] if len(sys.argv)>5 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(fn,s):
    s=max(1,int(s))
    if (fn,s) not in _F:
        try: _F[(fn,s)]=ImageFont.truetype(fn,s)
        except OSError: _F[(fn,s)]=ImageFont.truetype(FB,s)
    return _F[(fn,s)]
def fit(d,t,fn,size,maxw):
    while d.textlength(t,font=F(fn,size))>maxw: size-=2
    return F(fn,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
# Hintergrund: Papier + Messraster
BGIM=Image.new("RGB",(W,H),PA); _d=ImageDraw.Draw(BGIM)
for x in range(0,W,40): _d.line([(x,0),(x,H)],fill=(228,234,233),width=1)
for y in range(0,H,40): _d.line([(0,y),(W,y)],fill=(228,234,233),width=1)
for x in range(0,W,200): _d.line([(x,0),(x,H)],fill=(214,224,222),width=2)
for y in range(0,H,200): _d.line([(0,y),(W,y)],fill=(214,224,222),width=2)
def prep(n,tint,amt):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.1)
    im=Image.blend(im,Image.new("RGB",im.size,tint),amt)
    r=1400/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"c":prep("couch_gamer.png",(31,184,154),0.12),"s":prep("strasse.png",(255,90,78),0.10),"k":prep("controller.png",(124,108,242),0.15)}
def lowres(key,t,z,ox,oy,fps=12,outw=900,outh=450):
    # Bild wie auf dem 160x80-Display: grob gepixelt, nur fps Bilder/s
    src=IM[key]; tq=math.floor(t*fps)/fps
    cw=int(src.width*z); ch=int(cw/2)
    if ch>src.height: ch=src.height; cw=ch*2
    jx=int(18*math.sin(tq*1.7)); x=max(0,min(src.width-cw,int((src.width-cw)*ox)+jx)); y=int((src.height-ch)*oy)
    small=src.crop((x,y,x+cw,y+ch)).resize((160,80),Image.BILINEAR)
    small=ImageEnhance.Color(small).enhance(0.8)
    return small.resize((outw,outh),Image.NEAREST)
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=INK); d.text((161,210),"KI-generiert",font=F(FM,30),fill=WH,anchor="mm")
    d.text((64,312),"LABORBEFUND",font=F(FA,66),fill=INK,anchor="lm")
    led=MT if int(t*2.5)%2==0 else (180,230,220)
    d.ellipse([628,298,656,326],fill=led)
    d.rounded_rectangle([700,282,1016,344],31,fill=CO); d.text((858,313),"PROBE #GTA6",font=F(FB,30),fill=WH,anchor="mm")
    d.line([(64,372),(1016,372)],fill=INK,width=4); d.line([(64,382),(1016,382)],fill=INK,width=1)
def screen(im,key,t,z,ox,oy,box=(90,430,990,880),label="DISPLAY 160 × 80"):
    x0,y0,x1,y1=box; d=ImageDraw.Draw(im)
    d.rounded_rectangle([x0-16,y0-16,x1+16,y1+16],26,fill=INK)
    im.paste(lowres(key,t,z,ox,oy,outw=x1-x0,outh=y1-y0),(x0,y0)); d=ImageDraw.Draw(im)
    for yy in range(y0,y1,6): d.line([(x0,yy),(x1,yy)],fill=(0,0,0),width=1)
    d.rounded_rectangle([x0+16,y0+16,x0+330,y0+66],10,fill=(0,0,0)); d.text((x0+30,y0+41),label,font=F(FX,30),fill=(120,255,160),anchor="lm")
    fpsv="12 FPS"; d.rounded_rectangle([x1-180,y0+16,x1-16,y0+66],10,fill=(0,0,0)); d.text((x1-98,y0+41),fpsv,font=F(FX,30),fill=CO,anchor="mm")
def stamp(im,text,cx,cy,a,col=CO,size=64,ang=-9,sub=None):
    if a<=0: return
    f=F(FA,size); dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
    tw=int(dd.textlength(text,font=f)); bw=tw+70; bh=size+56+(40 if sub else 0)
    s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([10,10,bw+10,bh+10],18,outline=col+(255,),width=7)
    d.rounded_rectangle([20,20,bw,bh],12,outline=col+(255,),width=2)
    d.text(((bw+20)//2,10+(size+56)//2+4),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text(((bw+20)//2,bh-14),sub,font=F(FM,28),fill=col+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3)*0.92)); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def teststick(im,cx,cy,t,key,scale=1.0,ang=0):
    # gezeichneter digitaler Teststab mit Mini-LCD
    w,h=int(820*scale),int(230*scale)
    s=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([24,28,w+24,h+28],h//2,fill=(0,0,0,50))
    d.rounded_rectangle([20,20,w+16,h+20],h//2,fill=WH,outline=(200,208,212),width=3)
    d.rounded_rectangle([20,20,int(w*0.28),h+20],h//2,fill=(195,180,255))
    d.rectangle([int(w*0.2),20,int(w*0.28),h+20],fill=(195,180,255))
    lx0,ly0=int(w*0.40),int(20+h*0.22); lw,lh=int(w*0.38),int(w*0.19)
    d.rounded_rectangle([lx0-10,ly0-10,lx0+lw+10,ly0+lh+10],12,fill=(60,66,80))
    lcd=lowres(key,t,0.55,0.5,0.5,outw=lw,outh=lh)
    s.paste(lcd,(lx0,ly0)); d=ImageDraw.Draw(s)
    d.ellipse([int(w*0.86),int(20+h*0.42),int(w*0.86)+int(h*0.18),int(20+h*0.42)+int(h*0.18)],fill=(220,226,230))
    if ang: s=s.rotate(ang,expand=True,resample=Image.BICUBIC)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def bigtext(d,y,l1,l2,c1=INK,c2=CO,s1=150,s2=150):
    d.text((W//2,y),l1,font=fit(d,l1,FA,s1,950),fill=c1,anchor="mm")
    d.text((W//2,y+s1*0.5+s2*0.6+10),l2,font=fit(d,l2,FA,s2,950),fill=c2,anchor="mm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t)
    if i==0:
        screen(im,"s",t,0.55,0.4,0.5)
        d=ImageDraw.Draw(im)
        d.text((W//2,1010),"12 FPS AUF EINEM",font=fit(d,"12 FPS AUF EINEM",FA,110,950),fill=INK,anchor="mm")
        d.text((W//2,1140),"SCHWANGERSCHAFTS-",font=fit(d,"SCHWANGERSCHAFTS-",FA,104,950),fill=CO,anchor="mm")
        d.text((W//2,1250),"TEST?!",font=F(FA,104),fill=CO,anchor="mm")
        d.rounded_rectangle([170,1340,910,1430],45,fill=INK)
        d.text((W//2,1385),"…und ihr meckert über 30?",font=fit(d,"…und ihr meckert über 30?",FM,50,680),fill=WH,anchor="mm")
        stamp(im,"?!",930,860,1.0,col=LV,size=80,ang=10)
        return im
    if i==1:
        a=ease((t-S[1])/0.5)
        teststick(im,W//2+int(300*(1-a)),640,t,"s",scale=1.12,ang=-6)
        d=ImageDraw.Draw(im)
        d.text((80,900),"PROBAND:",font=F(FX,44),fill=GR,anchor="lm")
        d.text((80,975),"YouTuber MORPH",font=F(FA,84),fill=INK,anchor="lm")
        rows=[("Gerät","digitaler Schwangerschaftstest",S[1]+0.6),("Spiel","GTA VI",S[1]+1.2),("Status","läuft. Irgendwie.",S[1]+1.8)]
        for k,(a1,b1,t0) in enumerate(rows):
            p=ease((t-t0)/0.3)
            if p<=0: continue
            y=1080+k*95; x=80+int(40*(1-p))
            d.line([(80,y+70),(1000,y+70)],fill=(210,218,220),width=2)
            d.text((x,y+30),a1,font=F(FX,40),fill=GR,anchor="lm")
            d.text((x+250,y+30),b1,font=fit(d,b1,FM,48,660),fill=INK if k<2 else MT,anchor="lm")
        stamp(im,"POSITIV",780,1430,(t-S[1]-2.4)/0.35,col=CO,size=70,ang=-8,sub="auf GTA VI")
        return im
    if i==2:
        screen(im,"c",t,0.7,0.3+0.2*ease((t-S[2])/5),0.5)
        d=ImageDraw.Draw(im)
        d.text((80,960),"AUFLÖSUNG",font=F(FX,44),fill=GR,anchor="lm")
        p=ease((t-S[2]-0.3)/0.9)
        d.text((80,1060),f"{int(160*p)} × {int(80*p)}",font=F(FA,120),fill=INK,anchor="lm")
        d.text((80,1160),"Pixel. Ja, wirklich.",font=F(FM,46),fill=CO,anchor="lm")
        # Balkenvergleich
        q=ease((t-S[2]-1.2)/0.8)
        if q>0:
            d.text((80,1260),"12.800 Pixel",font=F(FM,40),fill=INK,anchor="lm")
            d.rounded_rectangle([420,1240,420+max(8,int(6*q)),1282],6,fill=CO)
            d.text((80,1340),"4K-TV: 8,3 Mio.",font=F(FM,40),fill=INK,anchor="lm")
            d.rounded_rectangle([420,1320,420+int(580*q),1362],10,fill=MT)
            d.text((80,1420),"= rund 650× weniger Pixel",font=F(FX,38),fill=GR,anchor="lm")
        stamp(im,"MIKROSKOP!",760,1520,(t-S[2]-2.2)/0.35,col=LV,size=46,ang=8)
        return im
    if i==3:
        d.text((80,450),"DER TRICK",font=F(FA,96),fill=INK,anchor="lm")
        d.text((80,535),"Der Test rechnet nichts – er empfängt nur.",font=fit(d,"Der Test rechnet nichts – er empfängt nur.",FM,42,940),fill=GR,anchor="lm")
        nodes=[("XBOX SERIES X","rechnet GTA VI",INK),("CAPTURE + PC","komprimiert",LV),("WLAN","funkt",MT),("CHIP IM TEST","ESP32-S3",CO)]
        for k,(n1,n2,col) in enumerate(nodes):
            t0=S[3]+0.3+k*0.55; p=ease((t-t0)/0.35)
            if p<=0: continue
            y=640+k*210; x=110+int(60*(1-p))
            d.rounded_rectangle([x,y,x+620,y+150],24,fill=WH,outline=col,width=6)
            d.rounded_rectangle([x,y,x+26,y+150],12,fill=col)
            d.text((x+60,y+52),n1,font=fit(d,n1,FA,54,540),fill=col,anchor="lm")
            d.text((x+60,y+110),n2,font=F(FM,38),fill=GR,anchor="lm")
            if k<3 and t>t0+0.35:
                d.line([(x+310,y+150),(x+310,y+210)],fill=INK,width=5)
                ph=((t*1.6+k*0.3)%1.0); py=y+150+int(60*ph)
                d.rectangle([x+300,py-8,x+320,py+8],fill=CO)
        teststick(im,860,1350,t,"s",scale=0.46,ang=70)
        stamp(im,"STREAM",880,1060,(t-S[3]-2.6)/0.35,col=CO,size=48,ang=-10,sub="kein Port")
        return im
    if i==4:
        d.text((80,450),"BASTEL-PROTOKOLL",font=F(FA,80),fill=INK,anchor="lm")
        # Tacho
        cx,cy,r=W//2,960,330
        d.arc([cx-r,cy-r,cx+r,cy+r],180,360,fill=(214,222,224),width=40)
        p=ease((t-S[4]-4.5)/0.9); v=0.5+11.5*p
        end=180+180*min(1,v/30)
        d.arc([cx-r,cy-r,cx+r,cy+r],180,end,fill=CO if p>0.5 else LV,width=40)
        for k,lab in enumerate(["0","10","20","30"]):
            a_=math.radians(180+60*k); d.text((cx+(r+60)*math.cos(a_),cy+(r+60)*math.sin(a_)),lab,font=F(FX,36),fill=GR,anchor="mm")
        a_=math.radians(end); d.line([(cx,cy),(cx+(r-60)*math.cos(a_),cy+(r-60)*math.sin(a_))],fill=INK,width=10); d.ellipse([cx-24,cy-24,cx+24,cy+24],fill=INK)
        txt=(f"{v:.1f}".replace(".",",") if v<10 else f"{v:.0f}")+" FPS"
        d.text((cx,cy+110),txt,font=F(FA,130),fill=INK,anchor="mm")
        d.text((cx,cy+215),"Version 1: 0,5 FPS  →  jetzt: 12 FPS",font=fit(d,"Version 1: 0,5 FPS  →  jetzt: 12 FPS",FM,44,900),fill=GR,anchor="mm")
        d.text((cx,cy+290),"Ziel der Konsole: 30 FPS",font=F(FX,36),fill=MT,anchor="mm")
        stamp(im,"2 TAGE",270,1500,(t-S[4]-0.2)/0.35,col=LV,size=70,ang=-8,sub="Bastelei")
        stamp(im,"×24",820,1500,(t-S[4]-5.2)/0.35,col=CO,size=80,ang=9,sub="schneller")
        return im
    if i==5:
        # Ergebnisfenster
        d.text((W//2,470),"ERGEBNIS-FENSTER",font=F(FX,46),fill=GR,anchor="mm")
        d.rounded_rectangle([140,520,940,780],60,fill=WH,outline=(200,208,212),width=4)
        d.rounded_rectangle([300,575,780,725],20,fill=(236,240,240))
        for k in range(2):
            p=ease((t-S[5]-0.3-0.4*k)/0.4)
            if p>0: d.rectangle([450+k*140,590,480+k*140,590+int(120*p)],fill=CO)
        d.text((410,750),"C",font=F(FX,30),fill=GR,anchor="mm"); d.text((605,750),"T",font=F(FX,30),fill=GR,anchor="mm")
        bigtext(d,920,"WÜRDET IHR SO","ZOCKEN?",s1=110,s2=140)
        for k,(txt,col) in enumerate([("JA",MT),("NEIN",CO)]):
            a=pop((t-S[5]-0.8-0.35*k)/0.35)
            if a>0:
                cx=290+k*500; sc=min(1,max(0.1,a))
                d.rounded_rectangle([cx-int(190*sc),1290-int(85*sc),cx+int(190*sc),1290+int(85*sc)],40,fill=col)
                d.text((cx,1290),txt,font=F(FA,96*sc),fill=WH,anchor="mm")
        if t>S[5]+1.8: d.text((W//2,1460),"Ab in die Kommentare!",font=F(FM,48),fill=INK,anchor="mm")
        return im
    screen(im,"k",t,0.6,0.5,0.5,label="SIGNAL OK")
    d=ImageDraw.Draw(im)
    bigtext(d,1040,"FOLGE DEM KANAL","FÜR MEHR INFOS!",s1=125,s2=125)
    d.text((W//2,1300),"12 FPS: Ja oder nein?",font=F(FM,50),fill=GR,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(3.0,(S[k+1]-S[k])*0.85) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*4,640*2),(0,0,0)); [sheet.paste(x,((k%4)*360,(k//4)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
