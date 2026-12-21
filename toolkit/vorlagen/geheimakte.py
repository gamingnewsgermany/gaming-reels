# Vorlage "Geheimakte / Identitäts-Enthüllung" (Schiefer-Nacht/Manila/Schwärzungs-Schwarz/Stempelrot/Violett):
# Aktenkopf mit Aktenzeichen + VERTRAULICH-Pill, Bildpanel mit Büroklammer + Duoton-Tönung, Schwärzungsbalken,
# die zur Seite gleiten (Reveal), Buchstaben-Umkehr-Animation (Name rückwärts), Stimmverzerrer-Waveform,
# Kommentar-Karte, hochzählender Zähler, runde Stempel, JA/NEIN-Akten-Reiter.
# Aufruf: python3 geheimakte.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S-Liste kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FO="/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Bold.ttf"
BG=(22,26,34); MN=(232,214,168); MD=(196,176,128); BK=(14,14,16); RD=(208,40,52); VI=(150,100,255); WH=(245,242,235); GY=(150,150,160)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]; PREV=sys.argv[5] if len(sys.argv)>5 else None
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
def prep(n,lo,hi):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    g=ImageEnhance.Contrast(im.convert("L")).enhance(1.4)
    im=Image.composite(Image.new("RGB",im.size,hi),Image.new("RGB",im.size,lo),g)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("headset.png",(20,10,50),(190,160,255)),prep("handy_news.png",(40,10,14),(255,200,190)),prep("geldregen.png",(30,24,10),(255,230,160))]
PX,PY,PW,PH=70,420,940,530
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM); random.seed(7)
for y in range(H): c=int(16*y/H); _d.line([(0,y),(W,y)],fill=(22+c//2,26+c//2,34+c))
for x in range(0,W,60): _d.line([(x,0),(x,H)],fill=(28,32,42))
for y in range(0,H,60): _d.line([(0,y),(W,y)],fill=(28,32,42))
def head(d,t):
    d.rounded_rectangle([70,186,272,234],24,fill=(0,0,0)); d.text((171,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    # Aktenreiter
    d.polygon([(70,300),(110,262),(420,262),(460,300)],fill=MD); d.rectangle([70,300,1010,370],fill=MN)
    d.text((100,335),"AKTE Nr. 56 · MEGABONK",font=F(FO,40),fill=BK,anchor="lm")
    d.rounded_rectangle([760,310,990,360],10,fill=RD); d.text((875,335),"VERTRAULICH",font=F(FB,28),fill=WH,anchor="mm")
def panel(im,d,t,i):
    k=0 if i<4 else (1 if i<5 else 2); src=IM[k]; t0=[0,S[4],S[5]][k]; p=min(1,(t-t0)/7)
    z=[0.7-0.12*p,0.8-0.1*p,0.75-0.15*p][k]
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    ox=[0.5,0.3+0.3*p,0.6-0.2*p][k]; oy=[0.4,0.45,0.5][k]
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    im.paste(src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR),(PX,PY))
    d.rectangle([PX-14,PY-14,PX+PW+14,PY+PH+14],outline=MN,width=14)
    # Büroklammer
    d.rounded_rectangle([PX+PW-150,PY-50,PX+PW-100,PY+90],22,outline=(200,200,210),width=7)
    d.rounded_rectangle([PX+PW-138,PY-30,PX+PW-112,PY+60],14,outline=(200,200,210),width=6)
    lab=["BEWEISFOTO 1","BEWEISFOTO 1","BEWEISFOTO 1","BEWEISFOTO 1","BEWEISFOTO 2","BEWEISFOTO 3","BEWEISFOTO 3","ENDE"][min(i,7)]
    d.rectangle([PX,PY+PH-56,PX+330,PY+PH],fill=BK); d.text((PX+20,PY+PH-28),lab,font=F(FO,32),fill=MN,anchor="lm")
def stamp(im,text,cx,cy,a,ang=-12,col=RD,size=80,rnd=False):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    if rnd:
        r=max(tw//2+40,size); s=Image.new("RGBA",(2*r+20,2*r+20),(0,0,0,0)); d=ImageDraw.Draw(s)
        d.ellipse([10,10,2*r+10,2*r+10],outline=col+(240,),width=12); d.ellipse([30,30,2*r-10,2*r-10],outline=col+(200,),width=4)
        d.text((r+10,r+10),text,font=f,fill=col+(240,),anchor="mm")
    else:
        bw=tw+70; bh=size+50; s=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(s)
        d.rectangle([10,10,bw+9,bh+9],outline=col+(240,),width=10); d.text(((bw+20)//2,(bh+20)//2+2),text,font=f,fill=col+(240,),anchor="mm")
    sc=1.8-0.8*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    s.putalpha(s.split()[3].point(lambda v:int(v*min(1,a*3))))
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def redact(d,x0,y,x1,h,a):
    # Schwärzungsbalken, der nach rechts weggleitet (a 0..1)
    w=x1-x0; xs=x0+int(w*ease(a))
    if xs<x1: d.rectangle([xs,y,x1,y+h],fill=BK)
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(d,t); panel(im,d,t,i)
    if i==0:
        d.text((W//2,1110),"3 MIO. ABOS",font=fit(d,"3 MIO. ABOS",FA,230,940),fill=WH,anchor="mm")
        d.text((W//2,1290),"ABSICHTLICH VERSTECKT?!",font=fit(d,"ABSICHTLICH VERSTECKT?!",FA,130,940),fill=VI,anchor="mm")
        d.text((W//2,1410),"YouTuber DaniDev · Megabonk",font=F(FM,46),fill=GY,anchor="mm")
        stamp(im,"?!",880,PY+PH-110,1 if t<0.05 else pop(0.6+t/0.5),ang=-12,col=RD,size=120,rnd=True)
        return im
    if i==1:
        d.rectangle([70,1030,1010,1520],fill=MN)
        d.text((110,1090),"PERSONALIEN",font=F(FB,46),fill=BK,anchor="lm")
        d.line([(110,1125),(970,1125)],fill=BK,width=3)
        rows=[("ENTWICKLER:","vedinad",0.0),("IDENTITÄT:","DANIDEV",0.9),("BERUF:","YOUTUBER",1.5)]
        for k,(l,v,dt) in enumerate(rows):
            y=1180+k*110
            d.text((110,y),l,font=F(FO,44),fill=BK,anchor="lm")
            d.text((450,y),v,font=F(FB,58),fill=RD if k==1 else BK,anchor="lm")
            if k>0: redact(d,440,y-40,960,80,(t-S[1]-dt)/0.5)
        stamp(im,"ENTHÜLLT",780,PY+PH//2,(t-S[1]-1.2)/0.35,ang=-10,col=RD,size=100)
        return im
    if i==2:
        d.text((W//2,1060),"NAME RÜCKWÄRTS GELESEN",font=F(FB,46),fill=MN,anchor="mm")
        a="VEDINAD"; b="DANIDEV"; p=ease((t-S[2]-0.6)/1.4)
        for k in range(7):
            x0=110+k*125; x1=110+(6-k)*125; x=x0+(x1-x0)*p
            yy=1220-int(120*math.sin(math.pi*p))*(1 if k%2 else -1)
            d.rounded_rectangle([x,yy-75,x+110,yy+75],12,fill=MN if p<1 else VI)
            d.text((x+55,yy),a[k],font=F(FA,110),fill=BK,anchor="mm")
        if p>=1: d.text((W//2,1400),"vedinad  =  DaniDev  ↺",font=F(FM,54),fill=WH,anchor="mm")
        stamp(im,"ERWISCHT",780,PY+PH//2,(t-S[2]-2.0)/0.35,ang=8,col=RD,size=96)
        return im
    if i==3:
        d.text((W//2,1060),"STIMMVERZERRER",font=F(FA,110),fill=WH,anchor="mm")
        d.rectangle([70,1150,1010,1450],fill=BK,outline=VI,width=5)
        for x in range(90,990,12):
            v=math.sin(x*0.05+t*9)*math.sin(x*0.013+t*3)
            hh=int(110*abs(v)*(1 if (x//36)%2 else 0.55)); col=VI if x<540 else RD
            d.rectangle([x,1300-hh,x+7,1300+hh],fill=col)
        d.text((100,1185),"ORIGINAL",font=F(FO,32),fill=VI,anchor="lm"); d.text((980,1185),"VERZERRT",font=F(FO,32),fill=RD,anchor="rm")
        d.rounded_rectangle([380,1490,700,1570],40,fill=RD); d.text((540,1530),"STATUS: AN",font=F(FB,40),fill=WH,anchor="mm")
        stamp(im,"TARNUNG",780,PY+PH//2,(t-S[3]-0.8)/0.35,ang=-8,col=VI,size=96)
        return im
    if i==4:
        a=ease((t-S[4])/0.4); y0=1060+int(60*(1-a))
        d.text((110,y0-10),"AUSLÖSER: EIN KOMMENTAR",font=F(FB,44),fill=MN,anchor="lm")
        d.rounded_rectangle([70,y0+40,1010,y0+380],30,fill=WH)
        d.ellipse([100,y0+80,180,y0+160],fill=GY)
        d.text((200,y0+100),"@kommentar · sinngemäß",font=F(FM,34),fill=GY,anchor="lm")
        d.text((110,y0+215),"„Deine Spiele laufen doch",font=F(FB,54),fill=BK,anchor="lm")
        d.text((110,y0+290),"nur wegen deiner Fans.“",font=F(FB,54),fill=BK,anchor="lm")
        d.polygon([(160,y0+380),(220,y0+380),(150,y0+440)],fill=WH)
        stamp(im,"HERAUSFORDERUNG",W//2,y0+520,(t-S[4]-1.2)/0.35,ang=-5,col=RD,size=76)
        return im
    if i==5:
        p=ease((t-S[5]-0.2)/1.6); n=int(4000000*p)
        d.text((W//2,1060),"VERKAUFT – LAUT DANI",font=F(FB,46),fill=MN,anchor="mm")
        s=f"{n:,}".replace(",",".")
        d.text((W//2,1200),s,font=fit(d,"4.000.000",FA,200,940),fill=WH,anchor="mm")
        d.text((W//2,1365),"KOPIEN",font=F(FA,90),fill=VI,anchor="mm")
        d.rectangle([110,1440,970,1490],outline=MN,width=4); d.rectangle([118,1448,118+int(844*p),1482],fill=VI)
        d.text((W//2,1560),"Steam-Peak 2025: über 117.000 Spieler",font=F(FM,40),fill=GY,anchor="mm")
        stamp(im,"OHNE KANAL",800,PY+PH//2,(t-S[5]-1.9)/0.35,ang=10,col=RD,size=90,rnd=False)
        return im
    if i==6:
        d.text((W//2,1060),"BRAUCHT EIN GUTES SPIEL",font=fit(d,"BRAUCHT EIN GUTES SPIEL",FA,120,940),fill=WH,anchor="mm")
        d.text((W//2,1200),"INFLUENCER?",font=F(FA,150),fill=VI,anchor="mm")
        for k,(txt,col) in enumerate([("JA",VI),("NEIN",RD)]):
            a=pop((t-S[6]-1.0-0.3*k)/0.35)
            if a>0:
                cx=300+k*480; w2=int(200*a)
                d.polygon([(cx-w2,1500),(cx-w2+40,1340),(cx+w2-40,1340),(cx+w2,1500)],fill=col)
                d.text((cx,1425),txt,font=F(FA,int(90*min(1,a))),fill=WH,anchor="mm")
        return im
    d.text((W//2,1100),"FOLGE DEM KANAL",font=F(FA,118),fill=WH,anchor="mm")
    d.text((W//2,1230),"FÜR MEHR INFOS!",font=F(FA,118),fill=VI,anchor="mm")
    d.text((W//2,1350),"Influencer nötig – ja oder nein? Ab in die Kommentare",font=fit(d,"Influencer nötig – ja oder nein? Ab in die Kommentare",FM,38,940),fill=GY,anchor="mm")
    stamp(im,"AKTE ZU",800,1560,(t-S[7]-0.4)/0.35,ang=-8,col=RD,size=90,rnd=True)
    return im
if PREV:
    ts=[0.0]+[S[k]+min(2.2,(S[k+1]-S[k])*0.8) for k in range(len(S)-1)]+[S[-1]+1.5]
    th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
