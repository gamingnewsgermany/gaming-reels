# Vorlage "Jahreszeugnis / Schulzeugnis" (Karo-Papier-Creme/Tinten-Navy/Rotstift/Textmarker-Gelb/Lehrer-Grün,
# Gelasio + Comic Relief + Archivo Black). Zeugnisbogen auf Schreibtisch, Foto mit Büroklammer, Fächer-Zeilen
# mit Rotstift-Noten, Strichliste, Tage-Balken, Durchstreichen, Jobs-Zähler mit Männchen-Raster, eingekreiste 6,
# runde Rotstift-Stempel, Ankreuzfelder mit Häkchen.
# Aufruf: python3 zeugnis.py <vo.mp3> <out_video_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FG="/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
FC="/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FS="/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf"
DESK=(58,74,98); PAP=(250,246,232); LINE=(196,214,232); INK=(28,40,92); RED=(212,36,40); YEL=(255,226,70); GRN=(36,140,78); GY=(120,124,140)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.9
S=[0,4.80,7.86,11.21,14.91,18.39,21.50,24.05,26.80]
def seg(t):
    i=0
    for k,s in enumerate(S):
        if t>=s: i=k
    return i
_F={}
def F(fn,s,wt=800):
    k=(fn,int(s),wt)
    if k not in _F:
        f=ImageFont.truetype(fn,int(s))
        try:
            vals=[]
            for a in f.get_variation_axes():
                vals.append(min(max(wt,a["minimum"]),a["maximum"]))
            f.set_variation_by_axes(vals)
        except Exception: pass
        _F[k]=f
    return _F[k]
def fit(d,t,fn,size,maxw,wt=800):
    while d.textlength(t,font=F(fn,size,wt))>maxw: size-=3
    return F(fn,size,wt)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost,sat=0.7,con=1.15):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)
    g=im.convert("L").convert("RGB"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),g,g.convert("L")),boost)
    r=900/im.width; return im.resize((int(im.width*r*1.3),int(im.height*r*1.3)),Image.LANCZOS)
IM={"a":prep("glitch.png",(230,60,70),0.25,0.8,1.2),"b":prep("spieleregal.png",(60,90,200),0.28,0.6),"c":prep("gaming_pc.png",(255,200,80),0.22,0.7)}
PX0,PY0,PW,PH=150,400,780,470
def which(i): return "a" if i<=2 else ("b" if i in (3,6,7,8) else "c")
def photo(t,i):
    key=which(i); im=IM[key]; st={"a":0,"b":S[3],"c":S[4]}[key]
    k=min(1,(t-st)/9)
    z={"a":0.58-0.10*k,"b":0.66-0.12*k,"c":0.62+0.08*k}[key]
    cw=int(im.width*z); ch=int(cw*PH/PW)
    if ch>im.height: ch=im.height; cw=int(ch*PW/PH)
    ox={"a":0.25+0.5*k,"b":0.7-0.4*k,"c":0.5}[key]; oy={"a":0.45,"b":0.4,"c":0.35+0.2*k}[key]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
BG=Image.new("RGB",(W,H),DESK); _d=ImageDraw.Draw(BG)
random.seed(3)
for _ in range(900):
    x=random.randint(0,W); y=random.randint(0,H); c=random.randint(-8,8)
    _d.line([(x,y),(x+random.randint(40,160),y)],fill=tuple(max(0,min(255,v+c)) for v in DESK),width=2)
_d.rectangle([48,236,W-28,1720],fill=(30,38,52))  # Schatten
_d.rectangle([36,224,W-40,1708],fill=PAP)
for y in range(224,1708,36): _d.line([(36,y),(W-40,y)],fill=LINE,width=1)
for x in range(36,W-40,36): _d.line([(x,224),(x,1708)],fill=LINE+(0,),width=1)
_d.line([(110,224),(110,1708)],fill=(236,150,150),width=3)
def rstamp(im,txt,cx,cy,col,ang,s=1.0):
    if s<=0.15: return
    f=F(FA,int(58*s)); tmp=Image.new("RGBA",(900,300),(0,0,0,0)); dd=ImageDraw.Draw(tmp)
    tw=dd.textlength(txt,font=f); rx=tw/2+44; ry=74*s
    dd.ellipse([450-rx,150-ry,450+rx,150+ry],outline=col+(235,),width=max(3,int(9*s)))
    if ry>30: dd.ellipse([450-rx+14,150-ry+12,450+rx-14,150+ry-12],outline=col+(150,),width=max(2,int(3*s)))
    dd.text((450,152),txt,font=f,fill=col+(240,),anchor="mm")
    for q in range(40):
        rr=random.Random(q*13+len(txt)); xx=rr.uniform(450-rx,450+rx); yy=rr.uniform(150-ry,150+ry)
        dd.ellipse([xx-3,yy-2,xx+3,yy+2],fill=(0,0,0,0))
    tmp=tmp.rotate(ang,resample=Image.BICUBIC); im.paste(tmp,(int(cx-450),int(cy-150)),tmp)
def marker(d,x0,y0,x1,y1,a):
    if a>0: d.rectangle([x0,y0,x0+(x1-x0)*a,y1],fill=YEL+(170,))
def grade(d,txt,cx,cy,a,col=RED):
    if a<=0: return
    s=pop(a); d.text((cx,cy),txt,font=F(FC,int(120*max(0.2,s))),fill=col,anchor="mm")
    if a>0.4:
        e=min(1,(a-0.4)/0.6); d.arc([cx-80,cy-80,cx+80,cy+80],-90,-90+360*e,fill=col,width=8)
def row(d,y,fach,txt,sub=None):
    d.text((140,y),fach,font=F(FS,36,800),fill=GY,anchor="lm")
    d.text((140,y+62),txt,font=fit(d,txt,FG,70,640,800),fill=INK,anchor="lm")
    if sub: d.text((140,y+132),sub,font=fit(d,sub,FS,42,720,700),fill=INK,anchor="lm")
def frame(t):
    i=seg(t); im=BG.copy(); d=ImageDraw.Draw(im,"RGBA")
    # Kopf
    pill="GAMING-BRANCHE"; pw=d.textlength(pill,font=F(FS,30,800))+40
    d.text((140,300),"JAHRESZEUGNIS 2026",font=fit(d,"JAHRESZEUGNIS 2026",FG,62,W-80-pw-170,800),fill=INK,anchor="lm")
    d.rounded_rectangle([W-80-pw,276,W-80,326],25,fill=INK); d.text((W-80-pw/2,301),pill,font=F(FS,30,800),fill=PAP,anchor="mm")
    d.line([(140,350),(W-80,350)],fill=INK,width=3)
    # Foto mit Büroklammer
    sh=0
    if i==0: sh=0
    p=photo(t,i)
    d.rectangle([PX0-14+6,PY0-14+8,PX0+PW+14+6,PY0+PH+14+8],fill=(0,0,0,60))
    d.rectangle([PX0-14,PY0-14,PX0+PW+14,PY0+PH+14],fill=(255,255,255))
    im.paste(p,(PX0,PY0))
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle([PX0+60,PY0-40,PX0+100,PY0+70],20,outline=(150,156,168),width=7)
    d.rounded_rectangle([PX0+70,PY0-26,PX0+92,PY0+50],11,outline=(190,196,206),width=5)
    y0=940
    if i==0:
        d.text((W//2,y0+70),"2026:",font=F(FA,120),fill=INK,anchor="mm")
        f=fit(d,"SCHLIMMSTES",FA,130,W-200); d.text((W//2,y0+210),"SCHLIMMSTES",font=f,fill=RED,anchor="mm")
        f=fit(d,"GAMING-JAHR EVER?!",FA,110,W-200); d.text((W//2,y0+350),"GAMING-JAHR EVER?!",font=f,fill=RED,anchor="mm")
        marker(d,170,y0+420,W-180,y0+470,1.0); d.text((W//2,y0+445),"Das große Zeugnis",font=F(FC,44),fill=INK,anchor="mm")
        rstamp(im,"?!",830,PY0+PH-40,RED,-12,1.5)
    elif i==1:
        d.text((W//2,y0+50),"KOTAKU-JAHRESRÜCKBLICK*",font=fit(d,"KOTAKU-JAHRESRÜCKBLICK*",FS,52,W-220,800),fill=GY,anchor="mm")
        n=min(17,int(ease((t-S[1])/2.2)*17.99))
        d.text((W//2,y0+200),f"{n}",font=F(FA,200),fill=RED,anchor="mm")
        d.text((W//2,y0+340),"GRÖSSTE ENTTÄUSCHUNGEN",font=fit(d,"GRÖSSTE ENTTÄUSCHUNGEN",FA,70,W-220),fill=INK,anchor="mm")
        for k in range(n):  # Strichliste
            g=k//5; j=k%5; x=200+g*190+j*30
            if j<4: d.line([(x,y0+420),(x-6,y0+500)],fill=INK,width=7)
            else: d.line([(x-130,y0+485),(x+10,y0+435)],fill=RED,width=7)
    elif i==2:
        row(d,y0+10,"FACH: LIVE-SERVICE","Highguard")
        a=ease((t-S[2])/2.0); n=int(45*a)
        d.rounded_rectangle([140,y0+150,820,y0+220],14,outline=INK,width=4)
        d.rounded_rectangle([146,y0+156,146+int(668*a),y0+214],10,fill=RED)
        d.text((480,y0+185),f"{n} TAGE ONLINE",font=F(FS,40,900),fill=PAP if a>0.5 else INK,anchor="mm")
        d.text((140,y0+290),"Start 26.01. · Server aus 12.03.",font=F(FC,46),fill=INK,anchor="lm")
        grade(d,"6",900,y0+110,(t-S[2]-0.8)/0.6)
        if t>S[2]+1.8: rstamp(im,"ABGESCHALTET",W//2,y0+440,RED,-6,pop((t-S[2]-1.8)/0.35))
    elif i==3:
        row(d,y0+10,"FACH: ROLLENSPIELE","EA schließt BioWare")
        txt="Nächstes Mass Effect"; f=F(FG,60,700)
        d.text((140,y0+190),txt,font=f,fill=INK,anchor="lm"); tw=d.textlength(txt,font=f)
        a=ease((t-S[3]-1.2)/0.8)
        if a>0: d.line([(130,y0+195),(130+(tw+20)*a,y0+185)],fill=RED,width=10)
        if t>S[3]+1.9: d.text((140,y0+280),"gestrichen!",font=F(FC,60),fill=RED,anchor="lm")
        grade(d,"6",900,y0+110,(t-S[3]-0.6)/0.6)
        if t>S[3]+2.4: rstamp(im,"GESCHLOSSEN",W//2,y0+440,RED,5,pop((t-S[3]-2.4)/0.35))
    elif i==4:
        row(d,y0+10,"FACH: PC-PORTS","Sony: Story-Spiele")
        d.text((140,y0+190),"bald nicht mehr auf PC",font=fit(d,"bald nicht mehr auf PC",FG,60,640,700),fill=INK,anchor="lm")
        marker(d,130,y0+250,640,y0+300,ease((t-S[4]-0.8)/0.7)); d.text((140,y0+276),"laut Bloomberg-Bericht*",font=F(FC,42),fill=INK,anchor="lm")
        grade(d,"5",900,y0+110,(t-S[4]-1.0)/0.6)
        if t>S[4]+2.0: rstamp(im,"LAUT BERICHT",W//2,y0+440,INK,-5,pop((t-S[4]-2.0)/0.35))
    elif i==5:
        d.text((W//2,y0+40),"JOBS WEG 2026 (SCHÄTZUNG)*",font=fit(d,"JOBS WEG 2026 (SCHÄTZUNG)*",FS,48,W-220,800),fill=GY,anchor="mm")
        a=ease((t-S[5])/2.2); v=int(15000*a/100)*100
        d.text((W//2,y0+170),("KNAPP " if a>=1 else "")+f"{v:,}".replace(",","."),font=fit(d,"KNAPP 15.000",FA,170,W-200),fill=RED,anchor="mm")
        cols=15; rows_=4; tot=int(cols*rows_*a)
        for k in range(cols*rows_):
            x=170+(k%cols)*52; y=y0+300+(k//cols)*62; c=RED if k<tot else LINE
            d.ellipse([x-10,y-24,x+10,y-4],fill=c); d.rounded_rectangle([x-15,y,x+15,y+28],8,fill=c)
        if t>S[5]+2.2: rstamp(im,"AUTSCH",850,PY0+PH-40,RED,9,pop((t-S[5]-2.2)/0.35))
    elif i==6:
        d.text((W//2,y0+50),"GESAMTNOTE",font=F(FG,64,800),fill=INK,anchor="mm")
        a=(t-S[6])/0.7; s=pop(a)
        d.text((W//2,y0+250),"6",font=F(FC,int(300*max(0.2,s))),fill=RED,anchor="mm")
        if a>0.3:
            e=min(1,(a-0.3)/0.7); d.arc([W//2-180,y0+80,W//2+180,y0+420],-90,-90+360*e,fill=RED,width=12)
        if t>S[6]+1.1: d.text((W//2,y0+500),"SETZEN!",font=F(FA,110),fill=INK,anchor="mm")
        if t>S[6]+0.6: d.text((140,y0+600),"Versetzung gefährdet (Meinung)",font=F(FC,40),fill=GY,anchor="lm")
    else:
        d.text((W//2,y0+50),"GRÖSSTER FLOP 2026?",font=fit(d,"GRÖSSTER FLOP 2026?",FA,96,W-200),fill=INK,anchor="mm")
        for k,txt in enumerate(["BIOWARE-AUS","HIGHGUARD"]):
            pv=ease((t-S[7]-0.3-0.4*k)/0.4)
            if pv<=0: continue
            yy=y0+180+k*150; xo=int((1-pv)*-300)
            d.rectangle([150+xo,yy,250+xo,yy+100],outline=INK,width=7)
            d.text((300+xo,yy+50),txt,font=F(FA,80),fill=RED if k==0 else INK,anchor="lm")
            ck=(t-S[7]-1.2-0.8*k)
            if ck>0:
                e=min(1,ck/0.35); px=[(165,yy+50),(195,yy+85),(255,yy-10)]
                if e<0.5: d.line([px[0],(px[0][0]+(px[1][0]-px[0][0])*e*2,px[0][1]+(px[1][1]-px[0][1])*e*2)],fill=RED,width=12)
                else:
                    d.line([px[0],px[1]],fill=RED,width=12); ee=(e-0.5)*2
                    d.line([px[1],(px[1][0]+(px[2][0]-px[1][0])*ee,px[1][1]+(px[2][1]-px[1][1])*ee)],fill=RED,width=12)
        if i==8:
            pf=pop((t-S[8])/0.4)
            if pf>0:
                d.rounded_rectangle([110,y0+480,W-130,y0+590],30,fill=INK)
                d.text((W//2-10,y0+535),"Folge dem Kanal für mehr Infos!",font=fit(d,"Folge dem Kanal für mehr Infos!",FS,int(58*min(1,pf)),W-300,900),fill=PAP,anchor="mm")
    for k,note in enumerate(["*Kotaku „17 Biggest Disappointments of 2026“ (28.12.) · Highguard lt. Gematsu · BioWare lt. GameNGuide (21.10.)","Sony-PC: Bloomberg/Jason Schreier lt. Notebookcheck · Jobs: Schätzung lt. Kotaku/gaminglayoffs.com"]):
        d.text((W//2-2,1600+k*40),note,font=fit(d,note,FS,28,W-160,600),fill=GY,anchor="mm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([40,164,260,216],26,fill=(0,0,0,150)); od.text((150,190),"KI-generiert",font=F(FS,32,700),fill=(255,255,255,215),anchor="mm")
    im.paste(ov,(0,0),ov)
    return im
if PREV:
    ts=[0.0,3.0,7.0,10.0,13.8,17.5,20.6,23.5,25.6,28.0]
    sheet=Image.new("RGB",(5*270,2*480))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((270,480)),((k%5)*270,(k//5)*480))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
N=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
