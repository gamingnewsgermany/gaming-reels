# Vorlage "Sortieranlage / Wertstoffhof" (Tannen-Petrol/Tonnen-Orange/Recycling-Grün/KI-Pink/Papierweiß, Montserrat Black + Source Sans 3)
# Warnstreifen-Kopf mit rotierender Rundumleuchte + Pill, Bildpanel mit orangem Rahmen + Absperrband-Ecken,
# Förderband mit Spielkartons (KI/OHNE-Etiketten), 100er-Kachelraster, wachsende Jahres-Balken, Geister-Monitore,
# Mülltonnen-Icons, Warnschild-Stempel, JA/NEIN-Tonnen.
# Aufruf: python3 sortieranlage.py <vo.mp3> <out_video_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
GF="/usr/share/fonts/truetype/google-fonts/ofl/"
BG=(12,36,34); CARD=(20,52,48); OR=(255,128,26); GN=(61,220,132); PK=(255,61,154); WH=(246,244,236); GY=(150,170,165); DK=(8,22,20); RD=(240,60,60)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+1.0
S=[0,3.94,6.29,12.77,17.94,24.40,28.18]
_F={}
def F(kind,s):
    s=max(8,int(s)); k=(kind,s)
    if k not in _F:
        if kind=="H": f=ImageFont.truetype(GF+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_axes([900])
        elif kind=="B": f=ImageFont.truetype(GF+"sourcesans3/SourceSans3[wght].ttf",s); f.set_variation_by_axes([700])
        else: f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",s)
        _F[k]=f
    return _F[k]
def fit(d,t,kind,size,maxw):
    while d.textlength(t,font=F(kind,size))>maxw and size>10: size-=3
    return F(kind,size)
def seg(t):
    i=0
    for k,s in enumerate(S):
        if t>=s: i=k
    return i
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost,sat):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(1.12)
    g=im.convert("L").convert("RGB"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),g,g.convert("L")),boost)
    r=1200/im.width; return im.resize((int(im.width*r*1.3),int(im.height*r*1.3)),Image.LANCZOS)
IM={"glitch":prep("glitch.png",(255,61,154),0.22,0.9),"regal":prep("spieleregal.png",(61,220,132),0.25,0.6),"rz":prep("rechenzentrum.png",(255,128,26),0.2,0.7)}
PX,PY,PW,PH=60,400,960,500
def which(i): return "glitch" if i<=1 or i>=5 else ("regal" if i in (2,3) else "rz")
def panel(t,i):
    key=which(i); im=IM[key]; st={"glitch":0 if i<=1 else S[5],"regal":S[2],"rz":S[4]}[key]
    k=min(1,(t-st)/7)
    z={"glitch":(0.58+0.10*k) if i<=1 else 0.72,"regal":0.75-0.15*k,"rz":0.66+0.08*k}[key]
    cw=int(im.width*z); ch=int(cw*PH/PW)
    if ch>im.height: ch=im.height; cw=int(ch*PW/PH)
    ox={"glitch":0.3+0.1*k if i<=1 else 0.45,"regal":0.1+0.35*k,"rz":0.5}[key]; oy={"glitch":0.45,"regal":0.35,"rz":0.6}[key]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],18,fill=255)
def hazard(d,x0,y0,x1,y1,off=0,c1=OR,c2=DK,w=34):
    d.rectangle([x0,y0,x1,y1],fill=c2)
    hh=y1-y0
    for k in range(-2,int((x1-x0)/w)+3):
        xx=x0+k*w*2+(off%(w*2))
        d.polygon([(xx,y1),(xx+w,y1),(xx+w+hh,y0),(xx+hh,y0)],fill=c1)
def sign(im,txt,cx,cy,col,ang,s=1.0):
    # Warnschild-Stempel mit Warnstreifen-Rand
    if s<=0.15: return
    f=F("H",int(70*s)); tmp=Image.new("RGBA",(1000,300),(0,0,0,0)); dd=ImageDraw.Draw(tmp)
    tw=dd.textlength(txt,font=f); x0=500-tw/2-40; x1=500+tw/2+40; h=62*s
    dd.rounded_rectangle([x0-12,150-h-12,x1+12,150+h+12],int(16*s),fill=DK+(245,))
    dd.rounded_rectangle([x0,150-h,x1,150+h],int(10*s),fill=col+(255,))
    dd.text((500,150),txt,font=f,fill=DK+(255,) if col!=RD and col!=PK else WH+(255,),anchor="mm")
    tmp=tmp.rotate(ang,resample=Image.BICUBIC); im.paste(tmp,(int(cx-500),int(cy-150)),tmp)
def bin_(d,cx,cy,w,col,lid=0,label=None):
    h=w*1.15
    d.rounded_rectangle([cx-w/2,cy-h/2+w*0.12,cx+w/2,cy+h/2],int(w*0.08),fill=col)
    for k in (-0.25,0,0.25): d.line([(cx+w*k,cy-h/2+w*0.3),(cx+w*k,cy+h/2-w*0.12)],fill=tuple(max(0,c-50) for c in col),width=max(3,int(w*0.05)))
    ly=cy-h/2+w*0.12-lid
    d.rounded_rectangle([cx-w*0.56,ly-w*0.1,cx+w*0.56,ly+w*0.02],int(w*0.04),fill=tuple(max(0,c-35) for c in col))
    d.ellipse([cx-w*0.42,cy+h/2-w*0.06,cx-w*0.22,cy+h/2+w*0.14],fill=DK); d.ellipse([cx+w*0.22,cy+h/2-w*0.06,cx+w*0.42,cy+h/2+w*0.14],fill=DK)
    if label: d.text((cx,cy+w*0.15),label,font=fit(d,label,"H",int(w*0.32),w*0.9),fill=DK if col!=RD else WH,anchor="mm")
def box(d,cx,cy,s,ki):
    d.rounded_rectangle([cx-s/2,cy-s*0.62,cx+s/2,cy+s*0.62],8,fill=(196,150,96),outline=(120,86,50),width=3)
    d.line([(cx,cy-s*0.62),(cx,cy-s*0.25)],fill=(120,86,50),width=3)
    col=PK if ki else GN; t="KI" if ki else "OHNE"
    d.rounded_rectangle([cx-s*0.42,cy-s*0.05,cx+s*0.42,cy+s*0.38],6,fill=col)
    d.text((cx,cy+s*0.17),t,font=fit(d,t,"H",int(s*0.3),s*0.78),fill=WH if ki else DK,anchor="mm")
KIPAT=[1,0,1,0,0,1,0,1,0,0,1,1,0,0,1,0,0,1]
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # Hintergrund: Fliesenraster + Bodenmarkierung
    for x in range(0,W,90): d.line([(x,0),(x,H)],fill=(16,42,40),width=2)
    for y in range(0,H,90): d.line([(0,y),(W,y)],fill=(16,42,40),width=2)
    hazard(d,0,1590,W,1616,off=t*40,c1=(70,60,20),c2=(18,30,28),w=26)
    # Kopf mit Rundumleuchte
    hazard(d,0,236,W,248,off=-t*60)
    d.rounded_rectangle([40,262,W-40,362],20,fill=CARD,outline=(40,80,72),width=2)
    a=t*7; d.ellipse([66,284,122,340],fill=(120,50,0)); d.pieslice([66,284,122,340],math.degrees(a)%360,math.degrees(a)%360+90,fill=OR)
    d.text((140,312),"SORTIERANLAGE STEAM",font=fit(d,"SORTIERANLAGE STEAM","H",50,560),fill=WH,anchor="lm")
    pill="WERTSTOFFHOF 2026"; pw=d.textlength(pill,font=F("B",30))+40
    d.rounded_rectangle([W-60-pw,287,W-60,337],25,fill=OR); d.text((W-60-pw/2,311),pill,font=F("B",30),fill=DK,anchor="mm")
    # Bildpanel
    p=panel(t,i); im.paste(p,(PX,PY),MASK)
    fc={0:PK,1:PK,2:GN,3:GN,4:OR,5:OR,6:OR}[i]
    d.rounded_rectangle([PX-5,PY-5,PX+PW+5,PY+PH+5],22,outline=fc,width=7)
    for (cx,cy,ang) in ((PX-10,PY+40,1),(PX+PW+10,PY+PH-40,-1)):
        tape=Image.new("RGBA",(300,48),(0,0,0,0)); td=ImageDraw.Draw(tape); hazard(td,0,0,300,48,off=t*30,c1=OR,c2=DK,w=24)
        tape=tape.rotate(35*ang,expand=True,resample=Image.BICUBIC); im.paste(tape,(int(cx-tape.width/2),int(cy-tape.height/2)),tape)
    tag={0:"ÜBER 12.000",1:"MÜLLHALDE?",2:"KI-ANGABE",3:"×5",4:"LEER",5:"JA/NEIN?",6:"JA/NEIN?"}[i]
    tw=d.textlength(tag,font=F("H",44))+46
    d.rounded_rectangle([PX+30,PY+28,PX+30+tw,PY+100],14,fill=fc); d.text((PX+30+tw/2,PY+64),tag,font=F("H",44),fill=DK if fc!=PK else WH,anchor="mm")
    y0=950
    if i==0:
        sc=1+0.035*math.sin(t*6)
        d.text((W//2,y0+40),"ÜBER",font=F("H",70),fill=WH,anchor="mm")
        d.text((W//2,y0+190),"12.000",font=F("H",int(210*sc)),fill=PK,anchor="mm")
        d.text((W//2,y0+360),"KI-SPIELE AUF STEAM",font=fit(d,"KI-SPIELE AUF STEAM","H",86,W-110),fill=WH,anchor="mm")
        d.text((W//2,y0+465),"– ALLEIN 2026!",font=F("H",72),fill=OR,anchor="mm")
    elif i==1:
        d.text((W//2,y0+50),"IST STEAM JETZT EINE",font=fit(d,"IST STEAM JETZT EINE","H",72,W-110),fill=WH,anchor="mm")
        d.text((W//2,y0+150),"KI-MÜLLHALDE?",font=fit(d,"KI-MÜLLHALDE?","H",110,W-110),fill=PK,anchor="mm")
        for k in range(3):
            cx=250+k*290; lid=abs(math.sin((t-S[1])*5+k))*22
            bin_(d,cx,y0+440,170,(70,90,88),lid,"KI")
            # fallende Kartons
            ph=((t-S[1])*1.3+k*0.33)%1
            box(d,cx+30*math.sin(k),y0+250+ph*120,70,True)
            bin_(d,cx,y0+440,170,(70,90,88),lid,"KI")
        if t>S[1]+0.6: sign(im,"MÜLLHALDE?!",700,PY+PH-60,RD,-8,pop((t-S[1]-0.6)/0.35))
    elif i==2:
        # Förderband
        by=y0+120
        d.rounded_rectangle([40,by+50,W-40,by+90],20,fill=(40,46,46))
        for k in range(30):
            xx=40+((k*60+t*180)%(W-80)); d.line([(xx,by+52),(xx-14,by+88)],fill=(70,78,78),width=4)
        for k in range(8):
            xx=-100+((k*170+t*180)%(W+200)); idx=int((k*170+t*180)//(W+200))*8+k
            box(d,xx,by-8,90,KIPAT[idx%len(KIPAT)]==1)
        # Kachelraster 100 = Anteil
        a=ease((t-S[2]-1.0)/3.2); n=int(round(41.7*a))
        gx,gy,cs=150,y0+200,62
        for k in range(100):
            r,c=divmod(k,10); x=gx+c*(cs+6)-0; y=gy+r*0
        # stattdessen Fortschrittsbalken + Zahl
        d.rounded_rectangle([60,y0+190,W-60,y0+560],26,fill=CARD,outline=GN,width=3)
        d.text((W//2,y0+260),"NEUE STEAM-SPIELE 2026 MIT KI-ANGABE",font=fit(d,"NEUE STEAM-SPIELE 2026 MIT KI-ANGABE","B",40,W-160),fill=GY,anchor="mm")
        d.text((W//2,y0+380),f"{41.7*a:.1f} %".replace(".",","),font=F("H",150),fill=PK,anchor="mm")
        d.rounded_rectangle([110,y0+470,W-110,y0+510],20,fill=(40,70,64))
        if a>0: d.rounded_rectangle([110,y0+470,110+max(40,int((W-220)*0.417*a)),y0+510],20,fill=PK)
        d.text((W//2,y0+535),"12.311 von 29.554 Releases (Stand 1.12.)*",font=F("B",30),fill=GY,anchor="mm")
        if t>S[2]+4.0: sign(im,"FAST JEDES 2.!",700,PY+PH-60,PK,7,pop((t-S[2]-4.0)/0.35))
    elif i==3:
        d.text((W//2,y0+40),"SPIELE MIT KI-ANGABE PRO JAHR",font=fit(d,"SPIELE MIT KI-ANGABE PRO JAHR","H",58,W-110),fill=WH,anchor="mm")
        vals=[("2024",2215,GY),("2025",4677,OR),("2026",12311,PK)]
        base=y0+560; mh=400
        for k,(yr,v,col) in enumerate(vals):
            a=ease((t-S[3]-0.2-k*0.6)/0.9); cx=230+k*310; hgt=mh*v/12311*a
            d.rounded_rectangle([cx-95,base-hgt,cx+95,base],14,fill=col)
            if a>0: d.text((cx,base-hgt-40),f"{int(v*a):,}".replace(",","."),font=F("H",54),fill=WH,anchor="mm")
            d.text((cx,base+40),yr,font=F("H",50),fill=GY,anchor="mm")
        d.line([(80,base),(W-80,base)],fill=GY,width=4)
        if t>S[3]+2.6: sign(im,"MEHR ALS ×5!",700,PY+PH-60,OR,-7,pop((t-S[3]-2.6)/0.35))
    elif i==4:
        d.text((W//2,y0+30),"NOVEMBER 2026:",font=F("H",56),fill=WH,anchor="mm")
        a=ease((t-S[4]-0.3)/2.0)
        d.text((260,y0+180),f"{int(83*a)} %",font=F("H",170),fill=OR,anchor="mm")
        d.text((260,y0+300),"der Neuerscheinungen",font=F("B",38),fill=WH,anchor="mm")
        d.text((260,y0+350),"nie über 10 Spieler",font=F("B",38),fill=OR,anchor="mm")
        d.text((260,y0+395),"gleichzeitig*",font=F("B",38),fill=WH,anchor="mm")
        # Geister-Monitore 10x10, 83 grau
        gx,gy,cs=520,y0+95,44
        lit=int(100*a)
        for k in range(100):
            r,c=divmod(k,10); x=gx+c*(cs+6); y=gy+r*(cs-4)
            on=k>=83
            col=(GN if on else (44,62,60)) if k<lit else (28,44,42)
            d.rounded_rectangle([x,y,x+cs,y+cs-12],5,fill=col)
        d.text((W//2,y0+540),"inkl. Demos & DLCs · Daten: Alinea Analytics",font=F("B",30),fill=GY,anchor="mm")
        if t>S[4]+2.6: sign(im,"GEISTERSTADT",700,PY+PH-60,OR,8,pop((t-S[4]-2.6)/0.35))
    else:
        d.text((W//2,y0+30),"SOLL VALVE KI-SPIELE",font=fit(d,"SOLL VALVE KI-SPIELE","H",76,W-110),fill=WH,anchor="mm")
        d.text((W//2,y0+130),"AUSSORTIEREN?",font=fit(d,"AUSSORTIEREN?","H",108,W-110),fill=PK,anchor="mm")
        pv=pop((t-S[5]-0.3)/0.45)
        if pv>0:
            for k,(txt,col) in enumerate([("JA",GN),("NEIN",RD)]):
                cx=320+k*440; lid=abs(math.sin(t*4+k*1.7))*14
                bin_(d,cx,y0+360,int(190*pv),col,lid*pv,txt)
        d.text((W//2,y0+505),"(und ja: auch dieses Video ist KI)",font=F("B",34),fill=GY,anchor="mm")
        if i==6:
            pf=pop((t-S[6])/0.4)
            if pf>0:
                d.rounded_rectangle([60,y0+540,W-60,y0+630],24,fill=WH)
                d.text((W//2,y0+585),"Folge dem Kanal für mehr Infos!",font=fit(d,"Folge dem Kanal für mehr Infos!","H",int(52*min(1,pf)),900),fill=DK,anchor="mm")
    foot="*Daten: SteamDB via GamesRadar/Pro-Gamer (1.12.2026), Kotaku (28.12.2026) · Alinea Analytics (Nov. 2026)"
    d.text((60,1640),foot,font=fit(d,foot,"B",26,W-120),fill=GY,anchor="lm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([40,170,262,222],26,fill=(0,0,0,150)); od.text((151,196),"KI-generiert",font=F("B",32),fill=(255,255,255,215),anchor="mm")
    im.paste(ov,(0,0),ov)
    return im
if PREV:
    ts=[0.0,2.0,5.0,8.0,11.5,15.5,21.0,23.5,26.0,29.5]
    sheet=Image.new("RGB",(5*270,2*480))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((270,480)),((k%5)*270,(k//5)*480))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
N=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
