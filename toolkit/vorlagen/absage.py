# Vorlage "Absage-Plakat / Event-Poster" (Asphalt-Lila/Signal-Orange/Eisblau/Off-White): Event-Plakat mit ABGESAGT-Banner,
# Kalenderblatt mit Durchstreichen, Demo-Flut (fallende Kacheln + Zähler), Balken Juni/Okt, Halb-Ring-Diagramm,
# Zitat-Karte, KI-Twist mit Glitch, JA/NEIN-Buttons, Endkarte.
# Aufruf: python3 absage.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BG=(28,21,38); BG2=(44,34,60); OR=(255,122,26); IB=(159,216,255); OW=(244,241,234); RD=(232,64,64); DK=(12,9,18); GR=(150,140,170)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,4.5,8.5,14.4,17.7,20.8,23.3,26.8]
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
IM={"messe":load("messe.png",(90,40,120),0.32,0.9),"glitch":load("rechenzentrum.png",(255,122,26),0.22,1.0),"pc":load("gaming_pc.png",(60,90,140),0.3,0.85)}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
BGI=Image.new("RGB",(W,H),BG); bd=ImageDraw.Draw(BGI)
for x in range(-H,W,60): bd.line([(x,0),(x+H,H)],fill=(33,25,45),width=18)
def header(d):
    d.rectangle([0,150,W,158],fill=OR)
    d.text((70,110),"EVENT-UPDATE",font=F(FB,40),fill=OR,anchor="lm")
def stamp(im,text,col,cx,cy,ang,sc,w=760,h=180,size=110):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rounded_rectangle([10,10,w+29,h+29],18,outline=col+(240,),width=14)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-70),fill=col+(245,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC); s=max(0.05,sc)
    tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def banner(im,text,cy,ang,col=RD,fg=OW,size=130):
    tmp=Image.new("RGBA",(1500,230),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rectangle([0,20,1500,210],fill=col+(255,)); d.text((750,115),text,font=F(FA,size),fill=fg+(255,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC); im.paste(tmp,(W//2-tmp.width//2,int(cy-tmp.height/2)),tmp)
def pill(d,txt,cx,y,bg,fg,size=50,maxw=960):
    f=fit(d,txt,FB,size,maxw-70); bw=d.textlength(txt,font=f)+70
    d.rounded_rectangle([cx-bw/2+6,y+8,cx+bw/2+6,y+98],46,fill=DK); d.rounded_rectangle([cx-bw/2,y,cx+bw/2,y+90],46,fill=bg)
    d.text((cx,y+45),txt,font=f,fill=fg,anchor="mm")
random.seed(7); TILES=[(random.randint(60,1000),random.uniform(0,1),random.uniform(0.6,1.4),random.choice([OR,IB,OW,GR])) for _ in range(70)]
def frame(t):
    i=seg(t); im=BGI.copy(); d=ImageDraw.Draw(im); header(d)
    if i==0:
        k=t/4.5; im.paste(crop("messe",0.55-0.07*k,0.5,0.4,940,700),(70,220)); d=ImageDraw.Draw(im)
        d.rectangle([70,220,1010,920],outline=OW,width=6)
        d.text((W//2,1030),"STEAM NEXT FEST",font=fit(d,"STEAM NEXT FEST",FA,170,940),fill=OW,anchor="mm",stroke_width=4,stroke_fill=DK)
        d.text((W//2,1170),"FEBRUAR 2027",font=F(FA,110),fill=IB,anchor="mm")
        banner(im,"ABGESAGT!",620,-8)
        d=ImageDraw.Draw(im)
        if t>2.2:
            pv=pop((t-2.2)/0.3)
            d.text((W//2,1390),"WEGEN",font=F(FA,int(110*cl(pv))),fill=OW,anchor="mm")
            d.text((W//2,1540),"KI-SCHROTT?",font=fit(d,"KI-SCHROTT?",FA,int(190*cl(pv)),960),fill=OR,anchor="mm",stroke_width=5,stroke_fill=DK)
    elif i==1:
        d.text((W//2,300),"VALVE STREICHT",font=fit(d,"VALVE STREICHT",FA,150,960),fill=OW,anchor="mm")
        d.text((W//2,430),"die Demo-Messe für Indie-Spiele",font=F(FM,48),fill=GR,anchor="mm")
        pv=pop((t-S[1])/0.35)
        x0,y0=240,540
        d.rounded_rectangle([x0+10,y0+12,x0+610,y0+712],30,fill=DK); d.rounded_rectangle([x0,y0,x0+600,y0+700],30,fill=OW)
        d.rounded_rectangle([x0,y0,x0+600,y0+170],30,fill=RD); d.rectangle([x0,y0+120,x0+600,y0+170],fill=RD)
        d.text((x0+300,y0+88),"FEBRUAR",font=F(FA,100),fill=OW,anchor="mm")
        d.text((x0+300,y0+400),"2027",font=F(FA,int(260*cl(pv))),fill=DK,anchor="mm")
        d.text((x0+300,y0+620),"NEXT FEST",font=F(FB,60),fill=GR,anchor="mm")
        if t>6.0:
            p=ease((t-6.0)/0.5)
            d.line([(x0+40,y0+660),(x0+40+520*p,y0+660-600*p)],fill=RD,width=26)
            d.line([(x0+560,y0+660),(x0+560-520*p,y0+660-600*p)],fill=RD,width=26)
        if t>6.8: pill(d,"Anmeldungen → erst wieder Juni",W//2,1330,IB,DK,48)
        d.text((W//2,1500),"lt. Valve-Mitteilung, via TheSixthAxis/Tom's Hardware",font=F(FM,34),fill=GR,anchor="mm")
    elif i==2:
        d.text((W//2,290),"NEXT FEST OKTOBER",font=fit(d,"NEXT FEST OKTOBER",FA,130,960),fill=OW,anchor="mm")
        for (x,ph,sp,col) in TILES:
            y=-120+((t-S[2])*420*sp+ph*1300)%1500+300
            if y<420 or y>1250 or t>12.0: continue
            d.rounded_rectangle([x-40,y-26,x+40,y+26],8,fill=col); d.text((x,y),"DEMO",font=F(FB,20),fill=DK,anchor="mm")
        p=ease((t-8.6)/2.4); v=int(7240*p)
        d.rounded_rectangle([90,620,990,980],40,fill=DK); d.rounded_rectangle([90,620,990,980],40,outline=OR,width=6)
        d.text((W//2,770),f"{v:,}".replace(",","."),font=F(FA,250),fill=OR,anchor="mm")
        d.text((W//2,920),"DEMOS",font=F(FB,60),fill=OW,anchor="mm")
        if t>12.2:
            pj=ease((t-12.2)/0.9)
            # Balken Juni vs Okt (Juni ≈ 7240/1.66 ≈ 4.400)
            bx0,by=150,1150; full=780
            d.text((bx0,by-40),"JUNI 2026",font=F(FB,40),fill=GR,anchor="lm")
            d.rounded_rectangle([bx0,by,bx0+full/1.66*pj,by+80],16,fill=GR)
            d.text((bx0,by+150),"OKTOBER 2026",font=F(FB,40),fill=OR,anchor="lm")
            d.rounded_rectangle([bx0,by+190,bx0+full*pj,by+270],16,fill=OR)
            if t>13.0: stamp(im,"+ FAST 2/3",IB,760,1640,-6,pop((t-13.0)/0.3)*0.9,w=600,h=170,size=110)
    elif i==3:
        d.text((W//2,290),"DAVON MIT",font=F(FA,130),fill=OW,anchor="mm")
        d.text((W//2,420),"KI-HINWEIS?",font=F(FA,130),fill=OR,anchor="mm")
        p=ease((t-S[3])/1.6); cx,cy,r=W//2,900,330
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=BG2)
        d.pieslice([cx-r,cy-r,cx+r,cy+r],-90,-90+180*p,fill=OR)
        d.ellipse([cx-190,cy-190,cx+190,cy+190],fill=BG)
        d.text((cx,cy),f"~{int(50*p)} %",font=F(FA,150),fill=OW,anchor="mm")
        d.text((W//2,1340),"„rund die Hälfte“",font=F(FB,64),fill=IB,anchor="mm")
        d.text((W//2,1440),"laut Spielern (Reddit-Auswertung), nicht von Valve",font=F(FM,36),fill=GR,anchor="mm")
        if t>16.0: stamp(im,"SELBST ANGEGEBEN",OR,W//2,1620,4,pop((t-16.0)/0.3)*0.85,w=800,h=150,size=90)
    elif i==4:
        k=(t-S[4])/3.1; im.paste(crop("pc",0.55-0.06*k,0.5,0.5,940,520),(70,220)); d=ImageDraw.Draw(im)
        d.rectangle([70,220,1010,740],outline=IB,width=5)
        d.text((W//2,840),"UND VALVE?",font=F(FA,140),fill=OW,anchor="mm")
        pv=pop((t-S[4])/0.35)
        d.rounded_rectangle([90,960,990,1380],36,fill=OW)
        d.polygon([(200,1380),(280,1380),(190,1460)],fill=OW)
        d.text((150,1010),"“",font=F(FA,160),fill=OR,anchor="lt")
        d.text((W//2,1120),"Prüfung dauert",font=F(FA,int(110*cl(pv))),fill=DK,anchor="mm")
        d.text((W//2,1250),"zu lange.",font=F(FA,int(110*cl(pv))),fill=DK,anchor="mm")
        d.text((W//2,1530),"Valve nennt KI nicht als Grund",font=F(FB,46),fill=IB,anchor="mm")
        if t>19.3: stamp(im,"KEIN WORT ZU KI",RD,W//2,1700,-5,pop((t-19.3)/0.3)*0.85,w=760,h=150,size=96)
    elif i==5:
        k=(t-S[5])/2.5; g=crop("glitch",0.6-0.1*k,0.5,0.5,940,760)
        if int(t*12)%3==0:
            r,gg,b=g.split(); g=Image.merge("RGB",(r.transform(r.size,Image.AFFINE,(1,0,8,0,1,0)),gg,b.transform(b.size,Image.AFFINE,(1,0,-8,0,1,0))))
        im.paste(g,(70,220)); d=ImageDraw.Draw(im); d.rectangle([70,220,1010,980],outline=OR,width=5)
        d.text((W//2,1110),"ÜBRIGENS:",font=F(FA,110),fill=GR,anchor="mm")
        d.text((W//2,1270),"DIESE STIMME",font=fit(d,"DIESE STIMME",FA,150,960),fill=OW,anchor="mm")
        d.text((W//2,1420),"IST AUCH KI.",font=fit(d,"IST AUCH KI.",FA,150,960),fill=OR,anchor="mm")
        if t>21.8: stamp(im,"ERWISCHT",IB,W//2,1640,6,pop((t-21.8)/0.3)*0.85,w=620,h=160,size=110)
    elif i==6:
        d.text((W//2,320),"SOLL STEAM",font=F(FA,150),fill=OW,anchor="mm")
        d.text((W//2,480),"KI-SPIELE",font=F(FA,150),fill=OR,anchor="mm")
        d.text((W//2,640),"RAUSFILTERN?",font=fit(d,"RAUSFILTERN?",FA,150,960),fill=OW,anchor="mm")
        for kk,(lab,sub,col,fg,ts) in enumerate([("JA","Filter her!",OR,DK,25.4),("NEIN","Spieler sollen entscheiden",IB,DK,25.9)]):
            y=800+kk*300; pv=pop((t-ts)/0.32)
            if pv<=0: d.rounded_rectangle([110,y,970,y+250],30,outline=GR,width=4); continue
            d.rounded_rectangle([118,y+10,978,y+260],30,fill=DK); d.rounded_rectangle([110,y,970,y+250],30,fill=col)
            d.text((W//2,y+100),lab,font=F(FA,int(130*cl(pv))),fill=fg,anchor="mm")
            d.text((W//2,y+200),sub,font=F(FB,44),fill=fg,anchor="mm")
        if t>24.0: pill(d,"↓ SCHREIB'S IN DIE KOMMENTARE",W//2,1450,OW,DK,46)
    else:
        pv=pop((t-S[7])/0.4)
        d.rounded_rectangle([100,420,980,1300],30,fill=OW)
        banner(im,"NICHT ABGESAGT:",560,-4,col=OR,fg=DK,size=96); d=ImageDraw.Draw(im)
        d.text((W//2,800),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(150*cl(pv)),760),fill=DK,anchor="mm")
        d.text((W//2,970),"KANAL",font=F(FA,int(160*cl(pv))),fill=DK,anchor="mm")
        d.text((W//2,1140),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(115*cl(pv)),760),fill=RD,anchor="mm")
        d.text((W//2,1250),"GAMING FACTS & NEWS",font=F(FB,34),fill=DK,anchor="mm")
        pill(d,"KI-FILTER: JA oder NEIN? → Kommentare",W//2,1460,IB,DK,42)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-290,178
    od.rounded_rectangle([bx,by,bx+230,by+54],27,fill=(0,0,0,150)); od.text((bx+115,by+27),"KI-generiert",font=F(FM,32),fill=(255,255,255,225),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,3.0,5.0,7.2,10.0,13.6,16.4,19.6,22.2,25.0,26.4,28.0]
    sheet=Image.new("RGB",(W//4*6,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%6)*W//4,(k//6)*H//4))
    sheet.save(PREV); frame(3.0).save(PREV.replace(".png","_hook.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
