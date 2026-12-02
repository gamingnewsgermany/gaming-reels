# Vorlage "Thronsturz / Live-Ranking" (Tiefindigo/Orange/Cyan/Gold): Ranking-Kopf, Bildpanel, Duell-Balken mit Zählern,
# fallende Krone, Stempel, JA/NEIN-Buttons. Aufruf: python3 thronsturz.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(16,10,38); OR=(255,122,20); CY=(0,214,255); GO=(255,200,40); WH=(255,255,255); GY=(150,140,190); PAN=(30,20,64); RD=(255,60,90)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,5.55,9.1,12.95,15.45,18.2,22.25,25.0]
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
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.5)).enhance(1.2)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(0,0,0)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("couch_gamer.png",(255,130,30),0.42),prep("pokal.png",(255,200,40),0.35),prep("controller.png",(0,200,255),0.4)]
PX,PY,PW,PH=60,400,960,560
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],36,fill=255)
def panel(t,i):
    k=0 if i<5 else (1 if i<7 else 2); im=IM[k]; t0=[0,S[5],S[7]][k]; p=min(1,(t-t0)/8)
    z=[1.0-0.15*p,0.85+0.15*p,1.0-0.1*p][k]
    cw=int(im.width*z*0.92); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.3+0.2*p,0.5,0.6-0.2*p][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.35,0.4,0.5][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def stamp(im,text,col,cx,cy,ang,a,size=78):
    if a<=0: return
    f=F(FB,size); tw=int(ImageDraw.Draw(im).textlength(text,font=f))+60
    s=Image.new("RGBA",(tw,size+50),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([4,4,tw-5,size+45],16,outline=col+(255,),width=8); d.text((tw//2,(size+50)//2),text,font=f,fill=col+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def crown(d,cx,cy,sc,col=GO):
    w=90*sc; h=60*sc
    pts=[(cx-w/2,cy+h/2),(cx-w/2,cy-h/2),(cx-w/4,cy),(cx,cy-h/2-8*sc),(cx+w/4,cy),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2)]
    d.polygon(pts,fill=col); [d.ellipse([px-7*sc,py-7*sc,px+7*sc,py+7*sc],fill=WH) for px,py in pts[1:6:2]]
def bars(im,d,t,i):
    y0=1060; gmax=43.8
    pg=ease((t-S[2])/2.6) if i>=2 else 0; pf=ease((t-S[3])/1.8) if i>=3 else 0
    for k,(name,val,col,p) in enumerate([("GTA VI",43.8,OR,pg),("FORTNITE",20.0,CY,pf)]):
        y=y0+k*190
        d.text((60,y),name,font=F(FB,52),fill=WH,anchor="lm")
        d.rounded_rectangle([60,y+40,900,y+110],22,fill=PAN)
        if p>0:
            bw=int(840*val/gmax*p); d.rounded_rectangle([60,y+40,60+max(44,bw),y+110],22,fill=col)
            num=("ca. " if k==1 else "")+f"{val*p:.1f}".replace(".",",")+" MIO."
            d.text((880,y),num,font=F(FA,60),fill=col,anchor="rm")
    return y0
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,90): d.line([(x,0),(x,H)],fill=(22,15,50),width=2)
    # KI-Badge
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    # Kopf
    d.text((60,300),"LIVE-RANKING",font=F(FA,74),fill=WH,anchor="lm")
    d.rounded_rectangle([555,268,930,332],32,fill=OR); d.text((742,300),"PS5 · 1 WOCHE",font=F(FB,36),fill=BG,anchor="mm")
    if (t*2)%2<1.3: d.ellipse([950,288,974,312],fill=RD)
    # Bildpanel
    pim=panel(t,i); im.paste(pim,(PX,PY),MASK); d.rounded_rectangle([PX,PY,PX+PW,PY+PH],36,outline=OR if i<5 else GO,width=6)
    if i==0:
        a=pop(t/0.35) if t>0.05 else 1
        d.rounded_rectangle([PX+30,PY+PH-170,PX+PW-30,PY+PH-30],24,fill=(0,0,0))
        f=fit(d,"FORTNITE IST TOT?",FA,118,860); d.text((W//2,PY+PH-100),"FORTNITE IST TOT?",font=f,fill=OR,anchor="mm")
        d.text((W//2,1120),"GTA VI hat auf der PS5",font=F(FB,62),fill=WH,anchor="mm")
        d.text((W//2,1210),"MEHR ALS DOPPELT",font=F(FA,120),fill=GO,anchor="mm")
        d.text((W//2,1320),"SO VIELE SPIELER!",font=F(FA,96),fill=WH,anchor="mm")
        return im
    if i==1:
        stamp(im,"INOFFIZIELL",RD,W//2,PY+PH//2,-8,(t-S[1]-0.3)/0.35,96)
        d.text((W//2,1120),"Datamine der",font=F(FB,62),fill=WH,anchor="mm")
        d.text((W//2,1215),"PS5-SPIELERDATEN",font=F(FA,104),fill=CY,anchor="mm")
        d.text((W//2,1320),"wöchentliche Accounts pro Spiel",font=F(FM,44),fill=GY,anchor="mm")
        return im
    if i in (2,3):
        bars(im,d,t,i)
        if i==3: stamp(im,"MEHR ALS 2×",GO,W//2,PY+PH//2,7,(t-S[3]-1.2)/0.35,104)
        d.text((60,1470),"Accounts in einer Woche (Datamine, Ende Nov.)",font=F(FM,38),fill=GY,anchor="lm")
        return im
    if i==4:
        bars(im,d,t,9)
        ov=Image.new("RGBA",(W,H),(16,10,38,170)); im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im)
        d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
        stamp(im,"SONY BESTÄTIGT",RD,W//2,1150,-5,(t-S[4]-0.5)/0.35,80)
        stamp(im,"NICHT!",RD,W//2,1300,-5,(t-S[4]-0.9)/0.35,96)
        return im
    if i==5:
        p=(t-S[5]); fall=ease(p/1.4)
        d.text((W//2,1100),"VOM THRON",font=F(FA,130),fill=GO,anchor="mm")
        d.text((W//2,1230),"GESCHUBST!",font=F(FA,130),fill=WH,anchor="mm")
        # Krone fällt von Fortnite (rechts) zu GTA VI (links)
        d.rounded_rectangle([90,1380,480,1470],24,fill=OR); d.text((285,1425),"GTA VI",font=F(FB,54),fill=BG,anchor="mm")
        d.rounded_rectangle([600,1380,990,1470],24,fill=PAN); d.text((795,1425),"FORTNITE",font=F(FB,50),fill=GY,anchor="mm")
        cx=795+(285-795)*fall; cy=1340-120*math.sin(math.pi*fall); crown(d,cx,cy,1.2)
        return im
    if i==6:
        d.text((W//2,1110),"IST FORTNITE",font=F(FA,120),fill=WH,anchor="mm")
        d.text((W//2,1235),"JETZT ERLEDIGT?",font=F(FA,120),fill=OR,anchor="mm")
        a=pop((t-S[6]-1.5)/0.3)
        for k,(txt,col) in enumerate([("JA",OR),("NEIN",CY)]):
            if a>0:
                cx=300+k*480; w=int(190*a); d.rounded_rectangle([cx-w,1340,cx+w,1470],30,fill=col)
                if a>0.6: d.text((cx,1405),txt,font=F(FB,72),fill=BG,anchor="mm")
        return im
    d.text((W//2,1120),"FOLGE DEM KANAL",font=F(FA,118),fill=WH,anchor="mm")
    d.text((W//2,1250),"FÜR MEHR INFOS!",font=F(FA,118),fill=GO,anchor="mm")
    d.text((W//2,1360),"Schreib JA oder NEIN in die Kommentare",font=F(FM,42),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,3,7,11,14.5,17,20.5,24,26.5]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
