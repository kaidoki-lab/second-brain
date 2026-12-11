# アダモ組み立て確認。部品は parts/ ではなく、split_white_sheet.py の raw_XX.png があるフォルダで実行する。
# 決定（2026-12-11）：手足は倍率0.9、関節を重ねて長さは0.7倍相当（LF=0.7/0.9）。股の位置 y=705、肩 (128,345)/(890,345)、本体は幅678で(170,12)（全身図1016x1168の座標）
import sys, math
sys.argv=sys.argv[:1]
exec(open(__file__.replace('adamo_rig_test.py','adamo_rig2.py')).read().split("if __name__")[0])
J['arm_upper']=((110,120,60),J['arm_upper'][1]); J['leg_thigh']=((115,45,60),J['leg_thigh'][1])
K=0.7
FB=Image.open('/home/user/second-brain/handoff/almost_genesis/parts/adamo_fullbody_v1.png').convert('RGBA'); W,H=FB.size
body=Image.open('../body2/raw_00.png').convert('RGBA'); body=body.resize((678,int(body.height*678/body.width)))
SX=1.0; LF=1.0
def place(can,n,piv,ang,m):
    im=P[n]; (tx,ty,_),(bx,by,_)=J[n]
    if m: im=im.transpose(Image.FLIP_LEFT_RIGHT); tx=im.width-tx; bx=im.width-bx
    im=im.resize((int(im.width*K*SX),int(im.height*K))); tx,ty,bx,by=tx*K*SX,ty*K,bx*K*SX,by*K
    D=int(2*math.hypot(*im.size))+4; big=Image.new('RGBA',(D,D)); big.paste(im,(int(D/2-tx),int(D/2-ty)))
    big=big.rotate(ang,resample=Image.BICUBIC,center=(D/2,D/2)); can.alpha_composite(big,(int(piv[0]-D/2),int(piv[1]-D/2)))
    a=math.radians(-ang); vx,vy=(bx-tx)*LF,(by-ty)*LF
    return (piv[0]+vx*math.cos(a)-vy*math.sin(a), piv[1]+vx*math.sin(a)+vy*math.cos(a))
def chain(can,ns,piv,angs,m):
    t=0
    for n,a in zip(ns,angs): t+=a; piv=place(can,n,piv,t,m)
def build(armR,armL,K_=0.9,SX_=1.0,LF_=0.7/0.9,hand='hand_open',handL=None,legR=(0,0,0),legL=(0,0,0)):
    global K,SX,LF
    K,SX,LF=K_,SX_,LF_
    O=240; can=Image.new("RGBA",(W+2*O,H+O+140))
    chain(can,['leg_thigh','leg_shin','foot'],(335+O,705+O),legR,False)
    chain(can,['leg_thigh','leg_shin','foot'],(681+O,705+O),[-a for a in legL],True)
    can.alpha_composite(body,(170+O,12+O))
    chain(can,['arm_upper','arm_fore',hand],(128+O,345+O),armR,False)
    chain(can,['arm_upper','arm_fore',handL or hand],(890+O,345+O),[-a for a in armL],True)
    return can
f=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',34)
poses=[('全身図（決定）',(lambda c:(c.alpha_composite(FB,(240,240)),c)[1])(Image.new("RGBA",(W+480,H+380)))),
 ('いま',build((0,0,0),(0,0,0))),
 ('A 拡大して関節を重ねる',build((0,0,0),(0,0,0),K_=0.9,LF_=0.7/0.9)),
 ('B 横にだけ太く',build((0,0,0),(0,0,0),SX_=1.3)),
 ('A を動かす',build((-150,-10,0),(20,35,0),K_=0.9,LF_=0.7/0.9,hand='hand_point',handL='hand_fist')),
 ('B を動かす',build((-150,-10,0),(20,35,0),SX_=1.3,hand='hand_point',handL='hand_fist'))]
th=900; pad=30; out=[(l,i.resize((int(i.width*th/(H+380)),th))) for l,i in poses]
can=Image.new('RGB',(sum(i.width for _,i in out)+pad*(len(out)+1),th+80),(48,54,72)); d=ImageDraw.Draw(can); x=pad
for l,i in out: can.paste(i,(x,70),i); d.text((x,18),l,fill='white',font=f); x+=i.width+pad
can.save('rig_thick.png')
