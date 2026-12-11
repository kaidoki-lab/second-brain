import sys, math
sys.argv=sys.argv[:1]
exec(open('rig2.py').read().split("if __name__")[0])
J['arm_upper']=((110,120,60),J['arm_upper'][1]); J['leg_thigh']=((115,45,60),J['leg_thigh'][1])
K=0.7
FB=Image.open('/home/user/second-brain/handoff/almost_genesis/parts/adamo_fullbody_v1.png').convert('RGBA'); W,H=FB.size
body=Image.open('../body2/raw_00.png').convert('RGBA'); body=body.resize((678,int(body.height*678/body.width)))
def place(can,n,piv,ang,m):
    im=P[n]; (tx,ty,_),(bx,by,_)=J[n]
    if m: im=im.transpose(Image.FLIP_LEFT_RIGHT); tx=im.width-tx; bx=im.width-bx
    im=im.resize((int(im.width*K),int(im.height*K))); tx,ty,bx,by=tx*K,ty*K,bx*K,by*K
    D=int(2*math.hypot(*im.size))+4; big=Image.new('RGBA',(D,D)); big.paste(im,(int(D/2-tx),int(D/2-ty)))
    big=big.rotate(ang,resample=Image.BICUBIC,center=(D/2,D/2)); can.alpha_composite(big,(int(piv[0]-D/2),int(piv[1]-D/2)))
    a=math.radians(-ang); vx,vy=bx-tx,by-ty
    return (piv[0]+vx*math.cos(a)-vy*math.sin(a), piv[1]+vx*math.sin(a)+vy*math.cos(a))
def chain(can,ns,piv,angs,m):
    t=0
    for n,a in zip(ns,angs): t+=a; piv=place(can,n,piv,t,m)
def build(armR,armL,hand='hand_open',handL=None,legR=(0,0,0),legL=(0,0,0)):
    O=160; can=Image.new("RGBA",(W+2*O,H+O+40))
    chain(can,['leg_thigh','leg_shin','foot'],(335+O,705+O),legR,False)
    chain(can,['leg_thigh','leg_shin','foot'],(681+O,705+O),[-a for a in legL],True)
    can.alpha_composite(body,(170+O,12+O))
    chain(can,['arm_upper','arm_fore',hand],(128+O,345+O),armR,False)
    chain(can,['arm_upper','arm_fore',handL or hand],(890+O,345+O),[-a for a in armL],True)
    return can
f=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',34)
poses=[('全身図（決定）',(lambda c:(c.alpha_composite(FB,(160,160)),c)[1])(Image.new('RGBA',(W+320,H+200)))),('組み立て',build((0,0,0),(0,0,0))),
 ('動かした例1',build((-160,-20,0),(15,30,0),hand='hand_point',handL='hand_fist',legR=(-15,10,5),legL=(10,0,-10))),
 ('動かした例2',build((-150,-10,0),(-150,-10,0),hand='hand_open',legR=(-20,15,5),legL=(-20,15,5)))]
th=900; pad=30; out=[(l,i.resize((int(i.width*th/(H+200)),th))) for l,i in poses]
can=Image.new('RGB',(sum(i.width for _,i in out)+pad*(len(out)+1),th+80),(48,54,72)); d=ImageDraw.Draw(can); x=pad
for l,i in out: can.paste(i,(x,70),i); d.text((x,18),l,fill='white',font=f); x+=i.width+pad
can.save('rig_test2.png')
