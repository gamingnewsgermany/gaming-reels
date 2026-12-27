# Vorlage "RPG-Dialogbox / Quest-Log" (Mitternachtsblau/Sternen-Gold/Herz-Pink/Mondweiss, Bebas-artig: Anton + Montserrat)
# Kopf QUEST-LOG mit pulsierendem Stern + Pill, Bildpanel mit Goldrahmen + Eckornamenten, Dialogbox mit Tipptext + Weiter-Pfeil,
# Kalender-Karte, Skript-Balken x2, Welten-Kugeln die verschwinden, Jahreszaehler, Stempel, JA/NEIN-Auswahlmenue mit Cursor.
# Aufruf: python3 dialogbox.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <segmente kommagetrennt> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FH="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FT="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
if not os.path.exists(FH): FH="/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(FT): FT="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"
BG=(12,14,40); BG2=(26,22,70); GD=(255,204,74); PK=(255,92,160); WH=(246,244,255); GY=(150,150,190); CY=(110,220,255); BOX=(10,12,34)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
PREV=sys.argv[5] if len(sys.argv)>5 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+1.0
def seg(t):
    i=0
    for k,s in enumerate(S):
        if t>=s: i=k
    return i
_F={}
def F(fn,s):
    k=(fn,int(s))
    if k not in _F:
        f=ImageFont.truetype(fn,int(s))
        if "wght" in fn:
            try: f.set_variation_by_axes([800])
            except Exception: pass
        _F[k]=f
    return _F[k]
def fit(d,t,fn,size,maxw):
    while d.textlength(t,font=F(fn,size))>maxw: size-=2
    return F(fn,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost,sat=0.6):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(1.15)
    g=im.convert("L").convert("RGB"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),g,g.convert("L")),boost)
    r=1200/im.width; return im.resize((int(im.width*r*1.3),int(im.height*r*1.3)),Image.LANCZOS)
IM={"a":prep("controller.png",(120,90,255),0.35,0.6),"b":prep("countdown.png",(255,90,170),0.30,0.6),"c":prep("couch_gamer.png",(90,180,255),0.30,0.55)}
PX,PY,PW,PH=60,390,960,560
def which(i): return "a" if i<=2 else ("b" if i in (3,4,5) else "c")
def panel(t,i):
    key=which(i); im=IM[key]; st={"a":0,"b":S[3],"c":S[6] if len(S)>6 else 0}[key]
    k=min(1,(t-st)/9)
    z={"a":0.62+0.12*k,"b":0.74-0.10*k,"c":0.70-0.08*k}[key]
    cw=int(im.width*z); ch=int(cw*PH/PW)
    if ch>im.height: ch=im.height; cw=int(ch*PW/PH)
    ox={"a":0.45,"b":0.2+0.5*k,"c":0.6-0.3*k}[key]; oy={"a":0.5,"b":0.4,"c":0.5}[key]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],26,fill=255)
def star(d,cx,cy,r,col):
    pts=[]
    for k in range(10):
        a=-math.pi/2+k*math.pi/5; rr=r if k%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=col)
def heart(d,cx,cy,r,col):
    d.ellipse([cx-r,cy-r*0.9,cx,cy+0.1*r],fill=col); d.ellipse([cx,cy-r*0.9,cx+r,cy+0.1*r],fill=col)
    d.polygon([(cx-r*0.97,cy-0.25*r),(cx+r*0.97,cy-0.25*r),(cx,cy+r)],fill=col)
def stamp(im,txt,cx,cy,col,ang,s=1.0):
    if s<=0: return
    f=F(FH,int(80*s)); tmp=Image.new("RGBA",(1000,300),(0,0,0,0)); dd=ImageDraw.Draw(tmp)
    tw=dd.textlength(txt,font=f); x0=500-tw/2-40; x1=500+tw/2+40
    dd.rounded_rectangle([x0,150-70*s,x1,150+70*s],int(30*s),outline=col+(240,),width=max(3,int(10*s)))
    star(dd,x0,150-70*s,18*s,col+(255,)); star(dd,x1,150+70*s,18*s,col+(255,))
    dd.text((500,150),txt,font=f,fill=col+(245,),anchor="mm")
    tmp=tmp.rotate(ang,resample=Image.BICUBIC,expand=False); im.paste(tmp,(int(cx-500),int(cy-150)),tmp)
def wrap(d,txt,font,maxw):
    out=[];cur=""
    for w in txt.split():
        tt=(cur+" "+w).strip()
        if d.textlength(tt,font=font)<=maxw: cur=tt
        else: out.append(cur); cur=w
    if cur: out.append(cur)
    return out
DIALOG=[("ERZÄHLER","Doppelt so viel Text wie Teil 3 – redet sich Kingdom Hearts zu Tode?!"),
        ("FAMITSU","Co-Director Tai Yasue: 2027 wird die Entwicklung endlich fertig."),
        ("RELEASE","Ende 2027 – für alle Plattformen, auch Switch 2."),
        ("NOMURA","Das Skript ist etwa doppelt so lang wie bei Teil 3."),
        ("NOMURA","…dafür gibt es weniger Welten als bei den Vorgängern."),
        ("ERZÄHLER","Teil 3 kam 2019. Acht Jahre warten…"),
        ("ERZÄHLER","…auf noch mehr Zwischensequenzen? Lohnt sich das?"),
        ("SYSTEM","Folge dem Kanal für mehr Infos!")]
STARS=[(int((k*397)%W),int((k*733)%H),1+(k%3)) for k in range(90)]
def frame(t):
    i=seg(t); lt=t-S[i]; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for y in range(0,H,8):
        c=tuple(int(BG[j]+(BG2[j]-BG[j])*(y/H)) for j in range(3)); d.rectangle([0,y,W,y+8],fill=c)
    for k,(x,y,r) in enumerate(STARS):
        b=0.5+0.5*math.sin(t*2+k); c=tuple(int(60+150*b) for _ in range(3))
        d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    # KI-Badge
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([60,170,268,220],22,fill=(0,0,0,120)); od.text((164,195),"KI-generiert",font=F(FB,32),fill=(255,255,255,215),anchor="mm")
    # Kopf
    d.rounded_rectangle([40,250,W-40,350],22,fill=BOX,outline=GD,width=3)
    star(d,100,300,26+4*math.sin(t*5),GD)
    d.text((145,302),"QUEST-LOG",font=F(FH,60),fill=WH,anchor="lm")
    pill="KH IV · STATUS"; pw=d.textlength(pill,font=F(FT,30))+44
    d.rounded_rectangle([W-64-pw,276,W-64,326],25,fill=PK); d.text((W-64-pw/2,301),pill,font=F(FT,30),fill=WH,anchor="mm")
    # Bild
    p=panel(t,i); im.paste(p,(PX,PY),MASK)
    d.rounded_rectangle([PX-6,PY-6,PX+PW+6,PY+PH+6],30,outline=GD,width=6)
    for (cx,cy) in [(PX,PY),(PX+PW,PY),(PX,PY+PH),(PX+PW,PY+PH)]: star(d,cx,cy,22,GD)
    # Overlays im Bild je Segment
    cx,cy=W//2,PY+PH//2
    if i==0:
        s=1
        if s>0:
            d.rounded_rectangle([PX+40,cy-110,PX+PW-40,cy+110],24,fill=(10,12,34))
            f=fit(d,"DOPPELT SO VIEL TEXT?!",FH,104,PW-180); d.text((cx,cy-30),"DOPPELT SO VIEL TEXT?!",font=f,fill=GD,anchor="mm")
            d.text((cx,cy+60),"wie Kingdom Hearts III",font=F(FT,44),fill=WH,anchor="mm")
    if i==2:
        s=pop(lt*2.5)
        if s>0:
            x0,y0=cx-230,cy-180
            d.rounded_rectangle([x0,y0,x0+460,y0+360],24,fill=WH)
            d.rounded_rectangle([x0,y0,x0+460,y0+100],24,fill=PK); d.rectangle([x0,y0+70,x0+460,y0+100],fill=PK)
            d.text((cx,y0+52),"RELEASE",font=F(FH,56),fill=WH,anchor="mm")
            d.text((cx,y0+190),"ENDE",font=F(FH,70),fill=BG,anchor="mm"); d.text((cx,y0+285),"2027",font=F(FH,110),fill=BG,anchor="mm")
    if i==5:
        yr=2019+int(min(8,ease(lt/1.6)*8))
        d.rounded_rectangle([cx-300,cy-150,cx+300,cy+150],24,fill=(10,12,34,),outline=PK,width=5)
        d.text((cx,cy-40),str(yr),font=F(FH,170),fill=GD,anchor="mm")
        d.text((cx,cy+95),"TEIL 3 → TEIL 4",font=F(FT,40),fill=WH,anchor="mm")
    # Info-Bereich unter Bild
    IY=PY+PH+40
    if i==0:
        d.text((W//2,IY+70),"KINGDOM HEARTS IV",font=fit(d,"KINGDOM HEARTS IV",FH,110,W-160),fill=WH,anchor="mm")
        d.text((W//2,IY+190),"zu viel Gelaber?",font=F(FT,60),fill=PK,anchor="mm")
    if i==5:
        d.text((W//2,IY+70),"8 JAHRE WARTEN",font=F(FH,110),fill=WH,anchor="mm")
        w=int(880*ease(lt/2)); d.rounded_rectangle([100,IY+160,100+max(w,10),IY+220],20,fill=PK)
        d.text((W//2,IY+270),"Teil 3: 2019  ·  Teil 4: Ende 2027",font=F(FT,38),fill=GY,anchor="mm")
    if i==1:
        d.rounded_rectangle([60,IY,W-60,IY+230],24,fill=BOX,outline=CY,width=4)
        d.text((100,IY+50),"„2027 wird die Entwicklung",font=F(FT,48),fill=WH,anchor="lm")
        d.text((100,IY+115),"endlich fertig.“",font=F(FT,48),fill=WH,anchor="lm")
        d.text((100,IY+185),"Tai Yasue, Co-Director – lt. Famitsu",font=F(FT,32),fill=CY,anchor="lm")
    if i==2:
        pls=["PS5","XBOX","PC","SWITCH 2"]; x=80
        for k,pl in enumerate(pls):
            s=pop((lt-0.2*k)*3)
            if s<=0: continue
            pw=d.textlength(pl,font=F(FH,54))+60; col=PK if pl=="SWITCH 2" else GD
            d.rounded_rectangle([x,IY+40,x+pw,IY+140],50,fill=col); d.text((x+pw/2,IY+90),pl,font=F(FH,54),fill=BG,anchor="mm"); x+=pw+24
        d.text((W//2,IY+200),"alle Plattformen – lt. Square Enix",font=F(FT,36),fill=GY,anchor="mm")
    if i==3:
        for k,(lab,val,col) in enumerate([("TEIL 3",0.5,GY),("TEIL 4",1.0,PK)]):
            y=IY+30+k*120; d.text((80,y+40),lab,font=F(FH,54),fill=WH,anchor="lm")
            w=int(700*val*ease((lt-0.4*k)/1.2)); d.rounded_rectangle([280,y,280+max(w,10),y+80],20,fill=col)
            if k==1 and w>650: d.text((280+w-30,y+40),"×2",font=F(FH,60),fill=WH,anchor="rm")
        d.text((80,IY+275),"Skriptlänge – lt. Tetsuya Nomura (Famitsu)",font=F(FT,32),fill=GY,anchor="lm")
    if i==4:
        n=8
        for k in range(n):
            x=110+k*122; y=IY+110; gone=k>=5 and lt>0.6+0.25*(k-5)
            col=(60,60,90) if gone else [GD,CY,PK][k%3]
            d.ellipse([x-48,y-48,x+48,y+48],fill=col)
            if gone: d.line([(x-40,y-40),(x+40,y+40)],fill=PK,width=8); d.line([(x+40,y-40),(x-40,y+40)],fill=PK,width=8)
        d.text((W//2,IY+230),"Weniger Welten – dafür detaillierter (lt. Nomura)",font=F(FT,36),fill=GY,anchor="mm")
    if i==6 or i==7:
        d.rounded_rectangle([200,IY,W-200,IY+300],26,fill=BOX,outline=GD,width=5)
        d.text((W//2,IY+55),"LOHNT SICH DAS?",font=F(FH,56),fill=GD,anchor="mm")
        cur=int(t*1.6)%2
        for k,o in enumerate(["JA","NEIN"]):
            y=IY+140+k*95; col=WH if cur==k else GY
            d.text((W//2,y),o,font=F(FH,72),fill=col,anchor="mm")
            if cur==k: heart(d,W//2-150,y,28,PK)
    # Dialogbox
    DY=1440; spk,txt=DIALOG[i]
    d.rounded_rectangle([40,DY,W-40,DY+300],26,fill=BOX,outline=WH,width=4)
    d.rounded_rectangle([60,DY-38,60+d.textlength(spk,font=F(FH,46))+56,DY+28],18,fill=GD)
    d.text((88,DY-5),spk,font=F(FH,46),fill=BG,anchor="lm")
    n=len(txt) if i==0 else int(len(txt)*min(1,lt/1.1)); lines=wrap(d,txt[:n] if n<len(txt) else txt,F(FT,50),W-180)
    full=wrap(d,txt,F(FT,50),W-180)
    shown=txt[:n]; y=DY+70; rem=len(shown)
    for ln in full:
        part=ln[:max(0,rem)]; d.text((80,y),part,font=F(FT,50),fill=WH,anchor="lm"); rem-=len(ln)+1; y+=66
    if n>=len(txt) and int(t*3)%2==0: d.polygon([(W-110,DY+250),(W-70,DY+250),(W-90,DY+275)],fill=GD)
    # Stempel
    STP={0:("?!",820,560,PK,-10),3:("×2",850,520,PK,8),4:("WENIGER WELTEN",540,780,GD,-6),5:("SEIT 2019",790,500,PK,-8),7:("FOLGEN!",800,520,GD,6)}
    if i in STP:
        tx,x,y,c,a=STP[i]; s=pop((lt-0.5)*3.5)
        if s>0: stamp(im,tx,x,y,c,a,s)
    im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
    return im
N=int(TOTAL*FPS)
if PREV:
    ts=[S[k]+1.4 for k in range(len(S))]
    th=[frame(x).resize((270,480)) for x in ts]; sh=Image.new("RGB",(270*4,480*2))
    for k,tm in enumerate(th[:8]): sh.paste(tm,((k%4)*270,(k//4)*480))
    sh.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for f in range(N): p.stdin.write(frame(f/FPS).tobytes())
p.stdin.close(); p.wait()
