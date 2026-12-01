# Vorlage "Weinkarte/Weinkeller" (Burgunder/Creme/Gold): Weinetikett "Jahrgang 2020", hochzählendes Preisschild,
# Regal mit NIRGENDS-Stempel, Wertkurve (früher billiger / heute teurer), Weinglas, Entweder-oder, Endkarte.
# Aufruf: python3 weinkarte.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FC="/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
FI="/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BG=(46,10,22); BG2=(66,16,32); BUR=(128,24,48); CR=(246,234,212); GO=(222,178,92); GO2=(255,214,120); DK=(22,5,11); GR=(170,140,140)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,3.4,8.3,11.3,15.8,18.45,22.7,27.2]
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
IM={"con":load("controller.png",(120,20,40),0.28,1.0),"reg":load("spieleregal.png",(110,30,40),0.3,0.95),"geld":load("neon_geld.png",(140,90,30),0.25,1.0)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
# Hintergrund: Vignette + feine Ornament-Rauten
BGI=Image.new("RGB",(W,H),BG); bd=ImageDraw.Draw(BGI)
for y in range(0,H,80):
    for x in range((y//80)%2*40,W,80): bd.polygon([(x,y-6),(x+6,y),(x,y+6),(x-6,y)],fill=(56,13,27))
vg=Image.new("L",(W,H),0); ImageDraw.Draw(vg).ellipse([-300,-200,W+300,H+200],fill=255); vg=vg.filter(ImageFilter.GaussianBlur(160))
BGI=Image.composite(BGI,Image.new("RGB",(W,H),DK),vg)
def frame_box(d,x0,y0,x1,y1,col=GO,w=5):
    d.rectangle([x0,y0,x1,y1],outline=col,width=w); d.rectangle([x0+14,y0+14,x1-14,y1-14],outline=col,width=2)
    for cx,cy in [(x0,y0),(x1,y0),(x0,y1),(x1,y1)]: d.polygon([(cx,cy-16),(cx+16,cy),(cx,cy+16),(cx-16,cy)],fill=col)
def header(d):
    d.text((W//2,120),"— LA CARTE DES CONSOLES —",font=F(FC,40),fill=GO,anchor="mm")
    d.line([(160,165),(920,165)],fill=GO,width=2)
def stamp(im,text,col,cx,cy,ang,sc,w=760,h=180,size=110):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rounded_rectangle([10,10,w+29,h+29],20,outline=col+(240,),width=14)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-70),fill=col+(245,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC); s=max(0.05,sc)
    tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def pill(d,txt,cx,y,bg,fg,size=50,maxw=960):
    f=fit(d,txt,FB,size,maxw-70); bw=d.textlength(txt,font=f)+70
    d.rounded_rectangle([cx-bw/2+6,y+8,cx+bw/2+6,y+98],46,fill=DK); d.rounded_rectangle([cx-bw/2,y,cx+bw/2,y+90],46,fill=bg)
    d.text((cx,y+45),txt,font=f,fill=fg,anchor="mm")
def eur(v): return f"{int(v)},{int(round((v-int(v))*100)):02d} €"
def glass(d,cx,cy,s,fill):
    d.chord([cx-90*s,cy-120*s,cx+90*s,cy+60*s],0,180,fill=fill)
    d.arc([cx-90*s,cy-180*s,cx+90*s,cy+60*s],0,180,fill=CR,width=int(6*s))
    d.line([(cx-90*s,cy-60*s),(cx-90*s,cy-150*s)],fill=CR,width=int(6*s)); d.line([(cx+90*s,cy-60*s),(cx+90*s,cy-150*s)],fill=CR,width=int(6*s))
    d.line([(cx,cy+60*s),(cx,cy+190*s)],fill=CR,width=int(8*s)); d.ellipse([cx-70*s,cy+180*s,cx+70*s,cy+205*s],fill=CR)
def frame(t):
    i=seg(t); im=BGI.copy(); d=ImageDraw.Draw(im)
    header(d)
    if i==0:
        k=t/3.4; im.paste(crop("con",0.5-0.06*k,0.5,0.45,900,560),(90,240)); d=ImageDraw.Draw(im)
        frame_box(d,90,240,990,800)
        d.text((W//2,900),"6 JAHRE ALT",font=fit(d,"6 JAHRE ALT",FA,200,940),fill=CR,anchor="mm",stroke_width=4,stroke_fill=DK)
        d.text((W//2,1120),"+50 % TEURER",font=fit(d,"+50 % TEURER",FA,200,940),fill=GO2,anchor="mm",stroke_width=4,stroke_fill=DK)
        d.text((W//2,1270),"PS5 Digital · 2020 vs. heute (UVP)",font=F(FI,52),fill=CR,anchor="mm")
        if t>1.5: stamp(im,"TEURER STATT BILLIGER",GO2,W//2,1520,-6,pop((t-1.5)/0.3)*0.95,w=900,h=170,size=96)
    elif i==1:
        # Weinetikett
        pv=pop((t-S[1])/0.35)
        d.rounded_rectangle([140,260,940,1300],30,fill=CR); frame_box(d,170,290,910,1270,col=BUR,w=6)
        d.text((W//2,400),"GRAND CRU",font=F(FI,56),fill=BUR,anchor="mm")
        d.text((W//2,530),"PS5",font=F(FA,int(200*cl(pv))),fill=DK,anchor="mm")
        d.text((W//2,680),"DIGITAL EDITION",font=F(FC,62),fill=DK,anchor="mm")
        d.line([(260,760),(820,760)],fill=BUR,width=3)
        d.text((W//2,830),"JAHRGANG",font=F(FC,48),fill=BUR,anchor="mm")
        d.text((W//2,940),"2020",font=F(FA,140),fill=BUR,anchor="mm")
        if t>4.8:
            p2=pop((t-4.8)/0.3); d.text((W//2,1080),"Startpreis",font=F(FI,52),fill=DK,anchor="mm")
            d.text((W//2,1180),"399,99 €",font=F(FA,int(120*cl(p2))),fill=DK,anchor="mm")
        d.text((W//2,1400),"Launch Nov. 2020 (Deutschland)",font=F(FI,44),fill=GR,anchor="mm")
        if t>6.4: stamp(im,"DAMALS",GO2,780,1600,8,pop((t-6.4)/0.3)*0.8,w=560,h=160,size=110)
    elif i==2:
        d.text((W//2,330),"HEUTE",font=F(FA,190),fill=CR,anchor="mm")
        p=ease((t-9.0)/1.4); v=399.99+200*p
        d.rounded_rectangle([110,500,970,900],40,fill=GO); d.rounded_rectangle([130,520,950,880],30,outline=DK,width=4)
        d.ellipse([160,680,200,720],fill=BG)
        d.text((575,700),eur(v),font=fit(d,"599,99 €",FA,230,700),fill=DK,anchor="mm")
        d.text((W//2,960),"UVP PS5 Digital · seit 2. April 2026",font=F(FI,48),fill=CR,anchor="mm")
        if t>10.2:
            pv=pop((t-10.2)/0.35)
            gl=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(gl)
            gd.text((W//2,1250),"+50 %",font=F(FA,int(330*cl(pv))),fill=GO2+(200,),anchor="mm")
            im=im.convert("RGBA"); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26))); im=im.convert("RGB"); d=ImageDraw.Draw(im)
            d.text((W//2,1250),"+50 %",font=F(FA,int(330*cl(pv))),fill=GO2,anchor="mm",stroke_width=5,stroke_fill=DK)
            d.text((W//2,1490),"+200 € in 6 Jahren",font=F(FC,70),fill=CR,anchor="mm")
    elif i==3:
        d.text((W//2,300),"BLACK FRIDAY 2026",font=fit(d,"BLACK FRIDAY 2026",FA,150,960),fill=GO2,anchor="mm")
        k=(t-S[3])/4.5; im.paste(crop("reg",0.55-0.08*k,0.3+0.3*k,0.5,900,560),(90,420)); d=ImageDraw.Draw(im)
        frame_box(d,90,420,990,980)
        d.text((W//2,1100),"PS5 ZUM UVP?",font=F(FA,140),fill=CR,anchor="mm")
        if t>13.0: stamp(im,"NIRGENDS",(235,70,70),W//2,1330,-7,pop((t-13.0)/0.3)*1.0,w=760,h=200,size=150)
        d.text((W//2,1560),"lt. PC Games Hardware, 28.11.2026",font=F(FI,46),fill=GR,anchor="mm")
    elif i==4:
        d.text((W//2,300),"AUF EBAY",font=F(FA,170),fill=CR,anchor="mm")
        d.text((W//2,430),"Drittanbieter, teils um die",font=F(FI,56),fill=GR,anchor="mm")
        k=(t-S[4])/2.7; im.paste(crop("geld",0.6-0.08*k,0.5,0.5,900,420),(90,500)); d=ImageDraw.Draw(im)
        frame_box(d,90,500,990,920)
        p=ease((t-16.0)/1.0); v=int(399+401*p)
        d.text((W//2,1120),f"{v} €",font=F(FA,280),fill=GO2,anchor="mm",stroke_width=5,stroke_fill=DK)
        if t>17.2: stamp(im,"DOPPELT SO VIEL WIE 2020",(235,70,70),W//2,1450,5,pop((t-17.2)/0.3)*0.95,w=940,h=170,size=88)
    elif i==5:
        d.text((W//2,290),"PREISKURVE",font=F(FA,130),fill=CR,anchor="mm")
        x0,x1,y0,y1=130,950,420,1000
        d.rectangle([x0-20,y0-20,x1+20,y1+20],fill=BG2); d.line([(x0,y1),(x1,y1)],fill=GR,width=4); d.line([(x0,y0),(x0,y1)],fill=GR,width=4)
        d.text((x0,y1+50),"LAUNCH",font=F(FB,32),fill=GR,anchor="lm"); d.text((x1,y1+50),"+6 JAHRE",font=F(FB,32),fill=GR,anchor="rm")
        p1=ease((t-18.5)/1.4)
        pts1=[(x0+(x1-x0)*u,y0+170+330*u**0.7) for u in [j/40*p1 for j in range(41)]]
        if p1>0: d.line(pts1,fill=GR,width=10); d.text((x1-10,y1-60),"FRÜHER",font=F(FA,60),fill=GR,anchor="rm")
        if t>20.5:
            p2=ease((t-20.5)/1.3)
            pts2=[(x0+(x1-x0)*u,y0+170-150*u**1.6) for u in [j/40*p2 for j in range(41)]]
            d.line(pts2,fill=GO2,width=14); d.text((x0+20,y0+20),"HEUTE",font=F(FA,60),fill=GO2,anchor="lt")
        d.text((W//2,1110),"Kurven = Symbolbild",font=F(FI,40),fill=GR,anchor="mm")
        if t>21.0:
            pv=pop((t-21.0)/0.35); glass(d,250,1420,0.9*cl(pv),BUR)
            d.text((640,1330),"REIFT WIE",font=F(FA,int(120*cl(pv))),fill=CR,anchor="mm")
            d.text((640,1480),"WEIN",font=F(FA,int(170*cl(pv))),fill=GO2,anchor="mm")
    elif i==6:
        k=(t-S[6])/4.5; im.paste(crop("con",0.45,0.2+0.5*k,0.6,900,420),(90,240)); d=ImageDraw.Draw(im)
        frame_box(d,90,240,990,660)
        d.text((W//2,780),"DEINE WAHL?",font=F(FA,140),fill=CR,anchor="mm")
        for kk,(lab,sub,col,fg,ts) in enumerate([("JETZT KAUFEN","wird eh nicht billiger",GO,DK,23.8),("AUF PS6 WARTEN","Geld behalten",BUR,CR,25.4)]):
            y=900+kk*280; pv=pop((t-ts)/0.32)
            if pv<=0: d.rounded_rectangle([90,y,990,y+230],30,outline=GR,width=4); continue
            d.rounded_rectangle([98,y+10,998,y+240],30,fill=DK); d.rounded_rectangle([90,y,990,y+230],30,fill=col)
            d.text((W//2,y+90),lab,font=F(FA,int(110*cl(pv))),fill=fg,anchor="mm")
            d.text((W//2,y+180),sub,font=F(FI,48),fill=fg,anchor="mm")
        if t>26.0: pill(d,"↓ SCHREIB'S IN DIE KOMMENTARE",W//2,1520,CR,DK,46)
    else:
        pv=pop((t-S[7])/0.4)
        d.rounded_rectangle([110,400,970,1340],30,fill=CR); frame_box(d,140,430,940,1310,col=BUR,w=6)
        d.text((W//2,540),"SANTÉ!",font=F(FI,64),fill=BUR,anchor="mm")
        d.text((W//2,720),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(150*cl(pv)),720),fill=DK,anchor="mm")
        d.text((W//2,900),"KANAL",font=F(FA,int(160*cl(pv))),fill=DK,anchor="mm")
        d.text((W//2,1080),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(115*cl(pv)),720),fill=BUR,anchor="mm")
        d.text((W//2,1220),"GAMING FACTS & NEWS",font=F(FB,34),fill=DK,anchor="mm")
        pill(d,"KAUFEN oder WARTEN? → Kommentare",W//2,1460,GO,DK,44)
    im2=BGI.copy(); header(ImageDraw.Draw(im2)); im2.paste(im.crop((0,175,W,H-45)),(0,220)); im=im2
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,178
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,140)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,2.2,4.0,6.8,8.6,10.8,13.6,16.2,17.8,19.5,21.8,24.2,26.4,28.0]
    sheet=Image.new("RGB",(W//4*7,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%7)*W//4,(k//7)*H//4))
    sheet.save(PREV); frame(2.5).save(PREV.replace(".png","_hook.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
