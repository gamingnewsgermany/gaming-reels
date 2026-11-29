# Vorlage "System-Update/Installer" (Creme/Tiefrot/Tinte/Petrol, helles Theme): UPDATE-VERFÜGBAR-Kopfzeile,
# Bildpanel, Kalenderblatt, hochzählendes Preisschild, Patch-Notes-Checkliste mit Haken, Download-Balken mit GB-Zähler,
# Stempel, Entweder-oder-Buttons. Aufruf: python3 systemupdate.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"; FS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG=(243,237,226); CARD=(255,252,246); RD=(215,38,61); INK=(24,22,30); TL=(27,153,139); GR=(130,122,112); LN=(222,212,196); WH=(255,255,255)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,3.99,8.75,12.45,19.13,21.81,25.11]
def seg(t):
    i=0
    for k,s in enumerate(S):
        if t>=s: i=k
    return i
_F={}
def F(fn,s):
    k=(fn,int(s))
    if k not in _F: _F[k]=ImageFont.truetype(fn,max(8,int(s)))
    return _F[k]
def fit(d,t,fn,size,maxw):
    while d.textlength(t,font=F(fn,size))>maxw and size>10: size-=3
    return F(fn,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def cl(v): return max(0.3,min(1.06,v))
PX,PY,PW=60,300,960
def prep(n,col,ctr,tint=None,a=0.2,br=1.0):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(col)).enhance(ctr)).enhance(br)
    if tint: im=Image.blend(im,Image.new("RGB",im.size,tint),a)
    r=PW*1.6/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"con":prep("controller.png",0.8,1.15,RD,0.16,1.15),"cou":prep("couch_gamer.png",1.1,1.1,(255,200,150),0.1,1.1),"geld":prep("geldregen.png",0.9,1.1,TL,0.14)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
def panel_h(i): return {0:640,1:560,2:520}.get(i,0)
def panel(t,i):
    ph=panel_h(i)
    if i==0: k=t/4; return crop("con",0.5-0.06*k,0.42,0.55,PW,ph)
    if i==1: k=(t-S[1])/4.8; return crop("cou",0.62-0.08*k,0.35+0.25*k,0.3,PW,ph)
    k=(t-S[2])/3.7; return crop("geld",0.55-0.07*k,0.3+0.3*k,0.5,PW,ph)
_M={}
def mask(ph):
    if ph not in _M:
        m=Image.new("L",(PW,ph),0); ImageDraw.Draw(m).rounded_rectangle([0,0,PW-1,ph-1],30,fill=255); _M[ph]=m
    return _M[ph]
def stamp(im,text,col,cx,cy,ang,sc,w=820,h=220,size=120):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rectangle([10,10,w+29,h+29],fill=(255,252,246,235),outline=col,width=14)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-60),fill=col,anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC)
    s=max(0.05,sc); tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def header(d,t):
    d.rectangle([0,0,W,236],fill=RD)
    d.rounded_rectangle([60,62,140,142],18,fill=WH)
    d.text((100,102),"↓",font=F(FS,62),fill=RD,anchor="mm")
    d.text((165,58),"UPDATE VERFÜGBAR",font=F(FA,64),fill=WH,anchor="lt")
    d.text((167,150),"SWITCH 2 EDITION · UPGRADE-PACK",font=F(FO,32),fill=(255,215,220),anchor="lt")
    for x in range(0,W,36):
        on=(x//36+int(t*8))%3==0
        d.rectangle([x,226,x+24,236],fill=WH if on else (240,120,135))
def window(d,x,y,w,h,title):
    d.rounded_rectangle([x+10,y+12,x+w+10,y+h+12],26,fill=LN)
    d.rounded_rectangle([x,y,x+w,y+h],26,fill=CARD,outline=INK,width=4)
    d.rounded_rectangle([x,y,x+w,y+76],26,fill=INK); d.rectangle([x,y+50,x+w,y+76],fill=INK)
    for k,c in enumerate([RD,(240,180,40),TL]): d.ellipse([x+28+k*44,y+24,x+56+k*44,y+52],fill=c)
    d.text((x+w-30,y+38),title,font=F(FO,32),fill=WH,anchor="rm")
def btn(d,x,y,w,h,lab,col,tc,sc=1):
    d.rounded_rectangle([x+8,y+10,x+w+8,y+h+10],30,fill=INK)
    d.rounded_rectangle([x,y,x+w,y+h],30,fill=col,outline=INK,width=5)
    d.text((x+w/2,y+h/2),lab,font=fit(d,lab,FA,int(84*sc),w-50),fill=tc,anchor="mm")
CHECK=[(13.25,"60 FPS","TV + Handheld"),(14.55,"4K IM TV-MODUS","4K-TV nötig"),(16.2,"NEUE HELDIN","Shimmer"),(17.55,"NEUER KAMPFMODUS","Kammer der Helden")]
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for yy in range(300,H,64): d.line([(0,yy),(W,yy)],fill=(236,228,214),width=2)
    header(d,t)
    ph=panel_h(i)
    if ph:
        im.paste(panel(t,i),(PX,PY),mask(ph)); d.rounded_rectangle([PX,PY,PX+PW,PY+ph],30,outline=INK,width=5)
    y0=PY+ph+50
    if i==0:
        # 60-FPS-Badge im Panel (ab Frame 0 sichtbar)
        r=1+0.04*math.sin(t*7)
        bw,bh=int(330*r),int(150*r); bx,by=PX+PW-bw-36,PY+ph-bh-36
        d.rounded_rectangle([bx+8,by+10,bx+bw+8,by+bh+10],28,fill=INK); d.rounded_rectangle([bx,by,bx+bw,by+bh],28,fill=WH,outline=INK,width=5)
        d.text((bx+bw/2,by+bh/2-4),"60 FPS",font=F(FA,int(76*r)),fill=RD,anchor="mm")
        d.text((60,y0),"10 EURO –",font=F(FA,150),fill=INK,anchor="lt")
        d.text((60,y0+185),"NUR FÜR 60 FPS?!",font=fit(d,"NUR FÜR 60 FPS?!",FA,118,960),fill=RD,anchor="lt")
        txt="UPGRADE ODER ABZOCKE?"; f=F(FA,52); bw=d.textlength(txt,font=f)+70
        d.rounded_rectangle([60,y0+370,60+bw,y0+470],50,fill=INK); d.text((60+bw/2,y0+420),txt,font=f,fill=WH,anchor="mm")
    elif i==1:
        pv=pop((t-S[1]-0.1)/0.4)
        if pv>0:
            cx,cy=W-230,PY+ph-60; s=cl(pv)
            w,h=int(300*s),int(330*s)
            d.rounded_rectangle([cx-w/2+8,cy-h/2+10,cx+w/2+8,cy+h/2+10],22,fill=INK)
            d.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],22,fill=WH,outline=INK,width=5)
            d.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy-h/2+int(90*s)],22,fill=RD); d.rectangle([cx-w/2,cy-h/2+int(60*s),cx+w/2,cy-h/2+int(90*s)],fill=RD)
            d.text((cx,cy-h/2+int(46*s)),"DEZ 2026",font=F(FA,int(44*s)),fill=WH,anchor="mm")
            d.text((cx,cy+int(45*s)),"3",font=F(FA,int(190*s)),fill=INK,anchor="mm")
        d.text((60,y0),"ERSCHEINT AM 3.12.",font=F(FO,44),fill=GR,anchor="lt")
        if t>5.3:
            p=ease((t-5.3)/0.4); d.text((60-int((1-p)*80),y0+70),"XENOBLADE",font=F(FA,130),fill=INK,anchor="lt")
            d.text((60-int((1-p)*80),y0+225),"CHRONICLES 3",font=F(FA,108),fill=INK,anchor="lt")
        if t>6.6:
            pv=pop((t-6.6)/0.35); txt="SWITCH 2 EDITION"; f=F(FA,int(64*cl(pv))); bw=d.textlength(txt,font=f)+70
            d.rounded_rectangle([60,y0+380,60+bw,y0+490],20,fill=RD); d.text((60+bw/2,y0+435),txt,font=f,fill=WH,anchor="mm")
    elif i==2:
        d.text((60,y0),"FÜR BESITZER DER SWITCH-1-VERSION:",font=fit(d,"FÜR BESITZER DER SWITCH-1-VERSION:",FO,40,960),fill=GR,anchor="lt")
        # Preisschild
        p=ease((t-S[2]-0.2)/1.4); val=9.99*p
        x,y,w,h=60,y0+80,960,330
        d.polygon([(x+8,y+10),(x+w-120+8,y+10),(x+w+8,y+h/2+10),(x+w-120+8,y+h+10),(x+8,y+h+10)],fill=INK)
        d.polygon([(x,y),(x+w-120,y),(x+w,y+h/2),(x+w-120,y+h),(x,y+h)],fill=WH,outline=INK)
        d.line([(x,y),(x+w-120,y),(x+w,y+h/2),(x+w-120,y+h),(x,y+h),(x,y)],fill=INK,width=6)
        d.ellipse([x+w-150,y+h/2-22,x+w-106,y+h/2+22],fill=BG,outline=INK,width=5)
        d.text((x+50,y+60),"UPGRADE-PACK",font=F(FO,44),fill=GR,anchor="lt")
        d.text((x+50,y+125),f"{val:.2f}".replace(".",",")+" €",font=F(FA,150),fill=RD,anchor="lt")
        if t>10.6: d.text((60,y0+460),"Komplett-Edition neu: 69,99 €",font=F(FM,46),fill=INK,anchor="lt")
        if t>11.2: stamp(im,"KOSTENPFLICHTIG",RD,W//2+120,PY+ph-90,-7,pop((t-11.2)/0.3)*0.72)
    elif i==3:
        window(d,60,330,960,1180,"PATCH-NOTES v2.0")
        d.text((110,450),"DAS BEKOMMST DU:",font=F(FO,42),fill=GR,anchor="lt")
        for k,(ts,lab,sub) in enumerate(CHECK):
            y=540+k*225; pv=pop((t-ts)/0.35)
            d.rounded_rectangle([110,y,970,y+190],22,fill=BG if pv<=0 else WH,outline=LN if pv<=0 else INK,width=4)
            d.rounded_rectangle([140,y+45,240,y+145],18,outline=INK,width=5,fill=TL if pv>0 else WH)
            if pv>0:
                d.text((190,y+97),"✓",font=F(FS,int(80*cl(pv))),fill=WH,anchor="mm")
                d.text((280,y+68),lab,font=fit(d,lab,FA,int(66*cl(pv)),660),fill=INK,anchor="lm")
                d.text((282,y+140),sub,font=F(FM,40),fill=GR,anchor="lm")
            else:
                d.text((280,y+95),"…",font=F(FA,60),fill=LN,anchor="lm")
        pr=ease((t-S[3])/6.0)
        d.rounded_rectangle([110,1440,970,1470],14,fill=LN); d.rounded_rectangle([110,1440,110+int(860*pr),1470],14,fill=RD)
        d.text((W//2,1600),"9,99 € wert?",font=F(FA,96),fill=RD,anchor="mm")
    elif i==4:
        window(d,60,330,960,820,"DOWNLOAD")
        p=ease((t-S[4]-0.15)/2.2); gb=29.8*p
        d.text((110,470),"UPGRADE-PACK WIRD GELADEN",font=fit(d,"UPGRADE-PACK WIRD GELADEN",FO,40,860),fill=GR,anchor="lt")
        d.text((110,560),f"{gb:.1f}".replace(".",","),font=F(FA,230),fill=INK,anchor="lt")
        d.text((110+d.textlength("29,8",font=F(FA,230))+30,770),"GB",font=F(FA,110),fill=RD,anchor="ls")
        d.rounded_rectangle([110,880,970,960],40,fill=LN,outline=INK,width=4)
        if p>0.02: d.rounded_rectangle([118,888,118+int(844*p),952],34,fill=TL)
        for s in range(0,int(844*p),48): d.line([(130+s,952),(160+s,888)],fill=(60,180,165),width=10)
        d.text((970,1010),f"{int(p*100)} %",font=F(FO,52),fill=INK,anchor="rt")
        d.text((110,1010),"lt. US-eShop-Daten",font=F(FM,34),fill=GR,anchor="lt")
        d.text((W//2,1330),"RUND 30 GB",font=F(FA,120),fill=INK,anchor="mm")
        d.text((W//2,1470),"OBENDRAUF!",font=F(FA,120),fill=RD,anchor="mm")
        if t>20.6: stamp(im,"SPEICHER VOLL?",RD,W//2,1700,6,pop((t-20.6)/0.3)*0.7)
    elif i==5:
        d.text((W//2,470),"FAIRER DEAL",font=F(FA,130),fill=INK,anchor="mm")
        d.text((W//2,640),"ODER ABZOCKE?",font=fit(d,"ODER ABZOCKE?",FA,130,960),fill=RD,anchor="mm")
        for k,(lab,col,tc,ts) in enumerate([("FAIR",TL,WH,22.9),("ABZOCKE",RD,WH,23.15)]):
            pv=pop((t-ts)/0.3)
            if pv<=0: continue
            btn(d,80+k*480,860,440,200,lab,col,tc,cl(pv))
        if t>23.8:
            d.rounded_rectangle([140,1180,940,1300],60,fill=INK); d.text((W//2,1240),"Ab in die Kommentare!",font=F(FB,56),fill=WH,anchor="mm")
        d.text((W//2,1420),"Upgrade 9,99 € · ab 3.12. · Switch 2",font=F(FM,40),fill=GR,anchor="mm")
    else:
        pv=pop((t-S[6])/0.4)
        window(d,90,560,900,640,"FOLGEN?")
        d.text((W//2,800),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FA,int(110*cl(pv)),800),fill=INK,anchor="mm")
        d.text((W//2,940),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(104*cl(pv)),780),fill=RD,anchor="mm")
        d.rounded_rectangle([290,1060,790,1140],40,fill=RD); d.text((W//2,1100),"GAMING FACTS & NEWS",font=F(FB,36),fill=WH,anchor="mm")
        if int(t*2)%2==0: d.text((W//2,1330),"▶ JETZT AKTUALISIEREN",font=F(FO,46),fill=TL,anchor="mm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,256
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,120)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,2,5,7.5,9.5,11.8,13.5,15,17,18.8,20.2,21.5,23,24.5,26,27.5]
    sheet=Image.new("RGB",(W//4*8,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%8)*W//4,(k//8)*H//4))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
