# Vorlage "Störungsmeldung / Service-Statusseite" (helles Status-Dashboard: Papierweiß/Tinte-Navy/Alarm-Rot/Warn-Orange/Grün):
# Status-Kopfzeile mit pulsierender Live-LED + Datum, Bildpanel mit Fehler-Overlay + drehendem Lade-Spinner,
# Service-Zeilen mit roten/grünen Status-Punkten, Störungs-Kurve mit hochzählendem Zähler, Support-Zitatkarte,
# Ausfall-Zeitstrahl (Balken in Stunden), Fehlercode-Toast, eckige Etiketten-Stempel, JA/NEIN-Buttons.
# Aufruf: python3 stoerung.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S als kommagetrennte Zeiten> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG=(243,244,246); CARD=(255,255,255); INK=(17,24,39); GY=(107,114,128); LG=(209,213,219)
RD=(220,38,38); OR=(245,158,11); GN=(22,163,74); BL=(37,99,235)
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
def prep(n,tint,amt,dark=(8,10,20)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.25)).enhance(1.25)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"c":prep("controller.png",(255,120,110),0.55),"s":prep("rechenzentrum.png",(150,190,255),0.6),"g":prep("couch_gamer.png",(255,200,140),0.5)}
PX,PY,PW,PH=60,420,960,500
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],36,fill=255)
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
for x in range(0,W,54):
    for y in range(0,H,54): _d.ellipse([x+26,y+26,x+29,y+29],fill=(226,228,233))
def head(d,t,i):
    d.rounded_rectangle([60,186,262,234],24,fill=(17,24,39)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(240,240,240),anchor="mm")
    d.rounded_rectangle([60,270,1020,370],26,fill=CARD,outline=LG,width=3)
    a=0.5+0.5*math.sin(t*6)
    col=RD if i<6 else OR
    d.ellipse([92-10*a,320-10*a,92+10*a+20,320+10*a+20-20],fill=None)
    d.ellipse([88,306,116,334],fill=col)
    d.text((134,320),"SERVICE-STATUS",font=F(FA,40),fill=INK,anchor="lm")
    d.rounded_rectangle([700,292,996,348],28,fill=(254,226,226))
    d.text((848,320),"STÖRUNG · 22.12.",font=F(FB,30),fill=RD,anchor="mm")
def spinner(d,cx,cy,r,t,col=CARD):
    for k in range(12):
        ang=t*7+k*math.pi/6; al=(k+1)/12
        c=tuple(int(col[j]*al+INK[j]*(1-al)) for j in range(3))
        d.line([(cx+r*0.55*math.cos(ang),cy+r*0.55*math.sin(ang)),(cx+r*math.cos(ang),cy+r*math.sin(ang))],fill=c,width=max(3,int(r/6)))
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45):
    src=IM[key]; p=ease((t-t0)/7)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    sh=Image.new("RGB",(PW+20,PH+20),BG); im.paste((200,203,210),(PX+8,PY+12,PX+PW+8,PY+PH+12),MASK) if False else None
    ImageDraw.Draw(im).rounded_rectangle([PX+6,PY+10,PX+PW+6,PY+PH+10],36,fill=(214,217,223))
    im.paste(c,(PX,PY),MASK)
def toast(d,t,t0,txt,sub,col=RD,y=PY+PH-130):
    a=ease((t-t0)/0.35)
    if a<=0: return
    x0=PX+40; x1=PX+PW-40; yy=y+int(40*(1-a))
    d.rounded_rectangle([x0,yy,x1,yy+100],22,fill=CARD,outline=col,width=4)
    d.ellipse([x0+24,yy+26,x0+72,yy+74],fill=col); d.text((x0+48,yy+50),"!",font=F(FB,36),fill=CARD,anchor="mm")
    d.text((x0+94,yy+34),txt,font=fit(d,txt,FB,36,x1-x0-120),fill=INK,anchor="lm")
    d.text((x0+94,yy+72),sub,font=F(FM,26),fill=GY,anchor="lm")
def stamp(im,text,cx,cy,a,ang=-8,col=RD,size=84):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    bw=tw+70; bh=size+50
    s=Image.new("RGBA",(bw+16,bh+16),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rectangle([8,8,bw+7,bh+7],outline=col+(255,),width=9); d.rectangle([20,20,bw-5,bh-5],outline=col+(255,),width=3)
    d.text(((bw+16)//2,(bh+16)//2+2),text,font=f,fill=col+(255,),anchor="mm")
    sc=1.8-0.8*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3)*0.92)); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def card(d,y0,y1): d.rounded_rectangle([60,y0,1020,y1],30,fill=CARD,outline=LG,width=3)
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t,i)
    if i==0:
        panel(im,t,"c",0,0.62,0.5,0.4,0.55)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle([PX,PY,PX+PW,PY+PH],36,fill=None,outline=RD,width=6)
        spinner(d,PX+PW//2,PY+PH//2-50,70,t)
        d.text((PX+PW//2,PY+PH//2+70),"Anmeldung fehlgeschlagen",font=F(FB,44),fill=CARD,anchor="mm",stroke_width=4,stroke_fill=INK)
        d.text((W//2,1100),"XBOX LIVE TOT?!",font=fit(d,"XBOX LIVE TOT?!",FA,150,960),fill=INK,anchor="mm")
        d.text((W//2,1270),"2 TAGE VOR WEIHNACHTEN",font=fit(d,"2 TAGE VOR WEIHNACHTEN",FA,96,960),fill=RD,anchor="mm")
        d.text((W//2,1385),"Massive Anmelde-Störung · 22.12.2026",font=F(FM,42),fill=GY,anchor="mm")
        stamp(im,"STÖRUNG",770,PY+95,1 if t<0.05 else pop(0.7+t/0.5),ang=-9,size=72)
        return im
    if i==1:
        panel(im,t,"s",S[1],0.8,0.6,0.2,0.6)
        d=ImageDraw.Draw(im); toast(d,t,S[1]+0.3,"Anmeldung nicht möglich","Laut Xbox-Statusseite: große Störung")
        d.text((60,995),"BETROFFEN · SEIT CA. 11:30 UHR",font=F(FB,40),fill=GY,anchor="lm")
        rows=[("Anmeldung / Konto",S[1]+0.5),("Konsole (Series X|S, One)",S[1]+1.6),("PC & Xbox-App",S[1]+2.5),("Cloud Gaming",S[1]+3.4)]
        for k,(txt,t0) in enumerate(rows):
            a=ease((t-t0)/0.3)
            if a<=0: continue
            y=1040+k*125; card(d,y,y+105)
            d.ellipse([92,y+33,132,y+73],fill=RD)
            d.text((160+int(40*(1-a)),y+53),txt,font=fit(d,txt,FB,44,600),fill=INK,anchor="lm")
            d.rounded_rectangle([780,y+26,995,y+80],27,fill=(254,226,226)); d.text((887,y+53),"STÖRUNG",font=F(FB,28),fill=RD,anchor="mm")
        if t>S[1]+4.2:
            d.text((60,1580),"Offline-Einzelspieler soll weiter laufen.",font=F(FM,38),fill=GN,anchor="lm")
        return im
    if i==2:
        d.text((60,470),"STÖRUNGSMELDUNGEN · USA",font=F(FB,44),fill=GY,anchor="lm")
        card(d,520,1150)
        p=ease((t-S[2])/1.6); n=int(3500*p)
        d.text((100,640),f"{n:,}".replace(",","."),font=F(FA,170),fill=RD,anchor="lm")
        if p>=1: d.text((100+d.textlength("3.500",font=F(FA,170))+20,650),"+",font=F(FA,150),fill=RD,anchor="lm")
        d.text((104,760),"Meldungen auf Downdetector (Spitze)",font=F(FM,36),fill=GY,anchor="lm")
        pts=[]; base=1100; top=820
        for k in range(61):
            x=100+k*14.0; u=k/60
            v=0.03+0.02*math.sin(k*1.7) if u<0.25 else min(1,(u-0.25)*6)*(0.92+0.08*math.sin(k*2.1))
            pts.append((x,base-(base-top)*v))
        m=min(len(pts),int(len(pts)*p)+1)
        if m>1:
            d.polygon(pts[:m]+[(pts[m-1][0],base),(100,base)],fill=(254,226,226)); d.line(pts[:m],fill=RD,width=6)
        d.line([(100,base),(980,base)],fill=LG,width=3)
        for k,l in enumerate(["06:00","09:00","12:00","15:00"]): d.text((100+k*290,1125),l,font=F(FM,26),fill=GY,anchor="lm")
        d.text((60,1210),"Quelle: Tom's Guide (Downdetector), Ortszeit",font=F(FM,30),fill=GY,anchor="lm")
        d.text((60,1300),"Allein in den USA.",font=F(FA,80),fill=INK,anchor="lm")
        stamp(im,"ÜBER 3.500",680,1470,(t-S[2]-1.7)/0.35,ang=-7,size=90)
        return im
    if i==3:
        panel(im,t,"g",S[3],0.9,0.7,0.6,0.35)
        d=ImageDraw.Draw(im); toast(d,t,S[3]+0.2,"Online-Dienste nicht erreichbar","Mehrspieler-Spiele starten nicht online")
        d.text((W//2,1110),"GTA VI ONLINE?",font=fit(d,"GTA VI ONLINE?",FA,150,960),fill=INK,anchor="mm")
        d.text((W//2,1250),"Laut Spieler-Berichten: geht nicht.",font=F(FM,44),fill=GY,anchor="mm")
        stamp(im,"PECH GEHABT",W//2,1450,(t-S[3]-0.9)/0.35,ang=-6,size=110)
        return im
    if i==4:
        d.text((60,470),"OFFIZIELL · XBOX SUPPORT",font=F(FB,44),fill=GY,anchor="lm")
        a=ease((t-S[4])/0.4); y0=540+int(40*(1-a))
        card(d,y0,y0+560)
        d.text((100,y0+40),"„",font=F(FA,180),fill=BL,anchor="lt")
        lines=["Unser Team untersucht","das Problem und arbeitet","an einer schnellen Lösung."]
        for k,l in enumerate(lines): d.text((110,y0+230+k*78),l,font=F(FB,56),fill=INK,anchor="lm")
        d.text((110,y0+490),"— Xbox Support auf X (sinngemäß)",font=F(FM,34),fill=GY,anchor="lm")
        spinner(d,W//2,1340,80,t,col=BG)
        d.text((W//2,1480),"Ursache? Zeitplan? Fehlanzeige.",font=F(FB,50),fill=INK,anchor="mm")
        stamp(im,"WIR ARBEITEN DRAN",W//2,1640,(t-S[4]-0.8)/0.35,ang=-5,col=OR,size=74)
        return im
    if i==5:
        d.text((60,470),"GROSSE XBOX-AUSFÄLLE 2026",font=F(FB,44),fill=GY,anchor="lm")
        card(d,520,1260)
        bars=[("JULI",16,"ca. 16 Std.",RD,S[5]+0.8),("SEPTEMBER",2,"ca. 2 Std.",OR,S[5]+1.6),("HEUTE",None,"seit 11:30 …",RD,S[5]+2.3)]
        for k,(lab,h,txt,col,t0) in enumerate(bars):
            y=600+k*215; a=ease((t-t0)/0.8)
            d.text((100,y),lab,font=F(FA,50),fill=INK,anchor="lm")
            d.rounded_rectangle([100,y+50,980,y+120],20,fill=(238,240,243))
            if h is None:
                w=int(880*min(1,0.08+0.02*(t-t0)))*(1 if a>0 else 0)
                if w>40:
                    d.rounded_rectangle([100,y+50,100+w,y+120],20,fill=col)
                    for q in range(0,w,40): d.line([(100+q,y+120),(130+q,y+50)],fill=(240,120,120),width=10)
            else:
                w=int(880*h/16*a)
                if w>40: d.rounded_rectangle([100,y+50,100+w,y+120],20,fill=col)
            d.text((960,y),txt,font=F(FB,40),fill=col,anchor="rm")
        stamp(im,"SCHON WIEDER",W//2,1460,(t-S[5]-0.5)/0.35,ang=-7,size=100)
        return im
    if i==6:
        panel(im,t,"c",S[6],0.5,0.45,0.7,0.5)
        d=ImageDraw.Draw(im)
        d.text((W//2,1080),"WÜRDET IHR JETZT NOCH",font=fit(d,"WÜRDET IHR JETZT NOCH",FA,84,960),fill=INK,anchor="mm")
        d.text((W//2,1200),"EINE XBOX KAUFEN?",font=fit(d,"EINE XBOX KAUFEN?",FA,120,960),fill=RD,anchor="mm")
        for k,(txt,col) in enumerate([("JA",GN),("NEIN",RD)]):
            a=pop((t-S[6]-0.8-0.35*k)/0.35)
            if a>0:
                cx=300+k*480; w2=int(200*a)
                d.rounded_rectangle([cx-w2,1320,cx+w2,1480],40,fill=col)
                d.text((cx,1400),txt,font=F(FA,80*min(1,a)),fill=CARD,anchor="mm")
        if t>S[6]+1.8: d.text((W//2,1580),"Ab in die Kommentare!",font=F(FM,44),fill=GY,anchor="mm")
        return im
    panel(im,t,"s",S[7],0.6,0.5,0.5,0.6)
    d=ImageDraw.Draw(im)
    d.text((W//2,1100),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FA,120,960),fill=INK,anchor="mm")
    d.text((W//2,1240),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,120,960),fill=RD,anchor="mm")
    d.text((W//2,1360),"Xbox kaufen: Ja oder nein?",font=F(FM,44),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(2.6,(S[k+1]-S[k])*0.8) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]+[S[1]+4.5]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
