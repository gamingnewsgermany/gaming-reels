# Vorlage "Erfolge-Popup / Gamerscore-Zähler" (Anthrazit/Neon-Grün/Pink/Gold): Kopf mit hochzählendem Punkte-Zähler,
# Bildpanel, gleitende "Erfolg freigeschaltet"-Toasts, Versionen-Karten x3, Balken-Vergleich, Stempel, FAIR/SPASS-WEG-Buttons.
# Aufruf: python3 erfolge.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(14,18,17); GR=(60,230,120); PK=(255,70,160); GO=(255,200,40); WH=(255,255,255); GY=(140,160,150); PAN=(28,36,33); RD=(255,60,70)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,2.25,8.9,13.85,16.15,20.85,24.6,27.35]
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
def prep(n,tint,boost):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.55)).enhance(1.15)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(0,0,0)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("pokal.png",(255,200,40),0.3),prep("spieleregal.png",(60,230,120),0.38),prep("controller.png",(255,70,160),0.35)]
PX,PY,PW,PH=60,400,960,560
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],36,fill=255)
def panel(t,i):
    k=0 if i<2 else (1 if i<5 else 2); im=IM[k]; t0=[0,S[2],S[5]][k]; p=min(1,(t-t0)/8)
    z=[0.82+0.12*p,1.0-0.14*p,0.9-0.1*p][k]
    cw=int(im.width*z); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.5,0.15+0.3*p,0.7-0.2*p][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.3,0.45,0.5][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def stamp(im,text,col,cx,cy,ang,a,size=78):
    if a<=0: return
    f=F(FB,size); tw=int(ImageDraw.Draw(im).textlength(text,font=f))+60
    s=Image.new("RGBA",(tw,size+50),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([4,4,tw-5,size+45],16,outline=col+(255,),width=8); d.text((tw//2,(size+50)//2),text,font=f,fill=col+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def trophy(d,cx,cy,r,col):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col)
    s=r/40
    d.polygon([(cx-18*s,cy-18*s),(cx+18*s,cy-18*s),(cx+12*s,cy+4*s),(cx-12*s,cy+4*s)],fill=BG)
    d.rectangle([cx-4*s,cy+4*s,cx+4*s,cy+14*s],fill=BG); d.rectangle([cx-13*s,cy+14*s,cx+13*s,cy+20*s],fill=BG)
def toast(im,y,a,title,sub,col=GR):
    if a<=0: return
    w=860; x=int(W//2-w//2+(1-ease(a))*-1000)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([x,y,x+w,y+130],65,fill=(8,10,9),outline=col,width=4)
    trophy(d,x+65,y+65,46,col)
    d.text((x+135,y+40),title,font=F(FM,32),fill=GY,anchor="lm")
    d.text((x+135,y+88),sub,font=fit(d,sub,FB,46,w-170),fill=WH,anchor="lm")
GSV=[(0,0),(2.25,0),(13.85,1000),(15.6,3000)]
def gs(t):
    if t<14.0: return 1000
    return int(1000+2000*ease((t-14.0)/1.4))
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for y in range(0,H,8): d.line([(0,y),(W,y)],fill=(17,22,20),width=1)
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((60,305),"ERFOLGE",font=F(FA,78),fill=WH,anchor="lm")
    v=gs(t); txt=f"{v:,}".replace(",",".")+" G"
    d.rounded_rectangle([600,268,1020,342],37,fill=GR if i<5 else PK); trophy(d,640,305,26,BG)
    d.text((1000,305),txt,font=F(FB,44),fill=BG,anchor="rm")
    pim=panel(t,i); im.paste(pim,(PX,PY),MASK); d.rounded_rectangle([PX,PY,PX+PW,PY+PH],36,outline=[GO,GR,PK][0 if i<2 else (1 if i<5 else 2)],width=6)
    if i==0:
        d.rounded_rectangle([PX+30,PY+PH-170,PX+PW-30,PY+PH-30],24,fill=(0,0,0))
        f=fit(d,"GAMERSCORE GEKAUFT?",FA,110,860); d.text((W//2,PY+PH-100),"GAMERSCORE GEKAUFT?",font=f,fill=GO,anchor="mm")
        toast(im,1080,1,"Erfolg freigeschaltet","Spiel gekauft · 1.000 G",GO)
        d.text((W//2,1320),"Dein Gamerscore",font=F(FB,64),fill=WH,anchor="mm")
        d.text((W//2,1420),"IST NICHTS WERT?",font=F(FA,110),fill=PK,anchor="mm")
        return im
    if i==1:
        p=t-S[1]; n=int(39*ease(p/1.6))
        d.text((W//2,1150),f"{n} %",font=F(FA,230),fill=PK,anchor="mm")
        d.text((W//2,1310),"der Xbox-Releases 2025",font=F(FB,58),fill=WH,anchor="mm")
        d.text((W//2,1395),"= GAMERSCORE-SPAM",font=F(FA,96),fill=GR,anchor="mm")
        d.text((W//2,1490),"lt. TrueAchievements · 880+ von 2.200+ Spielen",font=F(FM,36),fill=GY,anchor="mm")
        stamp(im,"SPAM",RD,W//2,PY+PH//2,-9,(p-3.2)/0.35,120)
        return im
    if i==2:
        p=t-S[2]
        d.text((W//2,1090),"DER TRICK:",font=F(FA,96),fill=GO,anchor="mm")
        d.text((W//2,1185),"dasselbe Spiel – 3 Store-Einträge",font=F(FB,48),fill=WH,anchor="mm")
        for k,(nm,tt) in enumerate([("XBOX ONE",2.4),("SERIES X|S",3.4),("PC",4.1)]):
            a=pop((p-tt+0.6)/0.35)
            if a<=0: continue
            cx=200+k*340; w=int(150*a); h=int(110*a)
            d.rounded_rectangle([cx-w,1330-h,cx+w,1330+h],24,fill=PAN,outline=GR,width=5)
            if a>0.6:
                d.text((cx,1295),nm,font=fit(d,nm,FB,44,270),fill=WH,anchor="mm")
                d.text((cx,1375),"1.000 G",font=F(FA,56),fill=GR,anchor="mm")
        return im
    if i==3:
        p=t-S[3]
        toast(im,1060,(p-0.0)/0.4,"Erfolg freigeschaltet","Version 1 · 1.000 G")
        toast(im,1210,(p-0.45)/0.4,"Erfolg freigeschaltet","Version 2 · 1.000 G")
        toast(im,1360,(p-0.9)/0.4,"Erfolg freigeschaltet","Version 3 · 1.000 G")
        stamp(im,"3× KAUFEN = 3× PUNKTE",PK,W//2,PY+PH//2,6,(p-1.2)/0.35,70)
        return im
    if i==4:
        p=t-S[4]
        n=int(246*ease((p-1.8)/1.4)) if p>1.8 else 0
        d.text((W//2,1100),f"{n}",font=F(FA,210),fill=GR,anchor="mm")
        d.text((W//2,1250),"TRIPLE-STACKS 2025",font=F(FA,92),fill=WH,anchor="mm")
        for k,(yr,val,col) in enumerate([("2024",37,GY),("2025",246,PK)]):
            y=1340+k*90; pb=ease((p-0.4-k*1.2)/1.2)
            d.text((60,y+30),yr,font=F(FB,44),fill=WH,anchor="lm")
            d.rounded_rectangle([200,y,1020,y+60],20,fill=PAN)
            if pb>0: d.rounded_rectangle([200,y,200+max(40,int(820*val/246*pb)),y+60],20,fill=col)
            d.text((1000,y+30),str(int(val*pb)),font=F(FB,40),fill=BG if (pb>0.9 and k==1) else WH,anchor="rm")
        d.text((60,1530),"lt. Achievement-Community via GoDisAGeek",font=F(FM,34),fill=GY,anchor="lm")
        return im
    if i==5:
        p=t-S[5]
        d.text((W//2,1100),"XBOX ZIEHT",font=F(FA,124),fill=WH,anchor="mm")
        d.text((W//2,1230),"DEN STECKER!",font=F(FA,124),fill=PK,anchor="mm")
        d.text((W//2,1340),"doppelte Erfolge über Plattformen",font=F(FB,46),fill=WH,anchor="mm")
        d.text((W//2,1400),"sollen verschwinden (Xbox, 2.12.)",font=F(FB,46),fill=WH,anchor="mm")
        stamp(im,"DOPPELT? WEG!",RD,W//2,PY+PH//2,-7,(p-1.9)/0.35,96)
        d.text((W//2,1490),"Startdatum noch offen",font=F(FM,36),fill=GY,anchor="mm")
        return im
    if i==6:
        p=t-S[6]
        d.text((W//2,1110),"ENDLICH FAIR",font=F(FA,120),fill=GR,anchor="mm")
        d.text((W//2,1235),"ODER SPASS WEG?",font=F(FA,120),fill=PK,anchor="mm")
        a=pop((p-0.5)/0.3)
        for k,(txt,col) in enumerate([("FAIR",GR),("SPASS WEG",PK)]):
            if a>0:
                cx=290+k*500; w=int(220*a); d.rounded_rectangle([cx-w,1340,cx+w,1470],30,fill=col)
                if a>0.6: d.text((cx,1405),txt,font=F(FB,62),fill=BG,anchor="mm")
        return im
    d.text((W//2,1120),"FOLGE DEM KANAL",font=F(FA,118),fill=WH,anchor="mm")
    d.text((W//2,1250),"FÜR MEHR INFOS!",font=F(FA,118),fill=GR,anchor="mm")
    d.text((W//2,1360),"FAIR oder SPASS WEG? Ab in die Kommentare",font=F(FM,40),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,5.5,12.5,15.4,19.5,23.0,26.0,28.5,10.2,4.0]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
