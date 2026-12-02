# Vorlage "Zeitung / Kleinanzeigen-Brett" (Zeitungspapier-Creme/Tinte/Signalrot/Senfgelb): Zeitungs-Kopfzeile,
# Schlagzeile + Foto im Rasterdruck-Look, AUSVERKAUFT-Stempel, Händler-Checkliste mit Kreuzen, Abreiß-Kleinanzeigen
# mit hochzählendem Preis + durchgestrichener UVP, Lieferstatus-Balken, Zitat-Karte, JA/NEIN-Buttons, Endkarte.
# Aufruf: python3 kleinanzeige.py <vo.mp3> <out_noaudio.mp4> <bilder_dir> [preview.png]
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
W,H,FPS=1080,1920,30
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FM="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
PA=(238,230,212); PA2=(224,214,192); INK=(24,22,26); RD=(206,38,38); MU=(232,176,36); GR=(120,112,100); WH=(252,250,245)
VO,OUT,BD=sys.argv[1],sys.argv[2],sys.argv[3]; PREV=sys.argv[4] if len(sys.argv)>4 else None
TOTAL=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",VO]))
S=[0,4.2,7.9,12.4,17.6,20.4,23.1,27.2]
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
def load(n,mode,w=1100):
    im=Image.open(os.path.join(BD,n)).convert("RGB")
    if mode=="duo":   # Zeitungsdruck: Graustufen -> Tinte/Papier
        g=ImageOps.autocontrast(im.convert("L"),cutoff=2); im=ImageOps.colorize(g,INK,PA)
    elif mode=="warm":
        im=ImageEnhance.Color(im).enhance(0.55); im=Image.blend(im,Image.new("RGB",im.size,MU),0.18)
    r=w*1.5/im.width; return im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
IM={"pad":load("controller.png","duo"),"regal":load("spieleregal.png","warm"),"geld":load("geldregen.png","duo"),"sofa":load("couch_gamer.png","duo")}
def crop(key,z,ox,oy,pw,ph):
    im=IM[key]; cw=int(im.width*z); ch=int(cw*ph/pw)
    if ch>im.height: ch=im.height; cw=int(ch*pw/ph)
    x=int((im.width-cw)*ox); y=int((im.height-ch)*oy)
    return im.crop((x,y,x+cw,y+ch)).resize((pw,ph),Image.BILINEAR)
# Papier-Hintergrund mit feinen Spaltenlinien
BGI=Image.new("RGB",(W,H),PA); bd=ImageDraw.Draw(BGI)
for y in range(0,H,7): bd.line([(0,y),(W,y)],fill=(234,226,207))
def header(d,sub="AUSGABE 02.12.2026"):
    d.text((W//2,120),"DIE GAMING-ZEITUNG",font=F(FA,64),fill=INK,anchor="mm")
    d.line([(60,165),(W-60,165)],fill=INK,width=5); d.line([(60,175),(W-60,175)],fill=INK,width=2)
    d.text((70,200),sub,font=F(FM,28),fill=GR,anchor="lm"); 
def stamp(im,text,col,cx,cy,ang,sc,w=760,h=180,size=110):
    if sc<=0: return
    tmp=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rounded_rectangle([10,10,w+29,h+29],14,outline=col+(235,),width=14)
    d.text(((w+40)//2,(h+40)//2),text,font=fit(d,text,FA,size,w-70),fill=col+(240,),anchor="mm")
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC); s=max(0.05,sc)
    tmp=tmp.resize((int(tmp.width*s),int(tmp.height*s)),Image.BILINEAR)
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def pill(d,txt,cx,y,bg,fg,size=50,maxw=960):
    f=fit(d,txt,FB,size,maxw-70); bw=d.textlength(txt,font=f)+70
    d.rounded_rectangle([cx-bw/2+6,y+8,cx+bw/2+6,y+98],14,fill=INK); d.rounded_rectangle([cx-bw/2,y,cx+bw/2,y+90],14,fill=bg)
    d.text((cx,y+45),txt,font=f,fill=fg,anchor="mm")
def photo(im,key,z,ox,oy,box,frame=INK):
    x0,y0,x1,y1=box; im.paste(crop(key,z,ox,oy,x1-x0,y1-y0),(x0,y0)); ImageDraw.Draw(im).rectangle(box,outline=frame,width=6)
def zettel(im,title,sub,uvp,price,p,strike,x0,y0,ang=0,pre=""):
    """Kleinanzeigen-Zettel mit Abreiß-Streifen; price zählt von uvp hoch (p 0..1)."""
    w,h=860,720; tmp=Image.new("RGBA",(w+30,h+30),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.rectangle([18,18,w+18,h+18],fill=(0,0,0,70)); d.rectangle([0,0,w,h],fill=WH)
    d.ellipse([w//2-18,14,w//2+18,50],fill=RD)  # Pin
    d.text((w//2,110),"VERKAUFE",font=F(FA,72),fill=RD,anchor="mm")
    d.text((w//2,200),title,font=fit(d,title,FA,100,w-80),fill=INK,anchor="mm")
    d.text((w//2,275),sub,font=F(FM,38),fill=GR,anchor="mm")
    v=uvp+(price-uvp)*ease(p); txt=pre+f"{int(round(v)):,} €".replace(",",".")
    d.text((w//2,420),txt,font=fit(d,txt,FA,170,w-60),fill=INK,anchor="mm")
    ut=f"UVP {uvp:.2f} €".replace(".",",") ; f=F(FB,50); uw=d.textlength(ut,font=f)
    d.text((w//2,545),ut,font=f,fill=GR,anchor="mm")
    if strike>0: d.line([(w//2-uw/2-10,548),(w//2-uw/2-10+(uw+20)*ease(strike),548)],fill=RD,width=9)
    for k in range(7):  # Abreiß-Streifen
        x=20+k*(w-40)/7; d.line([(x,610),(x,h)],fill=PA2,width=3)
        tt=Image.new("RGBA",(110,40),(0,0,0,0)); ImageDraw.Draw(tt).text((55,20),"Tel. ???",font=F(FM,24),fill=GR+(255,),anchor="mm")
        tt=tt.rotate(90,expand=True); tmp.paste(tt,(int(x+20),620),tt)
    tmp=tmp.rotate(ang,expand=True,resample=Image.BICUBIC); im.paste(tmp,(x0,y0),tmp)
def frame(t):
    i=seg(t); im=BGI.copy(); d=ImageDraw.Draw(im); header(d)
    if i==0:
        k=t/4.2; photo(im,"pad",0.62-0.08*k,0.45,0.45,(70,250,1010,900)); d=ImageDraw.Draw(im)
        d.text((W//2,1030),"XBOX IST TOT?",font=fit(d,"XBOX IST TOT?",FA,190,960),fill=INK,anchor="mm")
        d.line([(80,1150),(W-80,1150)],fill=INK,width=3)
        d.text((W//2,1215),"Komisch. Dann erklärt mal das hier:",font=F(FM,46),fill=GR,anchor="mm")
        if t>1.5:
            pv=pop((t-1.5)/0.3)
            d.text((W//2,1400),"KOMPLETT",font=F(FA,int(140*cl(pv))),fill=INK,anchor="mm")
            stamp(im,"AUSVERKAUFT!",RD,W//2,1600,-6,pv*0.95,w=860,h=200,size=140)
    elif i==1:
        d.text((W//2,345),"BUNDESWEIT",font=F(FA,160),fill=INK,anchor="mm")
        d.text((W//2,500),"VERGRIFFEN",font=F(FA,160),fill=RD,anchor="mm")
        photo(im,"regal",0.55-0.05*(t-S[1])/3.7,0.6,0.5,(70,600,1010,1000)); d=ImageDraw.Draw(im)
        rows=[("Elektromarkt",4.9),("Online-Shop",5.6),("Hersteller-Shop",6.3)]
        for kk,(lab,ts) in enumerate(rows):
            y=1060+kk*120; pv=pop((t-ts)/0.3)
            d.rounded_rectangle([90,y,990,y+100],12,fill=WH,outline=INK,width=3)
            d.text((130,y+50),lab,font=F(FB,50),fill=INK,anchor="lm")
            d.text((780,y+50),"Lager:",font=F(FM,40),fill=GR,anchor="rm")
            if pv>0: d.text((880,y+50),"✗ 0",font=F(FB,int(60*cl(pv))),fill=RD,anchor="mm")
        d.text((W//2,1460),"Xbox Series X|S – seit dem GTA-VI-Start",font=F(FB,44),fill=INK,anchor="mm")
        d.text((W//2,1530),"lt. GamesWirtschaft, 01.12.2026",font=F(FM,32),fill=GR,anchor="mm")
    elif i==2:
        d.text((W//2,325),"DRITTHÄNDLER-PREIS",font=fit(d,"DRITTHÄNDLER-PREIS",FA,120,960),fill=INK,anchor="mm")
        p=(t-8.4)/2.4; zettel(im,"XBOX SERIES S","512 GB · originalverpackt",499.99,800,p,(t-11.3)/0.4,95,410,ang=-2)
        d=ImageDraw.Draw(im)
        if t>11.3:
            pv=pop((t-11.3)/0.3)
            stamp(im,"STATT 500 €",RD,W//2,1360,5,pv*0.9,w=700,h=170,size=110)
            d.text((W//2,1530),"Händler: 700 bis 800 €",font=F(FB,48),fill=INK,anchor="mm")
    elif i==3:
        d.text((W//2,325),"UND DIE SERIES X?",font=fit(d,"UND DIE SERIES X?",FA,130,960),fill=INK,anchor="mm")
        p=(t-13.6)/1.6; zettel(im,"XBOX SERIES X","mit Laufwerk · originalverpackt",799.99,1200,p,(t-13.8)/0.4,95,410,ang=2,pre="ab ")
        d=ImageDraw.Draw(im)
        if t>15.8:
            pv=pop((t-15.8)/0.3)
            stamp(im,"+50 % AUFPREIS",RD,W//2,1430,-5,pv*0.95,w=820,h=190,size=130)
        d.text((W//2,1640),"lt. GamesWirtschaft (Dritthändler, 01.12.)",font=F(FM,32),fill=GR,anchor="mm")
    elif i==4:
        d.text((W//2,355),"NACHSCHUB?",font=F(FA,180),fill=INK,anchor="mm")
        d.rounded_rectangle([90,520,990,900],20,fill=WH,outline=INK,width=4)
        d.text((140,590),"LIEFERSTATUS",font=F(FB,44),fill=GR,anchor="lm")
        # Balken, der hängen bleibt
        p=min(0.18,ease((t-S[4])/0.8)*0.18)
        d.rounded_rectangle([140,650,940,730],16,fill=PA2); d.rounded_rectangle([140,650,140+800*p+1,730],16,fill=MU)
        dots="."*(1+int(t*3)%3)
        d.text((140,810),"Microsoft: keine Angabe"+(dots if t<18.6 else ""),font=F(FB,46),fill=INK,anchor="lm")
        if t>18.6:
            pv=pop((t-18.6)/0.3)
            stamp(im,"KEINE ANZEICHEN",RD,W//2,1120,-4,pv*0.95,w=880,h=190,size=130)
            d.text((W//2,1320),"sagen Händler – Preise bleiben hoch,",font=F(FB,44),fill=INK,anchor="mm")
            d.text((W//2,1385),"bis Microsoft nachliefert",font=F(FB,44),fill=INK,anchor="mm")
        d.text((W//2,1500),"lt. GamesWirtschaft, 01.12.2026",font=F(FM,32),fill=GR,anchor="mm")
    elif i==5:
        k=(t-S[5])/2.7; photo(im,"sofa",0.6-0.08*k,0.5,0.4,(70,250,1010,820)); d=ImageDraw.Draw(im)
        pv=pop((t-S[5])/0.35)
        d.rectangle([110,900,990,1290],fill=WH,outline=INK,width=4)
        d.text((150,930),"„",font=F(FA,180),fill=RD,anchor="lt")
        d.text((W//2,1060),"KEINER WILL",font=F(FA,int(120*cl(pv))),fill=INK,anchor="mm")
        d.text((W//2,1190),"MEHR EINE XBOX!",font=fit(d,"MEHR EINE XBOX!",FA,int(120*cl(pv)),840),fill=INK,anchor="mm")
        d.text((W//2,1350),"– angeblich das halbe Internet",font=F(FM,42),fill=GR,anchor="mm")
        if t>21.6: stamp(im,"AHA.",RD,W//2,1570,6,pop((t-21.6)/0.3)*0.9,w=440,h=180,size=140)
    elif i==6:
        d.text((W//2,355),"1.200 € FÜR",font=F(FA,170),fill=INK,anchor="mm")
        d.text((W//2,535),"EINE XBOX?",font=F(FA,170),fill=RD,anchor="mm")
        for kk,(lab,sub,col,fg,ts) in enumerate([("JA","GTA VI wartet nicht!",MU,INK,26.1),("NEIN","Niemals – ich warte",INK,WH,26.6)]):
            y=700+kk*300; pv=pop((t-ts)/0.32)
            if pv<=0: d.rounded_rectangle([110,y,970,y+250],18,outline=GR,width=4); continue
            d.rounded_rectangle([118,y+10,978,y+260],18,fill=(0,0,0)); d.rounded_rectangle([110,y,970,y+250],18,fill=col)
            d.text((W//2,y+100),lab,font=F(FA,int(130*cl(pv))),fill=fg,anchor="mm")
            d.text((W//2,y+200),sub,font=F(FB,44),fill=fg,anchor="mm")
        if t>24.0: pill(d,"↓ SCHREIB'S IN DIE KOMMENTARE",W//2,1360,RD,WH,46)
    else:
        pv=pop((t-S[7])/0.4)
        d.rectangle([100,420,980,1300],fill=WH,outline=INK,width=6)
        d.rectangle([100,420,980,560],fill=RD); d.text((W//2,490),"SONDERAUSGABE",font=F(FA,90),fill=WH,anchor="mm")
        d.text((W//2,760),"FOLGE DEM",font=fit(d,"FOLGE DEM",FA,int(150*cl(pv)),760),fill=INK,anchor="mm")
        d.text((W//2,940),"KANAL",font=F(FA,int(170*cl(pv))),fill=INK,anchor="mm")
        d.text((W//2,1120),"FÜR MEHR INFOS!",font=fit(d,"FÜR MEHR INFOS!",FA,int(115*cl(pv)),760),fill=RD,anchor="mm")
        d.text((W//2,1240),"GAMING FACTS & NEWS",font=F(FB,34),fill=INK,anchor="mm")
        pill(d,"1.200 € – JA oder NEIN? → Kommentare",W//2,1460,MU,INK,42)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    bx,by=W-300,174
    od.rounded_rectangle([bx,by,bx+230,by+52],26,fill=(0,0,0,140)); od.text((bx+115,by+26),"KI-generiert",font=F(FM,32),fill=(255,255,255,230),anchor="mm")
    im=im.convert("RGBA"); im.alpha_composite(ov); return im.convert("RGB")
N=int(TOTAL*FPS)+int(0.8*FPS)
if PREV:
    ts=[0.0,2.5,5.0,6.8,9.5,11.8,14.5,16.5,19.5,21.9,26.8,28.0]
    sheet=Image.new("RGB",(W//4*6,H//4*2),(0,0,0))
    for k,tt in enumerate(ts): sheet.paste(frame(tt).resize((W//4,H//4)),((k%6)*W//4,(k//6)*H//4))
    sheet.save(PREV); frame(2.5).save(PREV.replace(".png","_hook.png")); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait()
