# Vorlage "Preisalarm / Preisvergleichs-Tracker" (Graphit/Warn-Orange/Cyan/Preis-Rot, Archivo Black + Fira Sans)
# Kopf mit Glocke + Pill, Bildpanel mit Preisschild-Ecke, Preisverlauf-Kurve, Produkt-Karten mit durchgestrichener UVP,
# Konsolen-Raster, Ursachen-Karte, Stempel, JA/NEIN-Buttons.
# Aufruf: python3 preisalarm.py <vo.mp3> <out_video_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FH="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FT="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Bold.ttf"
FX="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Black.ttf"
FMO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BG=(17,17,24); CARD=(30,30,42); OR=(255,122,26); CY=(34,211,238); RD=(255,64,84); WH=(255,255,255); GY=(140,140,160); GN=(46,220,130)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+1.0
S=[0,2.73,7.52,13.53,18.11,20.26,24.45,28.55]
def seg(t):
    i=0
    for k,s in enumerate(S):
        if t>=s: i=k
    return i
_F={}
def F(fn,s):
    k=(fn,int(s))
    if k not in _F: _F[k]=ImageFont.truetype(fn,int(s))
    return _F[k]
def fit(d,t,fn,size,maxw):
    while d.textlength(t,font=F(fn,size))>maxw: size-=3
    return F(fn,size)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost,sat=0.6):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(1.2)
    g=im.convert("L").convert("RGB"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),g,g.convert("L")),boost)
    r=1200/im.width; return im.resize((int(im.width*r*1.3),int(im.height*r*1.3)),Image.LANCZOS)
IM={"pc":prep("gaming_pc.png",(255,120,30),0.30,0.7),"rz":prep("rechenzentrum.png",(30,200,240),0.38,0.5),"couch":prep("couch_gamer.png",(255,90,60),0.22,0.6)}
PX,PY,PW,PH=60,400,960,520
def which(i): return "pc" if i<=3 else ("couch" if i==4 or i>=6 else "rz")
def panel(t,i):
    key=which(i); im=IM[key]; st={"pc":0,"couch":S[4] if i==4 else S[6],"rz":S[5]}[key]
    k=min(1,(t-st)/8)
    z={"pc":0.78-0.10*k,"couch":0.70+0.10*k,"rz":0.66+0.12*k}[key]
    cw=int(im.width*z); ch=int(cw*PH/PW)
    if ch>im.height: ch=im.height; cw=int(ch*PW/PH)
    ox={"pc":0.70-0.4*k,"couch":0.35,"rz":0.2+0.5*k}[key]; oy={"pc":0.55,"couch":0.45,"rz":0.4}[key]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],30,fill=255)
def stamp(im,txt,cx,cy,col,ang,s=1.0):
    if s<=0: return
    f=F(FH,int(74*s)); tmp=Image.new("RGBA",(900,260),(0,0,0,0)); dd=ImageDraw.Draw(tmp)
    tw=dd.textlength(txt,font=f); x0=450-tw/2-34; x1=450+tw/2+34
    dd.rectangle([x0,130-62*s,x1,130+62*s],outline=col+(235,),width=max(3,int(9*s)))
    dd.rectangle([x0+14,130-48*s,x1-14,130+48*s],outline=col+(160,),width=max(2,int(3*s)))
    dd.text((450,130),txt,font=f,fill=col+(240,),anchor="mm")
    tmp=tmp.rotate(ang,resample=Image.BICUBIC,expand=False); im.paste(tmp,(int(cx-450),int(cy-130)),tmp)
def bell(d,x,y,on):
    c=OR if on else (110,60,20)
    d.pieslice([x-26,y-30,x+26,y+22],180,360,fill=c); d.rectangle([x-26,y-4,x+26,y+16],fill=c)
    d.rectangle([x-34,y+14,x+34,y+22],fill=c); d.ellipse([x-8,y+22,x+8,y+36],fill=c)
CURVE=[0.0,0.04,0.09,0.12,0.18,0.24,0.31,0.38,0.47,0.58,0.75,1.0]
MON=["J","F","M","A","M","J","J","A","S","O","N","D"]
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(22,22,31),width=1)
    # Kopf
    d.rounded_rectangle([40,250,W-40,350],24,fill=CARD)
    bell(d,100,292,int(t*2.5)%2==0)
    d.text((150,300),"PREISALARM",font=F(FH,56),fill=WH,anchor="lm")
    pill="GPU-MARKT · DEZ 2026"; pw=d.textlength(pill,font=F(FT,30))+40
    d.rounded_rectangle([W-60-pw,275,W-60,325],25,fill=OR); d.text((W-60-pw/2,300),pill,font=F(FT,30),fill=BG,anchor="mm")
    # Bild
    p=panel(t,i); im.paste(p,(PX,PY),MASK)
    d.rounded_rectangle([PX,PY,PX+PW,PY+PH],30,outline=OR if i<=3 else (CY if i==5 else RD),width=5)
    # Preisschild-Ecke
    d.polygon([(PX+PW-230,PY+20),(PX+PW-20,PY+20),(PX+PW-20,PY+100),(PX+PW-230,PY+100),(PX+PW-260,PY+60)],fill=RD)
    d.ellipse([PX+PW-238,PY+52,PX+PW-222,PY+68],fill=BG)
    tagtxt={0:"LUXUS?!",1:"+50 %",2:"+52 %",3:"+242 %",4:"10× PS5",5:"RAM-KRISE",6:"JA/NEIN?",7:"JA/NEIN?"}[i]
    d.text((PX+PW-115,PY+60),tagtxt,font=fit(d,tagtxt,FX,46,190),fill=WH,anchor="mm")
    y0=960
    if i==0:
        d.text((W//2,y0+80),"PC-GAMING =",font=F(FH,96),fill=WH,anchor="mm")
        d.text((W//2,y0+215),"LUXUS-HOBBY?!",font=fit(d,"LUXUS-HOBBY?!",FH,140,W-100),fill=OR,anchor="mm")
        d.rounded_rectangle([110,y0+320,W-110,y0+420],22,fill=CARD)
        d.text((W//2,y0+370),"Grafikkarten-Preise im Dezember",font=F(FT,46),fill=CY,anchor="mm")
        stamp(im,"LUXUS?!",820,PY+PH-60,RD,-12,1.0)
    elif i==1:
        a=ease((t-S[1])/2.6)
        d.text((70,y0+30),"PREISVERLAUF 2026 · ALLE GPUs*",font=F(FT,40),fill=GY,anchor="lm")
        cx0,cy0,cw,chh=90,y0+90,900,250
        d.rounded_rectangle([60,cy0-20,W-60,cy0+chh+80],24,fill=CARD)
        for k in range(4): d.line([(cx0,cy0+k*chh/3),(cx0+cw,cy0+k*chh/3)],fill=(50,50,66),width=2)
        n=len(CURVE); pts=[(cx0+k*cw/(n-1),cy0+chh-CURVE[k]*chh) for k in range(n)]
        m=max(2,int(1+a*(n-1))+1); pp=pts[:m]
        d.line(pp,fill=OR,width=10,joint="curve")
        x,y=pp[-1]; r=13+4*math.sin(t*7); d.ellipse([x-r,y-r,x+r,y+r],fill=OR)
        for k,mn in enumerate(MON): d.text((cx0+k*cw/(n-1),cy0+chh+40),mn,font=F(FMO,28),fill=GY,anchor="mm")
        d.text((W//2,y0+505),f"+{int(round(50*a))} %",font=F(FH,150),fill=OR,anchor="mm")
        if t>S[1]+2.6: stamp(im,"SEIT JANUAR",820,PY+PH-70,CY,8,pop((t-S[1]-2.6)/0.4))
    elif i in (2,3):
        if i==2: name,uvp,now,pct,col="RTX 5060","299 $",460,52,OR
        else: name,uvp,now,pct,col="RTX 5090","1.999 $",6800,242,RD
        a=ease((t-S[i])/1.8); pv=pop((t-S[i])/0.45)
        d.rounded_rectangle([60,y0+10,W-60,y0+560],30,fill=CARD,outline=col,width=4)
        d.text((110,y0+80),name,font=F(FH,int(90*max(0.6,min(1.1,pv)))),fill=WH,anchor="lm")
        d.text((W-110,y0+80),"Straßenpreis*",font=F(FT,36),fill=GY,anchor="rm")
        d.text((110,y0+200),"UVP",font=F(FT,46),fill=GY,anchor="lm")
        ux=260; d.text((ux,y0+200),uvp,font=F(FMO,64),fill=GY,anchor="lm")
        uw=d.textlength(uvp,font=F(FMO,64)); sa=ease((t-S[i]-0.6)/0.5)
        if sa>0: d.line([(ux-10,y0+205),(ux-10+(uw+20)*sa,y0+195)],fill=RD,width=8)
        d.text((110,y0+330),"JETZT",font=F(FT,46),fill=WH,anchor="lm")
        val=int(now*a); s=f"~{val:,} $".replace(",",".")
        d.text((W-110,y0+330),s,font=fit(d,"~6.800 $",FH,120,620),fill=col,anchor="rm")
        bw=W-220; d.rounded_rectangle([110,y0+440,110+bw,y0+500],18,fill=(45,45,60))
        d.rounded_rectangle([110,y0+440,110+max(40,int(bw*a*min(1,pct/250))),y0+500],18,fill=col)
        d.text((W//2,y0+470),f"+{int(pct*a)} % ÜBER UVP",font=F(FX,40),fill=WH,anchor="mm")
        if i==3 and t>S[3]+2.4: stamp(im,"AUTSCH!",300,PY+PH-80,RD,-10,pop((t-S[3]-2.4)/0.4))
        if i==2 and t>S[2]+3.0: stamp(im,"EINSTIEG?!",300,PY+PH-80,OR,9,pop((t-S[2]-3.0)/0.4))
    elif i==4:
        d.text((W//2,y0+50),"1× RTX 5090 (STRASSENPREIS) =",font=fit(d,"1× RTX 5090 (STRASSENPREIS) =",FT,48,W-120),fill=GY,anchor="mm")
        for k in range(10):
            pv=pop((t-S[4]-k*0.12)/0.3)
            if pv<=0: continue
            c=k%5; r=k//5; cx=150+c*195; cy=y0+190+r*210; w=75*pv; h=85*pv
            d.rounded_rectangle([cx-w,cy-h,cx+w,cy+h],18,fill=CARD,outline=CY,width=4)
            d.text((cx,cy-15),"PS5",font=F(FH,int(44*pv)),fill=WH,anchor="mm")
            d.text((cx,cy+38),"~650 $",font=F(FMO,int(28*pv)),fill=CY,anchor="mm")
        if t>S[4]+1.3: d.text((W//2,y0+540),"ZEHN KONSOLEN!",font=F(FH,96),fill=CY,anchor="mm")
    elif i==5:
        d.rounded_rectangle([60,y0+10,W-60,y0+560],30,fill=CARD,outline=CY,width=4)
        d.text((W//2,y0+80),"SCHULD: SPEICHER",font=F(FH,80),fill=WH,anchor="mm")
        a=ease((t-S[5])/1.8)
        d.text((W//2,y0+230),f"{1+5*a:.0f}×",font=F(FH,170),fill=CY,anchor="mm")
        d.text((W//2,y0+360),"DRAM-Vertragspreise seit Ende 2025*",font=fit(d,"DRAM-Vertragspreise seit Ende 2025*",FT,44,W-160),fill=WH,anchor="mm")
        pv=pop((t-S[5]-1.8)/0.4)
        if pv>0:
            txt="KI-RECHENZENTREN KAUFEN ALLES"; f=fit(d,txt,FX,int(46*pv),W-180)
            d.rounded_rectangle([100,y0+430,W-100,y0+520],20,fill=RD); d.text((W//2,y0+475),txt,font=f,fill=WH,anchor="mm")
    else:
        d.text((W//2,y0+70),"LOHNT SICH EIN",font=F(FH,90),fill=WH,anchor="mm")
        d.text((W//2,y0+190),"GAMING-PC NOCH?",font=fit(d,"GAMING-PC NOCH?",FH,110,W-100),fill=OR,anchor="mm")
        pv=pop((t-S[6]-0.4)/0.4)
        if pv>0:
            for k,(txt,col) in enumerate([("JA",GN),("NEIN",RD)]):
                cx=300+k*480; w2,h2=190*pv,80*pv
                d.rounded_rectangle([cx-w2,y0+330-h2,cx+w2,y0+330+h2],28,fill=col)
                d.text((cx,y0+330),txt,font=F(FH,int(84*pv)),fill=BG if k==0 else WH,anchor="mm")
        if i==7:
            pf=pop((t-S[7])/0.4)
            if pf>0:
                d.rounded_rectangle([60,y0+460,W-60,y0+570],28,fill=WH)
                d.text((W//2,y0+515),"Folge dem Kanal für mehr Infos!",font=fit(d,"Folge dem Kanal für mehr Infos!",FX,int(58*min(1,pf)),900),fill=BG,anchor="mm")
    d.text((60,1610),"*gerundete Straßenpreise lt. NoobFeed (24.12.2026) · DRAM: TrendForce via Notebookcheck",font=fit(d,"*gerundete Straßenpreise lt. NoobFeed (24.12.2026) · DRAM: TrendForce via Notebookcheck",FT,28,W-120),fill=GY,anchor="lm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([40,170,260,222],26,fill=(0,0,0,150)); od.text((150,196),"KI-generiert",font=F(FT,32),fill=(255,255,255,215),anchor="mm")
    im.paste(ov,(0,0),ov)
    return im
if PREV:
    ts=[0.0,2.0,5.0,10.5,16.5,19.5,23.0,26.5,29.5,31.0]
    sheet=Image.new("RGB",(5*270,2*480))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((270,480)),((k%5)*270,(k//5)*480))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
N=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
