# Vorlage "Autohaus / Showroom-Preisschild" (Asphalt-Schwarz/Racing-Gelb/Lack-Violett/Chrom-Silber/Ampel-Rot+Grün, Anton + Fira Sans)
# Showroom-Boden mit Fluchtlinien + Spots, AUTOHAUS-Kopf mit Blink-LED + Pill, Bildpanel mit Chromrahmen,
# Fahrzeug-Karten mit generischen Auto-Silhouetten (keine Logos), Preisschilder, Gleichungs-Karte, Abhol-Countdown,
# Tank-/Balkenanzeige, Versus-Karten, Kennzeichen-Stempel, JA/NEIN-Ampel.
# Aufruf: python3 autohaus.py <vo.mp3> <out_video_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FH="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FT="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Bold.ttf"
FX="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Black.ttf"
FMO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BG=(12,12,16); CARD=(26,26,34); YE=(255,212,0); VI=(150,92,255); CH=(200,205,215); RD=(255,59,70); GN=(40,220,120); WH=(255,255,255); GY=(135,138,150)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+1.0
S=[0,3.71,9.03,11.34,15.15,21.12,24.38,28.21]
CAR_T=[4.83,5.46,6.26]; PRICE_T=7.30; OLD_T=19.44; NEW_T=18.12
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
def prep(n,tint,boost,sat=0.7):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(1.15)
    g=im.convert("L").convert("RGB"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),g,g.convert("L")),boost)
    r=1200/im.width; return im.resize((int(im.width*r*1.3),int(im.height*r*1.3)),Image.LANCZOS)
IM={"car":prep("strasse.png",(255,200,40),0.18,0.9),"geld":prep("geldregen.png",(150,90,255),0.35,0.6),"regal":prep("spieleregal.png",(255,212,0),0.22,0.7)}
PX,PY,PW,PH=60,400,960,520
def which(i): return "car" if i<=3 or i>=6 else ("geld" if i==4 else "regal")
def panel(t,i):
    key=which(i); im=IM[key]; st={"car":0 if i<=3 else S[6],"geld":S[4],"regal":S[5]}[key]
    k=min(1,(t-st)/7)
    z={"car":(0.62-0.12*k) if i<=3 else 0.80,"geld":0.70+0.1*k,"regal":0.62+0.08*k}[key]
    cw=int(im.width*z); ch=int(cw*PH/PW)
    if ch>im.height: ch=im.height; cw=int(ch*PW/PH)
    ox={"car":0.02+0.10*k if i<=3 else 0.5,"geld":0.5,"regal":0.15+0.3*k}[key]; oy={"car":0.55,"geld":0.4,"regal":0.5}[key]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],26,fill=255)
def plate(im,txt,cx,cy,col,ang,s=1.0):
    # Kennzeichen-Stempel
    if s<=0.15: return
    f=F(FH,int(80*s)); tmp=Image.new("RGBA",(900,260),(0,0,0,0)); dd=ImageDraw.Draw(tmp)
    tw=dd.textlength(txt,font=f); x0=450-tw/2-60; x1=450+tw/2+34; h=58*s
    dd.rounded_rectangle([x0,130-h,x1,130+h],int(14*s),fill=(250,250,250,240),outline=(20,20,20,255),width=max(3,int(6*s)))
    dd.rectangle([x0+6,130-h+6,x0+44*s,130+h-6],fill=col+(255,))
    dd.text((450+13,130),txt,font=f,fill=(15,15,15,255),anchor="mm")
    tmp=tmp.rotate(ang,resample=Image.BICUBIC,expand=False); im.paste(tmp,(int(cx-450),int(cy-130)),tmp)
def car(d,cx,cy,w,col):
    # generische Sportwagen-Silhouette
    h=w*0.32; x0=cx-w/2; y0=cy-h/2
    body=[(x0,y0+h*0.75),(x0+w*0.02,y0+h*0.45),(x0+w*0.22,y0+h*0.38),(x0+w*0.38,y0+h*0.05),(x0+w*0.66,y0+h*0.05),(x0+w*0.82,y0+h*0.38),(x0+w*0.98,y0+h*0.48),(x0+w,y0+h*0.75)]
    d.polygon(body,fill=col)
    d.polygon([(x0+w*0.41,y0+h*0.14),(x0+w*0.51,y0+h*0.14),(x0+w*0.51,y0+h*0.38),(x0+w*0.28,y0+h*0.38)],fill=(60,70,90))
    d.polygon([(x0+w*0.54,y0+h*0.14),(x0+w*0.64,y0+h*0.14),(x0+w*0.76,y0+h*0.38),(x0+w*0.54,y0+h*0.38)],fill=(60,70,90))
    for wx in (0.22,0.78):
        r=h*0.24; d.ellipse([x0+w*wx-r,y0+h*0.75-r,x0+w*wx+r,y0+h*0.75+r],fill=(15,15,18)); r2=r*0.5
        d.ellipse([x0+w*wx-r2,y0+h*0.75-r2,x0+w*wx+r2,y0+h*0.75+r2],fill=CH)
    d.rectangle([x0+w*0.95,y0+h*0.5,x0+w,y0+h*0.58],fill=YE)
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # Showroom-Boden: Fluchtlinien + Spots
    vx=W/2
    for k in range(-8,9): d.line([(vx+k*40,1180),(vx+k*260,H)],fill=(24,24,32),width=2)
    for k in range(6):
        yy=1180+(k**1.7)*28+((t*60)%28)*(k/6); d.line([(0,yy),(W,yy)],fill=(22,22,30),width=2)
    for sx in (200,540,880):
        d.polygon([(sx-20,0),(sx+20,0),(sx+160,380),(sx-160,380)],fill=(18,18,24))
    # Kopf
    d.rounded_rectangle([40,250,W-40,350],22,fill=CARD,outline=(50,50,62),width=2)
    on=int(t*2.5)%2==0; d.ellipse([70,282,106,318],fill=RD if on else (90,20,25))
    d.text((126,300),"AUTOHAUS FORTNITE",font=F(FH,58),fill=WH,anchor="lm")
    pill="ITEM-SHOP · DEZ 2026"; pw=d.textlength(pill,font=F(FT,30))+40
    d.rounded_rectangle([W-60-pw,275,W-60,325],25,fill=YE); d.text((W-60-pw/2,300),pill,font=F(FT,30),fill=BG,anchor="mm")
    # Bild mit Chromrahmen
    p=panel(t,i); im.paste(p,(PX,PY),MASK)
    d.rounded_rectangle([PX-6,PY-6,PX+PW+6,PY+PH+6],30,outline=CH,width=4)
    d.rounded_rectangle([PX,PY,PX+PW,PY+PH],26,outline=YE if i<=3 else (VI if i in (4,5) else RD),width=4)
    # Preisschild am Bild
    tag={0:"23 €?!",1:"2.400 V",2:"= 22,99 €",3:"BALD WEG",4:"−400 V",5:"AUTO/SPIEL",6:"JA/NEIN?",7:"JA/NEIN?"}[i]
    tw=d.textlength(tag,font=F(FH,48))+50
    d.rounded_rectangle([PX+24,PY+24,PX+24+tw,PY+104],16,fill=YE); d.text((PX+24+tw/2,PY+64),tag,font=F(FH,48),fill=BG,anchor="mm")
    y0=960
    if i==0:
        sc=1+0.04*math.sin(t*6)
        d.text((W//2,y0+120),"23 €",font=F(FH,int(230*sc)),fill=YE,anchor="mm")
        d.text((W//2,y0+300),"FÜR EIN AUTO, DAS",font=F(FH,86),fill=WH,anchor="mm")
        d.text((W//2,y0+400),"NICHT MAL ECHT IST?!",font=fit(d,"NICHT MAL ECHT IST?!",FH,96,W-100),fill=RD,anchor="mm")
        plate(im,"WAHNSINN?!",760,PY+PH-70,RD,-9,1.0)
    elif i==1:
        names=[("FERRARI","FXX-K EVO",RD),("AUDI","R8",CH),("CADILLAC","ESCALADE-V",(40,40,48))]
        for k,(n1,n2,col) in enumerate(names):
            pv=pop((t-CAR_T[k]+0.15)/0.4)
            if pv<=0: continue
            cy=y0+20+k*190; d.rounded_rectangle([60,cy,W-60,cy+170],22,fill=CARD,outline=(60,60,74),width=2)
            sx=60+(1-ease((t-CAR_T[k]+0.15)/0.5))*-400
            car(d,sx+195,cy+90,int(260*min(1.05,pv)),col if col!=(40,40,48) else (70,72,84))
            d.text((405,cy+60),n1,font=F(FH,60),fill=WH,anchor="lm"); d.text((405,cy+122),n2,font=F(FT,38),fill=GY,anchor="lm")
            pp=pop((t-PRICE_T-k*0.12)/0.35)
            if pp>0:
                bx=W-90; s="2.400 V"; f=F(FH,int(56*pp)); tw2=d.textlength(s,font=f)
                d.rounded_rectangle([bx-tw2-40,cy+85-40*pp,bx,cy+85+40*pp],14,fill=YE); d.text((bx-tw2/2-20,cy+85),s,font=f,fill=BG,anchor="mm")
        d.text((W//2,y0+600),"je Bundle: Karosserie + Folien + Felgen*",font=F(FT,36),fill=GY,anchor="mm")
    elif i==2:
        pv=pop((t-S[2])/0.4)
        d.rounded_rectangle([60,y0+20,W-60,y0+560],28,fill=CARD,outline=YE,width=4)
        d.text((W//2,y0+120),"2.400 V-BUCKS",font=F(FH,int(120*max(0.5,pv))),fill=WH,anchor="mm")
        d.text((W//2,y0+250),"=",font=F(FH,110),fill=GY,anchor="mm")
        a=ease((t-S[2]-0.5)/1.0)
        d.text((W//2,y0+390),f"{22.99*a:.2f} €".replace(".",","),font=F(FH,150),fill=YE,anchor="mm")
        d.text((W//2,y0+505),"genau ein 22,99-€-Paket*",font=F(FT,40),fill=GY,anchor="mm")
        if t>S[2]+1.4: plate(im,"EXAKT!",780,PY+PH-70,YE,8,pop((t-S[2]-1.4)/0.35))
    elif i==3:
        d.text((W//2,y0+50),"ABHOLUNG NUR NOCH BIS …",font=F(FH,66),fill=WH,anchor="mm")
        days=[("01.01.","CADILLAC"),("03.01.","FERRARI"),("04.01.","AUDI R8")]
        for k,(dt,nm) in enumerate(days):
            pv=pop((t-S[3]-0.25-k*0.35)/0.4)
            if pv<=0: continue
            cx=200+k*340; w2=140*pv
            d.rounded_rectangle([cx-w2,y0+120,cx+w2,y0+400],20,fill=WH)
            d.rectangle([cx-w2,y0+120,cx+w2,y0+180],fill=RD)
            d.text((cx,y0+150),"JANUAR",font=F(FT,int(34*pv)),fill=WH,anchor="mm")
            d.text((cx,y0+270),dt[:2],font=F(FH,int(120*pv)),fill=BG,anchor="mm")
            d.text((cx,y0+365),nm,font=fit(d,nm,FX,int(34*pv),250),fill=BG,anchor="mm")
        rem=max(0,104*3600+59*60-(t-S[3]))
        hh=int(rem//3600); mm=int(rem%3600//60); ss=int(rem%60)
        d.text((W//2,y0+500),f"{hh:02d}:{mm:02d}:{ss:02d}",font=F(FMO,72),fill=YE,anchor="mm")
        d.text((W//2,y0+585),"bis der Cadillac weg ist (Stand 28.12.) · jeweils 23:59 UTC*",font=F(FT,32),fill=GY,anchor="mm")
        if t>S[3]+1.8: plate(im,"FOMO!",780,PY+PH-70,VI,-8,pop((t-S[3]-1.8)/0.35))
    elif i==4:
        d.text((W//2,y0+50),"FUN FACT: GLEICHES GELD, WENIGER BUCKS",font=fit(d,"FUN FACT: GLEICHES GELD, WENIGER BUCKS",FH,62,W-100),fill=WH,anchor="mm")
        d.rounded_rectangle([60,y0+110,W-60,y0+590],28,fill=CARD,outline=VI,width=4)
        bw=W-260
        for k,(lab,val,col,tt) in enumerate([("BIS MÄRZ 2026",2800,CH,OLD_T-1.3),("SEIT 19.03.2026",2400,YE,NEW_T)]):
            a=ease((t-tt)/0.9)
            yy=y0+170+k*190
            d.text((110,yy),lab,font=F(FT,38),fill=GY,anchor="lm"); d.text((W-110,yy),"für 22,99 €",font=F(FT,38),fill=GY,anchor="rm")
            d.rounded_rectangle([110,yy+40,110+bw+40,yy+120],18,fill=(44,44,56))
            if a>0:
                d.rounded_rectangle([110,yy+40,110+max(60,int((bw+40)*a*val/2800)),yy+120],18,fill=col)
                d.text((140,yy+80),f"{int(val*a):,} V-BUCKS".replace(",","."),font=F(FH,54),fill=BG,anchor="lm")
        if t>OLD_T+0.6:
            pv=pop((t-OLD_T-0.6)/0.4)
            d.text((W//2,y0+535),"−400 V-Bucks (≈ −14 %)",font=F(FH,int(64*max(0.4,pv))),fill=RD,anchor="mm")
        if t>OLD_T+1.2: plate(im,"WENIGER!",760,PY+PH-70,RD,9,pop((t-OLD_T-1.2)/0.35))
    elif i==5:
        a=pop((t-S[5])/0.4); b=pop((t-S[5]-1.2)/0.4)
        for k,(t1,t2,t3,col,pv) in enumerate([("1 AUTO-SKIN","ca. 23 €","fährt nur in Fortnite",YE,a),("1 GANZES SPIEL","ca. 20 €","z. B. Silksong*",VI,b)]):
            if pv<=0: continue
            cx=275+k*530; w2=210*pv
            d.rounded_rectangle([cx-w2,y0+40,cx+w2,y0+540],28,fill=CARD,outline=col,width=5)
            d.text((cx,y0+130),t1,font=fit(d,t1,FH,int(64*pv),390),fill=WH,anchor="mm")
            d.text((cx,y0+290),t2,font=F(FH,int(100*pv)),fill=col,anchor="mm")
            d.text((cx,y0+430),t3,font=fit(d,t3,FT,int(36*pv),380),fill=GY,anchor="mm")
        if t>S[5]+0.8: d.text((W//2,y0+290),"VS",font=F(FH,100),fill=RD,anchor="mm",stroke_width=6,stroke_fill=BG)
    else:
        d.text((W//2,y0+70),"23 € FÜR EIN",font=F(FH,100),fill=WH,anchor="mm")
        d.text((W//2,y0+195),"FAKE-AUTO?",font=F(FH,120),fill=YE,anchor="mm")
        pv=pop((t-S[6]-0.4)/0.4)
        if pv>0:
            for k,(txt,col) in enumerate([("JA",GN),("NEIN",RD)]):
                cx=300+k*480; w2,h2=190*pv,80*pv
                d.rounded_rectangle([cx-w2-14,y0+380-h2-14,cx+w2+14,y0+380+h2+14],36,fill=(30,30,36))
                d.rounded_rectangle([cx-w2,y0+380-h2,cx+w2,y0+380+h2],28,fill=col)
                d.text((cx,y0+380),txt,font=F(FH,int(90*pv)),fill=BG if k==0 else WH,anchor="mm")
        if i==7:
            pf=pop((t-S[7])/0.4)
            if pf>0:
                d.rounded_rectangle([60,y0+520,W-60,y0+630],28,fill=WH)
                d.text((W//2,y0+575),"Folge dem Kanal für mehr Infos!",font=fit(d,"Folge dem Kanal für mehr Infos!",FX,int(58*min(1,pf)),900),fill=BG,anchor="mm")
    foot="*Shop-Daten lt. GamingRoute (27.12.2026) · V-Bucks-Pakete seit 19.03.2026 lt. Epic via Gameswelt · Silksong-Preis ca."
    d.text((60,1625),foot,font=fit(d,foot,FT,28,W-120),fill=GY,anchor="lm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([40,170,260,222],26,fill=(0,0,0,150)); od.text((150,196),"KI-generiert",font=F(FT,32),fill=(255,255,255,215),anchor="mm")
    im.paste(ov,(0,0),ov)
    return im
if PREV:
    ts=[0.0,2.0,6.0,8.5,10.5,13.5,17.0,20.5,23.0,29.5]
    sheet=Image.new("RGB",(5*270,2*480))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((270,480)),((k%5)*270,(k//5)*480))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
N=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
