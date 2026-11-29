# Vorlage "Grabstein/R.I.P." (Nacht-Schiefer/Moosgrün/Knochenweiß/Kerzen-Orange): Nebel, Grabstein mit Gravur,
# flackernde Kerze, Sterbeliste mit Durchstreichen, KEIN-WITZ-Stempel, Ersatz-Karten, JA/NEIN-Buttons.
# Aufruf: python3 grabstein.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"; FS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG=(17,22,30); BG2=(28,36,46); STONE=(96,104,112); STONE2=(70,77,86); BONE=(238,232,216); MOSS=(126,200,110); OR=(255,128,40); RED=(232,64,64); GR=(150,158,166); WH=(255,255,255)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,3.25,5.12,9.6,12.15,16.2,21.75,22.95]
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
def prep(n,col,ctr,tint,a,br,w):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(col)).enhance(ctr)).enhance(br)
    im=Image.blend(im,Image.new("RGB",im.size,tint),a)
    r=w*1.5/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"sk":prep("router.png",0.55,1.2,MOSS,0.18,1.15,1080),"con":prep("controller.png",0.9,1.1,OR,0.12,1.1,960),"cou":prep("couch_gamer.png",0.8,1.1,(60,90,140),0.2,1.15,960)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
_M={}
def mask(pw,ph,r=30):
    k=(pw,ph)
    if k not in _M:
        m=Image.new("L",(pw,ph),0); ImageDraw.Draw(m).rounded_rectangle([0,0,pw-1,ph-1],r,fill=255); _M[k]=m
    return _M[k]
# Nebel-Ebene einmal vorrendern
FOG=Image.new("L",(W*2,520),0); fd=ImageDraw.Draw(FOG)
import random; random.seed(7)
for _ in range(60):
    x=random.randint(0,W*2); y=random.randint(80,440); r=random.randint(90,220); fd.ellipse([x-r*2,y-r//2,x+r*2,y+r//2],fill=random.randint(18,40))
FOG=FOG.filter(ImageFilter.GaussianBlur(40))
def fog(im,t,y):
    off=int(t*40)%W; part=FOG.crop((off,0,off+W,520))
    col=Image.new("RGB",(W,520),(190,205,215)); im.paste(col,(0,y),part)
def stamp(im,text,col,cx,cy,ang,sc,w=760,h=200,size=110):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rectangle([10,10,w+29,h+29],fill=(17,22,30,225),outline=col,width=14)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-60),fill=col,anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC)
    s=max(0.05,sc); tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def tomb(d,cx,top,w,h,sc=1.0):
    w=int(w*sc); h=int(h*sc); x0=cx-w//2; x1=cx+w//2; r=w//2
    d.rectangle([x0+14,top+r+14,x1+14,top+h+14],fill=(8,10,14)); d.pieslice([x0+14,top+14,x1+14,top+w+14],180,360,fill=(8,10,14))
    d.rectangle([x0,top+r,x1,top+h],fill=STONE); d.pieslice([x0,top,x1,top+w],180,360,fill=STONE)
    d.arc([x0+24,top+24,x1-24,top+w-24],180,360,fill=STONE2,width=8)
    d.line([(x0+24,top+r),(x0+24,top+h-30)],fill=STONE2,width=8); d.line([(x1-24,top+r),(x1-24,top+h-30)],fill=STONE2,width=8)
    # Risse
    d.line([(x1-90,top+r+40),(x1-130,top+r+120),(x1-110,top+r+190)],fill=STONE2,width=5)
    return x0,x1
def candle(d,cx,by,t):
    d.rounded_rectangle([cx-26,by-120,cx+26,by],8,fill=BONE)
    fl=1+0.15*math.sin(t*23)+0.1*math.sin(t*37)
    d.ellipse([cx-60*fl,by-200-50*fl,cx+60*fl,by-140+20*fl],fill=(80,50,20))
    d.ellipse([cx-18*fl,by-185-30*fl,cx+18*fl,by-125],fill=OR); d.ellipse([cx-8,by-160,cx+8,by-130],fill=(255,230,140))
def header(d,t):
    d.rectangle([0,0,W,230],fill=(10,13,18))
    d.text((60,62),"R.I.P.",font=F(FA,70),fill=OR,anchor="lt")
    d.text((290,70),"BATTLE PASS",font=F(FA,60),fill=BONE,anchor="lt")
    d.text((62,160),"skate. · EA · UPDATE 0.33.1",font=F(FO,32),fill=GR,anchor="lt")
    for k in range(3):
        a=0.5+0.5*math.sin(t*4+k)
        d.ellipse([W-90-k*46,92,W-62-k*46,120],fill=tuple(int(MOSS[j]*a+BG[j]*(1-a)) for j in range(3)))
    d.line([(0,228),(W,228)],fill=MOSS,width=4)
LIST=[(6.45,"SEASONS"),(7.35,"SKATE.PASS / PREMIUM PASS"),(8.35,"TIX-WÄHRUNG")]
def frame(t):
    i=seg(t); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for yy in range(230,H,6):
        k=(yy-230)/(H-230); d.line([(0,yy),(W,yy)],fill=tuple(int(BG[j]+(BG2[j]-BG[j])*k) for j in range(3)),width=6)
    header(d,t)
    if i==0:
        k=t/3.3; im.paste(crop("sk",0.55-0.07*k,0.3+0.1*k,0.55,960,700),(60,290),mask(960,700)); d=ImageDraw.Draw(im)
        d.rounded_rectangle([60,290,1020,990],30,outline=MOSS,width=5)
        bx,by=640,820; d.rounded_rectangle([bx+8,by+10,bx+348,by+150],24,fill=(0,0,0)); d.rounded_rectangle([bx,by,bx+340,by+140],24,fill=BONE)
        d.text((bx+170,by+72),"† 1.12.",font=F(FA,72),fill=BG,anchor="mm")
        d.text((60,1040),"DER BATTLE PASS",font=fit(d,"DER BATTLE PASS",FA,130,960),fill=BONE,anchor="lt")
        d.text((60,1200),"IST TOT –",font=F(FA,150),fill=RED,anchor="lt")
        txt="UND DAS IST GUT SO!"; f=F(FA,60); bw=d.textlength(txt,font=f)+70
        d.rounded_rectangle([60,1420,60+bw,1530],55,fill=MOSS); d.text((60+bw/2,1475),txt,font=f,fill=BG,anchor="mm")
    elif i==1:
        fog(im,t,1150); d=ImageDraw.Draw(im)
        pv=ease((t-S[1])/0.5); top=380+int((1-pv)*300)
        x0,x1=tomb(d,W//2,top,720,1000)
        d.text((W//2,top+250),"R.I.P.",font=F(FA,130),fill=BONE,anchor="mm")
        d.text((W//2,top+420),"BATTLE",font=F(FA,104),fill=BONE,anchor="mm")
        d.text((W//2,top+540),"PASS",font=F(FA,104),fill=BONE,anchor="mm")
        d.text((W//2,top+680),"bei skate.",font=F(FM,52),fill=(220,224,228),anchor="mm")
        d.text((W//2,top+770),"† 1. DEZEMBER 2026",font=F(FO,40),fill=OR,anchor="mm")
        d.rectangle([0,1480,W,H],fill=(14,18,24)); fog(im,t*1.3+5,1380); d=ImageDraw.Draw(im)
        candle(d,170,1560,t); candle(d,910,1560,t+0.7)
        if t>4.0:
            txt="EA SCHMEISST IHN RAUS"; f=fit(d,txt,FA,64,900); bw=d.textlength(txt,font=f)+70
            d.rounded_rectangle([W//2-bw/2,1640,W//2+bw/2,1750],55,fill=RED); d.text((W//2,1695),txt,font=f,fill=WH,anchor="mm")
    elif i==2:
        d.text((60,300),"AB 1. DEZEMBER",font=F(FO,46),fill=OR,anchor="lt")
        d.text((60,370),"STIRBT:",font=F(FA,150),fill=BONE,anchor="lt")
        for k,(ts,lab) in enumerate(LIST):
            y=620+k*270; pv=pop((t-ts)/0.35)
            if pv<=0:
                d.rounded_rectangle([60,y,1020,y+220],26,outline=STONE2,width=4); continue
            d.rounded_rectangle([68,y+10,1028,y+230],26,fill=(6,8,12)); d.rounded_rectangle([60,y,1020,y+220],26,fill=STONE)
            d.text((130,y+110),"✝",font=F(FS,int(90*cl(pv))),fill=BONE,anchor="mm")
            f=fit(d,lab,FA,int(76*cl(pv)),760); d.text((210,y+110),lab,font=f,fill=BONE,anchor="lm")
            sp=ease((t-ts-0.3)/0.4)
            if sp>0:
                lw=d.textlength(lab,font=f); d.line([(200,y+114),(200+int((lw+20)*sp),y+106)],fill=RED,width=14)
        if t>8.9:
            d.text((W//2,1530),"KEIN PASS. KEINE SEASONS.",font=fit(d,"KEIN PASS. KEINE SEASONS.",FA,64,960),fill=MOSS,anchor="mm")
        fog(im,t,1450)
    elif i==3:
        fog(im,t,1250); d=ImageDraw.Draw(im)
        d.text((W//2,560),"JA, RICHTIG",font=F(FA,120),fill=BONE,anchor="mm")
        d.text((W//2,710),"GEHÖRT:",font=F(FA,120),fill=BONE,anchor="mm")
        if t>11.35:
            pv=pop((t-11.35)/0.35); d.text((W//2,1000),"EA.",font=F(FA,int(340*cl(pv))),fill=OR,anchor="mm")
        else:
            d.text((W//2,1000),"…",font=F(FA,200),fill=STONE,anchor="mm")
        if t>11.75: stamp(im,"KEIN WITZ!",RED,W//2,1400,-6,pop((t-11.75)/0.3)*0.85)
    elif i==4:
        k=(t-S[4])/4; im.paste(crop("con",0.6-0.08*k,0.4,0.45+0.1*k,960,560),(60,290),mask(960,560)); d=ImageDraw.Draw(im)
        d.rounded_rectangle([60,290,1020,850],30,outline=OR,width=5)
        d.text((60,900),"STATTDESSEN:",font=F(FA,96),fill=BONE,anchor="lt")
        for k2,(ts,a,b,col) in enumerate([(12.55,"LAUFENDE UPDATES","statt Seasons",MOSS),(14.2,"KOSMETIK ÜBER BOUNTIES","erspielen statt Pass",OR)]):
            y=1060+k2*270; pv=pop((t-ts)/0.35)
            if pv<=0: continue
            d.rounded_rectangle([68,y+10,1028,y+230],26,fill=(6,8,12)); d.rounded_rectangle([60,y,1020,y+220],26,fill=BG2,outline=col,width=6)
            d.text((120,y+80),a,font=fit(d,a,FA,int(70*cl(pv)),860),fill=col,anchor="lm")
            d.text((122,y+165),b,font=F(FM,44),fill=GR,anchor="lm")
        d.text((60,1640),"lt. EA / Update 0.33.1",font=F(FM,34),fill=GR,anchor="lt")
    elif i==5:
        k=(t-S[5])/5.5; im.paste(crop("cou",0.6-0.07*k,0.3+0.3*k,0.4,960,460),(60,290),mask(960,460)); d=ImageDraw.Draw(im)
        d.rounded_rectangle([60,290,1020,750],30,outline=MOSS,width=5)
        d.text((60,800),"SOLLEN FORTNITE,",font=fit(d,"SOLLEN FORTNITE,",FA,104,960),fill=BONE,anchor="lt")
        d.text((60,930),"COD & CO.",font=F(FA,104),fill=BONE,anchor="lt")
        d.text((60,1060),"NACHZIEHEN?",font=F(FA,104),fill=OR,anchor="lt")
        if t>19.65:
            p=ease((t-19.65)/0.35); d.rounded_rectangle([60,1230,1020,1330],50,fill=BONE)
            d.text((W//2,1280),"BATTLE PASS ABSCHAFFEN?",font=fit(d,"BATTLE PASS ABSCHAFFEN?",FA,int(58*cl(p)),900),fill=BG,anchor="mm")
        for k2,(lab,col,ts) in enumerate([("JA",MOSS,20.45),("NEIN",RED,20.95)]):
            pv=pop((t-ts)/0.3)
            if pv<=0: continue
            x=80+k2*480; w,h=440,190
            d.rounded_rectangle([x+8,1400+10,x+w+8,1400+h+10],30,fill=(0,0,0)); d.rounded_rectangle([x,1400,x+w,1400+h],30,fill=col)
            d.text((x+w/2,1400+h/2),lab,font=F(FA,int(100*cl(pv))),fill=BG if col==MOSS else WH,anchor="mm")
    elif i==6:
        d.text((W//2,520),"BATTLE PASS",font=F(FA,120),fill=BONE,anchor="mm")
        d.text((W//2,670),"ABSCHAFFEN?",font=F(FA,120),fill=OR,anchor="mm")
        for k2,(lab,col) in enumerate([("JA",MOSS),("NEIN",RED)]):
            x=80+k2*480; w,h=440,190
            d.rounded_rectangle([x+8,850+10,x+w+8,850+h+10],30,fill=(0,0,0)); d.rounded_rectangle([x,850,x+w,850+h],30,fill=col)
            d.text((x+w/2,850+h/2),lab,font=F(FA,100),fill=BG if col==MOSS else WH,anchor="mm")
        pv=pop((t-S[6])/0.35)
        d.rounded_rectangle([140,1160,940,1290],65,fill=BONE); d.text((W//2,1225),"Ab in die Kommentare!",font=F(FB,int(56*cl(pv))),fill=BG,anchor="mm")
        fog(im,t,1400)
    else:
        fog(im,t,1250); d=ImageDraw.Draw(im)
        pv=pop((t-S[7])/0.4)
        tomb(d,W//2,420,820,900)
        d.text((W//2,760),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(110*cl(pv)),640),fill=BONE,anchor="mm")
        d.text((W//2,890),"KANAL",font=F(FA,int(110*cl(pv))),fill=BONE,anchor="mm")
        d.text((W//2,1030),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(76*cl(pv)),640),fill=OR,anchor="mm")
        d.rounded_rectangle([290,1140,790,1215],38,fill=MOSS); d.text((W//2,1178),"GAMING FACTS & NEWS",font=F(FB,34),fill=BG,anchor="mm")
        candle(d,150,1600,t); candle(d,930,1600,t+0.5)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,250
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,130)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,2,4.4,6.2,7.8,9.2,10.5,12.0,13.5,15.5,17.5,19.9,21.3,22.3,23.5,25.0]
    sheet=Image.new("RGB",(W//4*8,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%8)*W//4,(k//8)*H//4))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
