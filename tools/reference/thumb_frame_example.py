from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, sys, os
W,H=2560,1440
F=lambda w,s: ImageFont.truetype(os.path.expanduser(f"~/Library/Fonts/Inter-{w}.otf"), s)
face=Image.open('face_176.5.png').convert('RGB')
# head + shoulders, placed on the right
cw=2300; ch=int(cw*H/W)
box=(298, 150, 298+cw, 150+ch)
fr=face.crop(box).resize((W,H),Image.LANCZOS)
from PIL import ImageEnhance
fr=ImageEnhance.Contrast(fr).enhance(1.08); fr=ImageEnhance.Brightness(fr).enhance(1.05)
img=fr.copy().convert('RGBA')
# dark gradient from the left so text reads
g=np.zeros((H,W,4),np.uint8); x=np.linspace(0,1,W)
a=np.clip(1.15-x*1.75,0,1)**1.1*240
g[...,3]=a[None,:].astype(np.uint8); g[...,0:3]=(14,12,11)
img.alpha_composite(Image.fromarray(g,'RGBA'))
d=ImageDraw.Draw(img)
def outlined(xy,t,f,fill,stroke=(0,0,0),sw=14):
    d.text(xy,t,font=f,fill=fill,stroke_width=sw,stroke_fill=stroke)
# kicker
d.rounded_rectangle((110,110,760,186),38,fill=(236,140,62))
d.text((140,122),"MODEL DEPLOYMENT · EP 1",font=F("Black",42),fill=(33,28,24))
# headline
outlined((100,250),"WHY IS MY",F("Black",190),(245,242,236))
f=F("Black",250); tw=d.textbbox((0,0),"GPU FULL?",font=f)
d.rounded_rectangle((90,470,90+tw[2]+60,470+300),24,fill=(246,206,92))
d.text((120,480),"GPU FULL?",font=f,fill=(20,17,15))
# VRAM bar
x0,y0,x1,y1=110,880,1250,1010
d.rounded_rectangle((x0,y0,x1,y1),20,outline=(245,242,236),width=8,fill=(20,18,16))
m=x0+int((x1-x0)*28/40)
d.rounded_rectangle((x0+10,y0+10,m,y1-10),14,fill=(78,186,170))
d.text((x0+40,y0+28),"27B model · 28 GB",font=F("Black",58),fill=(20,17,15))
d.text(((m+x1)//2,(y0+y1)//2),"?",font=F("Black",110),fill=(214,84,66),anchor="mm")
d.text((x0,y1+30),"40 GB VRAM",font=F("Bold",56),fill=(220,214,204))
img.convert('RGB').resize((1280,720),Image.LANCZOS).save(sys.argv[1],quality=92)
