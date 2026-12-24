# Vorlage "Abo-Brief / Absage-Schreiben vom Abo-Service" (Petrol/Briefpapier-Creme/Tinte/Signalorange/Abo-Grün):
# Briefkopf ABO-SERVICE mit Kuvert-Icon + MITTEILUNG-Pill, Bildpanel mit Briefmarken-Zackenrand, Briefbogen mit
# Schreibmaschinen-Text (tippt sich auf), Leistungs-Tabelle mit Häkchen/Kreuz, durchgestrichene Abo-Pill im "Trailer",
# Zitat-Notizzettel, Jahres-Zähler 2021→2026 mit Kalender, runde Post-Stempel, JA/NEIN-Ankreuzfelder.
# Aufruf: python3 abo_brief.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> <S als kommagetrennte Zeiten> [preview.png]
import sys, subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FT="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
PT=(9,44,48); PT2=(14,58,62); PA=(247,242,228); INK=(30,34,40); GY=(120,124,120); OR=(255,116,24); AG=(40,170,90); RD=(214,40,48)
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
BGIM=Image.new("RGB",(W,H),PT); _d=ImageDraw.Draw(BGIM)
for k in range(-H,W,46): _d.line([(k,0),(k+H,H)],fill=PT2,width=14)
def prep(n,tint,amt,dark=(6,26,30)):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.35)).enhance(1.2)
    g=im.convert("L"); im=Image.blend(im,Image.composite(Image.new("RGB",im.size,tint),Image.new("RGB",im.size,dark),g),amt)
    r=1300/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"a":prep("couch_gamer.png",(255,150,70),0.5),"b":prep("glitch.png",(90,220,200),0.45),"c":prep("countdown.png",(255,190,90),0.5)}
PX,PY,PW,PH=80,410,920,470
def stampmask(w,h,r=14):
    m=Image.new("L",(w,h),255); d=ImageDraw.Draw(m)
    for x in range(0,w+1,2*r): d.ellipse([x-r//2,-r//2,x+r//2,r//2],fill=0); d.ellipse([x-r//2,h-r//2,x+r//2,h+r//2],fill=0)
    for y in range(0,h+1,2*r): d.ellipse([-r//2,y-r//2,r//2,y+r//2],fill=0); d.ellipse([w-r//2,y-r//2,w+r//2,y+r//2],fill=0)
    return m
MASK=stampmask(PW,PH)
def head(d,t):
    d.rounded_rectangle([60,186,262,234],24,fill=(4,22,26),outline=(60,100,100),width=2); d.text((161,210),"KI-generiert",font=F(FM,30),fill=(235,235,235),anchor="mm")
    # Kuvert-Icon
    x,y=64,286; d.rectangle([x,y,x+84,y+58],fill=PA); d.line([(x,y),(x+42,y+34),(x+84,y)],fill=INK,width=5)
    d.text((170,316),"ABO-SERVICE",font=F(FN,66),fill=PA,anchor="lm")
    a=0.75+0.25*math.sin(t*5)
    d.rounded_rectangle([700,286,1020,346],30,fill=tuple(int(c*a) for c in OR)); d.text((860,316),"MITTEILUNG",font=F(FB,34),fill=INK,anchor="mm")
    d.line([(60,380),(1020,380)],fill=(40,96,100),width=3)
def panel(im,t,key,t0,z0,z1,ox0,ox1,oy=0.45):
    src=IM[key]; p=ease((t-t0)/6)
    z=z0+(z1-z0)*p; ox=ox0+(ox1-ox0)*p
    cw=int(src.width*z); ch=int(cw*PH/PW)
    if ch>src.height: ch=src.height; cw=int(ch*PW/PH)
    x=int((src.width-cw)*ox); y=int((src.height-ch)*oy)
    c=src.crop((x,y,x+cw,y+ch)).resize((PW,PH),Image.BILINEAR)
    bg=Image.new("RGB",(PW+28,PH+28),PA); im.paste(bg,(PX-14,PY-14),stampmask(PW+28,PH+28,16))
    im.paste(c,(PX,PY),MASK)
def stamp(im,text,cx,cy,a,col=RD,size=60,ang=-12,rnd=True):
    if a<=0: return
    f=F(FN,size); tw=int(ImageDraw.Draw(Image.new("RGB",(1,1))).textlength(text,font=f))
    if rnd: bw=bh=max(tw+80,size*3)
    else: bw,bh=tw+80,size+60
    s=Image.new("RGBA",(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(s)
    if rnd:
        d.ellipse([4,4,bw-5,bh-5],outline=col+(255,),width=10); d.ellipse([22,22,bw-23,bh-23],outline=col+(255,),width=4)
    else:
        d.rectangle([4,4,bw-5,bh-5],outline=col+(255,),width=9)
    d.text((bw//2,bh//2),text,font=f,fill=col+(255,),anchor="mm")
    random.seed(len(text)*7)
    for _ in range(60):
        x,y=random.randint(0,bw),random.randint(0,bh); d.ellipse([x,y,x+5,y+5],fill=(0,0,0,0))
    sc=1.7-0.7*pop(a); s=s.resize((max(1,int(bw*sc)),max(1,int(bh*sc))),Image.BILINEAR).rotate(ang,expand=True,resample=Image.BICUBIC)
    al=s.split()[3].point(lambda v:int(v*0.92*min(1,a*3))); s.putalpha(al)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def letter(d,y0,y1):
    d.rectangle([66,y0+8,1026,y1+8],fill=(4,24,28)); d.rectangle([60,y0,1020,y1],fill=PA)
    for y in range(y0+70,y1-20,64): d.line([(100,y),(980,y)],fill=(226,220,204),width=2)
    d.line([(150,y0),(150,y1)],fill=(240,170,150),width=2)
def typed(d,x,y,txt,t,t0,font,col=INK,cps=34):
    n=int(max(0,(t-t0)*cps)); s=txt[:n]
    d.text((x,y),s,font=font,fill=col,anchor="lm")
    if n<len(txt) and int(t*4)%2==0 and n>0: d.text((x+d.textlength(s,font=font)+4,y),"▌",font=font,fill=OR,anchor="lm")
def check(d,x,y,ok,a=1):
    if a<=0: return
    r=int(30*min(1,a))
    d.rounded_rectangle([x-r,y-r,x+r,y+r],8,fill=AG if ok else RD)
    if ok: d.line([(x-14,y),(x-4,y+12),(x+16,y-12)],fill=PA,width=7)
    else: d.line([(x-12,y-12),(x+12,y+12)],fill=PA,width=7); d.line([(x-12,y+12),(x+12,y-12)],fill=PA,width=7)
def box(d,cx,cy,txt,col,a,x_on=False):
    if a<=0: return
    s=min(1,a)
    w=int(360*s); h=int(150*s)
    d.rounded_rectangle([cx-w//2,cy-h//2,cx+w//2,cy+h//2],20,fill=PA,outline=col,width=8)
    q=int(44*s); bx=cx-w//2+40
    d.rectangle([bx,cy-q,bx+2*q,cy+q],outline=INK,width=6)
    if x_on: d.line([(bx+8,cy-q+8),(bx+2*q-8,cy+q-8)],fill=col,width=9); d.line([(bx+8,cy+q-8),(bx+2*q-8,cy-q+8)],fill=col,width=9)
    d.text((bx+2*q+30,cy),txt,font=F(FN,int(96*max(0.2,s))),fill=col,anchor="lm")
def frame(t):
    i=seg(t); im=BGIM.copy(); d=ImageDraw.Draw(im)
    head(d,t)
    if i==0:
        panel(im,t,"a",0,0.6,0.5,0.35,0.6); d=ImageDraw.Draw(im)
        d.text((W//2,1060),"KOTOR IM GAME PASS?",font=fit(d,"KOTOR IM GAME PASS?",FN,150,960),fill=PA,anchor="mm")
        d.text((W//2,1250),"VERGESST ES!",font=fit(d,"VERGESST ES!",FN,200,960),fill=OR,anchor="mm")
        d.text((W//2,1400),"Zum Start: nicht im Abo",font=F(FM,50),fill=(170,200,196),anchor="mm")
        stamp(im,"?!",900,PY+60,1.0,col=OR,size=80,ang=10)
        if t>1.85: stamp(im,"ABGELEHNT",W//2,PY+PH//2,(t-1.85)/0.3,col=RD,size=80,ang=-10,rnd=False)
        return im
    if i==1:
        letter(d,420,1520)
        d.text((180,470),"Betreff: KOTOR Remake",font=F(FB,48),fill=INK,anchor="lm")
        d.text((180,530),"Absender: Saber-Chef Matt Karch",font=F(FM,36),fill=GY,anchor="lm")
        d.line([(180,580),(980,580)],fill=INK,width=3)
        f=F(FT,40)
        typed(d,180,660,"Sehr geehrte Abonnenten,",t,S[1]+0.2,f,cps=48)
        typed(d,180,724,"zum Start kommt das Remake",t,S[1]+0.8,f,cps=48)
        typed(d,180,788,"sicher NICHT in den Game Pass.",t,S[1]+1.5,f,col=RD,cps=48)
        rows=[("Game Pass zum Start",False),("Kauf zum Vollpreis",True)]
        for k,(nm,ok) in enumerate(rows):
            a=ease((t-S[1]-3.0-0.4*k)/0.3)
            if a<=0: continue
            y=930+k*110; d.rounded_rectangle([180,y-44,980,y+44],14,fill=(236,230,212))
            d.text((220,y),nm,font=F(FB,44),fill=INK,anchor="lm"); check(d,920,y,ok,a)
        d.text((180,1180),"sinngemäß lt. Game File / Kotaku, 22.12.",font=F(FM,32),fill=GY,anchor="lm")
        stamp(im,"OFFIZIELL",800,1380,(t-S[1]-1.6)/0.3,col=RD,size=54,ang=-14)
        return im
    if i==2:
        panel(im,t,"b",S[2],0.7,0.55,0.2,0.6); d=ImageDraw.Draw(im)
        # Fake-Player-Leiste im Panel
        d.rectangle([PX,PY+PH-70,PX+PW,PY+PH],fill=(4,22,26)); p=min(1,(t-S[2])/2.6)
        d.rectangle([PX+30,PY+PH-38,PX+30+int((PW-60)*p),PY+PH-30],fill=OR)
        d.polygon([(PX+40,PY+PH-60),(PX+40,PY+PH-46),(PX+52,PY+PH-53)],fill=PA)
        d.text((60,980),"GELEAKTER XBOX-TRAILER",font=fit(d,"GELEAKTER XBOX-TRAILER",FN,96,960),fill=PA,anchor="lm")
        d.text((60,1070),"Am Ende eingeblendet:",font=F(FM,44),fill=(170,200,196),anchor="lm")
        a=pop((t-S[2]-0.5)/0.4)
        if a>0:
            w=int(520*a); d.rounded_rectangle([W//2-w//2,1150,W//2+w//2,1290],70,fill=AG)
            d.text((W//2,1220),"GAME PASS",font=F(FN,int(96*max(0.2,a))),fill=PA,anchor="mm")
            q=ease((t-S[2]-1.5)/0.4)
            if q>0: d.line([(W//2-300,1300),(W//2-300+int(600*q),1140)],fill=RD,width=16)
        d.text((W//2,1380),"Saber: kein Day-One-Deal unterschrieben",font=fit(d,"Saber: kein Day-One-Deal unterschrieben",FM,40,960),fill=(170,200,196),anchor="mm")
        stamp(im,"GELEAKT",880,PY+70,(t-S[2]-0.9)/0.3,col=OR,size=48,ang=12)
        return im
    if i==3:
        panel(im,t,"b",S[3],0.5,0.42,0.7,0.5); d=ImageDraw.Draw(im)
        d.text((60,970),"KARCHS ANTWORT:",font=F(FN,90),fill=PA,anchor="lm")
        a=ease((t-S[3]-1.0)/0.4)
        if a>0:
            y=1070+int(60*(1-a))
            note=Image.new("RGBA",(900,330),(0,0,0,0)); nd=ImageDraw.Draw(note)
            nd.rectangle([0,0,899,329],fill=(255,226,120,255)); nd.rectangle([0,0,899,40],fill=(240,200,80,255))
            nd.text((450,140),"„Keine Ahnung, wie",font=F(FB,64),fill=INK+(255,),anchor="mm")
            nd.text((450,225),"das passiert ist.“",font=F(FB,64),fill=INK+(255,),anchor="mm")
            nd.text((870,300),"sinngemäß",font=F(FM,26),fill=(90,80,40,255),anchor="rm")
            note=note.rotate(-3,expand=True,resample=Image.BICUBIC); im.paste(note,(W//2-note.width//2,y),note)
        stamp(im,"UPS?!",860,1520,(t-S[3]-2.0)/0.3,col=RD,size=64,ang=-10)
        return im
    if i==4:
        panel(im,t,"c",S[4],0.65,0.5,0.6,0.3); d=ImageDraw.Draw(im)
        p=ease((t-S[4]-0.3)/1.6); yr=2021+int(round(5*p))
        d.text((60,960),"ANGEKÜNDIGT",font=F(FN,70),fill=(170,200,196),anchor="lm")
        # Kalenderblatt
        d.rectangle([60,1040,500,1440],fill=PA); d.rectangle([60,1040,500,1120],fill=RD)
        d.text((280,1080),"JAHR",font=F(FB,44),fill=PA,anchor="mm")
        d.text((280,1280),str(yr),font=F(FN,170),fill=INK,anchor="mm")
        d.text((560,1110),"Release-Termin:",font=F(FM,44),fill=PA,anchor="lm")
        if t>S[4]+2.4:
            d.text((560,1230),"???",font=F(FN,150),fill=OR,anchor="lm")
        d.text((560,1360),f"{yr-2021} Jahre später",font=F(FB,46),fill=PA,anchor="lm")
        stamp(im,"KEIN TERMIN",780,1580,(t-S[4]-3.0)/0.3,col=OR,size=52,ang=-8,rnd=False)
        return im
    if i==5:
        letter(d,430,1350)
        d.text((180,490),"MEINUNG DER REDAKTION",font=F(FB,44),fill=GY,anchor="lm")
        d.line([(180,540),(980,540)],fill=INK,width=3)
        lines=["WER NUR AUF","GAME PASS","WARTET, IST","SELBST SCHULD."]
        for k,l in enumerate(lines):
            a=ease((t-S[5]-0.5-0.45*k)/0.3)
            if a<=0: continue
            d.text((180+int(40*(1-a)),640+k*170),l,font=fit(d,l,FN,150,800),fill=RD if k==3 else INK,anchor="lm")
        stamp(im,"MEINUNG",820,1470,(t-S[5]-2.2)/0.3,col=OR,size=56,ang=-12)
        return im
    if i==6:
        panel(im,t,"a",S[6],0.45,0.4,0.7,0.5); d=ImageDraw.Draw(im)
        d.text((W//2,1010),"VOLLPREIS ZAHLEN?",font=fit(d,"VOLLPREIS ZAHLEN?",FN,140,960),fill=PA,anchor="mm")
        d.text((W//2,1120),"Bitte ankreuzen:",font=F(FM,46),fill=(170,200,196),anchor="mm")
        box(d,300,1300,"JA",AG,pop((t-S[6]-0.4)/0.35),x_on=t>S[6]+1.8)
        box(d,780,1300,"NEIN",RD,pop((t-S[6]-0.8)/0.35),x_on=t>S[6]+2.1)
        if t>S[6]+1.4: d.text((W//2,1460),"Ab in die Kommentare!",font=F(FM,46),fill=PA,anchor="mm")
        return im
    panel(im,t,"c",S[7],0.5,0.42,0.3,0.5); d=ImageDraw.Draw(im)
    d.text((W//2,1080),"FOLGE DEM KANAL",font=fit(d,"FOLGE DEM KANAL",FN,140,960),fill=PA,anchor="mm")
    d.text((W//2,1240),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FN,140,960),fill=OR,anchor="mm")
    d.text((W//2,1370),"KOTOR zum Vollpreis: Ja oder nein?",font=fit(d,"KOTOR zum Vollpreis: Ja oder nein?",FM,46,960),fill=(170,200,196),anchor="mm")
    return im
if PREV:
    ts=[0.0,2.4]+[S[k]+min(3.0,(S[k+1]-S[k])*0.9) if k+1<len(S) else S[k]+1.5 for k in range(1,len(S))]
    th=[frame(x).resize((360,640)) for x in ts[:10]]
    sheet=Image.new("RGB",(360*5,640*2),(0,0,0)); [sheet.paste(x,((k%5)*360,(k//5)*640)) for k,x in enumerate(th)]; sheet.save(PREV); frame(2.6).save(PREV.replace(".png","_hook.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(int(TOTAL*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
