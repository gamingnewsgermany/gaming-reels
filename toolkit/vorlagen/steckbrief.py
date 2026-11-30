# Vorlage "Western-Steckbrief/Saloon" (Holz-Dunkelbraun/Pergament/Blutrot/Messing): Holzbretter-Hintergrund,
# GESUCHT-Plakat mit Nägeln, Steam-Zähler hochzählend, Rekord-Balken, Plattform-Checkliste, BELOHNUNG-Plakat, Entweder-oder.
# Aufruf: python3 steckbrief.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FSER="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; FS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WOOD=(46,30,19); WOOD2=(62,41,26); INK=(40,24,14); PAP=(236,216,172); PAP2=(214,188,140); RED=(176,38,28); BR=(222,168,62); TEAL=(70,160,145); WH=(255,255,255); GR=(170,150,120)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,5.19,12.23,14.72,21.1,23.2,26.99]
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
def cl(v): return max(0.3,min(1.06,v))
def sepia(n,amt,br,w,tint=(150,100,50)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    g=ImageEnhance.Contrast(im.convert("L").convert("RGB")).enhance(1.15)
    im=Image.blend(im,g,amt); im=Image.blend(im,Image.new("RGB",im.size,tint),0.28)
    im=ImageEnhance.Brightness(im).enhance(br)
    r=w*1.5/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"pc":sepia("gaming_pc.png",0.75,1.1,1000),"con":sepia("controller.png",0.5,1.05,1000,(120,60,40)),"cou":sepia("couch_gamer.png",0.6,1.1,1000,(60,110,100))}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
# Holzbretter + Papierstruktur vorrendern
random.seed(3)
BGI=Image.new("RGB",(W,H),WOOD); bd=ImageDraw.Draw(BGI)
for k,y in enumerate(range(0,H,160)):
    c=WOOD if k%2 else WOOD2; bd.rectangle([0,y,W,y+156],fill=c); bd.line([(0,y+157),(W,y+157)],fill=(22,14,8),width=6)
    for _ in range(14):
        yy=y+random.randint(10,146); bd.line([(random.randint(-200,W),yy),(random.randint(0,W+200),yy+random.randint(-4,4))],fill=tuple(max(0,v-random.randint(6,14)) for v in c),width=2)
NOISE=Image.effect_noise((W,H),40).convert("L").filter(ImageFilter.GaussianBlur(1.2))
def paper(im,box,rot=0,col=PAP):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    p=Image.new("RGB",(w,h),col); n=NOISE.crop((0,0,w,h))
    p=Image.composite(Image.new("RGB",(w,h),PAP2),p,n.point(lambda v:int(max(0,v-118)*1.6)))
    m=Image.new("L",(w,h),0); md=ImageDraw.Draw(m); random.seed(w*7+h)
    pts=[(0,0)]+[(x,random.randint(0,10)) for x in range(30,w,40)]+[(w,0)]+[(w-random.randint(0,10),y) for y in range(30,h,40)]+[(w,h)]+[(x,h-random.randint(0,10)) for x in range(w-30,0,-40)]+[(0,h)]+[(random.randint(0,10),y) for y in range(h-30,0,-40)]
    md.polygon(pts,fill=255)
    sh=Image.new("L",(w,h),0); sh.paste(m); im.paste((14,8,4),(x0+12,y0+16),sh.filter(ImageFilter.GaussianBlur(8)))
    im.paste(p,(x0,y0),m); d=ImageDraw.Draw(im)
    for nx,ny in [(x0+34,y0+34),(x1-34,y0+34)]:
        d.ellipse([nx-12,ny-12,nx+12,ny+12],fill=(70,60,50)); d.ellipse([nx-6,ny-8,nx+2,ny],fill=(150,140,120))
    return d
def stamp(im,text,col,cx,cy,ang,sc,w=760,h=190,size=110):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rectangle([10,10,w+29,h+29],outline=col+(235,),width=14); d.rectangle([28,28,w+11,h+11],outline=col+(160,),width=4)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-70),fill=col+(240,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC)
    s=max(0.05,sc); tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def header(d,t):
    d.rectangle([0,0,W,230],fill=(24,15,9)); d.line([(0,226),(W,226)],fill=BR,width=5)
    d.text((60,52),"WILD WEST",font=F(FA,74),fill=BR,anchor="lt")
    d.text((420,52),"GAMING-NEWS",font=F(FA,74),fill=PAP,anchor="lt")
    d.text((62,160),"STEAM · ROCKSTAR · 30.11.2026",font=F(FM,32),fill=GR,anchor="lt")
    a=0.5+0.5*math.sin(t*5); d.ellipse([W-96,82,W-60,118],fill=tuple(int(RED[j]*a+WOOD[j]*(1-a)) for j in range(3)))
def pill(d,txt,cx,y,bg,fg,size=58,maxw=960):
    f=fit(d,txt,FB,size,maxw-70); bw=d.textlength(txt,font=f)+70
    d.rounded_rectangle([cx-bw/2+6,y+8,cx+bw/2+6,y+108],50,fill=(10,6,3)); d.rounded_rectangle([cx-bw/2,y,cx+bw/2,y+100],50,fill=bg)
    d.text((cx,y+50),txt,font=f,fill=fg,anchor="mm")
def num(v): return f"{int(v):,}".replace(",",".")
def frame(t):
    i=seg(t); im=BGI.copy(); d=ImageDraw.Draw(im); header(d,t)
    if i==0:
        d=paper(im,(90,280,990,1130))
        d.text((W//2,390),"GESUCHT",font=F(FSER,120),fill=INK,anchor="mm")
        d.line([(150,470),(930,470)],fill=INK,width=4)
        k=t/5.2; im.paste(crop("pc",0.62-0.08*k,0.45,0.4+0.15*k,700,420),(190,495)); d=ImageDraw.Draw(im)
        d.rectangle([190,495,890,915],outline=INK,width=6)
        d.text((W//2,990),"GTA VI FÜR PC",font=F(FA,104),fill=RED,anchor="mm")
        d.text((W//2,1078),"– bisher nirgends gesichtet –",font=F(FSER,36),fill=INK,anchor="mm")
        d.text((60,1180),"ROCKSTAR IGNORIERT",font=fit(d,"ROCKSTAR IGNORIERT",FA,140,960),fill=PAP,anchor="lt",stroke_width=4,stroke_fill=(10,6,3))
        d.text((60,1345),"PC-SPIELER?!",font=F(FA,170),fill=BR,anchor="lt",stroke_width=4,stroke_fill=(10,6,3))
        if t>2.6:
            pv=pop((t-2.6)/0.35); pill(d,"…und die zocken ein 7 Jahre altes Spiel",W//2,1590,RED,WH,int(50*cl(pv)))
    elif i==1:
        d=paper(im,(70,270,1010,1180),col=(232,210,166))
        d.text((W//2,370),"NEUER STEAM-REKORD",font=fit(d,"NEUER STEAM-REKORD",FA,96,820),fill=INK,anchor="mm")
        d.text((W//2,470),"Red Dead Redemption 2",font=F(FSER,54),fill=RED,anchor="mm")
        p=ease((t-8.2)/1.6); v=99993*0+ (40000+65033*p if t>=8.2 else 0)
        txt=num(105033 if p>=1 else v) if t>=8.2 else "???.???"
        f=F(FA,int(230*(1+0.06*math.sin(t*12)*(p>=1 and t<10.6))))
        d.text((W//2,680),txt,font=f,fill=INK,anchor="mm")
        d.text((W//2,860),"SPIELER GLEICHZEITIG",font=F(FA,72),fill=INK,anchor="mm")
        d.text((W//2,950),"lt. SteamDB · 29.11.2026",font=F(FSER,40),fill=(110,80,50),anchor="mm")
        d.text((W//2,1060),"PC-Version erschien 2019",font=F(FM,38),fill=(110,80,50),anchor="mm")
        # Kurve Tages-Peaks
        cx0,cy0,cw,ch=120,1230,840,360
        d.rounded_rectangle([cx0-30,cy0-20,cx0+cw+30,cy0+ch+90],24,fill=(30,19,11),outline=BR,width=4)
        pts=[(0,"22.11.",70000,"<70.000"),(0.78,"28.11.",99000,"~100.000"),(1,"29.11.",105033,"105.033")]
        def P(x,v): return (cx0+40+x*(cw-140), cy0+ch-30-(v-50000)/72000*(ch-60))
        g=ease((t-S[1])/2.5)
        xy=[P(x,v) for x,_,v,_ in pts]
        segs=[]
        for a,b in zip(xy,xy[1:]): segs.append((a,b))
        tot=g*2
        for k,(a,b) in enumerate(segs):
            q=max(0,min(1,tot-k))
            if q>0: d.line([a,(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q)],fill=TEAL,width=10)
        for k,(x,lab,v,vl) in enumerate(pts):
            if g*2>=k-0.02:
                px,py=P(x,v); d.ellipse([px-14,py-14,px+14,py+14],fill=BR if k==2 else PAP)
                d.text((px,cy0+ch+40),lab,font=F(FM,32),fill=GR,anchor="mm")
                d.text((px+(0 if k else 30),py-42),vl,font=F(FB,34),fill=BR if k==2 else PAP,anchor="mm")
    elif i==2:
        d.text((W//2,370),"ALTER REKORD",font=F(FA,120),fill=PAP,anchor="mm")
        d.text((W//2,485),"vs. NEUER REKORD",font=F(FA,80),fill=BR,anchor="mm")
        for k,(lab,v,col,ts) in enumerate([("FEB. 2025",99993,PAP2,12.25),("29.11.2026",105033,BR,12.5)]):
            y=640+k*330; p=ease((t-ts)/0.6)
            d.text((90,y),lab,font=F(FA,60),fill=PAP,anchor="lt")
            bw=int(880*v/105033*p); d.rectangle([90,y+90,90+880,y+230],fill=(30,19,11))
            if bw>0: d.rectangle([90,y+90,90+bw,y+230],fill=col)
            d.text((110,y+160),num(v*p),font=F(FA,96),fill=INK,anchor="lm")
        if t>13.3: stamp(im,"GEBROCHEN!",RED,W//2,1440,-7,pop((t-13.3)/0.3)*0.9)
    elif i==3:
        d.text((60,280),"DER GRUND?",font=F(FA,160),fill=BR,anchor="lt")
        k=(t-S[3])/6.4; im.paste(crop("con",0.6-0.08*k,0.5,0.5,960,380),(60,500)); d=ImageDraw.Draw(im)
        d.rectangle([60,500,1020,880],outline=BR,width=5)
        d.text((60,930),"GTA VI · SEIT 19.11.",font=F(FA,74),fill=PAP,anchor="lt")
        rows=[("PLAYSTATION 5",True,15.4),("XBOX SERIES X|S",True,16.3),("PC",False,17.4)]
        for k2,(lab,ok,ts) in enumerate(rows):
            y=1040+k2*160; pv=pop((t-ts)/0.3)
            if pv<=0: continue
            d=paper(im,(60,y,1020,y+140),col=PAP if ok else (240,200,180))
            d.text((120,y+72),lab,font=fit(d,lab,FA,int(72*cl(pv)),640),fill=INK,anchor="lm")
            d.text((930,y+72),"✔" if ok else "✘",font=F(FS,int(96*cl(pv))),fill=(40,120,60) if ok else RED,anchor="mm")
        if t>18.73: stamp(im,"NICHT MAL ANGEKÜNDIGT",RED,W//2,1580,-4,pop((t-18.73)/0.3)*0.95,w=900,h=150,size=90)
    elif i==4:
        d=paper(im,(110,290,970,1400))
        d.text((W//2,400),"BELOHNUNG",font=F(FSER,104),fill=INK,anchor="mm")
        d.line([(170,480),(910,480)],fill=INK,width=4)
        k=(t-S[4])/2.2; im.paste(crop("pc",0.45,0.2+0.2*k,0.6,640,330),(220,510)); d=ImageDraw.Draw(im)
        d.rectangle([220,510,860,840],outline=INK,width=6)
        pv=pop((t-21.5)/0.35)
        d.text((W//2,1030),"-75 %",font=F(FA,int(280*cl(pv))),fill=RED,anchor="mm")
        d.text((W//2,1230),"RDR2 auf Steam · bis 7.12.",font=F(FSER,44),fill=INK,anchor="mm")
        d.text((W//2,1310),"(Black-Friday-Sale)",font=F(FSER,36),fill=(110,80,50),anchor="mm")
        pill(d,"PC-SPIELER: ALLE IN DEN WILDEN WESTEN",W//2,1520,BR,INK,48)
    elif i==5:
        k=(t-S[5])/3.8; im.paste(crop("cou",0.58-0.07*k,0.3+0.3*k,0.45,960,520),(60,280)); d=ImageDraw.Draw(im)
        d.rectangle([60,280,1020,800],outline=BR,width=5)
        d.text((60,850),"UND JETZT?",font=F(FA,150),fill=PAP,anchor="lt")
        for k2,(lab,sub,col,fg,ts) in enumerate([("AUF PC WARTEN","Rockstar sagt: nichts",BR,INK,23.88),("KONSOLE KAUFEN","PS5 oder Xbox",RED,WH,25.64)]):
            y=1080+k2*270; pv=pop((t-ts)/0.32)
            if pv<=0:
                d.rounded_rectangle([60,y,1020,y+220],30,outline=GR,width=4); continue
            d.rounded_rectangle([68,y+10,1028,y+230],30,fill=(10,6,3)); d.rounded_rectangle([60,y,1020,y+220],30,fill=col)
            d.text((W//2,y+85),lab,font=F(FA,int(96*cl(pv))),fill=fg,anchor="mm")
            d.text((W//2,y+170),sub,font=F(FM,40),fill=fg,anchor="mm")
        if t>25.0: d.text((W//2,1680),"ODER",font=F(FSER,46),fill=PAP,anchor="mm") if t<25.64 else None
    else:
        d=paper(im,(110,380,970,1300))
        pv=pop((t-S[6])/0.4)
        d.text((W//2,500),"– SALOON-AUSHANG –",font=F(FSER,46),fill=RED,anchor="mm")
        d.text((W//2,680),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(140*cl(pv)),760),fill=INK,anchor="mm")
        d.text((W//2,860),"KANAL",font=F(FA,int(150*cl(pv))),fill=INK,anchor="mm")
        d.text((W//2,1040),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(110*cl(pv)),760),fill=RED,anchor="mm")
        d.rounded_rectangle([290,1150,790,1225],38,fill=INK); d.text((W//2,1188),"GAMING FACTS & NEWS",font=F(FB,34),fill=PAP,anchor="mm")
        pill(d,"PC WARTEN oder KONSOLE? → Kommentare",W//2,1420,BR,INK,46)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,244
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,130)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,3.0,6.0,9.0,10.5,12.6,14.2,15.0,17.8,19.5,22.0,23.5,24.5,26.2,27.5,29.0]
    sheet=Image.new("RGB",(W//4*8,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%8)*W//4,(k//8)*H//4))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
