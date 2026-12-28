# Vorlage "Port-Check / Handheld-Prüfstand" (Wüstennacht-Karmin/Sand/Türkis/Anthrazit, Bitter Black + DM Sans)
# Gezeichneter generischer Handheld (ohne Logos) mit Bild im Display, wehender Sand, Port-Fortschrittsbalken,
# Halbjahres-Kalender, Verkaufszähler, Spec-Checkliste mit ???, Tacho WUNDER-PORT vs. DIASHOW mit ruckelndem Display,
# Sand-Stempel, JA/NEIN-Tasten.
# Aufruf: python3 port_check.py <vo.mp3> <out_video_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter[wght].ttf"
FD="/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
FMO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BG1=(26,10,14); BG2=(70,22,26); CR=(214,34,52); SA=(236,200,140); TQ=(40,214,196); AN=(34,32,38); WH=(255,248,238); GY=(170,150,140); GN=(70,220,120)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+1.0
S=[0,2.38,4.49,6.72,11.32,15.43,18.87,22.11,26.57]
def seg(t):
    i=0
    for k,s in enumerate(S):
        if t>=s: i=k
    return i
_F={}
def F(fn,s,wt=900):
    k=(fn,int(s),wt)
    if k not in _F:
        f=ImageFont.truetype(fn,int(s))
        try:
            ax=f.get_variation_axes(); vals=[]
            for a in ax:
                nm=a.get("name",b"")
                nm=nm.decode() if isinstance(nm,bytes) else str(nm)
                if "eight" in nm: vals.append(min(wt,a["maximum"]))
                else: vals.append(min(max(28,a["minimum"]),a["maximum"]))
            f.set_variation_by_axes(vals)
        except Exception: pass
        _F[k]=f
    return _F[k]
def fit(d,t,fn,size,maxw,wt=900):
    while d.textlength(t,font=F(fn,size,wt))>maxw: size-=3
    return F(fn,size,wt)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1+2.2*(x-1)**3+1.2*(x-1)**2
def prep(n,tint,boost,sat=0.6,con=1.2):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)
    g=im.convert("L").convert("RGB"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),g,g.convert("L")),boost)
    r=900/im.width; return im.resize((int(im.width*r*1.35),int(im.height*r*1.35)),Image.LANCZOS)
IM={"tv":prep("couch_gamer.png",(255,150,70),0.30,0.75),"gl":prep("glitch.png",(255,60,80),0.28,0.6,1.3),"pad":prep("controller.png",(60,230,210),0.30,0.6)}
# Handheld-Geometrie
HX0,HY0,HX1,HY1=30,400,1050,960
SX0,SY0,SW,SH=215,445,650,470
def which(i): return "tv" if i<=4 else ("gl" if i in (5,6) else "pad")
def screen(t,i):
    key=which(i); im=IM[key]; st={"tv":0,"gl":S[5],"pad":S[7]}[key]
    tt=t
    if i==6:  # Ruckel-Diashow: Bild friert in Stufen ein
        tt=S[6]+math.floor((t-S[6])*3)/3
    k=min(1,(tt-st)/7)
    z={"tv":0.62-0.12*k,"gl":0.70-0.14*k,"pad":0.66+0.10*k}[key]
    cw=int(im.width*z); ch=int(cw*SH/SW)
    if ch>im.height: ch=im.height; cw=int(ch*SW/SH)
    ox={"tv":0.80-0.35*k,"gl":0.3+0.4*k,"pad":0.45}[key]; oy={"tv":0.25,"gl":0.5,"pad":0.5}[key]
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((SW,SH),Image.BILINEAR)
SMASK=Image.new("L",(SW,SH),0); ImageDraw.Draw(SMASK).rounded_rectangle([0,0,SW-1,SH-1],18,fill=255)
random.seed(7)
SAND=[(random.random()*W,random.random()*H,random.uniform(1.5,4),random.uniform(60,200)) for _ in range(140)]
BGIMG=Image.new("RGB",(W,H))
_bd=ImageDraw.Draw(BGIMG)
for y in range(H):
    a=y/H; _bd.line([(0,y),(W,y)],fill=tuple(int(BG1[c]*(1-a)+BG2[c]*a) for c in range(3)))
for k,(amp,base,col) in enumerate([(40,1500,(92,32,30)),(55,1640,(120,48,36)),(35,1780,(150,70,44))]):
    pts=[(x,base+amp*math.sin(x/170+k*1.7)) for x in range(0,W+20,20)]+[(W,H),(0,H)]
    _bd.polygon(pts,fill=col)
def stamp(im,txt,cx,cy,col,ang,s=1.0):
    if s<=0: return
    f=F(FB,int(70*s)); tmp=Image.new("RGBA",(900,260),(0,0,0,0)); dd=ImageDraw.Draw(tmp)
    tw=dd.textlength(txt,font=f); x0=450-tw/2-36; x1=450+tw/2+36
    dd.rounded_rectangle([x0,130-60*s,x1,130+60*s],18,outline=col+(240,),width=max(3,int(8*s)))
    dd.text((450,132),txt,font=f,fill=col+(245,),anchor="mm")
    # Sand-Kratzer
    for q in range(26):
        xx=random.Random(q*31+len(txt)).uniform(x0,x1); yy=random.Random(q*17).uniform(130-55*s,130+55*s)
        dd.ellipse([xx-3,yy-3,xx+3,yy+3],fill=(0,0,0,0))
    tmp=tmp.rotate(ang,resample=Image.BICUBIC,expand=False); im.paste(tmp,(int(cx-450),int(cy-130)),tmp)
def handheld(im,d,t,i):
    sh=0
    if i==1: sh=int(6*math.sin(t*60))*(1 if t-S[1]<0.6 else 0)
    x0,y0,x1,y1=HX0+sh,HY0,HX1+sh,HY1
    d.rounded_rectangle([x0+8,y0+14,x1+8,y1+14],90,fill=(12,4,6))
    d.rounded_rectangle([x0,y0,x0+200,y1],90,fill=CR)
    d.rounded_rectangle([x1-200,y0,x1,y1],90,fill=SA)
    d.rectangle([x0+150,y0,x1-150,y1],fill=AN)
    # Sticks / Tasten
    d.ellipse([x0+55,y0+70,x0+145,y0+160],fill=(40,10,14)); d.ellipse([x0+70,y0+85,x0+130,y0+145],fill=(70,20,26))
    cx,cy=x0+100,y0+330
    for dx,dy in [(0,-45),(0,45),(-45,0),(45,0)]: d.ellipse([cx+dx-22,cy+dy-22,cx+dx+22,cy+dy+22],fill=(120,16,30))
    cx,cy=x1-100,y0+150
    for k,(dx,dy) in enumerate([(0,-45),(0,45),(-45,0),(45,0)]):
        lit= i==7 and int(t*4)%4==k
        d.ellipse([cx+dx-22,cy+dy-22,cx+dx+22,cy+dy+22],fill=TQ if lit else (150,120,80))
    d.ellipse([x1-145,y0+300,x1-55,y0+390],fill=(150,120,80)); d.ellipse([x1-130,y0+315,x1-70,y0+375],fill=(190,160,110))
    p=screen(t,i)
    if i==6 and int((t-S[6])*3)!=int((t-S[6]+1/30)*3):
        p=ImageEnhance.Brightness(p).enhance(1.4)
    im.paste(p,(SX0+sh,SY0),SMASK)
    d.rounded_rectangle([SX0+sh-6,SY0-6,SX0+sh+SW+6,SY0+SH+6],22,outline=(10,10,12),width=8)
    # FPS-Overlay im Display
    if i>=5 and i<=6:
        fps="?? FPS" if i==5 else f"{random.Random(int(t*3)).choice([9,12,17,21,24,30,14,8])} FPS"
        d.rounded_rectangle([SX0+sh+16,SY0+16,SX0+sh+220,SY0+70],12,fill=(0,0,0))
        d.text((SX0+sh+118,SY0+43),fps,font=F(FMO,34),fill=GN if i==5 else (255,210,60),anchor="mm")
def frame(t):
    i=seg(t); im=BGIMG.copy(); d=ImageDraw.Draw(im,"RGBA")
    # wehender Sand
    for (x,y,r,v) in SAND:
        xx=(x+t*v)%W; yy=(y+math.sin(t*1.3+x)*12)%H
        d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=SA+(70,))
    # Kopf
    d.rounded_rectangle([40,255,W-40,350],26,fill=(0,0,0,110),outline=SA+(120,),width=2)
    on=int(t*2.5)%2==0; d.ellipse([72,288,104,320],fill=CR if on else (90,20,26))
    d.text((126,303),"PORT-CHECK",font=F(FB,54),fill=WH,anchor="lm")
    pill="SWITCH 2 · 2027?"; pw=d.textlength(pill,font=F(FD,30,800))+44
    d.rounded_rectangle([W-64-pw,276,W-64,330],27,fill=TQ); d.text((W-64-pw/2,303),pill,font=F(FD,30,800),fill=BG1,anchor="mm")
    handheld(im,d,t,i)
    y0=1000
    if i==0:
        d.text((W//2,y0+80),"CRIMSON DESERT",font=fit(d,"CRIMSON DESERT",FB,118,W-90),fill=WH,anchor="mm")
        d.text((W//2,y0+225),"AUF SWITCH 2?!",font=fit(d,"AUF SWITCH 2?!",FB,140,W-90),fill=CR,anchor="mm")
        d.rounded_rectangle([140,y0+330,W-140,y0+420],22,fill=(0,0,0,120))
        d.text((W//2,y0+375),"Das Open-World-Monster im Handheld",font=fit(d,"Das Open-World-Monster im Handheld",FD,44,W-320,700),fill=SA,anchor="mm")
        stamp(im,"?!",880,SY0+SH-40,CR,-12,1.0)
    elif i==1:
        pv=pop((t-S[1])/0.35)
        d.text((W//2,y0+110),"DAS PACKT",font=F(FB,int(130*max(0.3,pv))),fill=WH,anchor="mm")
        d.text((W//2,y0+260),"DIE DOCH NIE!",font=fit(d,"DIE DOCH NIE!",FB,int(150*max(0.3,pv)),W-90),fill=CR,anchor="mm")
        if t>S[1]+0.7: stamp(im,"NIEMALS?!",W//2,y0+430,SA,6,pop((t-S[1]-0.7)/0.35))
    elif i==2:
        a=ease((t-S[2])/1.6)
        d.text((W//2,y0+70),"DOCH PEARL ABYSS",font=fit(d,"DOCH PEARL ABYSS",FB,96,W-100),fill=WH,anchor="mm")
        d.text((W//2,y0+180),"PLANT GENAU DAS",font=fit(d,"PLANT GENAU DAS",FB,96,W-100),fill=TQ,anchor="mm")
        d.rounded_rectangle([90,y0+280,W-90,y0+350],35,fill=(0,0,0,140),outline=SA,width=3)
        d.rounded_rectangle([96,y0+286,96+int((W-192)*a*0.62),y0+344],30,fill=CR)
        d.text((W//2,y0+315),"SWITCH-2-PORT: IN PLANUNG",font=F(FD,36,800),fill=WH,anchor="mm")
        if t>S[2]+1.3: stamp(im,"OFFIZIELL",W//2,y0+460,TQ,-5,pop((t-S[2]-1.3)/0.35))
    elif i==3:
        d.text((W//2,y0+50),"LAUT CEO HEO JIN-YOUNG*",font=fit(d,"LAUT CEO HEO JIN-YOUNG*",FD,46,W-120,800),fill=GY,anchor="mm")
        d.rounded_rectangle([70,y0+100,W-70,y0+500],30,fill=(250,240,224),outline=CR,width=6)
        d.rectangle([70,y0+100,W-70,y0+175],fill=CR); d.rounded_rectangle([70,y0+100,W-70,y0+140],30,fill=CR)
        d.text((W//2,y0+140),"RELEASE-FENSTER",font=F(FD,42,900),fill=WH,anchor="mm")
        mon=["J","F","M","A","M","J","J","A","S","O","N","D"]
        for k,m in enumerate(mon):
            pv=pop((t-S[3]-0.15*k)/0.3)
            cx=125+k*75; cy=y0+260; hi=k<6
            if pv>0:
                r=31*pv; d.rounded_rectangle([cx-r,cy-r*1.2,cx+r,cy+r*1.2],10,fill=CR if hi else (215,200,185))
                d.text((cx,cy),m,font=F(FD,int(36*pv),900),fill=WH if hi else (120,100,90),anchor="mm")
        d.text((W//2,y0+400),"1. HALBJAHR 2027",font=fit(d,"1. HALBJAHR 2027",FB,104,W-180),fill=BG1,anchor="mm")
        if t>S[3]+2.6: stamp(im,"KEIN TERMIN",820,SY0+SH-50,CR,9,pop((t-S[3]-2.6)/0.35))
    elif i==4:
        a=ease((t-S[4])/2.2)
        d.text((W//2,y0+55),"VERKAUFT SEIT 19.03.2026",font=fit(d,"VERKAUFT SEIT 19.03.2026",FD,50,W-120,800),fill=GY,anchor="mm")
        v=6.0*a
        d.text((W//2,y0+215),f"{v:.1f} MIO.".replace(".",",") if a<1 else "6 MIO.+",font=F(FB,190),fill=SA,anchor="mm")
        for k in range(6):
            pv=pop((t-S[4]-0.35*k)/0.3)
            if pv<=0: continue
            cx=165+k*150; cy=y0+410; w=52*pv; h=68*pv
            d.rounded_rectangle([cx-w,cy-h,cx+w,cy+h],10,fill=CR,outline=SA,width=3)
            d.text((cx,cy),"1M",font=F(FD,int(36*pv),900),fill=WH,anchor="mm")
        if t>S[4]+2.4: stamp(im,"KASSE!",560,SY0+SH-60,SA,-8,pop((t-S[4]-2.4)/0.35))
    elif i==5:
        d.text((W//2,y0+50),"UND DIE TECHNIK?",font=F(FB,90),fill=WH,anchor="mm")
        rows=[("AUFLÖSUNG","???"),("FPS","???"),("GRAFIKMODI","???")]
        for k,(a1,b1) in enumerate(rows):
            pv=ease((t-S[5]-0.45*k)/0.35)
            if pv<=0: continue
            yy=y0+150+k*105; xo=int((1-pv)*-400)
            d.rounded_rectangle([80+xo,yy,W-80+xo,yy+88],20,fill=(0,0,0,150),outline=SA,width=2)
            d.text((120+xo,yy+44),a1,font=F(FD,46,800),fill=SA,anchor="lm")
            d.text((W-120+xo,yy+44),b1,font=F(FMO,54),fill=CR,anchor="rm")
        if t>S[5]+1.9: stamp(im,"KEIN WORT",W//2,y0+515,CR,-6,pop((t-S[5]-1.9)/0.35))
    elif i==6:
        d.text((W//2,y0+60),"WUNDER-PORT",font=F(FB,96),fill=TQ,anchor="mm")
        d.text((W//2,y0+150),"ODER RUCKEL-DIASHOW?",font=fit(d,"ODER RUCKEL-DIASHOW?",FB,80,W-100),fill=CR,anchor="mm")
        cx,cy,R=W//2,y0+470,250
        d.pieslice([cx-R,cy-R,cx+R,cy+R],180,270,fill=CR); d.pieslice([cx-R,cy-R,cx+R,cy+R],270,360,fill=TQ)
        d.pieslice([cx-R+40,cy-R+40,cx+R-40,cy+R-40],180,360,fill=BG2)
        d.text((cx-210,cy+40),"DIASHOW",font=F(FD,40,900),fill=CR,anchor="mm"); d.text((cx+210,cy+40),"WUNDER",font=F(FD,40,900),fill=TQ,anchor="mm")
        ang=math.pi*(1.5+0.42*math.sin((t-S[6])*3.1))
        d.line([(cx,cy),(cx+math.cos(ang)*190,cy+math.sin(ang)*190)],fill=WH,width=12)
        d.ellipse([cx-22,cy-22,cx+22,cy+22],fill=WH)
        if t>S[6]+1.6: stamp(im,"MEINUNG?",600,SY0+SH-60,SA,10,pop((t-S[6]-1.6)/0.35))
    else:
        d.text((W//2,y0+60),"WÜRDET IHR'S AUF",font=fit(d,"WÜRDET IHR'S AUF",FB,92,W-100),fill=WH,anchor="mm")
        d.text((W//2,y0+170),"SWITCH 2 ZOCKEN?",font=fit(d,"SWITCH 2 ZOCKEN?",FB,104,W-100),fill=SA,anchor="mm")
        pv=pop((t-S[7]-0.3)/0.4)
        if pv>0:
            for k,(txt,col) in enumerate([("JA",GN),("NEIN",CR)]):
                cx=300+k*480; w2,h2=190*pv,82*pv
                d.rounded_rectangle([cx-w2,y0+330-h2,cx+w2,y0+330+h2],40,fill=col,outline=WH,width=4)
                d.text((cx,y0+330),txt,font=F(FB,int(84*pv)),fill=BG1 if k==0 else WH,anchor="mm")
        if i==8:
            pf=pop((t-S[8])/0.4)
            if pf>0:
                d.rounded_rectangle([60,y0+455,W-60,y0+565],30,fill=WH)
                d.text((W//2,y0+510),"Folge dem Kanal für mehr Infos!",font=fit(d,"Folge dem Kanal für mehr Infos!",FD,int(58*min(1,pf)),900,900),fill=BG1,anchor="mm")
    for k,note in enumerate(["*CEO Heo Jin-young im Interview mit ThisIsGame (21.12.2026), lt. Eurogamer/Gamereactor","6 Mio.: offizieller Crimson-Desert-Account (06/2026) · keine Angaben zu Auflösung/FPS"]):
        d.text((W//2,1600+k*40),note,font=fit(d,note,FD,30,W-100,600),fill=(240,222,198),anchor="mm")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([40,172,260,224],26,fill=(0,0,0,150)); od.text((150,198),"KI-generiert",font=F(FD,32,700),fill=(255,255,255,215),anchor="mm")
    im.paste(ov,(0,0),ov)
    return im
if PREV:
    ts=[0.0,3.0,5.8,9.5,14.0,17.5,20.5,24.5,27.5,29.0]
    sheet=Image.new("RGB",(5*270,2*480))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((270,480)),((k%5)*270,(k//5)*480))
    sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
N=int(TOTAL*FPS)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
