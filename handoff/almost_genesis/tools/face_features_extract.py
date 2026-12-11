import numpy as np
from PIL import Image
from scipy import ndimage as nd
names=['futsu','warudakumi','odoroki','ikari','akire','uttori']
for i,n in enumerate(names):
    im=np.array(Image.open(f'raw_{i:02d}.png').convert('RGBA')).astype(float)
    H,W=im.shape[:2]; cy,cx=H/2,W/2; R=min(H,W)/2
    yy,xx=np.mgrid[:H,:W]; rr=np.hypot(yy-cy,xx-cx)/R
    rgb=im[...,:3]
    # face base color: local median blur
    m=rr<0.8; base=np.broadcast_to(np.median(rgb[m],axis=0),rgb.shape)
    d=base-rgb
    dark=np.clip((d.sum(-1)-30)/90,0,1)            # darker than surroundings
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    warm=np.clip(((r-b)-(base[...,0]-base[...,2])-25)/40,0,1)*(r>g+15)   # freckles / pink mouth
    bright=np.clip(((rgb-base).sum(-1)-45)/60,0,1)*(nd.maximum_filter(dark,size=15)>0.5)
    a=np.maximum(np.maximum(dark,warm),bright)
    a*=(r>g-5)            # drop green tint
    a*=np.clip((0.86-rr)/0.04,0,1)    # inside face, away from rim
    a=nd.grey_closing(a,size=3)
    out=np.zeros((H,W,4),np.uint8); out[...,:3]=rgb.astype(np.uint8); out[...,3]=(a*255).astype(np.uint8)
    Image.fromarray(out).save(f'feat_{n}.png')
print('ok')
