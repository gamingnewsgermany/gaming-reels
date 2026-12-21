# Vorlage "Horror-VHS / Found-Footage-Kassette" (Tiefschwarz-Violett/Blutrot/Knochenweiß/Nachtsicht-Grün):
# VHS-OSD-Kopfzeile (PLAY ▶, REC-Punkt, Bandzähler), Scanlines + wandernder Tracking-Störstreifen, Bildpanel mit
# Nachtsicht-/Blut-Tönung und Vignette, Preisetikett, Filmstreifen-Vergleich 30 vs 60 Bilder, Modell-Karten,
# Options-Checkliste mit Kreuz/Haken, Kassetten-Etikett mit Datum, Kreide-/Tape-Stempel, Entweder-oder-Buttons.
# Aufruf: python3 horror_vhs.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FO="/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Bold.ttf"
BG=(13,10,18); DK=(34,24,40); RD=(214,24,46); BN=(238,230,214); NV=(140,255,160); GY=(150,140,150); AM=(255,190,60)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,5.37,11.10,13.59,16.64,18.28,20.54,26.75]; SDB=23.85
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
def prep(n,tint,boost,dark=(10,4,10)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.3)).enhance(1.35)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),boost)
    r=1350/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("controller.png",(255,70,80),0.65),prep("couch_gamer.png",(150,255,160),0.7,(2,14,4)),prep("glitch.png",(230,200,255),0.5)]
PX,PY,PW,PH=60,400,960,540
# Vignette-Maske fürs Panel
VG=Image.new("L",(PW,PH),0); _v=ImageDraw.Draw(VG)
for k in range(40): _v.rounded_rectangle([k*4,k*3,PW-k*4,PH-k*3],60,fill=int(255*min(1,(k+1)/40)**0.6))
VG=VG.filter(ImageFilter.GaussianBlur(25)); BLK=Image.new("RGB",(PW,PH),(0,0,0))
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM); random.seed(13)
for y in range(H):
    c=int(14*y/H); _d.line([(0,y),(W,y)],fill=(13+c,10,18+c//2))
for y in range(0,H,4): _d.line([(0,y),(W,y)],fill=(8,6,12))
NOISE=[Image.effect_noise((W,60),60).convert("RGB") for _ in range(4)]
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((60,310),"PLAY",font=F(FO,64),fill=BN,anchor="lm"); d.polygon([(232,284),(232,336),(276,310)],fill=BN)
    if int(t*2)%2==0: d.ellipse([330,292,366,328],fill=RD)
    d.text((380,310),"REC",font=F(FO,48),fill=RD,anchor="lm")
    m=int(t)//60; s=t%60
    d.text((1020,310),f"SP 0:{m:02d}:{s:05.2f}",font=F(FO,46),fill=BN,anchor="rm")
def panel(t,i):
    k=0 if i<1 else (1 if i<4 else 2); im=IM[k]; t0=[0,S[1],S[4]][k]; p=min(1,(t-t0)/8)
    z=[0.62+0.1*p,0.9-0.15*p,0.85-0.15*p][k]
    cw=int(im.width*z); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.45,0.2+0.3*p,0.6-0.3*p][k]; oy=[0.35,0.4,0.5][k]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    c=im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    return Image.composite(c,BLK,VG)
def osd(im,d,t,i):
    d.rectangle([PX,PY,PX+PW,PY+PH],outline=BN,width=4)
    for (x,y,sx,sy) in [(PX+20,PY+20,1,1),(PX+PW-20,PY+20,-1,1),(PX+20,PY+PH-20,1,-1),(PX+PW-20,PY+PH-20,-1,-1)]:
        d.line([(x,y),(x+50*sx,y)],fill=BN,width=5); d.line([(x,y),(x,y+50*sy)],fill=BN,width=5)
    lab=["CAM 1 · WOHNZIMMER","NACHTSICHT","NACHTSICHT","NACHTSICHT","SIGNALSTÖRUNG"][min(i,4)] if i<5 else "BAND 2 · 28.01."
    d.text((PX+40,PY+PH-50),lab,font=F(FO,32),fill=NV if "NACHT" in lab else BN,anchor="lm")
    d.text((PX+PW-40,PY+60),"30 FPS",font=F(FO,40),fill=AM,anchor="rm")
    # Tracking-Störstreifen
    yy=PY+int((t*230)%(PH+80))-40
    if PY<yy<PY+PH-60:
        n=NOISE[int(t*15)%4].crop((0,0,PW,60)); im.paste(Image.blend(im.crop((PX,yy,PX+PW,yy+60)),n,0.35),(PX,yy))
def stamp(im,text,cx,cy,a,ang=-10,col=RD,size=80,sub=None):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    sw=0 if not sub else int(tmp.textlength(sub,font=F(FB,int(size*0.34))))
    bw=max(tw,sw)+70; bh=size+46+(int(size*0.5) if sub else 0)
    s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rectangle([10,10,bw+9,bh+9],fill=col+(235,))  # Gaffa-Tape
    for k in range(10,bh+10,14): d.polygon([(10,k),(0,k+7),(10,k+14)],fill=(0,0,0,0)); d.polygon([(bw+9,k),(bw+19,k+7),(bw+9,k+14)],fill=(0,0,0,0))
    d.text(((bw+20)//2,28+size//2+4),text,font=f,fill=BN+(255,),anchor="mm")
    if sub: d.text(((bw+20)//2,bh-12-int(size*0.2)),sub,font=F(FB,int(size*0.34)),fill=BN+(255,),anchor="mm")
    sc=1.7-0.7*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def filmstrip(d,t,y,n,col,lab,speed):
    d.text((60,y-34),lab,font=F(FO,36),fill=col,anchor="lm")
    d.rectangle([60,y,1020,y+110],fill=(0,0,0))
    off=(t*speed)%1
    cw=960/n
    for k in range(-1,n+1):
        x=60+(k+off)*cw
        if x+cw*0.85<60 or x>1020: continue
        x0=max(60,x+cw*0.08); x1=min(1020,x+cw*0.92)
        if x1>x0: d.rectangle([x0,y+22,x1,y+88],fill=col)
    for x in range(70,1020,30): d.rectangle([x,y+6,x+14,y+14],fill=(60,50,60)); d.rectangle([x,y+96,x+14,y+104],fill=(60,50,60))
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t)
    im.paste(panel(t,i),(PX,PY)); osd(im,d,t,i)
    if i==0:
        d.text((W//2,1100),"FAST 900 €",font=fit(d,"FAST 900 €",FA,230,960),fill=BN,anchor="mm")
        d.text((W//2,1285),"UND NUR 30 FPS?!",font=fit(d,"UND NUR 30 FPS?!",FA,140,960),fill=RD,anchor="mm")
        d.text((W//2,1410),"PS5 Pro · UVP 899,99 €",font=F(FM,46),fill=GY,anchor="mm")
        stamp(im,"?!",880,PY+PH-120,1 if t<0.05 else pop(0.6+t/0.5),ang=-12,col=RD,size=120)
        return im
    if i==1:
        d.text((60,1010),"SONY-FAQ ZU UNTIL DAWN 2",font=F(FB,44),fill=NV,anchor="lm")
        d.text((60,1090),"Ziel-Framerate auf ALLEN PS5:",font=F(FM,44),fill=BN,anchor="lm")
        for k,txt in enumerate(["PS5","PS5 DIGITAL","PS5 PRO"]):
            a=pop((t-S[1]-1.2-0.7*k)/0.35)
            if a<=0: continue
            x=60+k*325; w=300
            d.rectangle([x,1150,x+w,1400],fill=DK,outline=RD if k==2 else BN,width=5)
            d.text((x+w//2,1205),txt,font=fit(d,txt,FB,40,w-30),fill=BN,anchor="mm")
            d.text((x+w//2,1295),"30",font=F(FA,int(120*max(0.2,a))),fill=RD if k==2 else AM,anchor="mm")
            d.text((x+w//2,1375),"FPS",font=F(FB,30),fill=GY,anchor="mm")
        if t>S[1]+3.2:
            filmstrip(d,t,1500,10,AM,"30 BILDER / SEK.",0.8)
        stamp(im,"OFFIZIELL",760,PY+PH//2,(t-S[1]-1.0)/0.35,ang=8,col=RD,size=96)
        return im
    if i in (2,3):
        d.text((60,1010),"OPTIONEN",font=F(FA,80),fill=BN,anchor="lm")
        rows=[("GRAFIKMODI",False,S[2]+0.1),("PERFORMANCE-MODUS",False,S[2]+1.0),("PSSR-UPSCALING (PRO)",True,S[3]+0.6),("BESSERES RAYTRACING (PRO)",True,S[3]+1.8)]
        for k,(txt,ok,t0) in enumerate(rows):
            a=ease((t-t0)/0.3)
            if a<=0: continue
            y=1100+k*120; col=NV if ok else RD
            d.rectangle([60,y,1020,y+100],fill=DK,outline=col,width=4)
            d.rectangle([80,y+18,144,y+82],fill=col)
            sym="✓" if ok else "✕"
            d.text((112,y+50),sym,font=F("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",48),fill=BG,anchor="mm")
            d.text((170+int(40*(1-a)),y+50),txt,font=fit(d,txt,FB,44,820),fill=BN,anchor="lm")
            if not ok: d.text((1000,y+50),"NICHT DA",font=F(FO,34),fill=RD,anchor="rm")
        if i==3 and t>S[3]+2.6:
            d.text((60,1600),"Mehr FPS auf der Pro? Nein.",font=F(FB,48),fill=AM,anchor="lm")
        stamp(im,"GESPERRT",780,PY+PH//2,(t-S[2]-1.6)/0.35,ang=-9,col=RD,size=96)
        return im
    if i==4:
        a=pop((t-S[4])/0.4)
        d.text((W//2,1170),"WARUM?",font=F(FA,int(260*max(0.3,a))),fill=BN,anchor="mm")
        d.text((W//2,1360),"Einen Grund nennt Sony nicht.",font=F(FB,50),fill=GY,anchor="mm")
        stamp(im,"KEIN KOMMENTAR",W//2,1530,(t-S[4]-0.6)/0.35,ang=-6,col=RD,size=80)
        return im
    if i==5:
        a=ease((t-S[5])/0.5); y0=1020+int(50*(1-a))
        d.rectangle([60,y0,1020,y0+430],fill=(18,14,22),outline=BN,width=4)
        d.rectangle([100,y0+40,980,y0+250],fill=BN)
        d.text((540,y0+100),"RELEASE",font=F(FO,46),fill=BG,anchor="mm")
        d.text((540,y0+185),"28. JANUAR 2027",font=fit(d,"28. JANUAR 2027",FA,110,840),fill=RD,anchor="mm")
        for cx in (300,780):
            d.ellipse([cx-75,y0+280,cx+75,y0+400],fill=(0,0,0),outline=GY,width=4)
            ang=t*4*(1 if cx<500 else 1.3)
            for q in range(6): d.line([(cx,y0+340),(cx+40*math.cos(ang+q*1.047),y0+340+40*math.sin(ang+q*1.047))],fill=GY,width=5)
        d.text((540,y0+340),"NUR PS5",font=F(FB,40),fill=AM,anchor="mm")
        return im
    if i==6:
        d.text((W//2,1050),"30 FPS IM HORROR:",font=fit(d,"30 FPS IM HORROR:",FA,130,960),fill=BN,anchor="mm")
        d.text((W//2,1200),"DEALBREAKER ODER EGAL?",font=fit(d,"DEALBREAKER ODER EGAL?",FA,120,960),fill=RD,anchor="mm")
        for k,(txt,col) in enumerate([("DEALBREAKER",RD),("EGAL",NV)]):
            a=pop((t-SDB-0.3*k)/0.35)
            if a>0:
                cxb=290+k*500; w2=int(220*a)
                d.rectangle([cxb-w2,1330,cxb+w2,1480],fill=col); d.text((cxb,1405),txt,font=F(FA,max(1,int(70*min(1,a)))),fill=BG,anchor="mm")
        if t>SDB+1.5:
            filmstrip(d,t,1600,10,AM,"30 FPS",0.8);
        return im
    d.text((W//2,1080),"FOLGE DEM KANAL",font=F(FA,118),fill=BN,anchor="mm")
    d.text((W//2,1210),"FÜR MEHR INFOS!",font=F(FA,118),fill=RD,anchor="mm")
    d.text((W//2,1330),"Dealbreaker oder egal? Ab in die Kommentare",font=F(FM,38),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,3.0,8.8,12.5,15.8,17.5,19.5,22.0,25.0,28.0]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
