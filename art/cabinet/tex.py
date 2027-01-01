from PIL import Image, ImageDraw, ImageFont
import random, qrcode, math
random.seed(4)
T='tex/'
from fontTools.ttLib import TTFont
import glob,os
def conv(src,dst):
    if not os.path.exists(dst):
        f=TTFont(src); f.flavor=None; f.save(dst)
B='node_modules/@fontsource/'
conv(B+'dela-gothic-one/files/dela-gothic-one-latin-400-normal.woff2',T+'dela.ttf')
conv(B+'zen-kaku-gothic-new/files/zen-kaku-gothic-new-latin-700-normal.woff2',T+'zen.ttf')
D=lambda s: ImageFont.truetype(T+'dela.ttf',s); Z=lambda s: ImageFont.truetype(T+'zen.ttf',s)
NAVY='#10104a'; ROSE='#e58f9f'; MINT='#7fcfc3'; SKY='#63b8de'; SUN='#f6b73c'; PAPER='#fbfaf5'
def scribble(d,x,y,w,c='#2b3f9a',lw=5):
    px=x; pts=[]
    while px<x+w:
        pts.append((px,y+random.uniform(-15,13))); px+=random.uniform(6,15)
    d.line(pts,fill=c,width=lw,joint='curve')
# admission form, invented
im=Image.new('RGB',(1000,1360),PAPER); d=ImageDraw.Draw(im)
d.rectangle((60,60,940,150),fill=NAVY); d.text((90,72),'Admission form',font=Z(54),fill='white')
d.rectangle((720,190,940,450),outline=NAVY,width=5); d.ellipse((785,225,875,325),fill='#b9b7c9'); d.pieslice((745,330,915,560),180,360,fill='#b9b7c9')
for i,l in enumerate(['Name','Born','Parent','Address','','Subject','Marks','Signed']):
    y=215+i*135; w=600 if y<460 else 880
    if l: d.text((60,y-26),l,font=Z(34),fill='#77779a')
    d.line((60,y+62,60+w,y+62),fill='#a9a9c4',width=3); 
    x=80+random.randint(0,20)
    for _ in range(random.randint(2,4)):
        ww=random.randint(90,170)
        if x+ww>60+w: break
        scribble(d,x,y+38,ww); x+=ww+34
im.save(T+'form.png')
# laptop screen: grid of tagged assets
im=Image.new('RGB',(1280,800),NAVY); d=ImageDraw.Draw(im)
cols=[ROSE,MINT,SUN,SKY]
for r in range(4):
    for c in range(6):
        x=60+c*196; y=60+r*176; k=cols[(r*2+c*3)%4]; on=(r,c)!=(1,3)
        d.rounded_rectangle((x,y,x+170,y+150),24,fill=k if on else 'white')
        if on:
            d.rounded_rectangle((x+50,y+36,x+120,y+84),8,fill=NAVY); d.rectangle((x+76,y+84,x+94,y+100),fill=NAVY); d.rectangle((x+56,y+100,x+114,y+110),fill=NAVY)
        else:
            d.line([(x+48,y+78),(x+76,y+106),(x+126,y+48)],fill=NAVY,width=18,joint='curve')
im.save(T+'assets.png')
# QR to her own site
q=qrcode.QRCode(border=1,box_size=24,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data('https://smrita.me'); q.make()
q.make_image(fill_color=NAVY,back_color='white').convert('RGB').resize((900,900),0).save(T+'qr.png')
im=Image.new('RGB',(1000,1300),'white'); d=ImageDraw.Draw(im); d.rectangle((0,0,1000,210),fill=NAVY); d.text((500,105),'Scan and pay',font=D(84),fill='white',anchor='mm')
qq=Image.open(T+'qr.png').resize((840,840)); im.paste(qq,(80,270)); d.text((500,1200),'UPI accepted here',font=Z(62),fill=NAVY,anchor='mm'); im.save(T+'standee.png')
# ID card
im=Image.new('RGB',(1000,1400),'white'); d=ImageDraw.Draw(im); d.rectangle((0,0,1000,250),fill=MINT); d.text((500,125),'Digital ID',font=D(100),fill=NAVY,anchor='mm')
d.rounded_rectangle((250,320,750,860),50,fill='#d9eef6'); d.ellipse((395,410,605,640),fill=NAVY); d.pieslice((300,660,700,1120),180,360,fill=NAVY); d.rectangle((240,861,760,1130),fill='white')
d.rounded_rectangle((120,950,360,1120),24,fill=SUN); d.line((120,1035,360,1035),fill='#b9821c',width=7); d.line((240,950,240,1120),fill='#b9821c',width=7)
for i,w in enumerate((420,320,420)): d.rounded_rectangle((430,950+i*62,430+w,950+i*62+30),15,fill='#c9c9dc')
for i in range(54):
    w=random.choice([6,10,16]); x=120+i*14.2; d.rectangle((x,1190,x+w*.6,1320),fill=NAVY)
im.save(T+'id.png')
# phone: practice bench
im=Image.new('RGB',(900,1800),'#eaf7f5'); d=ImageDraw.Draw(im)
d.rounded_rectangle((70,150,830,980),70,fill=NAVY)
def tr(p,c): d.line(p,fill=c,width=20,joint='curve'); [d.ellipse((x-26,y-26,x+26,y+26),fill=c) for x,y in (p[0],p[-1])]
tr([(160,290),(330,290),(330,480),(560,480)],MINT); tr([(160,840),(450,840),(450,640),(730,640)],ROSE); tr([(730,260),(730,430),(620,430)],SUN)
d.rounded_rectangle((540,420,680,560),20,fill='white'); d.rounded_rectangle((250,560,390,740),20,fill=SKY)
d.ellipse((290,1090,610,1410),fill=MINT); d.line([(370,1250),(435,1320),(540,1180)],fill=NAVY,width=40,joint='curve')
d.rounded_rectangle((120,1500,780,1640),70,fill=NAVY); d.text((450,1570),'Fault found',font=Z(66),fill='white',anchor='mm'); im.save(T+'phone.png')
# book cover
im=Image.new('RGB',(1000,1450),NAVY); d=ImageDraw.Draw(im)
for r in range(620,40,-58):
    t=1-r/640; c=tuple(int(a+(b-a)*t) for a,b in zip((16,16,74),(246,183,60))); d.ellipse((500-r,980-r*.5,500+r,980+r*.5),outline=c,width=9)
d.ellipse((450,720,550,980),fill='white'); d.ellipse((456,610,544,715),fill='white')
d.text((500,190),'Faraway',font=D(150),fill='white',anchor='mm'); d.text((500,370),'Memories',font=D(150),fill='white',anchor='mm'); d.text((500,1370),'Smrita Pandey',font=Z(64),fill='white',anchor='mm'); im.save(T+'book.png')
# barcode tag
im=Image.new('RGB',(900,520),'white'); d=ImageDraw.Draw(im); x=70
while x<830:
    w=random.choice([8,8,14,22]); d.rectangle((x,70,x+w,330),fill=NAVY); x+=w+random.choice([8,12,18])
d.text((450,420),'Tag 0042',font=Z(90),fill=NAVY,anchor='mm'); im.save(T+'tag.png')
