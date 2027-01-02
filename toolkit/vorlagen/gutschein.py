# Vorlage "Gutschein / Kleingedrucktes" (Reel 80): Gratis-Gutschein mit Haken
# Aufruf: python3 gutschein.py [preview]  (liest align.json mit "start" (7 Abschnitte) + "total", BILDER-Ordner via env BILDER)
import json, os, sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
HEAD="/usr/share/fonts/truetype/anton/Anton-Regular.ttf"
if not os.path.exists(HEAD):
    import glob; HEAD=glob.glob("/usr/share/fonts/**/Anton-Regular.ttf",recursive=True)[0]
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
MONO="/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
BIL=os.environ.get("BILDER","../bilder/")
TEAL=(10,58,62); CREAM=(250,241,222); CORAL=(255,104,78); GOLD=(244,192,62); MINT=(80,220,180); WHITE=(255,255,255); INK=(28,34,40); RED=(225,55,60)
AL=json.load(open("align.json")); TOTAL=AL["total"]; starts=AL["start"]; ends=starts[1:]+[TOTAL]
IMG=["neon_geld.png","neon_geld.png","gaming_pc.png","couch_gamer.png","gaming_pc.png","couch_gamer.png","neon_geld.png"]
TINT=[(1.0,0.75,0.6),(0.7,1.0,0.95),(0.75,0.95,1.0),(1.0,0.85,0.75),(0.8,1.0,0.9),(0.75,0.95,1.0),(0.7,1.0,0.95)]
_C={}
def bg(n,tint,blur=0,dark=0.6):
    k=(n,tint,blur,dark)
    if k not in _C:
        im=Image.open(BIL+n).convert("RGB"); r=max(W*1.25/im.width,H*1.08/im.height); im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
        if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
        a=np.asarray(ImageEnhance.Color(im).enhance(0.7)).astype(np.float32)*dark*np.array(tint,np.float32)
        a=a*0.82+np.array(TEAL,np.float32)*0.18
        _C[k]=a
    return _C[k]
def rgba(im): return np.asarray(im).astype(np.float32)
def txt(text,font,size,col,stroke=6,maxw=W-100,sc=(0,0,0)):
    f=ImageFont.truetype(font,size)
    while f.getlength(text)>maxw: size-=3; f=ImageFont.truetype(font,size)
    im=Image.new("RGBA",(W,int(size*1.6)),(0,0,0,0)); ImageDraw.Draw(im).text((W//2,im.height//2),text,font=f,fill=col,anchor="mm",stroke_width=stroke,stroke_fill=sc)
    return rgba(im)
def voucher(l1,l2,l3,w=860,h=470,col=CORAL):
    im=Image.new("RGBA",(w+20,h+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([14,14,w+14,h+14],30,fill=(0,0,0,110))
    d.rounded_rectangle([0,0,w,h],30,fill=CREAM+(255,))
    d.rounded_rectangle([0,0,w,110],30,fill=col+(255,)); d.rectangle([0,70,w,110],fill=col+(255,))
    for cx in (0,w): d.ellipse([cx-34,h//2-34,cx+34,h//2+34],fill=(0,0,0,0))
    for x in range(60,w-50,36): d.line([(x,h-120),(x+18,h-120)],fill=(170,160,140,255),width=4)
    d.text((w//2,56),l1,font=ImageFont.truetype(HEAD,72),fill=CREAM,anchor="mm")
    f=ImageFont.truetype(HEAD,190)
    d.text((w//2,232),l2,font=f,fill=INK,anchor="mm")
    d.text((w//2,h-60),l3,font=ImageFont.truetype(MONO,40),fill=(90,80,70),anchor="mm")
    # Lochstanzung
    im2=Image.new("RGBA",im.size,(0,0,0,0)); im2.paste(im,(0,0))
    return rgba(im2)
def stamp(text,col=RED,size=120,rot=-12):
    f=ImageFont.truetype(HEAD,size); w=int(f.getlength(text))+90
    im=Image.new("RGBA",(w,int(size*1.6)),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([6,6,w-6,im.height-6],18,outline=col+(255,),width=12); d.rounded_rectangle([22,22,w-22,im.height-22],10,outline=col+(200,),width=4)
    d.text((w//2,im.height//2),text,font=f,fill=col+(255,),anchor="mm")
    return rgba(im.rotate(rot,expand=True,resample=Image.BICUBIC))
def panel(w,h,fill=(8,30,34,225),outline=MINT):
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,w-1,h-1],28,fill=fill,outline=outline+(255,),width=5); return im
def queue_panel(p,tl):
    im=panel(880,520); d=ImageDraw.Draw(im)
    d.text((440,70),"MATCHMAKING",font=ImageFont.truetype(HEAD,80),fill=MINT,anchor="mm")
    d.text((440,165),"MODUS: SOLO (NUR BOTS)",font=ImageFont.truetype(MONO,40),fill=CREAM,anchor="mm")
    # Spinner
    cx,cy=440,285
    for k in range(12):
        a=k/12*2*math.pi; al=int(255*(((k-tl*12)%12)/12))
        d.ellipse([cx+70*math.cos(a)-11,cy+70*math.sin(a)-11,cx+70*math.cos(a)+11,cy+70*math.sin(a)+11],fill=GOLD+(al,))
    d.rounded_rectangle([80,390,800,430],20,fill=(40,70,74,255)); d.rounded_rectangle([80,390,80+int(720*min(1,p)),430],20,fill=CORAL+(255,))
    m=int(tl*17)%60; d.text((440,480),f"WARTEZEIT 00:{min(59,int(tl*7)):02d}:{m:02d} ...",font=ImageFont.truetype(MONO,38),fill=CREAM,anchor="mm")
    return rgba(im)
def rating_panel(p):
    im=panel(880,430,outline=GOLD); d=ImageDraw.Draw(im)
    d.text((440,70),"STEAM-BEWERTUNGEN",font=ImageFont.truetype(HEAD,74),fill=GOLD,anchor="mm")
    x0,x1=80,800; half=x0+int((x1-x0)*0.5*min(1,p*2)); d.rounded_rectangle([x0,170,x1,240],30,fill=(40,70,74,255))
    if p>0: d.rounded_rectangle([x0,170,max(x0+30,half),240],30,fill=(70,170,110,255))
    if p>0.5: d.rectangle([x0+360,170,x0+360+int(360*min(1,(p-0.5)*2)),240],fill=(200,70,60,255))
    d.text((440,330),"„GEMISCHT“",font=ImageFont.truetype(HEAD,110),fill=CREAM,anchor="mm")
    return rgba(im)
def fine_panel(p):
    im=panel(900,360,fill=(250,241,222,240),outline=CORAL); d=ImageDraw.Draw(im)
    d.text((450,60),"* KLEINGEDRUCKTES",font=ImageFont.truetype(MONO,44),fill=CORAL,anchor="mm")
    s="GRATIS ≠ AUTOMATISCH GUT."; n=int(len(s)*min(1,p))
    d.text((450,170),s[:n],font=ImageFont.truetype(MONO,50),fill=INK,anchor="mm")
    d.text((450,270),"Preis: deine Zeit & Nerven.",font=ImageFont.truetype(MONO,34),fill=(110,100,90),anchor="mm")
    return rgba(im)
def btn(text,col,w=380,h=170,glow=0):
    im=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    if glow: d.rounded_rectangle([0,0,w+39,h+39],40,fill=col+(int(90*glow),))
    d.rounded_rectangle([20,20,w+20,h+20],34,fill=col+(255,),outline=CREAM+(255,),width=6)
    d.text((w//2+20,h//2+20),text,font=ImageFont.truetype(HEAD,110),fill=CREAM,anchor="mm"); return rgba(im)
def badge():
    f=ImageFont.truetype(FM,32); w=int(f.getlength("KI-generiert"))+44
    im=Image.new("RGBA",(w,56),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,w-1,55],28,fill=(0,0,0,120)); d.text((w//2,28),"KI-generiert",font=f,fill=(255,255,255,200),anchor="mm"); return rgba(im)
BADGE=badge()
def over(fr,ov,cx,cy,a=1.0,scale=1.0):
    if a<=0.01 or scale<=0.02: return
    if abs(scale-1)>0.005:
        im=Image.fromarray(ov.astype(np.uint8),"RGBA"); im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BILINEAR); ov=rgba(im)
    h,w=ov.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    o=ov[y0-y:y1-y,x0-x:x1-x]; al=o[:,:,3:4]/255*a; fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-al)+o[:,:,:3]*al
def pop(t): return 0 if t<=0 else (1 if t>=1 else 1+2.0*(t-1)**3+1.2*(t-1)**2)
V0=voucher("GUTSCHEIN","0,00 €","PAYDAY 3 · EPIC GAMES STORE")
V1=voucher("GRATIS BEI EPIC","07.01.","GÜLTIG BIS 17:00 UHR (DE)",col=(20,140,120))
D=lambda k,default: AL.get("d",{}).get(str(k),default)
EL={0:[(txt("GRATIS –",HEAD,170,CREAM,8),330,-9),(txt("UND TROTZDEM",HEAD,130,WHITE,8),500,-9),(txt("ZU TEUER?!",HEAD,190,CORAL,8),680,-9),(V0,1180,-9)],
    1:[(txt("KOSTENLOS BEI EPIC",HEAD,120,MINT,7),330,0),(V1,900,0.2),(stamp("KOSTENLOS",(20,150,110),120,-10),1290,D(1,1.6))],
    2:[(txt("START 2023:",HEAD,120,GOLD,7),300,0),(txt("WARTESCHLANGE",HEAD,140,CREAM,7),450,0.3),(stamp("SOGAR SOLO?!",RED,110,8),1330,D(2,2.6))],
    3:[(txt("UND HEUTE?",HEAD,140,CREAM,7),320,0),(stamp("NUR GEMISCHT",CORAL,110,-8),1300,D(3,1.8))],
    4:[(txt("GRATIS = GUT?",HEAD,150,GOLD,8),330,0),(stamp("MEINUNG",RED,110,10),1290,D(4,1.3))],
    5:[(txt("HOLT IHR'S EUCH",HEAD,140,CREAM,8),420,0),(txt("TROTZDEM?",HEAD,170,CORAL,8),600,0.2)],
    6:[(txt("FOLGE DEM KANAL",HEAD,140,CREAM,8),780,0),(txt("FÜR MEHR INFOS!",HEAD,150,GOLD,8),960,0.3)]}
def frame(i):
    t=i/FPS; si=max(k for k in range(len(starts)) if starts[k]<=t+1e-6); tl=t-starts[si]; dur=ends[si]-starts[si]; z=tl/max(dur,0.1)
    blur=14 if si in (2,3,4,5,6) else 0
    a=bg(IMG[si],TINT[si],blur,0.62 if blur else 0.7)
    mh,mw=a.shape[0]-H,a.shape[1]-W; zx=(0.15+0.7*z) if si%2==0 else (0.85-0.7*z)
    fr=a[mh//2:mh//2+H,int(mw*zx):int(mw*zx)+W].copy()
    for ov,cy,dl in EL[si]:
        sc=1.0 if dl<0 else pop((tl-dl)/0.25)
        s=1.0
        if si==0 and cy==1180: s=1.0+0.03*math.sin(t*4)
        over(fr,ov,W//2,cy,1,sc*s)
    if si==2: over(fr,queue_panel(min(0.93,tl/max(dur,0.1)*0.9),tl),W//2,880,1,pop((tl-0.5)/0.3))
    if si==3: over(fr,rating_panel((tl-0.4)/1.2),W//2,800,1,pop((tl-0.3)/0.3))
    if si==4: over(fr,fine_panel((tl-0.3)/1.0),W//2,820,1,pop((tl-0.2)/0.3))
    if si==5:
        g=0.5+0.5*math.sin(t*6)
        over(fr,btn("JA",(40,160,110),glow=g),W//2-220,1000,1,pop((tl-0.5)/0.3)); over(fr,btn("NEIN",RED,glow=1-g),W//2+220,1000,1,pop((tl-0.7)/0.3))
    over(fr,BADGE,W-150,200,1)
    return np.clip(fr,0,255).astype(np.uint8)
if len(sys.argv)>1 and sys.argv[1]=="preview":
    ks=list(range(7)); ims=[]
    for k in ks: ims.append(Image.fromarray(frame(int((starts[k]+(ends[k]-starts[k])*0.9)*FPS))).resize((270,480)))
    s=Image.new("RGB",(270*7+60,480),(255,255,255))
    for j,im in enumerate(ims): s.paste(im,(j*280,0))
    s.save("pv.jpg"); Image.fromarray(frame(0)).save("frame0.png"); sys.exit()
n=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","v.mp4"],stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print("video ok")
