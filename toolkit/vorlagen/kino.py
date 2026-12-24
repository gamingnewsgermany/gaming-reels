# Vorlage "Kino-Premiere / Marquee" (Samt-Bordeaux/Glühbirnen-Gold/Popcorn-Weiß/Türkis/Signalrot):
# Leuchtreklame-Kopf mit Lauflicht-Glühbirnen, Samtvorhang-Hintergrund, Leinwand-Bildpanel mit Filmstreifen-Rand,
# Kinoticket mit Perforation + Abriss, Fan-Sprechblasen (Jubel/Lästern) mit Daumen-Meter,
# hochzählender Einspiel-Zähler (Box Office), Klappen-Stempel, Entweder-oder-Tickets.
# Aufruf: python3 kino.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S als kommagetrennte Zeiten> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(34,6,16); VEL=(70,10,28); GD=(255,196,72); PW_=(250,244,230); TQ=(38,206,190); RD=(236,58,64); DK=(14,4,8); MU=(205,170,170)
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
random.seed(61)
# Samtvorhang
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
for x in range(W):
    v=(math.sin(x/38.0)+1)/2; v=v**1.6
    c=tuple(int(BG[k]+(VEL[k]-BG[k])*v) for k in range(3)); _d.line([(x,0),(x,H)],fill=c)
for y in range(H):
    a=abs(y-H*0.55)/(H*0.55)
    if a>0.6:
        f=1-(a-0.6)*0.9
        for x in range(0,W,6): pass
VIG=Image.new("L",(W,H),0); _v=ImageDraw.Draw(VIG)
for k in range(40): _v.rectangle([k*6,k*9,W-k*6,H-k*9],fill=int(255*k/40))
BGIM=Image.composite(BGIM,Image.new("RGB",(W,H),DK),VIG)
def prep(n,tint,amt,dark=(10,2,6)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.55)).enhance(1.12)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"c":prep("couch_gamer.png",(255,200,120),0.35),"m":prep("messe.png",(120,230,215),0.4),"g":prep("geldregen.png",(255,205,90),0.45)}
PX,PY,PWW,PH=90,430,900,470
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(10,2,6),outline=(110,60,70),width=2); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    # Marquee
    d.rounded_rectangle([60,254,1020,390],18,fill=(22,4,10),outline=GD,width=4)
    d.text((W//2,322),"HEUTE IM KINO",font=F(FN,74),fill=GD,anchor="mm")
    n=24; ph=int(t*8)
    for k in range(n):
        x=78+k*(924/(n-1))
        for y in (254,390):
            on=(k+ph)%3!=0
            c=(255,236,170) if on else (90,60,30)
            d.ellipse([x-7,y-7,x+7,y+7],fill=c)
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.4):
    src=IM[key]; p=ease((t-t0)/6)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PWW)
    if ch>src.height: ch=src.height; cw=int(ch*PWW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PWW,PH),Image.BILINEAR)
    d=ImageDraw.Draw(im)
    # Filmstreifen-Rand
    d.rectangle([PX-30,PY-46,PX+PWW+30,PY+PH+46],fill=(8,8,8))
    off=int(t*60)%60
    for k in range(-1,17):
        x=PX-20+k*60+off
        if PX-30<=x<=PX+PWW+10:
            d.rounded_rectangle([x,PY-36,x+30,PY-14],4,fill=(230,225,215)); d.rounded_rectangle([x,PY+PH+14,x+30,PY+PH+36],4,fill=(230,225,215))
    im.paste(c,(PX,PY))
def stamp(im,text,cx,cy,a,col=RD,size=70,ang=-10,fg=PW_):
    if a<=0: return
    f=F(FN,size); tw=int(ImageDraw.Draw(Image.new("RGB",(1,1))).textlength(text,font=f))
    bw=tw+70; bh=size+50
    s=Image.new("RGBA",(bw,bh+30),(0,0,0,0)); d=ImageDraw.Draw(s)
    # Filmklappe: gestreifte Leiste oben
    d.rectangle([0,0,bw,26],fill=(20,20,20,255))
    for k in range(0,bw,40): d.polygon([(k,0),(k+20,0),(k+40,26),(k+20,26)],fill=(245,245,245,255))
    d.rectangle([0,30,bw,bh+30],fill=col+(255,))
    d.text((bw//2,30+bh//2),text,font=f,fill=fg+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); s=s.resize((max(1,int(bw*sc)),max(1,int((bh+30)*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def ticket(d,x,y,w,h,col,a=1):
    d.rounded_rectangle([x,y,x+w,y+h],22,fill=col)
    for k in range(10):
        yy=y+18+k*(h-36)/9; d.ellipse([x+w-230-7,yy-7,x+w-230+7,yy+7],fill=BG)
    d.ellipse([x-24,y+h//2-24,x+24,y+h//2+24],fill=BG); d.ellipse([x+w-24,y+h//2-24,x+w+24,y+h//2+24],fill=BG)
def bubble(d,x,y,w,h,col,txt,sub,tail_left=True,fg=DK):
    d.rounded_rectangle([x,y,x+w,y+h],40,fill=col)
    if tail_left: d.polygon([(x+80,y+h-2),(x+60,y+h+60),(x+170,y+h-2)],fill=col)
    else: d.polygon([(x+w-170,y+h-2),(x+w-60,y+h+60),(x+w-80,y+h-2)],fill=col)
    d.text((x+w//2,y+h//2-24),txt,font=fit(d,txt,FB,60,w-60),fill=fg,anchor="mm")
    d.text((x+w//2,y+h//2+46),sub,font=fit(d,sub,FM,32,w-60),fill=fg,anchor="mm")
def thumb(d,cx,cy,up,col,r=60):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col)
    d.line([(cx-28,cy+2),(cx-8,cy+24),(cx+30,cy-22)],fill=DK,width=12,joint="curve")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im)
    head(d,t)
    if i==0:
        panel(im,t,"c",0,0.5,0.42,0.55,0.62,0.25); d=ImageDraw.Draw(im)
        d.text((W//2,1080),"ZELDA ALS REALFILM",font=fit(d,"ZELDA ALS REALFILM",FN,150,960),fill=PW_,anchor="mm")
        d.text((W//2,1260),"BRAUCHT DAS WER?!",font=fit(d,"BRAUCHT DAS WER?!",FN,150,960),fill=GD,anchor="mm")
        stamp(im,"?!",920,PY+40,1.0,col=RD,size=90,ang=9)
        return im
    if i==1:
        panel(im,t,"m",S[1],0.75,0.6,0.3,0.6,0.35); d=ImageDraw.Draw(im)
        a=pop((t-S[1]-0.1)/0.4)
        r=int(70*a)
        if r>0:
            d.ellipse([W//2-r,PY+PH//2-r,W//2+r,PY+PH//2+r],fill=PW_)
            d.polygon([(W//2-r*0.3,PY+PH//2-r*0.45),(W//2-r*0.3,PY+PH//2+r*0.45),(W//2+r*0.5,PY+PH//2)],fill=RD)
        d.text((W//2,1070),"ERSTER TRAILER",font=fit(d,"ERSTER TRAILER",FN,160,960),fill=PW_,anchor="mm")
        d.text((W//2,1210),"Nintendo Direct · 22.12.2026",font=F(FM,50),fill=GD,anchor="mm")
        stamp(im,"PREMIERE",W//2,1420,(t-S[1]-0.9)/0.35,col=TQ,size=66,ang=-5,fg=DK)
        return im
    if i==2:
        d.text((W//2,500),"DEIN TICKET",font=F(FN,80),fill=MU,anchor="mm")
        a=ease((t-S[2])/0.45); x=70+int(300*(1-a))
        ticket(d,x,580,940,420,GD)
        d.text((x+60,650),"THE LEGEND OF ZELDA",font=F(FB,40),fill=DK,anchor="lm")
        d.text((x+60,700),"Realfilm · Regie: Wes Ball",font=F(FM,32),fill=(90,40,20),anchor="lm")
        d.text((x+60,800),"KINOSTART",font=F(FB,40),fill=DK,anchor="lm")
        d.text((x+60,900),"ENDE APRIL 2027",font=fit(d,"ENDE APRIL 2027",FN,104,640),fill=RD,anchor="lm")
        d.text((x+825,700),"REIHE",font=F(FB,30),fill=DK,anchor="mm"); d.text((x+825,770),"1",font=F(FN,90),fill=DK,anchor="mm")
        d.text((x+825,880),"PLATZ",font=F(FB,30),fill=DK,anchor="mm"); d.text((x+825,945),"?",font=F(FN,80),fill=DK,anchor="mm")
        d.text((W//2,1090),"USA: 30.04.2027",font=F(FM,44),fill=PW_,anchor="mm")
        # Countdown-Tage
        b=ease((t-S[2]-0.8)/1.4)
        d.text((W//2,1250),f"noch {int(round(127*b))} Tage",font=F(FN,120),fill=PW_,anchor="mm")
        d.text((W//2,1360),"bis zum US-Start",font=F(FM,40),fill=MU,anchor="mm")
        stamp(im,"VORMERKEN",W//2,1530,(t-S[2]-1.8)/0.35,col=RD,size=62,ang=-6)
        return im
    if i in (3,4):
        panel(im,t,"m",S[3],0.62,0.5,0.6,0.4,0.6); d=ImageDraw.Draw(im)
        a=pop((t-S[3]-0.1)/0.4)
        if a>0:
            bubble(d,70,990,800,200,TQ,"„They absolutely nailed it“","Fan auf X (via IBTimes)")
            thumb(d,950,1090,True,TQ)
        if i==3:
            d.text((W//2,1400),"DIE EINEN FEIERN",font=F(FN,96),fill=TQ,anchor="mm")
        if i==4:
            b=pop((t-S[4]-0.1)/0.4)
            if b>0:
                bubble(d,210,1300,800,200,RD,"„Die Goronen? Gruselig!“","Kritik in Fan-Kommentaren",tail_left=False,fg=PW_)
                d.ellipse([70,1340,190,1460],fill=RD)
                d.line([(104,1374),(156,1426)],fill=PW_,width=12); d.line([(156,1374),(104,1426)],fill=PW_,width=12)
            stamp(im,"CGI-ALARM",760,860,(t-S[4]-1.6)/0.35,col=RD,size=64,ang=8)
            d.text((W//2,1610),"DIE ANDEREN LÄSTERN",font=F(FN,80),fill=RD,anchor="mm")
        return im
    if i==5:
        panel(im,t,"g",S[5],0.7,0.5,0.4,0.6); d=ImageDraw.Draw(im)
        d.text((W//2,1030),"BOX OFFICE · MARIO-FILM 2026",font=fit(d,"BOX OFFICE · MARIO-FILM 2026",FB,46,960),fill=MU,anchor="mm")
        p=ease((t-S[5]-2.2)/2.6)
        v=p*1000
        txt=f"{v/1000:.2f} MRD $".replace(".",",") if v>=1000*0.999 else f"{int(v)} MIO $"
        if p>=0.999: txt="> 1 MRD $"
        d.rounded_rectangle([90,1090,990,1300],26,fill=DK,outline=GD,width=4)
        d.text((W//2,1195),txt,font=fit(d,txt,FN,170,860),fill=GD,anchor="mm")
        d.rounded_rectangle([90,1340,990,1380],20,fill=(60,20,30)); d.rounded_rectangle([90,1340,90+int(900*p),1380],20,fill=GD)
        d.text((W//2,1460),"Nintendo kann's egal sein?",font=F(FM,48),fill=PW_,anchor="mm")
        stamp(im,"KASSE!",W//2,1610,(t-S[5]-5.0)/0.35,col=GD,size=70,ang=-5,fg=DK)
        return im
    if i==6:
        panel(im,t,"c",S[6],0.42,0.36,0.62,0.58,0.25); d=ImageDraw.Draw(im)
        d.text((W//2,1050),"ZELDA-FILM:",font=fit(d,"ZELDA-FILM:",FN,140,960),fill=PW_,anchor="mm")
        for k,(txt,col,fg) in enumerate([("PFLICHT IM KINO",TQ,DK),("TOTGEBURT",RD,PW_)]):
            a=pop((t-S[6]-0.4-0.5*k)/0.35)
            if a<=0: continue
            y=1170+k*230; w=int(920*min(1,a)); x=W//2-w//2
            ticket(d,x,y,w,190,col)
            d.text((x+(w-230)//2,y+95),txt,font=fit(d,txt,FN,100,max(10,w-300)),fill=fg,anchor="mm")
            d.text((x+w-115,y+95),"A" if k==0 else "B",font=F(FN,110),fill=fg,anchor="mm")
        return im
    panel(im,t,"m",S[7],0.5,0.45,0.5,0.55); d=ImageDraw.Draw(im)
    d.text((W//2,1080),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FN,140,960),fill=PW_,anchor="mm")
    d.text((W//2,1240),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FN,140,960),fill=GD,anchor="mm")
    d.text((W//2,1370),"Zelda-Film: Pflicht oder Totgeburt?",font=F(FM,46),fill=MU,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(2.8,(S[k+1]-S[k])*0.9) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]+[S[5]+5.6]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
