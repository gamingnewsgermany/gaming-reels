# Vorlage "Neon-Automat / Tokio-Nacht" (Nacht-Violett mit Regen/Neon-Pink/Lime/Cyan/Warmweiß):
# Leuchtreklame-Kopf mit flackerndem Neon + Wochen-Pill, Bildpanel mit Neonrahmen + Lauflicht,
# Getränkeautomat mit Fächern (Verkaufszahlen als LED-Zähler + Füllbalken), Münzen, Gesamt-Säulen,
# Neon-Schild-Stempel, JA/NEIN-Automatentasten.
# Aufruf: python3 neon_automat.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FH="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FL="/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Bold.ttf"
BG=(17,9,30); PK=(255,46,140); LI=(170,255,60); CY=(40,225,255); WW=(255,244,228); GY=(150,138,170); MA=(40,26,60); AM=(255,190,40)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[float(x) for x in os.environ.get("SEGS","0,5.83,8.07,15.18,23.48,26.88").split(",")]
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
def de(n): return f"{int(round(n)):,}".replace(",",".")
def prep(n,tint,boost):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.5)).enhance(1.2)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(12,6,26)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("skyline.png",(255,60,150),0.45),prep("arcade.png",(60,210,255),0.42),prep("controller.png",(170,255,80),0.36)]
PX,PY,PW,PH=60,390,960,500
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],30,fill=255)
random.seed(11)
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
for y in range(H):
    c=int(10*y/H); _d.line([(0,y),(W,y)],fill=(17+c,9+c//2,30+c))
for k in range(9):  # unscharfe Neon-Lichter im Hintergrund
    x=random.randint(0,W); y=random.randint(900,H); r=random.randint(60,160); col=random.choice([PK,CY,LI,AM])
    _d.ellipse([x-r,y-r,x+r,y+r],fill=tuple(int(c*0.22+17*0.78) for c in col))
BGIM=BGIM.filter(ImageFilter.GaussianBlur(40))
RAIN=[(random.randint(0,W),random.randint(0,H),random.randint(30,90),random.uniform(900,1500)) for _ in range(70)]
def rain(d,t):
    for x,y,l,v in RAIN:
        yy=(y+v*t)%(H+100)-100; xx=x-0.12*(yy-y)%W
        d.line([(xx,yy),(xx-l*0.12,yy+l)],fill=(70,60,110),width=2)
def glow_text(im,xy,txt,font,col,anchor="mm",blur=14,a=1.0):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(L); ld.text(xy,txt,font=font,fill=col+(int(255*a),),anchor=anchor)
    G=L.filter(ImageFilter.GaussianBlur(blur)); im.paste(G,(0,0),G); im.paste(G,(0,0),G); im.paste(L,(0,0),L)
def flick(t,seed):  # Neon-Flackern
    v=math.sin(t*37+seed)*math.sin(t*11.3+seed*2)
    return 0.35 if v>0.93 else 1.0
def neon_sign(im,text,cx,cy,a,col=PK,ang=-8,size=64,sub=None):
    if a<=0: return
    f=F(FH,size); tmp=ImageDraw.Draw(Image.new("RGB",(1,1)))
    tw=int(tmp.textlength(text,font=f)); bw=tw+90; bh=size+70+(46 if sub else 0)
    D=Image.new("RGBA",(bw+80,bh+80),(0,0,0,0)); d=ImageDraw.Draw(D)
    d.rounded_rectangle([40,40,40+bw,40+bh],26,fill=(20,10,34,235),outline=col+(255,),width=8)
    g=D.filter(ImageFilter.GaussianBlur(12)); D=Image.alpha_composite(g,D); d=ImageDraw.Draw(D)
    d.text((40+bw//2,40+35+size//2),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text((40+bw//2,40+bh-40),sub,font=F(FB,32),fill=WW+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); D=D.resize((max(1,int(D.width*sc)),max(1,int(D.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=D.split()[3].point(lambda v:int(v*min(1,a*3))); D.putalpha(al)
    im.paste(D,(int(cx-D.width/2),int(cy-D.height/2)),D)
def coin(d,cx,cy,r):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=AM,outline=(150,100,10),width=4); d.ellipse([cx-r*0.6,cy-r*0.6,cx+r*0.6,cy+r*0.6],outline=(200,140,20),width=3)
    d.text((cx,cy),"¥",font=F(FB,int(r*1.0)),fill=(150,100,10),anchor="mm")
def panel(t,i):
    k=0 if i<2 else (1 if i<4 else 2); im=IM[k]; t0=[0,S[2],S[4]][k]; p=min(1,(t-t0)/8)
    z=[1.0-0.15*p,0.82+0.15*p,1.0-0.12*p][k]
    cw=int(im.width*z*0.92); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.3+0.35*p,0.65-0.35*p,0.5][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.5,0.4,0.5][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def head(im,d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    glow_text(im,(60,312),"KONSOLEN-AUTOMAT",fit(d,"KONSOLEN-AUTOMAT",FH,62,600),PK,anchor="lm",a=flick(t,1))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([700,282,1020,342],30,outline=CY,width=4); d.text((860,312),"JAPAN · KW 51",font=F(FB,32),fill=CY,anchor="mm")
    return d
def frame_panel(im,d,t,i):
    pim=panel(t,i); im.paste(pim,(PX,PY),MASK)
    col=[PK,CY,LI][0 if i<2 else (1 if i<4 else 2)]
    G=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(G); gd.rounded_rectangle([PX,PY,PX+PW,PY+PH],30,outline=col+(255,),width=8)
    gb=G.filter(ImageFilter.GaussianBlur(10)); im.paste(gb,(0,0),gb); im.paste(G,(0,0),G)
    d=ImageDraw.Draw(im)
    for k in range(16):  # Lauflicht unten
        on=(int(t*8)+k)%4==0; x=PX+40+k*(PW-80)/15
        d.ellipse([x-8,PY+PH-26,x+8,PY+PH-10],fill=AM if on else (90,70,40))
    return d
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); rain(d,t); d=head(im,d,t); d=frame_panel(im,d,t,i)
    if i==0:
        glow_text(im,(W//2,1120),"675",F(FH,300),PK,blur=22)
        d=ImageDraw.Draw(im)
        d.text((W//2,1330),"XBOXEN IN EINER WOCHE",font=fit(d,"XBOXEN IN EINER WOCHE",FB,74,960),fill=WW,anchor="mm")
        d.text((W//2,1420),"verkauft – in ganz Japan",font=F(FM,48),fill=GY,anchor="mm")
        neon_sign(im,"NUR?!",830,PY+120,(t-1.3)/0.35,col=LI,ang=9,size=70)
        return im
    if i==1:
        d.text((W//2,1050),"IST XBOX IN JAPAN",font=fit(d,"IST XBOX IN JAPAN",FH,92,960),fill=WW,anchor="mm")
        glow_text(im,(W//2,1210),"TOT?",F(FH,190),PK,blur=20,a=flick(t,4))
        neon_sign(im,"GAME OVER?",W//2,1430,(t-S[1]-0.9)/0.35,col=CY,ang=-6,size=70)
        return im
    if i==2:
        tt=t-S[2]
        d.rounded_rectangle([60,960,1020,1600],34,fill=(32,20,52),outline=CY,width=6)
        d.text((100,1010),"VERKAUFT · 14.–20.12.",font=F(FH,46),fill=CY,anchor="lm")
        rows=[("SWITCH 2",87138,LI,0.6),("PS5-FAMILIE",35230,CY,1.2),("XBOX SERIES",675,PK,2.2)]
        for k,(name,val,col,dl) in enumerate(rows):
            y=1080+k*165; p=ease((tt-dl)/2.4)
            d.rounded_rectangle([90,y,990,y+140],20,fill=(14,8,26),outline=(70,56,96),width=3)
            d.text((120,y+38),name,font=F(FB,40),fill=WW,anchor="lm")
            d.text((960,y+40),de(val*p),font=F(FL,62),fill=col,anchor="rm")
            d.rounded_rectangle([120,y+82,960,y+118],12,fill=(40,30,60))
            bw=int(840*val/87138*p)
            if p>0: d.rounded_rectangle([120,y+82,120+max(14,bw),y+118],12,fill=col)
        if tt>0.6 and tt<3.2:
            cy=1100+((tt-0.6)*700)%400; coin(d,1000,cy,26)
        neon_sign(im,"RUND 130×",780,PY+130,(tt-5.6)/0.35,col=LI,ang=8,size=76,sub="mehr Switch 2")
        d=ImageDraw.Draw(im)
        d.text((W//2,1640),"Quelle: Famitsu via Gematsu (24.12.2026)",font=F(FM,30),fill=GY,anchor="mm")
        return im
    if i==3:
        tt=t-S[3]; base=1540; hmax=420
        d.text((60,990),"GESAMT IN JAPAN",font=F(FH,66),fill=WW,anchor="lm")
        cols=[("SWITCH 2",6935745,LI,"seit Juni 2025"),("XBOX SERIES",713198,PK,"seit Nov. 2020")]
        for k,(name,val,col,sub) in enumerate(cols):
            cx=300+k*480; p=ease((tt-0.8-k*3.8)/2.4)
            h=int(hmax*val/6935745*p)
            if p>0:
                d.rectangle([cx-140,base-h,cx+140,base],fill=col)
                for yy in range(base-h+20,base,46): d.line([(cx-140,yy),(cx+140,yy)],fill=BG,width=3)
            d.text((cx,base-max(h,0)-55),de(val*p),font=fit(d,"6.935.745",FL,70,400),fill=col,anchor="mm")
            d.text((cx,base+42),name,font=F(FB,44),fill=WW,anchor="mm")
            d.text((cx,base+92),sub,font=F(FM,34),fill=GY,anchor="mm")
        d.line([(80,base),(1000,base)],fill=WW,width=5)
        neon_sign(im,"FAST 10×",800,PY+130,(tt-6.2)/0.35,col=PK,ang=-8,size=80)
        d=ImageDraw.Draw(im)
        d.text((W//2,1700),"Famitsu-Gesamtzahlen, Xbox = Series X + X Digital + S",font=F(FM,28),fill=GY,anchor="mm")
        return im
    if i==4:
        tt=t-S[4]
        d.text((W//2,1030),"SOLLTE MICROSOFT",font=fit(d,"SOLLTE MICROSOFT",FH,96,960),fill=WW,anchor="mm")
        glow_text(im,(W//2,1170),"JAPAN AUFGEBEN?",fit(d,"JAPAN AUFGEBEN?",FH,110,980),PK,blur=16)
        d=ImageDraw.Draw(im)
        for k,(txt,col) in enumerate([("JA",LI),("NEIN",CY)]):
            a=pop((tt-1.6-0.3*k)/0.35)
            if a<=0: continue
            cx=300+k*480; w=int(190*a); hgt=int(120*a); on=(int(t*4)+k)%2==0
            G=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(G)
            gd.rounded_rectangle([cx-w,1390-hgt//2-20,cx+w,1390+hgt//2+20],30,fill=(20,10,34,255),outline=col+(255,),width=8)
            gb=G.filter(ImageFilter.GaussianBlur(14 if on else 6)); im.paste(gb,(0,0),gb); im.paste(G,(0,0),G)
            d=ImageDraw.Draw(im); d.text((cx,1390),txt,font=F(FH,int(96*a)+1),fill=col,anchor="mm")
        return im
    glow_text(im,(W//2,1090),"FOLGE DEM KANAL",fit(d,"FOLGE DEM KANAL",FH,104,980),WW,blur=10)
    glow_text(im,(W//2,1230),"FÜR MEHR INFOS!",fit(d,"FÜR MEHR INFOS!",FH,104,980),PK,blur=16)
    d=ImageDraw.Draw(im)
    d.text((W//2,1360),"Schreib JA oder NEIN in die Kommentare",font=F(FM,42),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,1.8,6.8,9.5,13.5,16.5,22.0,24.5,26.0,28.5]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
