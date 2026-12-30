# Vorlage "Datenschutz-Dialog / Einwilligungs-Falle" (Nacht-Pflaume mit fallendem Binär-Regen/Neon-Violett/Daten-Cyan/Warn-Gelb/Off-White):
# DATENSCHUTZ-UPDATE-Kopf mit pulsierendem Auge + Versions-Pill, Bildpanel mit Cyan-Scanlinie + Datenpunkten,
# Richtlinien-Dokument mit Mono-Tipptext + Textmarker, Zeitstrahl Gültig->Mail mit fliegendem Kuvert + Monatszähler,
# Einstellungs-Schalter mit fehlendem KI-Schalter, Consent-Dialog (AKZEPTIEREN leuchtet, ABLEHNEN grau + Cursor wackelt),
# Chat mit Tipp-Punkten (Funkstille), Pixel-Stempel, JA/NEIN-Schalter.
# Aufruf: python3 datenschutz.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S kommagetrennt> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FMO="/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Bold.ttf"
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BG0=(26,11,46); BG1=(9,5,22); CARD=(36,22,62); CARD2=(48,30,82); LN=(92,64,140)
VI=(168,85,247); CY=(34,211,238); YE=(250,204,21); OW=(245,240,255); GY=(160,150,185); RD=(244,63,94); GN=(52,211,153)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; S=[float(x) for x in sys.argv[4].split(",")]
PREV=sys.argv[5] if len(sys.argv)>5 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))+0.85
def seg(t): return max(k for k,s in enumerate(S) if t>=s)
_F={}
def F(fn,s):
    s=max(1,int(s))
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
def prep(n,tint,amt,dark=(12,4,30)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.2)).enhance(1.3)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"c":prep("controller.png",(190,120,255),0.65),"h":prep("handy_news.png",(110,230,250),0.6),"g":prep("couch_gamer.png",(230,150,255),0.55)}
PX,PY,PW,PH=60,420,960,500
MASK=Image.new("L",(PW,PH),0); ImageDraw.Draw(MASK).rounded_rectangle([0,0,PW-1,PH-1],30,fill=255)
BGIM=Image.new("RGB",(W,H)); _d=ImageDraw.Draw(BGIM)
for y in range(H):
    u=y/H; _d.line([(0,y),(W,y)],fill=tuple(int(BG0[j]*(1-u)+BG1[j]*u) for j in range(3)))
random.seed(7); COLS=[(x,random.uniform(0,H),random.uniform(60,140),"".join(random.choice("01") for _ in range(30))) for x in range(18,W,46)]
def rain(d,t):
    for x,o,sp,s in COLS:
        y0=(o+t*sp)%(H+600)-600
        for k,ch in enumerate(s[:18]):
            y=y0+k*34
            if 0<y<H: d.text((x,y),ch,font=F(FMO,28),fill=(48+k*2,24,80+k*2))
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(0,0,0)); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    d.rounded_rectangle([60,270,1020,370],24,fill=CARD,outline=LN,width=3)
    a=0.5+0.5*math.sin(t*5)
    cx,cy=110,320
    d.ellipse([cx-30,cy-17,cx+30,cy+17],outline=CY,width=4)
    r=8+4*a; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=CY)
    d.text((158,320),"DATENSCHUTZ-UPDATE",font=F(FA,38),fill=OW,anchor="lm")
    d.rounded_rectangle([744,292,996,348],28,fill=VI)
    d.text((870,320),"VERSION 10",font=F(FMO,32),fill=OW,anchor="mm")
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45,scan=True):
    src=IM[key]; p=ease((t-t0)/6)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    d=ImageDraw.Draw(im); d.rounded_rectangle([PX-6,PY-6,PX+PW+6,PY+PH+6],34,fill=VI)
    im.paste(c,(PX,PY),MASK); d=ImageDraw.Draw(im)
    if scan:
        sy=PY+int((PH-10)*(0.5+0.5*math.sin(t*2.2)))
        d.rectangle([PX,sy,PX+PW,sy+4],fill=CY)
        for k in range(7):
            px=PX+60+((k*137+int(t*90))%(PW-120)); py=sy+((k*53)%40)-20
            d.rectangle([px,py,px+8,py+8],fill=CY)
        d.rounded_rectangle([PX+24,PY+PH-70,PX+380,PY+PH-22],12,fill=(0,0,0))
        d.text((PX+40,PY+PH-46),"DATEN WERDEN ERFASST"+"."*(int(t*3)%4),font=F(FMO,28),fill=CY,anchor="lm")
def stamp(im,text,cx,cy,a,ang=-8,col=YE,size=84):
    if a<=0: return
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1))); f=F(FA,size); tw=int(tmp.textlength(text,font=f))
    bw=tw+70; bh=size+50
    s=Image.new("RGBA",(bw+24,bh+24),(0,0,0,0)); d=ImageDraw.Draw(s)
    # Pixel-Rahmen (gestufte Ecken)
    st=12
    d.rectangle([12+st,12,bw+12-st,bh+12],fill=col+(255,)); d.rectangle([12,12+st,bw+12,bh+12-st],fill=col+(255,))
    d.rectangle([12+st+10,22,bw+2-st,bh+2],fill=(14,6,30,255)); d.rectangle([22,22+st,bw+2,bh+2-st],fill=(14,6,30,255))
    d.text(((bw+24)//2,(bh+24)//2+2),text,font=f,fill=col+(255,),anchor="mm")
    sc=1.8-0.8*pop(a); s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*min(1,a*3)*0.95)); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def card(d,y0,y1,col=CARD): d.rounded_rectangle([60,y0,1020,y1],28,fill=col,outline=LN,width=3)
def toggle(d,x,y,on,a=1.0,col=GN):
    d.rounded_rectangle([x,y,x+120,y+64],32,fill=col if on else (80,70,100))
    k=x+8+int(56*(a if on else 0)); d.ellipse([k,y+8,k+48,y+56],fill=OW)
def cursor(d,x,y):
    d.polygon([(x,y),(x,y+60),(x+16,y+46),(x+28,y+72),(x+38,y+67),(x+26,y+42),(x+46,y+42)],fill=OW,outline=(0,0,0))
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im); rain(d,t); head(d,t)
    if i==0:
        panel(im,t,"c",0,0.6,0.48,0.35,0.55); d=ImageDraw.Draw(im)
        d.text((W//2,1090),"SONY FÜTTERT KI",font=fit(d,"SONY FÜTTERT KI",FA,130,960),fill=OW,anchor="mm")
        d.text((W//2,1235),"MIT DEINEN DATEN?!",font=fit(d,"MIT DEINEN DATEN?!",FA,130,960),fill=YE,anchor="mm")
        d.text((W//2,1360),"Und Nein sagen geht nicht.",font=F(FM,46),fill=GY,anchor="mm")
        stamp(im,"KEIN NEIN?!",780,PY+80,1 if t<0.05 else pop(0.7+t/0.5),ang=-9,col=RD,size=70)
        return im
    if i==1:
        d.text((60,470),"PLAYSTATION-DATENSCHUTZERKLÄRUNG",font=fit(d,"PLAYSTATION-DATENSCHUTZERKLÄRUNG",FB,42,960),fill=GY,anchor="lm")
        a=ease((t-S[1])/0.4); y0=530+int(40*(1-a)); card(d,y0,y0+700,CARD2)
        d.text((100,y0+50),"§ PERSONENBEZOGENE DATEN",font=F(FMO,34),fill=VI,anchor="lm")
        lines=["Wir können personen-","bezogene Daten nutzen,","um neue Technologien","zu entwickeln – inklusive","Entwicklung und Training","von KI- und ML-Modellen."]
        tot=sum(len(l) for l in lines); n=int(tot*min(1,(t-S[1]-0.3)/2.4)); y=y0+130
        for k,l in enumerate(lines):
            s=l[:max(0,n)]; n-=len(l)
            if k>=4 and len(s)>0:
                hp=ease((t-S[1]-2.7)/0.6)
                if hp>0: d.rectangle([92,y-30,92+int((d.textlength(l,font=F(FMO,52))+16)*hp),y+30],fill=(120,96,10))
            d.text((100,y),s,font=F(FMO,52),fill=OW,anchor="lm"); y+=78
        d.text((100,y0+640),"sinngemäß übersetzt · Version 10 (08.2026)",font=F(FM,30),fill=GY,anchor="lm")
        d.text((60,1300),"Betrifft das PlayStation Network –",font=F(FM,40),fill=OW,anchor="lm")
        d.text((60,1355),"lt. TNW ca. 125 Mio. aktive Nutzer/Monat.",font=F(FM,40),fill=GY,anchor="lm")
        stamp(im,"KI-TRAINING",W//2+120,1520,(t-S[1]-3.4)/0.35,ang=-6,size=96)
        return im
    if i==2:
        d.text((60,470),"ZEITSTRAHL",font=F(FB,44),fill=GY,anchor="lm")
        card(d,520,1080)
        # zwei Kalenderblätter
        for k,(top,day,mon,lab,col) in enumerate([("GÜLTIG AB","29.","SEPT.","Neue Regeln aktiv",CY),("MAIL KOMMT","~25.","DEZ.","Rund um Weihnachten",RD)]):
            a=pop((t-S[2]-0.2-1.6*k)/0.35)
            if a<=0: continue
            x=150+k*480; w=int(150*a)
            d.rounded_rectangle([x+150-w,600,x+150+w,940],22,fill=OW)
            d.rectangle([x+150-w,600,x+150+w,670],fill=col)
            if a>0.8:
                d.text((x+150,635),top,font=F(FB,30),fill=(10,5,25),anchor="mm")
                d.text((x+150,770),day,font=F(FA,96),fill=(10,5,25),anchor="mm")
                d.text((x+150,880),mon,font=F(FA,46),fill=(10,5,25),anchor="mm")
                d.text((x+150,1000),lab,font=F(FM,32),fill=GY,anchor="mm")
        p=ease((t-S[2]-0.7)/1.3)
        if p>0:
            d.line([(460,770),(460+int(160*p),770)],fill=YE,width=8)
            if p>=1: d.polygon([(620,750),(650,770),(620,790)],fill=YE)
            ex=460+int(160*p); ey=700-int(30*math.sin(p*math.pi))
            d.rectangle([ex-34,ey-22,ex+34,ey+22],fill=OW); d.line([(ex-34,ey-22),(ex,ey+4),(ex+34,ey-22)],fill=(10,5,25),width=4)
        m=min(3,ease((t-S[2]-1.0)/1.6)*3)
        d.text((60,1200),f"FAST {m:.0f} MONATE",font=F(FA,110),fill=YE,anchor="lm")
        d.text((60,1310),"zwischen Gültigkeit und Info-Mail",font=F(FM,42),fill=OW,anchor="lm")
        d.text((60,1370),"lt. Notebookcheck / PC Gamer / TNW",font=F(FM,32),fill=GY,anchor="lm")
        stamp(im,"ZU SPÄT?!",780,1520,(t-S[2]-2.6)/0.35,ang=-7,col=RD,size=90)
        return im
    if i==3:
        d.text((60,470),"DEINE DATENSCHUTZ-OPTIONEN",font=F(FB,44),fill=GY,anchor="lm")
        card(d,520,1320)
        rows=[("Personalisierte Werbung",True),("Marketing-Mails",True),("Sprach-Transkription",True),("Daten für KI-Training",None)]
        for k,(txt,on) in enumerate(rows):
            t0=S[3]+0.15+0.35*k; a=ease((t-t0)/0.3)
            if a<=0: continue
            y=570+k*180; ox=int(40*(1-a))
            d.text((100+ox,y+55),txt,font=fit(d,txt,FB,46,600),fill=OW if on else YE,anchor="lm")
            if on is None:
                d.rounded_rectangle([760,y+20,980,y+90],16,outline=RD,width=4)
                d.text((870,y+55),"FEHLT",font=F(FMO,40),fill=RD,anchor="mm")
            else:
                toggle(d,840,y+23,True,ease((t-t0-0.3)/0.3))
            if k<3: d.line([(100,y+150),(980,y+150)],fill=LN,width=2)
        d.text((60,1400),"Opt-out speziell für KI-Training:",font=F(FM,44),fill=OW,anchor="lm")
        d.text((60,1460),"laut Berichten keins.",font=F(FM,44),fill=YE,anchor="lm")
        stamp(im,"KEIN OPT-OUT",W//2+60,1640,(t-S[3]-1.9)/0.35,ang=-6,col=RD,size=88)
        return im
    if i==4:
        d.rectangle([0,380,W,1700],fill=(6,3,14))
        a=pop((t-S[4])/0.4); w=int(470*a)
        if w>10:
            d.rounded_rectangle([W//2-w,520,W//2+w,1320],32,fill=CARD2,outline=VI,width=4)
        if a>0.8:
            d.text((W//2,610),"NEUE BEDINGUNGEN",font=F(FA,62),fill=OW,anchor="mm")
            d.text((W//2,720),"Wer PlayStation weiter nutzt,",font=F(FM,44),fill=GY,anchor="mm")
            d.text((W//2,780),"stimmt automatisch zu.",font=F(FM,44),fill=GY,anchor="mm")
            g=0.5+0.5*math.sin(t*6)
            d.rounded_rectangle([140-int(8*g),880-int(8*g),940+int(8*g),1030+int(8*g)],40,fill=tuple(int(GN[j]*(0.75+0.25*g)) for j in range(3)))
            d.text((W//2,955),"WEITERSPIELEN",font=F(FA,64),fill=(6,3,14),anchor="mm")
            d.rounded_rectangle([140,1080,940,1230],40,fill=(70,62,90))
            d.text((W//2,1155),"ABLEHNEN",font=F(FA,64),fill=(120,110,140),anchor="mm")
            d.line([(300,1155),(780,1155)],fill=RD,width=8)
            cx=760+int(14*math.sin(t*28)) if t>S[4]+0.9 else 820; cursor(d,cx,1150)
        d.text((W//2,1420),"„Keine Aktion nötig“ – heißt es in der Mail.",font=fit(d,"„Keine Aktion nötig“ – heißt es in der Mail.",FM,40,960),fill=OW,anchor="mm")
        stamp(im,"ALTERNATIVLOS",W//2,1580,(t-S[4]-1.0)/0.35,ang=-5,size=92)
        return im
    if i==5:
        panel(im,t,"h",S[5],0.7,0.55,0.3,0.6,scan=False); d=ImageDraw.Draw(im)
        d.text((W//2,1080),"UND SONY?",font=F(FA,140),fill=OW,anchor="mm")
        d.rounded_rectangle([300,1180,780,1320],60,fill=CARD2,outline=LN,width=3)
        for k in range(3):
            b=0.5+0.5*math.sin(t*8-k*0.9); r=18+8*b
            d.ellipse([440+k*100-r,1250-r,440+k*100+r,1250+r],fill=tuple(int(GY[j]*(0.6+0.4*b)) for j in range(3)))
        d.text((W//2,1400),"Bisher kein Kommentar (Stand 29.12.)",font=F(FM,40),fill=GY,anchor="mm")
        stamp(im,"FUNKSTILLE",W//2,PY+90,(t-S[5]-0.6)/0.35,ang=-7,col=CY,size=90)
        return im
    if i==6:
        panel(im,t,"g",S[6],0.55,0.45,0.6,0.4); d=ImageDraw.Draw(im)
        d.text((W//2,1070),"BLEIBT IHR TROTZDEM",font=fit(d,"BLEIBT IHR TROTZDEM",FA,96,960),fill=OW,anchor="mm")
        d.text((W//2,1190),"BEI PLAYSTATION?",font=fit(d,"BEI PLAYSTATION?",FA,120,960),fill=YE,anchor="mm")
        for k,(txt,col) in enumerate([("JA",GN),("NEIN",RD)]):
            a=pop((t-S[6]-0.6-0.35*k)/0.35)
            if a>0:
                cx=300+k*480; w2=int(200*a)
                d.rounded_rectangle([cx-w2,1300,cx+w2,1460],80,fill=CARD2,outline=col,width=6)
                if a>0.8:
                    toggle(d,cx-170,1348,k==0,1,col) if k==0 else toggle(d,cx-170,1348,False)
                    d.text((cx+60,1380),txt,font=F(FA,72),fill=col,anchor="mm")
        if t>S[6]+1.6: d.text((W//2,1560),"Ab in die Kommentare!",font=F(FM,44),fill=GY,anchor="mm")
        return im
    panel(im,t,"c",S[7],0.45,0.4,0.7,0.5); d=ImageDraw.Draw(im)
    d.text((W//2,1090),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FA,120,960),fill=OW,anchor="mm")
    d.text((W//2,1230),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,120,960),fill=YE,anchor="mm")
    d.text((W//2,1350),"PlayStation bleiben: Ja oder nein?",font=F(FM,44),fill=GY,anchor="mm")
    return im
if PREV:
    ts=[0.0]+[S[k]+min(3.2,(S[k+1]-S[k])*0.85) if k+1<len(S) else S[k]+1.5 for k in range(len(S))]+[S[1]+1.5]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(0).save(PREV.replace(".png","_f0.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
