from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np, os
W,H=2560,1440
F=lambda w,s: ImageFont.truetype(os.path.expanduser(f"~/Library/Fonts/Inter-{w}.otf"), s)
OUTD=os.path.expanduser("~/Desktop/Model deployment final/youtube/")
face=Image.open('face_37.0.png').convert('RGB')

def base(cw, left, top, color=1.0, grad=(1.15,1.75,240)):
    ch=int(cw*H/W)
    fr=face.crop((left,top,left+cw,top+ch)).resize((W,H),Image.LANCZOS)
    fr=ImageEnhance.Color(fr).enhance(color); fr=ImageEnhance.Contrast(fr).enhance(1.08)
    img=fr.convert('RGBA')
    x=np.linspace(0,1,W); a,b,m=grad
    al=np.clip(a-x*b,0,1)**1.1*m
    g=np.zeros((H,W,4),np.uint8); g[...,:3]=(14,12,11); g[...,3]=al[None,:].astype(np.uint8)
    img.alpha_composite(Image.fromarray(g,'RGBA'))
    return img

# ---- bold ----
img=base(2300,218,150)
d=ImageDraw.Draw(img)
d.rounded_rectangle((110,110,760,186),38,fill=(236,140,62))
d.text((140,122),"MODEL DEPLOYMENT · EP 2",font=F("Black",42),fill=(33,28,24))
d.text((100,250),"THE HIDDEN",font=F("Black",190),fill=(245,242,236),stroke_width=14,stroke_fill=(0,0,0))
f=F("Black",250); tw=d.textbbox((0,0),"KV CACHE",font=f)
d.rounded_rectangle((90,470,90+tw[2]+60,770),24,fill=(246,206,92))
d.text((120,480),"KV CACHE",font=f,fill=(20,17,15))
# 10 requests x 0.5 GB
x0,y0=110,880; bw,gap=96,14
for i in range(10):
    x=x0+i*(bw+gap)
    d.rounded_rectangle((x,y0,x+bw,y0+120),14,fill=(236,140,62) if i%2==0 else (214,120,50))
    d.text((x+bw/2,y0+60),"0.5",font=F("Black",40),fill=(20,17,15),anchor="mm")
d.text((x0,y0+150),"10 requests × 0.5 GB  =  5 GB of GPU memory",font=F("Bold",52),fill=(235,229,220))
img.convert('RGB').resize((1280,720),Image.LANCZOS).save(OUTD+"Episode 2 thumbnail.jpg",quality=92)

# ---- minimal ----
img=base(2500,-180+250,90,0.8,(1.15,1.75,250))
x=np.linspace(0,1,W); a=np.clip((0.62-x)/0.22,0,1); a=a*a*(3-2*a)*250
img2=base(2500,0,90,0.8,(0,0,0))
g=np.zeros((H,W,4),np.uint8); g[...,:3]=(12,12,13); g[...,3]=a[None,:].astype(np.uint8)
img2.alpha_composite(Image.fromarray(g,'RGBA'))
img=img2; d=ImageDraw.Draw(img)
WHITE=(245,243,240); MUTED=(150,148,145); ACC=(236,140,62)
X=150
d.text((X,270),"MODEL DEPLOYMENT  —  02",font=F("SemiBold",44),fill=MUTED)
d.text((X,380),"Prefill.",font=F("Black",200),fill=WHITE)
d.text((X,590),"Decode.",font=F("Black",200),fill=WHITE)
d.text((X,800),"KV cache.",font=F("Black",200),fill=ACC)
y0=1090
segs=[(0.30,(90,90,95)),(0.25,(150,150,155)),(0.40,ACC)]
xx=X
for frac,col in segs:
    w=int(1000*frac); d.rounded_rectangle((xx,y0,xx+w-8,y0+22),11,fill=col); xx+=w
d.text((X,y0+50),"what happens when your prompt hits the GPU",font=F("Medium",44),fill=MUTED)
img.convert('RGB').resize((1280,720),Image.LANCZOS).save(OUTD+"Episode 2 thumbnail - minimal.jpg",quality=93)
for n in ["Episode 2 thumbnail.jpg","Episode 2 thumbnail - minimal.jpg"]:
    Image.open(OUTD+n).resize((320,180),Image.LANCZOS).save("small_"+n.replace(' ','_'))
