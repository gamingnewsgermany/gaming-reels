# Vorlage "Japan-Charts / Hanko" (Washi-Creme/Sonnenrot/Tinte/Indigo): Sonnenkreis-Kopf, Wochen-Pill, Bildpanel,
# Hardware-Duell mit Zählern + wandernder Krone, Rangliste, Säulenvergleich, runde Hanko-Stempel, JA/NEIN-Siegel.
# Aufruf: python3 japan_charts.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
BG=(244,239,230); INK=(21,21,24); RD=(212,32,52); IN=(36,52,92); GY=(120,112,104); PAN=(226,218,204); WH=(255,255,255); GO=(222,170,40)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,2.5,6.35,12.65,17.45,22.65,27.45]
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
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.45)).enhance(1.15)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(10,10,20)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("arcade.png",(255,70,80),0.38),prep("spieleregal.png",(70,100,200),0.42),prep("controller.png",(230,40,60),0.4)]
PX,PY,PW,PH=60,400,960,520
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],28,fill=255)
# Hintergrund (Washi-Fasern) einmal vorberechnen
BGIM=Image.new("RGB",(W,H),BG); _d=ImageDraw.Draw(BGIM)
import random; random.seed(7)
for _ in range(260):
    y=random.randint(0,H); x=random.randint(-200,W); l=random.randint(60,320); c=random.randint(228,238)
    _d.line([(x,y),(x+l,y+random.randint(-3,3))],fill=(c,c-4,c-12),width=random.choice([1,1,2]))
_d.ellipse([720,90,1120,490],fill=(240,214,206))
def panel(t,i):
    k=0 if i<3 else (1 if i<5 else 2); im=IM[k]; t0=[0,S[3],S[5]][k]; p=min(1,(t-t0)/7)
    z=[1.0-0.16*p,0.84+0.14*p,1.0-0.12*p][k]
    cw=int(im.width*z*0.92); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.35+0.25*p,0.6-0.3*p,0.45][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.45,0.35,0.5][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def hanko(im,text,cx,cy,r,a,ang=-12,col=RD,size=None,sub=None):
    if a<=0: return
    D=2*r+20; s=Image.new("RGBA",(D,D),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.ellipse([10,10,D-10,D-10],fill=BG+(225,),outline=col+(255,),width=10); d.ellipse([26,26,D-26,D-26],outline=col+(255,),width=3)
    f=fit(d,text,FB,size or int(r*0.62),int(r*1.45))
    d.text((D//2,D//2-(14 if sub else 0)),text,font=f,fill=col+(255,),anchor="mm")
    if sub: d.text((D//2,D//2+int(r*0.42)),sub,font=fit(d,sub,FB,int(r*0.22),int(r*1.2)),fill=col+(255,),anchor="mm")
    sc=1.7-0.7*pop(a); s=s.resize((max(1,int(D*sc)),max(1,int(D*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def crown(d,cx,cy,sc,col=GO):
    w=80*sc; h=52*sc
    pts=[(cx-w/2,cy+h/2),(cx-w/2,cy-h/2),(cx-w/4,cy),(cx,cy-h/2-8*sc),(cx+w/4,cy),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2)]
    d.polygon(pts,fill=col,outline=INK); [d.ellipse([px-6*sc,py-6*sc,px+6*sc,py+6*sc],fill=RD) for px,py in pts[1:6:2]]
def duel(d,rows,p,y0,vmax):
    for k,(name,val,col) in enumerate(rows):
        y=y0+k*170
        d.text((60,y),name,font=F(FB,50),fill=INK,anchor="lm")
        d.rounded_rectangle([60,y+38,1020,y+108],18,fill=PAN)
        bw=int(960*val/vmax*p)
        if p>0: d.rounded_rectangle([60,y+38,60+max(40,bw),y+108],18,fill=col)
        d.text((1020,y),de(val*p),font=F(FA,64),fill=col,anchor="rm")
def head(im,d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.text((60,310),"JAPAN-CHARTS",font=F(FA,84),fill=INK,anchor="lm")
    d.rounded_rectangle([590,276,1020,344],34,fill=RD); d.text((805,310),"FAMITSU · KW 48",font=F(FB,38),fill=WH,anchor="mm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); head(im,d,t)
    pim=panel(t,i); im.paste(pim,(PX,PY),MASK); d.rounded_rectangle([PX,PY,PX+PW,PY+PH],28,outline=INK,width=6)
    d.rectangle([PX+PW-150,PY-8,PX+PW-30,PY+8],fill=RD)
    if i==0:
        d.text((W//2,1060),"JAPAN IST",font=F(FA,140),fill=INK,anchor="mm")
        f=fit(d,"GTA VI EGAL?",FA,170,960); d.text((W//2,1230),"GTA VI EGAL?",font=f,fill=RD,anchor="mm")
        d.text((W//2,1370),"Die neuen Wochen-Charts sind brutal.",font=F(FM,46),fill=GY,anchor="mm")
        hanko(im,"?!",880,PY+PH-110,105,1 if t<0.05 else pop(0.6+t/0.5),ang=-14)
        return im
    if i==1:
        p=ease((t-S[1])/1.2)
        d.text((60,1000),"VORWOCHE",font=F(FA,70),fill=GY,anchor="lm")
        duel(d,[("PS5-Familie",41472,IN),("Switch 2",36817,RD)],p,1100,45182)
        if p>0.9: crown(d,60+d.textlength("PS5-Familie",font=F(FB,50))+60,1094,0.9)
        hanko(im,"1 WOCHE",820,PY+PH//2,150,(t-S[1]-2.0)/0.35,ang=-10,sub="AN DER SPITZE")
        return im
    if i==2:
        p=ease((t-S[2]-0.6)/2.4); q=ease((t-S[2]-3.6)/1.6)
        d.text((60,1000),"KONSOLEN 23.–29.11.",font=F(FA,70),fill=INK,anchor="lm")
        duel(d,[("Switch 2",45182,RD),("PS5-Familie",41472-(41472-28169)*q,IN)],p,1100,45182)
        if p>0.95: crown(d,60+d.textlength("Switch 2",font=F(FB,50))+60,1094,0.9)
        hanko(im,"−32 %",830,PY+PH//2,135,(t-S[2]-5.0)/0.35,ang=12,col=IN,sub="PS5 ZUR VORWOCHE")
        d.text((60,1480),"Verkaufte Geräte laut Famitsu",font=F(FM,38),fill=GY,anchor="lm")
        return im
    if i==3:
        p=ease((t-S[3]-1.0)/2.8)
        d.text((60,1000),"SOFTWARE · BOX-KOPIEN",font=F(FA,70),fill=INK,anchor="lm")
        d.rounded_rectangle([60,1060,1020,1270],26,fill=WH,outline=INK,width=5)
        d.text((150,1165),"#1",font=F(FA,130),fill=RD,anchor="mm")
        d.text((260,1120),"GTA VI (PS5)",font=F(FB,58),fill=INK,anchor="lm")
        d.text((260,1205),"+48.124 diese Woche",font=F(FM,40),fill=GY,anchor="lm")
        d.text((W//2,1360),de(248883*p),font=F(FA,120),fill=INK,anchor="mm")
        d.text((W//2,1450),"Kopien gesamt",font=F(FM,42),fill=GY,anchor="mm")
        hanko(im,"PLATZ 1",840,PY+PH//2,140,(t-S[3]-1.3)/0.35,ang=-8)
        return im
    if i==4:
        p=ease((t-S[4]-0.8)/2.6); base=1480; hmax=440
        d.text((60,1000),"GESAMT IN JAPAN",font=F(FA,70),fill=INK,anchor="lm")
        for k,(name,val,col) in enumerate([("GTA VI",248883,IN),("ZELDA-REMAKE*",688080,RD)]):
            cx=300+k*480; h=int(hmax*val/688080*(p if k==1 else min(1,p*2.5)))
            d.rectangle([cx-130,base-h,cx+130,base],fill=col)
            d.text((cx,base-h-50),de(val*(p if k==1 else min(1,p*2.5))),font=F(FA,62),fill=col,anchor="mm")
            d.text((cx,base+40),name,font=fit(d,name,FB,44,420),fill=INK,anchor="mm")
        d.line([(80,base),(1000,base)],fill=INK,width=5)
        hanko(im,"FAST 3×",850,PY+PH//2,145,(t-S[4]-3.4)/0.35,ang=10)
        d.text((60,1580),"* Ocarina of Time, Switch 2 – seit Release",font=F(FM,32),fill=GY,anchor="lm")
        return im
    if i==5:
        d.text((W//2,1050),"IST GTA VI IN JAPAN",font=fit(d,"IST GTA VI IN JAPAN",FA,110,960),fill=INK,anchor="mm")
        d.text((W//2,1190),"EIN FLOP?",font=F(FA,150),fill=RD,anchor="mm")
        for k,(txt,col) in enumerate([("JA",RD),("NEIN",IN)]):
            hanko(im,txt,330+k*420,1410,120,(t-S[5]-2.4-0.25*k)/0.3,ang=-8+16*k,col=col)
        return im
    d.text((W//2,1080),"FOLGE DEM KANAL",font=F(FA,118),fill=INK,anchor="mm")
    d.text((W//2,1210),"FÜR MEHR INFOS!",font=F(FA,118),fill=RD,anchor="mm")
    d.text((W//2,1330),"Schreib JA oder NEIN in die Kommentare",font=F(FM,42),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0,1.5,5.5,9,12.3,16.5,21.5,26,28.5,30.0]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
