import numpy as np
from PIL import Image
from scipy import ndimage as nd
import sys; S=sys.argv[1] if len(sys.argv) > 1 else '.'   # 出力フォルダ（E-06 イヴルのかなしい顔2つ（2026-12-23）。assets/eve_expressions_sad_v1.png から切り出す）
im=Image.open('assets/eve_expressions_sad_v1.png').convert('RGBA'); a=np.array(im).astype(float)
nonw=(a[...,:3].min(-1)<235)
lab,n=nd.label(nd.binary_fill_holes(nd.binary_closing(nonw,iterations=3)))
sizes=nd.sum(np.ones_like(lab),lab,range(1,n+1)); big=np.argsort(sizes)[::-1][:2]+1
objs=nd.find_objects(lab)
boxes=sorted([objs[b-1] for b in big],key=lambda s:s[1].start)
names=['kanashii','nakisou']
for (ys,xs),nm in zip(boxes,names):
    print(nm,ys,xs)
    c=im.crop((xs.start,ys.start,xs.stop,ys.stop)); c.save(f'{S}/raw_{nm}.png')
    im2=np.array(c.convert('RGBA')).astype(float)
    H,W=im2.shape[:2]; cy,cx=H/2,W/2; R=min(H,W)/2
    yy,xx=np.mgrid[:H,:W]; rr=np.hypot(yy-cy,xx-cx)/R
    rgb=im2[...,:3]; m=rr<0.8; base=np.broadcast_to(np.median(rgb[m],axis=0),rgb.shape)
    d=base-rgb; dark=np.clip((d.sum(-1)-30)/90,0,1)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    warm=np.clip(((r-b)-(base[...,0]-base[...,2])-25)/40,0,1)*(r>g+15)
    bright=np.clip(((rgb-base).sum(-1)-45)/60,0,1)*(nd.maximum_filter(dark,size=15)>0.5)
    al=np.maximum(np.maximum(dark,warm),bright); al*=(r>g-5); al*=np.clip((0.86-rr)/0.04,0,1)
    al=nd.grey_closing(al,size=3)
    solid=nd.binary_fill_holes(al>0.5)&(rr<0.86)
    al=np.maximum(al,solid*1.0)
    out=np.zeros((H,W,4),np.uint8); out[...,:3]=rgb.astype(np.uint8); out[...,3]=(al*255).astype(np.uint8)
    Image.fromarray(out).save(f'{S}/eve_face_{nm}.png')
