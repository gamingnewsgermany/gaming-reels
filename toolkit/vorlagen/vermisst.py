# Vorlage "Vermisst-Aushang/Pinnwand" (Kork-Braun/Papier-Creme/Tinte/Signalrot/Klebeband-Blau): Korkwand mit Körnung,
# VERMISST-Zettel mit Pins + Klebeband, Foto mit Polaroid-Rand, Store-Liste mit WEG-Durchstreichen, Preisschild -95 %,
# Zwei-Zettel-Vergleich (✓/✕), Abreißzettel-Liste mit Zähler, Gummistempel, DISC/DIGITAL-Abreißzettel.
# Aufruf: python3 vermisst.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"; FS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CORK=(168,118,72); CORK2=(140,95,55); PAP=(246,240,222); PAP2=(232,224,200); INK=(26,26,32); RED=(214,38,38); BLUE=(70,140,220)
GRN=(40,150,80); GR=(110,104,96); WH=(255,255,255); YEL=(255,214,60)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,3.85,9.55,13.85,17.7,22.68,26.42]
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
IM={"reg":prep("spieleregal.png",0.85,1.15,(200,140,80),0.10,1.05),"con":prep("controller.png",0.7,1.2,(60,110,200),0.15,1.2),
    "cou":prep("couch_gamer.png",0.75,1.1,(230,170,90),0.14,1.15)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
# Kork-Hintergrund einmal vorrendern
random.seed(3); BGIM=Image.new("RGB",(W,H),CORK); bd=ImageDraw.Draw(BGIM)
for _ in range(26000):
    x=random.randint(0,W); y=random.randint(0,H); c=random.choice([CORK2,(190,140,90),(120,80,45),(180,130,82)])
    r=random.randint(1,3); bd.ellipse([x,y,x+r,y+r],fill=c)
BGIM=BGIM.filter(ImageFilter.GaussianBlur(0.6))
vg=Image.new("L",(W,H),0); ImageDraw.Draw(vg).ellipse([-300,-200,W+300,H+200],fill=255); vg=vg.filter(ImageFilter.GaussianBlur(160))
BGIM=Image.composite(BGIM,ImageEnhance.Brightness(BGIM).enhance(0.55),vg)
def paper(im,x0,y0,x1,y1,ang=0,col=PAP,tape=None,pins=True):
    w=x1-x0; h=y1-y0; tmp=Image.new("RGBA",(w+60,h+60),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rectangle([38,40,w+38,h+40],fill=(0,0,0,90)); d.rectangle([30,30,w+30,h+30],fill=col)
    if ang: tmp=tmp.rotate(ang,expand=False,resample=Image.BICUBIC)
    im.paste(tmp,(x0-30,y0-30),tmp); d=ImageDraw.Draw(im)
    if tape:
        for tx in tape:
            t2=Image.new("RGBA",(170,56),(BLUE[0],BLUE[1],BLUE[2],175)).rotate(-8+tx%13,expand=True,resample=Image.BICUBIC)
            im.paste(t2,(tx-85,y0-30),t2)
    elif pins:
        for px in (x0+40,x1-40): pin(d,px,y0+30)
def pin(d,x,y,col=RED):
    d.ellipse([x-17,y-13,x+21,y+25],fill=(0,0,0)); d.ellipse([x-20,y-20,x+20,y+20],fill=col); d.ellipse([x-9,y-12,x+1,y-2],fill=(255,170,170))
def stamp(im,text,col,cx,cy,ang,sc,w=700,h=190,size=104):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rounded_rectangle([10,10,w+29,h+29],18,fill=(246,240,222,215),outline=col+(235,),width=13)
    d.rounded_rectangle([30,30,w+9,h+9],10,outline=col+(200,),width=4)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-90),fill=col+(235,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC)
    s=max(0.05,sc); tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def photo(im,key,z,ox,oy,x,y,pw,ph,ang=0):
    fr=Image.new("RGBA",(pw+44,ph+110),(250,248,242,255)); fr.paste(crop(key,z,ox,oy,pw,ph),(22,22))
    sh=Image.new("RGBA",fr.size,(0,0,0,100))
    if ang: fr=fr.rotate(ang,expand=True,resample=Image.BICUBIC); sh=sh.rotate(ang,expand=True,resample=Image.BICUBIC)
    im.paste(sh,(x+10,y+12),sh); im.paste(fr,(x,y),fr)
def header(im,t):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,200],fill=(52,34,20)); d.rectangle([0,196,W,206],fill=(92,62,36))
    d.text((60,52),"SCHWARZES BRETT",font=F(FA,58),fill=PAP,anchor="lt")
    d.text((62,132),"AUSHANG · 26.12.2026",font=F(FO,30),fill=(210,180,140),anchor="lt")
    a=0.5+0.5*math.sin(t*5)
    d.rounded_rectangle([W-300,60,W-60,130],35,fill=tuple(int(RED[j]*(0.6+0.4*a)) for j in range(3)))
    d.text((W-180,95),"DELISTED",font=F(FB,34),fill=WH,anchor="mm")
STORES=[(6.7,"STEAM"),(7.25,"XBOX"),(7.85,"PLAYSTATION"),(8.78,"NINTENDO ESHOP")]
GAMES=["UNTITLED GOOSE GAME","BOOMERANG FU","POWER RANGERS: BFTG","ARKHERON","STREET OUTLAWS 2","TROLLHUNTERS"]
def frame(t):
    i=seg(t); im=BGIM.copy(); header(im,t); d=ImageDraw.Draw(im)
    if i==0:
        k=t/3.85
        photo(im,"reg",0.62-0.08*k,0.15+0.1*k,0.45,70,270,900,620,-2)
        d=ImageDraw.Draw(im); pin(d,540,290)
        paper(im,70,1060,1010,1640,1.2,col=PAP,tape=[200,880])
        d=ImageDraw.Draw(im)
        d.text((W//2,1170),"DIGITAL GEKAUFT?",font=fit(d,"DIGITAL GEKAUFT?",FA,104,860),fill=INK,anchor="mm")
        d.text((W//2,1320),"GEHÖRT EUCH",font=fit(d,"GEHÖRT EUCH",FA,118,860),fill=INK,anchor="mm")
        d.text((W//2,1470),"NICHT!",font=F(FA,150),fill=RED,anchor="mm")
        if t>1.55: stamp(im,"WIRKLICH?!",RED,760,930,-8,pop((t-1.55)/0.3)*0.7)
    elif i==1:
        pv=ease((t-S[1])/0.4)
        paper(im,60,260+int((1-pv)*120),1020,1820,-0.8,pins=True); d=ImageDraw.Draw(im)
        d.text((W//2,395),"VERMISST",font=fit(d,"VERMISST",FA,170,840),fill=RED,anchor="mm")
        photo(im,"reg",0.4,0.08,0.2+0.15*(t-S[1])/5.7,170,500,700,380,1.5); d=ImageDraw.Draw(im)
        d.text((W//2,1050),"LEGO DIE UNGLAUBLICHEN",font=fit(d,"LEGO DIE UNGLAUBLICHEN",FA,72,880),fill=INK,anchor="mm")
        d.text((W//2,1120),"zuletzt gesehen: Winter-Sale 2026",font=F(FM,38),fill=GR,anchor="mm")
        for k,(ts,lab) in enumerate(STORES):
            y=1200+k*140; pv2=pop((t-ts)/0.3)
            if pv2<=0:
                d.rounded_rectangle([140,y,940,y+110],14,outline=PAP2,width=4); continue
            d.rounded_rectangle([140,y,940,y+110],14,fill=PAP2)
            f=fit(d,lab,FA,int(62*cl(pv2)),560); d.text((180,y+55),lab,font=f,fill=INK,anchor="lm")
            sp=ease((t-ts-0.25)/0.3)
            if sp>0:
                lw=d.textlength(lab,font=f); d.line([(172,y+60),(172+int((lw+16)*sp),y+52)],fill=RED,width=12)
                d.text((900,y+55),"WEG",font=F(FA,int(54*cl(pop((t-ts-0.3)/0.3)))),fill=RED,anchor="rm")
    elif i==2:
        paper(im,70,260,1010,760,1.0,tape=[220,860]); d=ImageDraw.Draw(im)
        d.text((W//2,420),"OHNE",font=F(FA,140),fill=INK,anchor="mm")
        d.text((W//2,600),"VORWARNUNG",font=fit(d,"VORWARNUNG",FA,140,860),fill=INK,anchor="mm")
        if t>9.85: stamp(im,"EINFACH WEG",RED,W//2,880,-7,pop((t-9.85)/0.3)*0.8)
        if t>11.15:
            pv=pop((t-11.15)/0.35)
            # Preisschild
            tmp=Image.new("RGBA",(760,640),(0,0,0,0)); td=ImageDraw.Draw(tmp)
            td.polygon([(120,40),(720,40),(720,600),(120,600),(20,320)],fill=YEL); td.ellipse([60,295,110,345],fill=CORK2)
            td.text((420,150),"STEAM-SALE",font=F(FA,60),fill=INK,anchor="mm")
            pct=int(95*ease((t-11.9)/0.6)) if t>11.9 else 0
            td.text((420,330),f"-{pct} %",font=F(FA,170),fill=RED,anchor="mm")
            td.text((420,500),"ca. 1,99 $",font=F(FA,64),fill=INK,anchor="mm")
            tmp=tmp.rotate(-6,expand=True,resample=Image.BICUBIC); s=max(0.05,pv)
            tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
            im.paste(tmp,(int(W//2-tmp.width/2),int(1330-tmp.height/2)),tmp)
            d=ImageDraw.Draw(im); d.text((W//2,1760),"Preis lt. Beebom (USA)",font=F(FM,34),fill=PAP,anchor="mm")
    elif i==3:
        k=(t-S[3])/3.9
        photo(im,"cou",0.55-0.06*k,0.6,0.3+0.2*k,150,250,760,430,-1.5); d=ImageDraw.Draw(im); pin(d,550,270)
        for k2,(ts,ic,a,b,col) in enumerate([(13.95,"✓","SCHON GEKAUFT?","darf weiterspielen",GRN),(15.8,"✕","ALLE ANDEREN?","kein Kauf mehr möglich",RED)]):
            pv=pop((t-ts)/0.35)
            if pv<=0: continue
            y=860+k2*400
            paper(im,80,y,1000,y+330,(-1.2 if k2 else 1.0),col=PAP,pins=True); d=ImageDraw.Draw(im)
            d.text((170,y+165),ic,font=F(FS,int(140*cl(pv))),fill=col,anchor="mm")
            d.text((260,y+125),a,font=fit(d,a,FA,int(70*cl(pv)),700),fill=INK,anchor="lm")
            d.text((262,y+215),b,font=F(FM,46),fill=GR,anchor="lm")
        if t>16.7: stamp(im,"PECH GEHABT",RED,W//2,1720,-5,pop((t-16.7)/0.3)*0.78)
    elif i==4:
        k=(t-S[4])/5
        photo(im,"con",0.55-0.06*k,0.55,0.4,110,240,500,340,-3); d=ImageDraw.Draw(im); pin(d,370,262)
        paper(im,640,280,1010,620,3,col=PAP,pins=False,tape=[820]); d=ImageDraw.Draw(im)
        d.text((825,360),"XBOX",font=F(FA,54),fill=INK,anchor="mm"); d.text((825,420),"DEZEMBER",font=F(FM,40),fill=GR,anchor="mm")
        n=int(12*ease((t-19.55)/0.7)) if t>19.55 else 0
        d.text((825,530),str(n),font=F(FA,130),fill=RED,anchor="mm")
        paper(im,70,760,1010,1850,-0.6,pins=True); d=ImageDraw.Draw(im)
        d.text((W//2,860),"FLIEGEN RAUS:",font=F(FA,78),fill=INK,anchor="mm")
        for k2,g in enumerate(GAMES):
            ts=18.6+k2*0.38; pv=pop((t-ts)/0.3); y=945+k2*105
            if pv<=0: continue
            hl=(k2==0 and t>21.15)
            if hl: d.rounded_rectangle([110,y,970,y+100],12,fill=YEL)
            f=fit(d,g,FA,int(54*cl(pv)),720); d.text((150,y+50),g,font=f,fill=INK,anchor="lm")
            d.line([(150,y+54),(150+int((d.textlength(g,font=f)+10)*ease((t-ts-0.2)/0.3)),y+50)],fill=RED,width=8)
        d.text((W//2,1610),"+ 6 weitere · lt. Pure Xbox",font=F(FM,40),fill=GR,anchor="mm")
        if t>21.25: stamp(im,"SOGAR DIE GANS!",RED,W//2,1750,-6,pop((t-21.25)/0.3)*0.72)
    elif i==5:
        paper(im,70,280,1010,800,-1,tape=[230,850]); d=ImageDraw.Draw(im)
        d.text((W//2,420),"DISC",font=F(FA,150),fill=INK,anchor="mm")
        d.text((W//2,560),"ODER",font=F(FA,90),fill=GR,anchor="mm")
        d.text((W//2,700),"DIGITAL?",font=F(FA,140),fill=RED,anchor="mm")
        for k2,(lab,col,ts) in enumerate([("DISC",BLUE,23.65),("DIGITAL",RED,24.5)]):
            pv=pop((t-ts)/0.3)
            if pv<=0: continue
            x=90+k2*470; w,h=430,420
            paper(im,x,900,x+w,900+h,(2 if k2 else -2),col=PAP,pins=True); d=ImageDraw.Draw(im)
            d.rounded_rectangle([x+30,960,x+w-30,1160],24,fill=col)
            d.text((x+w/2,1060),lab,font=fit(d,lab,FA,int(96*cl(pv)),w-90),fill=WH,anchor="mm")
            d.text((x+w/2,1240),"✂ abreißen",font=F(FS,40),fill=GR,anchor="mm")
        if t>25.15:
            pv=pop((t-25.15)/0.35); d.rounded_rectangle([140,1460,940,1590],65,fill=INK)
            d.text((W//2,1525),"Ab in die Kommentare!",font=F(FB,int(56*cl(pv))),fill=PAP,anchor="mm")
    else:
        pv=pop((t-S[6])/0.4)
        paper(im,90,520,990,1260,-1.2,tape=[260,820]); d=ImageDraw.Draw(im)
        d.text((W//2,700),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(118*cl(pv)),780),fill=INK,anchor="mm")
        d.text((W//2,850),"KANAL",font=F(FA,int(130*cl(pv))),fill=INK,anchor="mm")
        d.text((W//2,1000),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(84*cl(pv)),780),fill=RED,anchor="mm")
        d.rounded_rectangle([290,1110,790,1185],38,fill=INK); d.text((W//2,1148),"GAMING FACTS & NEWS",font=F(FB,34),fill=PAP,anchor="mm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,224
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,140)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,2.0,4.5,7.0,9.4,10.5,12.6,14.5,16.9,18.8,20.2,21.8,23.0,25.0,25.6,27.5]
    sheet=Image.new("RGB",(W//4*8,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%8)*W//4,(k//8)*H//4))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
