# Vorlage "Unboxing / Paketkarton" (Kraftpapier/Tinte/Klebeband-Gelb/Signalrot): Klebeband-Leiste, Versandetikett-Kopf,
# Foto mit Klebestreifen, aufklappender Karton mit herausfliegender Code-Karte, Donut-Diagramm, Stempel, JA/NEIN-Checkboxen.
# Aufruf: python3 unboxing.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
KR=(196,152,104); KD=(150,108,68); INK=(28,22,18); TP=(255,206,0); RD=(222,38,38); WH=(255,252,244); PA=(245,236,214)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
S=[0,4.26,10.6,14.97,18.56,23.54,26.97]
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
# Karton-Hintergrund mit Faserstruktur
random.seed(7)
BGI=Image.new("RGB",(W,H),KR); _d=ImageDraw.Draw(BGI)
for _ in range(2600):
    x=random.randint(0,W); y=random.randint(0,H); l=random.randint(8,40); c=random.choice([KD,(210,168,120),(180,136,90)])
    _d.line([(x,y),(x+l,y+random.randint(-2,2))],fill=c,width=1)
for y in range(0,H,14): _d.line([(0,y),(W,y)],fill=(188,145,98),width=1)
BGI=BGI.filter(ImageFilter.GaussianBlur(0.6))
def prep(n,tint,boost):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.6)).enhance(1.15)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,(20,10,0)),g),boost)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM=[prep("spieleregal.png",(255,190,90),0.38),prep("pokal.png",(255,214,60),0.3),prep("handy_news.png",(255,120,60),0.4)]
PX,PY,PW,PH=80,480,920,540
def panel(t,k,t0):
    im=IM[k]; p=min(1,max(0,(t-t0)/6))
    z=[1.0-0.14*p,0.82+0.12*p,0.95-0.12*p][k]
    cw=int(im.width*z*0.9); ch=int(cw*PH/PW); ch=min(ch,im.height); cw=int(ch*PW/PH)
    ox=[0.15+0.25*p,0.5,0.55][k]; x=int((im.width-cw)*ox); y=int((im.height-ch)*[0.45,0.45,0.4][k])
    return im.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
def photo(im,t,k,t0,ang=-2):
    pim=panel(t,k,t0); fr=Image.new("RGBA",(PW+40,PH+40),WH+(255,)); fr.paste(pim,(20,20))
    sh=Image.new("RGBA",fr.size,(0,0,0,90)); fr=fr.rotate(ang,expand=True,resample=Image.BICUBIC); sh=sh.rotate(ang,expand=True)
    im.paste((0,0,0),(PX-20+10,PY-20+14),sh); im.paste(fr,(PX-20,PY-20),fr)
    d=ImageDraw.Draw(im)
    for cx in (PX+60,PX+PW-60): tape(im,cx,PY-18,20 if cx<W//2 else -20,180)
def tape(im,cx,cy,ang,w=200):
    s=Image.new("RGBA",(w,60),(255,220,60,200)); dd=ImageDraw.Draw(s)
    for x in range(0,w,6): dd.line([(x,0),(x,3)],fill=(255,240,150,220))
    s=s.rotate(ang,expand=True,resample=Image.BICUBIC); im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def stamp(im,text,col,cx,cy,ang,a,size=80):
    if a<=0: return
    f=F(FB,size); tw=int(ImageDraw.Draw(im).textlength(text,font=f))+60
    s=Image.new("RGBA",(tw,size+50),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle([4,4,tw-5,size+45],12,outline=col+(255,),width=9); d.text((tw//2,(size+50)//2),text,font=f,fill=col+(255,),anchor="mm")
    sc=1.6-0.6*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3)*0.92)); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def header(im,d,t):
    # Klebeband-Leiste oben
    d.rectangle([0,120,W,170],fill=TP)
    tw=int(d.textlength("VORSICHT · KEINE DISC · ",font=F(FB,30))); off=int(t*60)%tw
    d.text((off-tw,145),"VORSICHT · KEINE DISC · "*8,font=F(FB,30),fill=INK,anchor="lm")
    # KI-Badge
    d.rounded_rectangle([60,196,262,244],24,fill=(0,0,0)); d.text((161,220),"KI-generiert",font=F(FM,30),fill=(240,240,240),anchor="mm")
    # Versandetikett
    d.rectangle([60,268,1020,370],fill=WH,outline=INK,width=4)
    d.text((84,300),"SENDUNG",font=F(FM,28),fill=(110,100,90),anchor="lm")
    d.text((84,342),"GTA VI · BOX-EDITION",font=F(FB,40),fill=INK,anchor="lm")
    for k in range(34):
        x=760+k*7; w=2 if (k*7)%3 else 4; d.rectangle([x,290,x+w,350],fill=INK)
def box(im,d,t,cx,cy,openp,cardp):
    # Karton (Front) + aufklappende Laschen + Code-Karte
    bw,bh=520,300
    x0,y0=cx-bw//2,cy-bh//2
    # Innenraum
    d.polygon([(x0,y0),(x0+bw,y0),(x0+bw-40,y0-60),(x0+40,y0-60)],fill=(90,62,36))
    # Code-Karte fliegt raus
    if cardp>0:
        cy2=y0-40-int(220*ease(cardp)); ang=-8*ease(cardp)
        c=Image.new("RGBA",(400,240),(0,0,0,0)); cd=ImageDraw.Draw(c)
        cd.rounded_rectangle([0,0,399,239],20,fill=WH,outline=INK,width=5)
        cd.text((200,60),"DOWNLOAD-CODE",font=F(FB,34),fill=INK,anchor="mm")
        cd.rounded_rectangle([30,100,370,170],12,fill=(235,225,200))
        cd.text((200,135),"XXXX-XXXX-XXXX",font=F(FM,36),fill=(90,80,70),anchor="mm")
        cd.text((200,205),"Das ist alles.",font=F(FM,28),fill=RD,anchor="mm")
        c=c.rotate(ang,expand=True,resample=Image.BICUBIC); im.paste(c,(cx-c.width//2,cy2-c.height//2),c)
    d.rectangle([x0,y0,x0+bw,y0+bh],fill=KD,outline=INK,width=5)
    d.rectangle([x0,y0+bh//2-22,x0+bw,y0+bh//2+22],fill=TP)
    d.text((cx,y0+bh//2),"FRAGILE? NÖ.",font=F(FB,32),fill=INK,anchor="mm")
    # Laschen
    a=ease(openp)
    for sgn in (-1,1):
        hx=x0 if sgn<0 else x0+bw
        L=bw//2; ang=math.radians(180*a*0.75)
        ex=hx-sgn*L*math.cos(ang)*-1 if False else hx+(-sgn)*L*math.cos(ang)
        ey=y0-L*math.sin(ang)*0.55
        d.polygon([(hx,y0),(ex,ey),(ex,ey-10),(hx,y0-10)],fill=(176,130,84),outline=INK)
        d.line([(hx,y0),(ex,ey)],fill=INK,width=5)
def donut(d,cx,cy,r,p):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(170,128,84))
    if p>0: d.pieslice([cx-r,cy-r,cx+r,cy+r],-90,-90+360*0.74*p,fill=RD)
    d.ellipse([cx-r*0.58,cy-r*0.58,cx+r*0.58,cy+r*0.58],fill=PA)
    d.text((cx,cy-8),f"{int(round(74*p))} %",font=F(FA,96),fill=INK,anchor="mm")
    d.text((cx,cy+62),"GTA VI",font=F(FB,34),fill=RD,anchor="mm")
def frame(t):
    i=seg(t); im=BGI.copy(); d=ImageDraw.Draw(im); header(im,d,t)
    if i==0:
        photo(im,t,0,0); d=ImageDraw.Draw(im)
        d.rectangle([60,1110,1020,1430],fill=INK)
        f=fit(d,"SCHACHTEL OHNE DISC",FA,124,900); d.text((W//2,1200),"SCHACHTEL OHNE DISC",font=f,fill=TP,anchor="mm")
        d.text((W//2,1340),"– UND IHR FEIERT DAS?!",font=fit(d,"– UND IHR FEIERT DAS?!",FA,104,900),fill=WH,anchor="mm")
        stamp(im,"LEER?!",RD,830,940,12,1 if t<0.05 else pop(t/0.3)*0+1,92)
        return im
    if i==1:
        photo(im,t,1,S[1],2); d=ImageDraw.Draw(im)
        d.text((W//2,1160),"MEISTVERKAUFTES",font=F(FA,116),fill=INK,anchor="mm")
        d.text((W//2,1285),"BOX-SPIEL 2026",font=F(FA,116),fill=WH,anchor="mm")
        d.rectangle([180,1370,900,1450],fill=INK); d.text((W//2,1410),"USA · NACH NUR 1 WOCHE",font=F(FB,42),fill=TP,anchor="mm")
        stamp(im,"PLATZ 1",RD,800,940,-10,(t-S[1]-1.6)/0.35,92)
        return im
    if i==2:
        photo(im,t,1,S[1],2); d=ImageDraw.Draw(im)
        d.rectangle([60,1100,1020,1500],fill=PA,outline=INK,width=5)
        d.text((W//2,1160),"LAUT CIRCANA:",font=F(FB,44),fill=(110,90,70),anchor="mm")
        d.text((W//2,1250),"GRÖSSTER BOX-START",font=fit(d,"GRÖSSTER BOX-START",FA,104,900),fill=INK,anchor="mm")
        d.text((W//2,1360),"SEIT ZELDA: TOTK",font=F(FA,96),fill=RD,anchor="mm")
        d.text((W//2,1455),"(2023, nach Stück & Umsatz)",font=F(FM,38),fill=(110,90,70),anchor="mm")
        return im
    if i==3:
        p=t-S[3]
        d.text((W//2,520),"UND DRIN?",font=F(FA,140),fill=INK,anchor="mm")
        box(im,d,t,W//2,1230,ease(p/0.7),max(0,(p-1.0)/0.9))
        stamp(im,"KEINE DISC",RD,W//2,1500,-6,(p-0.9)/0.35,88)
        if p>2.1: stamp(im,"NUR CODE",INK,W//2,1650,5,(p-2.1)/0.35,80)
        return im
    if i==4:
        p=t-S[4]
        photo(im,t,0,S[4],-2); d=ImageDraw.Draw(im)
        d.rectangle([60,1090,1020,1650],fill=PA,outline=INK,width=5)
        d.text((W//2,1150),"ENGLAND · BOX-SPIELE DER WOCHE",font=fit(d,"ENGLAND · BOX-SPIELE DER WOCHE",FB,44,900),fill=INK,anchor="mm")
        donut(d,330,1390,190,ease((p-0.4)/1.8))
        d.text((790,1290),"FAST 3",font=F(FA,110),fill=RD,anchor="mm")
        d.text((790,1400),"VON 4",font=F(FA,110),fill=INK,anchor="mm")
        d.text((790,1490),"verkauften Box-Spielen",font=F(FM,36),fill=INK,anchor="mm")
        d.text((W//2,1610),"(lt. NielsenIQ via The Brief)",font=F(FM,30),fill=(110,90,70),anchor="mm")
        return im
    if i==5:
        p=t-S[5]
        d.rectangle([60,480,1020,1500],fill=WH,outline=INK,width=6)
        d.text((W//2,600),"RÜCKFRAGE",font=F(FB,44),fill=(110,100,90),anchor="mm")
        d.text((W//2,760),"IST DIE DISC",font=F(FA,136),fill=INK,anchor="mm")
        d.text((W//2,910),"TOT?",font=F(FA,170),fill=RD,anchor="mm")
        for k,(txt,col) in enumerate([("JA",RD),("NEIN",INK)]):
            a=pop((p-0.8-k*0.3)/0.3); y=1110+k*190
            sz=int(120*a); d.rectangle([260-sz//2,y+60-sz//2,260+sz//2,y+60+sz//2],outline=col,width=8)
            if a<=0: continue
            d.text((370,y+60),txt,font=F(FA,110),fill=col,anchor="lm")
        return im
    d.rectangle([0,700,W,1260],fill=INK)
    tape(im,W//2,700,0,600); d=ImageDraw.Draw(im)
    d.text((W//2,880),"FOLGE DEM KANAL",font=F(FA,120),fill=WH,anchor="mm")
    d.text((W//2,1020),"FÜR MEHR INFOS!",font=F(FA,120),fill=TP,anchor="mm")
    d.text((W//2,1160),"JA oder NEIN? Ab in die Kommentare",font=fit(d,"JA oder NEIN? Ab in die Kommentare",FM,44,900),fill=PA,anchor="mm")
    return im
if PREV:
    ts=[0.0,6,12.5,16.2,18.0,21.5,25.5,27.8]; th=[frame(t).resize((360,640)) for t in ts]
    sheet=Image.new("RGB",(360*4,640*2),(0,0,0)); [sheet.paste(x,((k%4)*360,(k//4)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
