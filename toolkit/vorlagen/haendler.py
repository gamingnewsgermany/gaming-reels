# Vorlage "Händler-Shop/RPG-Inventar" (Winternacht-Indigo/Gold/Frost-Cyan/Karmin/Off-White): fallender Schnee,
# SHOP-Kopf mit pulsierender EVENT-Pill, Bildpanel mit Goldrahmen, Inventar-Raster das sich füllt + Zähler 0→67,
# GRATIS-Preisschild, Slot-Maschine "ZUFÄLLIGER DEBUFF", Rang-Abzeichen mit Riss, Item-Karte (Seltenheit, Werte),
# Schneeball-Partikel, Reaktions-Balken, Zitat-Karten, Wappen-Stempel, GENIAL/FRECHHEIT-Buttons.
# Aufruf: python3 haendler.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG1=(16,14,44); BG2=(34,22,70); GOLD=(244,196,70); CY=(120,226,255); RED=(226,48,72); OFF=(246,242,232); GR=(150,150,190)
GRN=(70,210,120); WH=(255,255,255); PAN=(30,26,70)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,4.3,9.36,12.72,15.6,20.9,23.76,27.28]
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
def prep(n,col,ctr,tint,a,br):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(col)).enhance(ctr)).enhance(br)
    im=Image.blend(im,Image.new("RGB",im.size,tint),a)
    r=1500/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"gli":prep("glitch.png",1.1,1.2,(90,40,160),0.22,1.05),"arc":prep("arcade.png",0.9,1.15,(40,80,200),0.18,1.1),
    "hea":prep("headset.png",0.8,1.2,(200,40,80),0.2,1.1)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
# Hintergrund: Verlauf + Sterne
BGIM=Image.new("RGB",(W,H),BG1); bd=ImageDraw.Draw(BGIM)
for y in range(H):
    a=y/H; bd.line([(0,y),(W,y)],fill=tuple(int(BG1[j]*(1-a)+BG2[j]*a) for j in range(3)))
random.seed(7)
for _ in range(260):
    x=random.randint(0,W); y=random.randint(0,H); r=random.choice([1,1,2]); bd.ellipse([x,y,x+r,y+r],fill=(200,200,240))
SNOW=[(random.uniform(0,W),random.uniform(0,H),random.uniform(2,6),random.uniform(40,120),random.uniform(0,6.28)) for _ in range(140)]
def snow(im,t):
    d=ImageDraw.Draw(im)
    for x,y,r,v,ph in SNOW:
        yy=(y+v*t)%H; xx=(x+18*math.sin(t*0.8+ph))%W; d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(235,240,255))
def panel(im,key,z,ox,oy,x,y,pw,ph):
    d=ImageDraw.Draw(im); d.rounded_rectangle([x-14,y-14,x+pw+14,y+ph+14],26,fill=GOLD)
    d.rounded_rectangle([x-6,y-6,x+pw+6,y+ph+6],20,fill=BG1)
    m=Image.new("L",(pw,ph),0); ImageDraw.Draw(m).rounded_rectangle([0,0,pw-1,ph-1],16,fill=255)
    im.paste(crop(key,z,ox,oy,pw,ph),(x,y),m)
def box(d,x0,y0,x1,y1,fill=PAN,ol=GOLD,w=5,r=24):
    d.rounded_rectangle([x0,y0,x1,y1],r,fill=fill,outline=ol,width=w)
def stamp(im,text,col,cx,cy,ang,sc,w=680,h=180,size=100):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.polygon([(30,20),(w+10,20),(w+30,(h+40)//2),(w+10,h+20),(30,h+20),(10,(h+40)//2)],fill=(16,14,44,230),outline=col+(255,))
    d.polygon([(40,32),(w,32),(w+16,(h+40)//2),(w,h+8),(40,h+8),(24,(h+40)//2)],outline=col+(255,))
    d.line([(30,20),(w+10,20),(w+30,(h+40)//2),(w+10,h+20),(30,h+20),(10,(h+40)//2),(30,20)],fill=col+(255,),width=10)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FN,size,w-90),fill=col+(255,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC)
    s=max(0.05,sc); tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def header(im,t):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,190],fill=(10,8,30)); d.rectangle([0,186,W,194],fill=GOLD)
    d.text((60,40),"DER HÄNDLER",font=F(FN,72),fill=GOLD,anchor="lt")
    d.text((62,134),"WINTER-EVENT · DEADLOCK",font=F(FM,30),fill=CY,anchor="lt")
    a=0.5+0.5*math.sin(t*5)
    d.rounded_rectangle([W-290,62,W-60,128],33,fill=tuple(int(RED[j]*(0.6+0.4*a)) for j in range(3)))
    d.text((W-175,95),"LIMITIERT",font=F(FB,32),fill=WH,anchor="mm")
def coin(d,cx,cy,r,t):
    sx=abs(math.cos(t*4)); d.ellipse([cx-r*sx,cy-r,cx+r*sx,cy+r],fill=GOLD,outline=(150,110,20),width=4)
ITEMS=["❄","★","✦","♦","☃","✚","⚡","♥","☀","✿","♣","☂"]
def frame(t):
    i=seg(t); im=BGIM.copy(); snow(im,t); header(im,t); d=ImageDraw.Draw(im)
    if i==0:
        k=t/S[1]
        panel(im,"gli",0.6-0.1*k,0.4,0.4+0.1*k,90,270,900,640); d=ImageDraw.Draw(im)
        box(d,70,1000,1010,1600,fill=(10,8,30),ol=RED,w=8)
        d.text((W//2,1100),"VALVE ZERSTÖRT",font=fit(d,"VALVE ZERSTÖRT",FN,130,880),fill=OFF,anchor="mm")
        d.text((W//2,1260),"SEIN EIGENES",font=fit(d,"SEIN EIGENES",FN,130,880),fill=OFF,anchor="mm")
        d.text((W//2,1440),"RANKED?!",font=F(FN,190),fill=RED,anchor="mm")
        if t>2.6: stamp(im,"MIT ABSICHT?!",GOLD,W//2,1760,-6,pop((t-2.6)/0.3)*0.8)
    elif i==1:
        k=(t-S[1])/(S[2]-S[1])
        panel(im,"arc",0.5-0.06*k,0.3+0.2*k,0.5,90,250,900,420); d=ImageDraw.Draw(im)
        d.rounded_rectangle([110,600,520,650],25,fill=(10,8,30)); d.text((315,625),"DER „BROKER“ IST DA",font=F(FB,28),fill=GOLD,anchor="mm")
        box(d,70,730,1010,1420)
        d.text((110,775),"INVENTAR",font=F(FN,56),fill=GOLD,anchor="lm")
        n=int(67*ease((t-7.2)/0.9)) if t>7.2 else 0
        d.text((970,775),f"{n}/67",font=F(FN,64),fill=CY,anchor="rm")
        filled=int(24*ease((t-7.0)/1.2)) if t>7.0 else 0
        for s in range(24):
            cx=110+(s%6)*145; cy=840+(s//6)*140
            d.rounded_rectangle([cx,cy,cx+125,cy+120],14,fill=(20,18,50),outline=(80,70,140),width=3)
            if s<filled:
                d.rounded_rectangle([cx,cy,cx+125,cy+120],14,outline=[GOLD,CY,RED,GRN][s%4],width=5)
                d.text((cx+62,cy+60),ITEMS[s%12],font=F(FS,64),fill=[GOLD,CY,RED,GRN][s%4],anchor="mm")
        if t>8.2:
            pv=pop((t-8.2)/0.35)
            tmp=Image.new("RGBA",(700,250),(0,0,0,0)); td=ImageDraw.Draw(tmp)
            td.polygon([(80,20),(680,20),(680,230),(80,230),(10,125)],fill=GOLD); td.ellipse([42,105,82,145],fill=BG1)
            td.text((395,125),"PREIS: GRATIS",font=F(FN,104),fill=BG1,anchor="mm")
            tmp=tmp.rotate(4,expand=True,resample=Image.BICUBIC); s=max(0.05,pv)
            tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
            im.paste(tmp,(int(W//2-tmp.width/2),int(1590-tmp.height/2)),tmp)
    elif i==2:
        box(ImageDraw.Draw(im),70,270,1010,620,fill=(10,8,30)); d=ImageDraw.Draw(im)
        d.text((W//2,380),"DER HAKEN:",font=F(FN,120),fill=GOLD,anchor="mm")
        d.text((W//2,520),"zufälliger Debuff als Preis",font=F(FM,52),fill=OFF,anchor="mm")
        # Slot-Maschine
        box(d,110,700,970,1300,fill=(40,10,30),ol=RED,w=10,r=40)
        d.text((W//2,770),"DEBUFF-ROULETTE",font=F(FB,44),fill=RED,anchor="mm")
        roll=["???","LANGSAMER","WENIGER LEBEN","MEHR COOLDOWN","???"]
        for r in range(3):
            x=160+r*270; d.rounded_rectangle([x,840,x+220,1200],18,fill=OFF)
            stop=10.3+r*0.5
            if t<stop:
                off=(t*14+r*1.7)%5; sym=["?","✕","☠","↓","?"][int(off)]
                d.text((x+110,1020+int((off%1)*40)-20),sym,font=F(FS,150),fill=(60,40,60),anchor="mm")
            else:
                d.text((x+110,1020),"?",font=F(FN,190),fill=RED,anchor="mm")
        d.text((W//2,1250),"welcher? Zufall!",font=F(FM,38),fill=GR,anchor="mm")
        if t>11.5: stamp(im,"RISIKO!",RED,W//2,1480,-5,pop((t-11.5)/0.3)*0.8)
        d=ImageDraw.Draw(im); d.text((W//2,1700),"Gratis-Item ↔ zufälliger Nachteil",font=F(FM,40),fill=CY,anchor="mm")
    elif i==3:
        k=(t-S[3])/(S[4]-S[3])
        panel(im,"hea",0.55-0.08*k,0.5,0.4,90,250,900,430); d=ImageDraw.Draw(im)
        d.text((W//2,800),"SOGAR IM",font=F(FN,120),fill=OFF,anchor="mm")
        d.text((W//2,950),"RANKED!",font=F(FN,170),fill=RED,anchor="mm")
        # Rang-Abzeichen mit Riss
        cx,cy=W//2,1330; pv=pop((t-13.6)/0.35)
        if pv>0:
            r=int(220*cl(pv))
            pts=[(cx+r*math.cos(a*math.pi/3+math.pi/6),cy+r*math.sin(a*math.pi/3+math.pi/6)) for a in range(6)]
            d.polygon(pts,fill=(60,50,120),outline=GOLD); d.line(pts+[pts[0]],fill=GOLD,width=12)
            d.text((cx,cy-30),"RANKED",font=F(FN,int(70*cl(pv))),fill=GOLD,anchor="mm")
            d.text((cx,cy+50),"★★★",font=F(FS,int(56*cl(pv))),fill=CY,anchor="mm")
            if t>14.3:
                c=ease((t-14.3)/0.4); path=[(cx-40,cy-r),(cx+10,cy-90),(cx-30,cy-10),(cx+30,cy+70),(cx-10,cy+r)]
                n=max(2,int(len(path)*c)); d.line(path[:n],fill=RED,width=10)
        if t>14.6: stamp(im,"BALANCE? WEG",RED,W//2,1690,-5,pop((t-14.6)/0.3)*0.78)
    elif i==4:
        box(ImageDraw.Draw(im),110,250,970,1240,fill=(14,26,60),ol=CY,w=8,r=34); d=ImageDraw.Draw(im)
        d.rounded_rectangle([150,290,560,350],30,fill=CY); d.text((355,320),"WINTER-ITEM · GRATIS",font=F(FB,30),fill=BG1,anchor="mm")
        f=fit(d,"WEIHNACHTSFRIEDEN",FN,104,800); d.text((W//2,440),"WEIHNACHTSFRIEDEN",font=f,fill=OFF,anchor="mm")
        d.text((W//2,600),"☃",font=F(FS,int(170+10*math.sin(t*4))),fill=OFF,anchor="mm")
        rows=[(18.0,"KUGELN","→ SCHNEEBÄLLE",CY),(19.6,"SCHADEN","→ 0",RED)]
        for k2,(ts,a,b,col) in enumerate(rows):
            pv=pop((t-ts)/0.3)
            if pv<=0: continue
            y=760+k2*200; d.rounded_rectangle([160,y,920,y+160],20,fill=(10,8,30))
            d.text((200,y+80),a,font=F(FN,int(76*cl(pv))),fill=GOLD,anchor="lm")
            d.text((880,y+80),b,font=fit(d,b,FN,int(76*cl(pv)),430),fill=col,anchor="rm")
        # Schneeball-Flug
        if t>18.0:
            for j in range(6):
                p=((t-18.0)*0.9+j/6)%1; x=60+p*960; y=1380+60*math.sin(p*math.pi*2+j)-j*12
                d.ellipse([x-22,y-22,x+22,y+22],fill=WH,outline=CY,width=3)
        if t>20.1: stamp(im,"FRIEDEN?!",GOLD,W//2,1640,-6,pop((t-20.1)/0.3)*0.75)
        d=ImageDraw.Draw(im); d.text((W//2,1820),"Item-Effekt lt. Kotaku (23.12.)",font=F(FM,32),fill=GR,anchor="mm")
    elif i==5:
        d.text((W//2,330),"DIE REAKTIONEN",font=F(FN,100),fill=OFF,anchor="mm")
        for k2,(ts,lab,val,col,em) in enumerate([(21.0,"RANKED-SPIELER","KOCHEN",RED,"☹"),(22.3,"ALLE ANDEREN","FEIERN",GRN,"☺")]):
            pv=pop((t-ts)/0.35)
            if pv<=0: continue
            y=470+k2*430; box(d,80,y,1000,y+370,ol=col,w=7)
            d.text((140,y+90),lab,font=F(FB,int(52*cl(pv))),fill=OFF,anchor="lm")
            d.text((140,y+220),val,font=F(FN,int(130*cl(pv))),fill=col,anchor="lm")
            d.text((900,y+200),em,font=F(FS,int(170*cl(pv))),fill=col,anchor="mm")
            bw=int(780*ease((t-ts-0.2)/0.6)); d.rounded_rectangle([140,y+300,140+max(10,bw),y+330],15,fill=col)
        if t>22.9:
            pv=pop((t-22.9)/0.3); box(d,120,1380,960,1640,fill=OFF,ol=GOLD,w=6)
            d.text((W//2,1470),"„HOLY THEY COOKED“",font=fit(d,"„HOLY THEY COOKED“",FN,int(80*cl(pv)),780),fill=BG1,anchor="mm")
            d.text((W//2,1570),"Spieler-Post auf X, via Kotaku",font=F(FM,34),fill=(90,90,110),anchor="mm")
    elif i==6:
        box(ImageDraw.Draw(im),70,280,1010,840,fill=(10,8,30),ol=GOLD,w=8); d=ImageDraw.Draw(im)
        d.text((W//2,410),"WEIHNACHTS-CHAOS",font=fit(d,"WEIHNACHTS-CHAOS",FN,110,860),fill=OFF,anchor="mm")
        d.text((W//2,560),"IM RANKED:",font=F(FN,110),fill=GOLD,anchor="mm")
        d.text((W//2,730),"GENIAL ODER FRECHHEIT?",font=fit(d,"GENIAL ODER FRECHHEIT?",FN,90,860),fill=CY,anchor="mm")
        for k2,(lab,col,ts) in enumerate([("GENIAL",GRN,25.5),("FRECHHEIT",RED,26.3)]):
            pv=pop((t-ts)/0.3)
            if pv<=0: continue
            y=960+k2*260; d.rounded_rectangle([140,y,940,y+210],105,fill=col)
            d.text((W//2,y+105),lab,font=fit(d,lab,FN,int(120*cl(pv)),700),fill=WH,anchor="mm")
        if t>26.6:
            pv=pop((t-26.6)/0.3); d.rounded_rectangle([170,1560,910,1680],60,fill=OFF)
            d.text((W//2,1620),"Ab in die Kommentare!",font=F(FB,int(52*cl(pv))),fill=BG1,anchor="mm")
    else:
        pv=pop((t-S[7])/0.4)
        box(d,90,560,990,1260,fill=(10,8,30),ol=GOLD,w=8); d=ImageDraw.Draw(im)
        d.text((W//2,720),"FOLGE DEM",font=fit(d,"FOLGE DEM",FN,int(130*cl(pv)),780),fill=OFF,anchor="mm")
        d.text((W//2,880),"KANAL",font=F(FN,int(150*cl(pv))),fill=GOLD,anchor="mm")
        d.text((W//2,1040),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FN,int(96*cl(pv)),780),fill=CY,anchor="mm")
        d.rounded_rectangle([290,1140,790,1215],38,fill=GOLD); d.text((W//2,1178),"GAMING FACTS & NEWS",font=F(FB,34),fill=BG1,anchor="mm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,212
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,150)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,3.0,5.0,8.8,10.0,12.0,13.5,15.0,18.5,20.5,21.5,23.3,25.0,26.9,28.0,29.5]
    sheet=Image.new("RGB",(W//4*8,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%8)*W//4,(k//8)*H//4))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
