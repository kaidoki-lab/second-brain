import sys
from PIL import Image, ImageDraw, ImageFont
head=Image.open('../body/raw_00.png').convert('RGBA')
BD=Image.open('../bang2/raw_00.png').convert('RGBA'); BU=Image.open('../bang2/raw_01.png').convert('RGBA')
names=['futsu','warudakumi','odoroki','ikari','akire','uttori']; jp=['ふだん','悪だくみ','驚き','怒り','あきれ','うっとり']
R=float(sys.argv[1]) if len(sys.argv)>1 else 145; CX,CY=442,float(sys.argv[2]) if len(sys.argv)>2 else 440
def face(n,bang=None):
    c=Image.new('RGBA',head.size); c.alpha_composite(head)
    f=Image.open(f'feat_{n}.png'); k=R/(f.width/2); f=f.resize((int(f.width*k),int(f.height*k)))
    c.alpha_composite(f,(int(CX-f.width/2),int(CY-f.height/2)))
    if bang=='down': b=BD.resize((int(BD.width*.85),int(BD.height*.85))); c.alpha_composite(b,(int(400-218*.85),int(300-6*.85)))
    if bang=='up': b=BU.resize((int(BU.width*.8),int(BU.height*.8))); c.alpha_composite(b,(int(315-262*.8),int(285-4*.8)))
    return c.crop((0,60,head.width,head.height))
fnt=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',30)
rows=[[(jp[i],face(n)) for i,n in enumerate(names)],[(jp[i]+'＋前髪',face(n,'down' if i in (0,1,5) else 'up')) for i,n in enumerate(names)]]
tw=360; cells=[[(l,im.resize((tw,int(im.height*tw/im.width)))) for l,im in r] for r in rows]
ch=cells[0][0][1].height+45
c=Image.new('RGB',(tw*6+20*7,ch*2+20),'white'); d=ImageDraw.Draw(c)
for ri,r in enumerate(cells):
    for ci,(l,im) in enumerate(r):
        x=20+ci*(tw+20); y=10+ri*ch; c.paste(im,(x,y+40),im); d.text((x,y),l,fill='black',font=fnt)
c.save('expr_test.png')
