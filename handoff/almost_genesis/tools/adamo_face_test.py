import os, sys
from PIL import Image, ImageDraw, ImageFont
os.chdir('adamo/limbs2'); sys.argv=['x']
exec(open('show4.py').read().split("f=ImageFont")[0])
os.chdir('../expr')
names=['futsu','oowarai','odoroki','konwaku','hoshigaru','naki']; jp=['ふだん','大笑い','驚き','困惑','欲しがる','泣き顔']
poses={'futsu':((0,0,0),(0,0,0)),'oowarai':((-150,-10,0),(-150,-10,0)),'odoroki':((-60,-40,0),(-60,-40,0)),
 'konwaku':((-20,-120,0),(0,0,0)),'hoshigaru':((-80,0,0),(-80,0,0)),'naki':((10,-140,0),(10,-140,0))}
CX,CY,R=500,292,282
outs=[]
for n,j in zip(names,jp):
    aR,aL=poses[n]; c=build(aR,aL,K_=0.9,LF_=0.7/0.9)
    f=Image.open(f'feat_{n}.png'); k=R/(f.width/2); f=f.resize((int(f.width*k),int(f.height*k)))
    c.alpha_composite(f,(int(CX+240-f.width/2),int(CY+240-f.height/2)))
    outs.append((j,c.crop(c.getbbox())))
fnt=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',36)
th=520; outs=[(l,i.resize((int(i.width*th/i.height),th))) for l,i in outs]
W=sum(i.width for _,i in outs)+30*7; c=Image.new('RGB',(W,th+70),(48,54,72)); d=ImageDraw.Draw(c); x=30
for l,i in outs: c.paste(i,(x,60),i); d.text((x,12),l,fill='white',font=fnt); x+=i.width+30
c.save('adamo_expr_test.png')
