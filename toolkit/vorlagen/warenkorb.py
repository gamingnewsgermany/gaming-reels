# Vorlage "Warenkorb / Online-Checkout" (Nacht-Navy/Seidenweiß/Karmin/Silber/Gratis-Grün):
# Shop-Kopfzeile mit Warenkorb-Badge, Bildpanel mit abgerundeten Ecken, Produktzeilen die in den Warenkorb fliegen,
# hochzählende Zwischensumme, 0,00-€-Preise mit GRATIS-Etiketten, AAA-Gegen-Kasse mit Aufpreis-Zeilen,
# Rabatt-Etiketten-Stempel, JA/NEIN-Kaufbuttons.
# Aufruf: python3 warenkorb.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S als kommagetrennte Zeiten> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
NV=(13,16,30); CARD=(24,29,50); WH=(242,238,230); SV=(160,168,186); CR=(226,38,66); GR=(52,211,128); GD=(250,204,21)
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
random.seed(60)
BGIM=Image.new("RGB",(W,H),NV); _d=ImageDraw.Draw(BGIM)
for y in range(H):
    v=int(10*math.sin(y/H*math.pi)); _d.line([(0,y),(W,y)],fill=(NV[0]+v,NV[1]+v,NV[2]+v+6))
for k in range(0,W,60): _d.line([(k,0),(k,H)],fill=(18,22,40))
def prep(n,tint,amt,dark=(8,10,20)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.4)).enhance(1.15)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"c":prep("controller.png",(235,70,90),0.5),"r":prep("spieleregal.png",(120,230,170),0.45),"m":prep("geldregen.png",(250,210,80),0.5)}
PX,PY,PW,PH=60,400,960,480
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],36,fill=255)
def head(d,t,n):
    d.rounded_rectangle([60,186,262,234],24,fill=(8,10,20),outline=(70,78,100),width=2); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((62,318),"CHECKOUT",font=F(FN,70),fill=WH,anchor="lm")
    d.text((330,322),"· Warenkorb prüfen",font=F(FM,34),fill=SV,anchor="lm")
    # Warenkorb-Icon
    cx,cy=930,316
    d.line([(cx-60,cy-30),(cx-40,cy-30),(cx-22,cy+20),(cx+34,cy+20),(cx+46,cy-14),(cx-34,cy-14)],fill=WH,width=6,joint="curve")
    d.ellipse([cx-24,cy+28,cx-10,cy+42],fill=WH); d.ellipse([cx+18,cy+28,cx+32,cy+42],fill=WH)
    if n>0:
        a=0.85+0.15*math.sin(t*6); r=int(26*a)
        d.ellipse([cx+30-r,cy-48-r,cx+30+r,cy-48+r],fill=CR); d.text((cx+30,cy-48),str(n),font=F(FB,30),fill=WH,anchor="mm")
    d.line([(60,370),(1020,370)],fill=(40,46,70),width=3)
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45):
    src=IM[key]; p=ease((t-t0)/7)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    im.paste(c,(PX,PY),MASK)
    ImageDraw.Draw(im).rounded_rectangle([PX,PY,PX+PW,PY+PH],36,outline=(60,68,96),width=3)
def tag(im,text,cx,cy,a,col=CR,size=64,ang=-8,fg=WH):
    if a<=0: return
    f=F(FN,size); tw=int(ImageDraw.Draw(Image.new("RGB",(1,1))).textlength(text,font=f))
    bw=tw+120; bh=size+56
    s=Image.new("RGBA",(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.polygon([(40,0),(bw,0),(bw,bh),(40,bh),(0,bh//2)],fill=col+(255,)); d.ellipse([22,bh//2-9,40,bh//2+9],fill=NV+(255,))
    d.text((bw//2+20,bh//2),text,font=f,fill=fg+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); s=s.resize((max(1,int(bw*sc)),max(1,int(bh*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def row(d,y,name,sub,price,a,pcol=WH,strike=False):
    if a<=0: return
    x=60+int(80*(1-a))
    d.rounded_rectangle([x,y,x+960,y+150],24,fill=CARD,outline=(50,58,86),width=2)
    d.rounded_rectangle([x+24,y+25,x+124,y+125],18,fill=(40,48,78))
    d.text((x+74,y+75),"▶" if False else "◆",font=F(FM,48),fill=pcol,anchor="mm")
    d.text((x+150,y+55),name,font=fit(d,name,FB,46,520),fill=WH,anchor="lm")
    d.text((x+150,y+108),sub,font=fit(d,sub,FM,32,520),fill=SV,anchor="lm")
    d.text((x+930,y+75),price,font=F(FN,72),fill=pcol,anchor="rm")
def summe(d,y,val,label="ZWISCHENSUMME",col=WH):
    d.line([(60,y),(1020,y)],fill=(60,68,96),width=3)
    d.text((70,y+60),label,font=F(FB,40),fill=SV,anchor="lm")
    d.text((1010,y+60),val,font=F(FN,90),fill=col,anchor="rm")
def eur(v): return f"{v:.2f}".replace(".",",")+" €"
def button(d,cx,cy,txt,col,a):
    if a<=0: return
    w=int(200*min(1,a)+40); h=int(80*min(1,a)+20)
    d.rounded_rectangle([cx-w,cy-h,cx+w,cy+h],h,fill=col)
    d.text((cx,cy),txt,font=F(FN,int(96*min(1,max(0.2,a)))),fill=NV,anchor="mm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im)
    n=0 if i<1 else (1 if i<2 else (2 if i<3 else 3))
    head(d,t,n)
    if i==0:
        panel(im,t,"c",0,0.6,0.5,0.4,0.6); d=ImageDraw.Draw(im)
        d.text((W//2,1050),"20 € – UND 2 DLCs",font=fit(d,"20 € – UND 2 DLCs",FN,170,960),fill=WH,anchor="mm")
        d.text((W//2,1240),"GRATIS?!",font=fit(d,"GRATIS?!",FN,210,960),fill=GR,anchor="mm")
        d.text((W//2,1390),"Team Cherry blamiert die AAA-Branche",font=fit(d,"Team Cherry blamiert die AAA-Branche",FM,48,960),fill=SV,anchor="mm")
        tag(im,"?!",900,PY+70,1.0,col=CR,size=90,ang=8)
        return im
    if i==1:
        panel(im,t,"c",S[1],0.75,0.6,0.7,0.4); d=ImageDraw.Draw(im)
        a=ease((t-S[1]-0.2)/0.4)
        row(d,940,"HOLLOW KNIGHT: SILKSONG","Hauptspiel · seit 4. Sept. 2025","~20 €",a)
        p=ease((t-S[1]-0.6)/0.9)
        summe(d,1140,f"~{int(round(20*p))} €")
        d.text((W//2,1330),"über 7 Mio. verkauft (bis Dez. 2025)",font=F(FM,42),fill=SV,anchor="mm")
        tag(im,"RUND 20 €",W//2,1500,(t-S[1]-1.2)/0.35,col=GD,size=66,ang=-5,fg=NV)
        return im
    if i==2:
        panel(im,t,"r",S[2],0.8,0.6,0.3,0.6); d=ImageDraw.Draw(im)
        row(d,940,"HOLLOW KNIGHT: SILKSONG","Hauptspiel","~20 €",1)
        a=ease((t-S[2]-0.3)/0.4)
        row(d,1110,"SEA OF SORROW","Erweiterung · seit 11.12.2026","0,00 €",a,pcol=GR)
        summe(d,1300,"~20 €")
        tag(im,"GRATIS",820,830,(t-S[2]-1.0)/0.35,col=GR,size=60,ang=-9,fg=NV)
        return im
    if i==3:
        d.text((60,440),"NEU IM WARENKORB",font=F(FN,64),fill=SV,anchor="lm")
        row(d,520,"HOLLOW KNIGHT: SILKSONG","Hauptspiel","~20 €",1)
        row(d,690,"SEA OF SORROW","Erweiterung 1","0,00 €",1,pcol=GR)
        a=ease((t-S[3]-0.2)/0.4)
        row(d,860,"STEELSLAYER","Erweiterung 2 · kommt 2027","0,00 €",a,pcol=GR)
        feats=["neue Bosse","neue Werkzeuge","neue Musik"]
        for k,f in enumerate(feats):
            b=ease((t-S[3]-0.8-0.45*k)/0.3)
            if b<=0: continue
            y=1080+k*90; x=90+int(40*(1-b))
            d.ellipse([x,y-20,x+40,y+20],fill=GR); d.line([(x+10,y),(x+18,y+9),(x+31,y-9)],fill=NV,width=6)
            d.text((x+66,y),f,font=F(FB,52),fill=WH,anchor="lm")
        summe(d,1370,"~20 €",label="SUMME",col=GR)
        tag(im,"GRATIS FÜR ALLE",W//2,1580,(t-S[3]-2.4)/0.35,col=GR,size=62,ang=-4,fg=NV)
        return im
    if i==4:
        panel(im,t,"m",S[4],0.7,0.55,0.4,0.6); d=ImageDraw.Draw(im)
        d.text((60,960),"UND DIE GROSSEN STUDIOS?",font=fit(d,"UND DIE GROSSEN STUDIOS?",FN,90,960),fill=WH,anchor="lm")
        items=[("Erweiterung","+ Aufpreis"),("Season Pass","+ Aufpreis"),("Skin-Paket","+ Aufpreis")]
        for k,(nm,pr) in enumerate(items):
            a=ease((t-S[4]-0.5-0.35*k)/0.3)
            if a<=0: continue
            y=1060+k*120; x=60+int(70*(1-a))
            d.rounded_rectangle([x,y,x+960,y+100],20,fill=CARD,outline=(80,40,52),width=2)
            d.text((x+30,y+50),nm,font=F(FB,46),fill=WH,anchor="lm"); d.text((x+930,y+50),pr,font=F(FN,58),fill=CR,anchor="rm")
        d.text((W//2,1460),"Meinung: DLCs kosten bei AAA meist extra",font=fit(d,"Meinung: DLCs kosten bei AAA meist extra",FM,36,960),fill=SV,anchor="mm")
        tag(im,"KASSE KLINGELT",W//2,1600,(t-S[4]-1.6)/0.35,col=CR,size=62,ang=-6)
        return im
    if i==5:
        panel(im,t,"c",S[5],0.5,0.42,0.6,0.5); d=ImageDraw.Draw(im)
        d.text((W//2,1030),"GRATIS-DLCs",font=fit(d,"GRATIS-DLCs",FN,170,960),fill=GR,anchor="mm")
        d.text((W//2,1200),"ALS PFLICHT?",font=fit(d,"ALS PFLICHT?",FN,150,960),fill=WH,anchor="mm")
        button(d,290,1400,"JA",GR,pop((t-S[5]-0.6)/0.35))
        button(d,790,1400,"NEIN",CR,pop((t-S[5]-0.95)/0.35))
        if t>S[5]+1.6: d.text((W//2,1550),"Ab in die Kommentare!",font=F(FM,46),fill=SV,anchor="mm")
        return im
    panel(im,t,"r",S[6],0.6,0.5,0.5,0.6); d=ImageDraw.Draw(im)
    d.text((W//2,1080),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FN,140,960),fill=WH,anchor="mm")
    d.text((W//2,1240),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FN,140,960),fill=GR,anchor="mm")
    d.text((W//2,1370),"Gratis-DLCs: Ja oder nein?",font=F(FM,46),fill=SV,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(2.8,(S[k+1]-S[k])*0.85) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]+[S[3]+0.5,S[4]+0.6]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
