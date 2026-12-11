import numpy as np, sys, math
from PIL import Image, ImageDraw, ImageFont
names=['arm_upper','arm_fore','hand_open','hand_fist','hand_point','leg_thigh','leg_shin','foot']
P={n:Image.open(f'raw_{i:02d}.png').convert('RGBA') for i,n in enumerate(names)}
def ball(a):
    H,W=a.shape; w=a.sum(1); top=int(np.argmax(w>0)); mw=0; y=top
    while y<H and (w[y]>=0.85*mw or y-top<10): mw=max(mw,w[y]); y+=1
    ys,xs=np.where(a[top:y]); r=mw/2; return (xs.mean(), top+min(r,y-top), r)
def top(im): return ball(np.array(im)[...,3]>60)
def bot(im):
    a=(np.array(im)[...,3]>60)[::-1]; x,y,r=ball(a); return (x, a.shape[0]-1-y, r)
J={n:(top(P[n]),bot(P[n])) for n in names}
if __name__=='__main__':
    for n in names: print(n,P[n].size,[round(v) for v in J[n][0]],[round(v) for v in J[n][1]])
