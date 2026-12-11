# イヴル組み立て確認。eve_joints.py と raw_XX.png（手足シートの切り出し）、../body/raw_00.png（頭）、raw_01.png（胴体）があるフォルダで実行する。
# 決定（2026-12-11）：胴体0.57倍、頭0.68倍、腕0.6倍、脚0.72倍で太ももとすねは横だけ0.45倍（まろさん「b」）、足0.5倍。
import math, sys
from PIL import Image, ImageDraw, ImageFont
exec(open('joints.py').read())
P=[Image.open(f'raw_{i:02d}.png').convert('RGBA') for i in range(8)]
head=Image.open('../body/raw_00.png').convert('RGBA'); tor=Image.open('../body/raw_01.png').convert('RGBA')
FB=Image.open('/home/user/second-brain/handoff/almost_genesis/assets/eve_fullbody_v1.png').convert('RGBA')
S=0.57; HS=0.68; K=0.6; KL=0.72; FK=0.5
TJ={'shL':(62,195),'shR':(456,195),'hipL':(128,665),'hipR':(387,665)}
LSX=0.45
def rend(i,m,k):
    im=P[i]; (tx,ty),b=J[i]
    sx=LSX if i in (5,6) else 1.0
    if m: im=im.transpose(Image.FLIP_LEFT_RIGHT); tx=im.width-tx; b=(im.width-b[0],b[1]) if b else None
    im=im.resize((int(im.width*k*sx),int(im.height*k)))
    return im,(tx*k*sx,ty*k),(b[0]*k*sx,b[1]*k) if b else None
def chain(ids,piv,angs,m,k):
    out=[];t=0
    for i,a in zip(ids,angs):
        t+=a; im,(tx,ty),b=rend(i,m,FK if i==7 else k)
        D=int(2*math.hypot(*im.size))+4; big=Image.new('RGBA',(D,D)); big.paste(im,(int(D/2-tx),int(D/2-ty)))
        big=big.rotate(t,resample=Image.BICUBIC,center=(D/2,D/2)); out.append((big,(int(piv[0]-D/2),int(piv[1]-D/2))))
        if b:
            r=math.radians(-t); vx,vy=b[0]-tx,b[1]-ty
            piv=(piv[0]+vx*math.cos(r)-vy*math.sin(r),piv[1]+vx*math.sin(r)+vy*math.cos(r))
    return out[::-1]   # child behind parent
def build(armR=(-6,4,0),armL=(-6,4,0),hand=2,handL=None,legR=(0,0,0),legL=(0,0,0),tilt=0,O=200):
    W,H=FB.size; can=Image.new('RGBA',(W+2*O,H+2*O))
    tx=533-258*S+O; ty=430-200*S+O
    T=tor.resize((int(tor.width*S),int(tor.height*S)))
    J2=lambda k:(tx+TJ[k][0]*S,ty+TJ[k][1]*S)
    # legs: image-left leg = character right (unmirrored)
    for big,p in chain([5,6,7],J2('hipL'),legR,False,KL)+chain([5,6,7],J2('hipR'),[-a for a in legL],True,KL): can.alpha_composite(big,p)
    for big,p in chain([0,1,hand],J2('shL'),armR,False,K)+chain([0,1,handL or hand],J2('shR'),[-a for a in armL],True,K): can.alpha_composite(big,p)
    can.alpha_composite(T,(int(tx),int(ty)))
    Hd=head.resize((int(head.width*HS),int(head.height*HS)))
    nx,ny=tx+258*S,ty+8*S+12
    D=int(2*math.hypot(*Hd.size)); big=Image.new('RGBA',(D,D)); big.paste(Hd,(int(D/2-440*HS),int(D/2-575*HS)))
    big=big.rotate(tilt,resample=Image.BICUBIC,center=(D/2,D/2)); can.alpha_composite(big,(int(nx-D/2),int(ny-D/2)))
    return can
if __name__=='__main__':
    f=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',40)
    fbc=Image.new('RGBA',(FB.width+400,FB.height+400)); fbc.alpha_composite(FB,(200,200))
    poses=[('全身図（決定）',fbc),('組み立て',build()),('動かした例1',build(armR=(-150,-20,0),armL=(25,40,0),hand=4,handL=3,tilt=10,legL=(10,0,0))),('動かした例2',build(armR=(30,60,0),armL=(-170,-20,0),hand=3,handL=2,tilt=-12,legR=(-10,15,0)))]
    th=1000; pad=30; out=[(l,i.resize((int(i.width*th/i.height),th))) for l,i in poses]
    c=Image.new('RGB',(sum(i.width for _,i in out)+pad*5,th+70),(48,54,72)); d=ImageDraw.Draw(c); x=pad
    for l,i in out: c.paste(i,(x,60),i); d.text((x,10),l,fill='white',font=f); x+=i.width+pad
    c.save(sys.argv[1] if len(sys.argv)>1 else 'eve_rig.png')
