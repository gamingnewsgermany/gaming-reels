# Vorlage "Optionsmenü/Kamera-Einstellungen" (Graphit/Elektro-Cyan/Hot-Orange): Spiel-Pausenmenü mit Tabs,
# ausgegrauter Toggle "Ego-Perspektive", Fernglas-/Zielfernrohr-Maske, Zeitstrahl 2013→2014, Entweder-oder.
# Aufruf: python3 optionsmenue.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"; FS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG=(16,18,24); PAN=(28,32,42); PAN2=(40,46,60); CY=(0,225,255); OR=(255,118,38); WH=(255,255,255); GR=(130,140,160); DK=(8,9,12)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,3.88,8.2,12.3,19.88,23.87]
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
def load(n,tint,amt,br,con=1.1,w=1100):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(im).enhance(con); im=Image.blend(im,Image.new("RGB",im.size,tint),amt)
    im=ImageEnhance.Brightness(im).enhance(br); r=w*1.5/im.width
    return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"cou":load("couch_gamer.png",(0,90,120),0.22,1.0),"sky":load("skyline.png",(20,60,80),0.18,1.05),"con":load("controller.png",(120,50,10),0.2,1.0)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
BGI=Image.new("RGB",(W,H),BG); bd=ImageDraw.Draw(BGI)
for y in range(0,H,6): bd.line([(0,y),(W,y)],fill=(19,21,28))
for x in range(0,W,90): bd.line([(x,0),(x,H)],fill=(22,25,33))
def header(d,t,tab):
    d.rectangle([0,0,W,240],fill=DK); d.line([(0,238),(W,238)],fill=CY,width=4)
    d.text((60,40),"PAUSE",font=F(FA,70),fill=WH,anchor="lt")
    d.text((290,58),"· EINSTELLUNGEN",font=F(FM,40),fill=GR,anchor="lt")
    tabs=["ANZEIGE","KAMERA","AUDIO","STEUERUNG"]; x=60
    for k,tb in enumerate(tabs):
        f=F(FB,30); w=d.textlength(tb,font=f)
        if k==tab: d.rounded_rectangle([x-16,150,x+w+16,206],12,fill=CY); d.text((x,178),tb,font=f,fill=DK,anchor="lm")
        else: d.text((x,178),tb,font=f,fill=GR,anchor="lm")
        x+=w+60
def pill(d,txt,cx,y,bg,fg,size=56,maxw=960):
    f=fit(d,txt,FB,size,maxw-70); bw=d.textlength(txt,font=f)+70
    d.rounded_rectangle([cx-bw/2+6,y+8,cx+bw/2+6,y+108],50,fill=DK); d.rounded_rectangle([cx-bw/2,y,cx+bw/2,y+100],50,fill=bg)
    d.text((cx,y+50),txt,font=f,fill=fg,anchor="mm")
def stamp(im,text,col,cx,cy,ang,sc,w=760,h=180,size=110):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rounded_rectangle([10,10,w+29,h+29],20,outline=col+(240,),width=14)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-70),fill=col+(245,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC); s=max(0.05,sc)
    tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def toggle(d,y,label,state,col,t_on=None,t=0,locked=False):
    d.rounded_rectangle([60,y,1020,y+130],22,fill=PAN,outline=PAN2,width=3)
    d.text((100,y+65),label,font=fit(d,label,FB,44,560),fill=GR if locked else WH,anchor="lm")
    x0=800; d.rounded_rectangle([x0,y+35,x0+170,y+95],30,fill=col if state else (60,64,78))
    kx=x0+140 if state else x0+30; d.ellipse([kx-24,y+41,kx+24,y+89],fill=WH)
    if locked: d.text((x0-50,y+65),"🔒",font=F(FS,40),fill=OR,anchor="mm"); d.text((x0-60,y+65),"",font=F(FS,10))
def lock(d,cx,cy,s=1.0,col=OR):
    d.rounded_rectangle([cx-26*s,cy-6*s,cx+26*s,cy+34*s],6*s,fill=col)
    d.arc([cx-18*s,cy-34*s,cx+18*s,cy+6*s],180,360,fill=col,width=int(8*s))
def frame(t):
    i=seg(t); im=BGI.copy(); d=ImageDraw.Draw(im)
    header(d,t,1)
    if i==0:
        k=t/3.9; im.paste(crop("cou",0.55-0.06*k,0.45,0.4,960,520),(60,280)); d=ImageDraw.Draw(im)
        d.rectangle([60,280,1020,800],outline=CY,width=5)
        d.rounded_rectangle([60,840,1020,990],22,fill=PAN,outline=OR,width=4)
        d.text((100,915),"EGO-PERSPEKTIVE",font=F(FB,50),fill=GR,anchor="lm")
        lock(d,800,900,1.1); d.text((990,915),"N/V",font=F(FA,60),fill=OR,anchor="rm")
        d.text((60,1040),"KEIN EGO-MODUS",font=fit(d,"KEIN EGO-MODUS",FA,170,960),fill=WH,anchor="lt",stroke_width=4,stroke_fill=DK)
        d.text((60,1240),"IN GTA VI",font=F(FA,170),fill=CY,anchor="lt",stroke_width=4,stroke_fill=DK)
        if t>3.0: stamp(im,"GUT SO!",OR,W//2,1590,-6,pop((t-3.0)/0.3)*0.95)
    elif i==1:
        d.text((60,290),"ROCKSTAR NORTH",font=F(FA,96),fill=CY,anchor="lt")
        d.text((60,410),"zum Launch-Fokus:",font=F(FM,46),fill=GR,anchor="lt")
        k=(t-S[1])/4.3
        im.paste(crop("con",0.5-0.06*k,0.5,0.5,960,420),(60,500)); d=ImageDraw.Draw(im)
        d.rectangle([60,500,1020,920],outline=OR,width=5)
        bars=[("THIRD-PERSON-ANIMATIONEN",1.0,CY,4.6),("EGO-MODUS",0.0,OR,5.6)]
        for kk,(lab,v,col,ts) in enumerate(bars):
            y=990+kk*260; p=ease((t-ts)/0.8)
            d.text((60,y),lab,font=fit(d,lab,FB,50,960),fill=WH,anchor="lt")
            d.rounded_rectangle([60,y+80,1020,y+170],20,fill=PAN)
            if v*p>0: d.rounded_rectangle([60,y+80,60+int(960*v*p),y+170],20,fill=col)
            d.text((990,y+125),f"{int(100*v*p)} %" if v else "0 %",font=F(FA,64),fill=DK if v*p>0.9 else WH,anchor="rm")
        d.text((W//2,1560),"lt. Rob Nelson, Rockstar North (via Vice)",font=F(FM,34),fill=GR,anchor="mm")
        d.text((W//2,1610),"Balken = Symbolbild",font=F(FM,28),fill=(90,98,115),anchor="mm")
    elif i==2:
        # Fernglas-Maske über Skyline
        k=(t-S[2])/4.1; view=crop("sky",0.42-0.05*k,0.2+0.5*k,0.5,960,620)
        m=Image.new("L",(960,620),0); md=ImageDraw.Draw(m)
        md.ellipse([30,40,500,580],fill=255); md.ellipse([460,40,930,580],fill=255)
        box=Image.new("RGB",(960,620),DK); box.paste(view,(0,0),m.filter(ImageFilter.GaussianBlur(6)))
        im.paste(box,(60,290)); d=ImageDraw.Draw(im)
        d.line([(265,600),(305,600)],fill=CY,width=3); d.line([(285,580),(285,620)],fill=CY,width=3)
        d.text((60,950),"EGO-SICHT NUR BEI:",font=fit(d,"EGO-SICHT NUR BEI:",FA,110,960),fill=WH,anchor="lt")
        rows=[("ZIELEN",9.3),("UMSCHAUEN",10.2),("FERNGLAS",11.1)]
        for kk,(lab,ts) in enumerate(rows):
            y=1120+kk*160; pv=pop((t-ts)/0.3)
            if pv<=0: continue
            d.rounded_rectangle([60,y,1020,y+130],22,fill=PAN,outline=CY,width=3)
            d.text((110,y+65),lab,font=F(FA,int(74*cl(pv))),fill=WH,anchor="lm")
            d.text((960,y+65),"✔",font=F(FS,int(80*cl(pv))),fill=CY,anchor="mm")
    elif i==3:
        d.text((W//2,420),"UND GTA V?",font=F(FA,170),fill=OR,anchor="mm")
        # Zeitstrahl
        y=760; d.line([(120,y),(960,y)],fill=GR,width=8)
        pts=[(160,"SEPT. 2013","Release PS3/360","OHNE EGO",13.5,OR),(920,"NOV. 2014","PS4/Xbox One","MIT EGO",16.0,CY)]
        for x,a,b,c,ts,col in pts:
            pv=pop((t-ts)/0.3)
            if pv<=0: d.ellipse([x-18,y-18,x+18,y+18],outline=GR,width=5); continue
            d.ellipse([x-26,y-26,x+26,y+26],fill=col)
            ax="la" if x<500 else "ra"
            d.text((x if x<500 else x,y-150),a,font=F(FA,int(80*cl(pv))),fill=WH,anchor="ls" if x<500 else "rs")
            d.text((x,y+60),b,font=F(FM,40),fill=GR,anchor=ax)
            d.text((x,y+120),c,font=F(FB,44),fill=col,anchor=ax)
        if t>16.4:
            p=ease((t-16.4)/1.2); d.line([(160,y),(160+760*p,y)],fill=CY,width=10)
        if t>17.2:
            pv=pop((t-17.2)/0.35)
            d.text((W//2,1180),"+14",font=F(FA,int(300*cl(pv))),fill=CY,anchor="mm")
            d.text((W//2,1380),"MONATE SPÄTER",font=F(FA,int(110*cl(pv))),fill=WH,anchor="mm")
        if t>18.5: stamp(im,"NACHGELIEFERT",OR,W//2,1640,-5,pop((t-18.5)/0.3)*0.9,w=820,h=160,size=100)
    elif i==4:
        k=(t-S[4])/4.2; im.paste(crop("cou",0.5,0.2+0.5*k,0.6,960,500),(60,280)); d=ImageDraw.Draw(im)
        d.rectangle([60,280,1020,780],outline=CY,width=5)
        d.text((W//2,880),"DEINE MEINUNG?",font=F(FA,130),fill=WH,anchor="mm")
        for kk,(lab,sub,col,fg,ts) in enumerate([("RÜCKSCHRITT","Ego-Modus muss her",OR,DK,20.4),("VÖLLIG EGAL","Third Person reicht",CY,DK,21.3)]):
            y=1020+kk*280; pv=pop((t-ts)/0.32)
            if pv<=0: d.rounded_rectangle([60,y,1020,y+230],30,outline=GR,width=4); continue
            d.rounded_rectangle([68,y+10,1028,y+240],30,fill=DK); d.rounded_rectangle([60,y,1020,y+230],30,fill=col)
            d.text((W//2,y+90),lab,font=F(FA,int(110*cl(pv))),fill=fg,anchor="mm")
            d.text((W//2,y+180),sub,font=F(FM,42),fill=fg,anchor="mm")
        if t>22.5: pill(d,"↓ SCHREIB'S IN DIE KOMMENTARE",W//2,1600,WH,DK,48)
    else:
        pv=pop((t-S[5])/0.4)
        d.rounded_rectangle([90,420,990,1340],40,fill=PAN,outline=CY,width=5)
        d.text((W//2,540),"► WEITERSPIELEN",font=F(FB,44),fill=CY,anchor="mm")
        d.text((W//2,720),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(150*cl(pv)),780),fill=WH,anchor="mm")
        d.text((W//2,900),"KANAL",font=F(FA,int(160*cl(pv))),fill=WH,anchor="mm")
        d.text((W//2,1080),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(115*cl(pv)),780),fill=OR,anchor="mm")
        d.rounded_rectangle([290,1190,790,1265],38,fill=DK); d.text((W//2,1228),"GAMING FACTS & NEWS",font=F(FB,34),fill=WH,anchor="mm")
        pill(d,"RÜCKSCHRITT oder EGAL? → Kommentare",W//2,1460,OR,DK,46)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,254
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,140)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,3.3,5.0,7.5,9.5,11.8,13.0,16.5,17.8,19.2,20.6,22.8,24.5,26.2]
    sheet=Image.new("RGB",(W//4*7,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%7)*W//4,(k//7)*H//4))
    sheet.save(PREV); frame(3.5).save(PREV.replace(".png","_hook.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
