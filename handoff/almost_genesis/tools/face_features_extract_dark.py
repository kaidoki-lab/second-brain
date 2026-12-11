import numpy as np
from PIL import Image
from scipy import ndimage as nd
names=['futsu','oowarai','odoroki','konwaku','hoshigaru','naki']
for i,n in enumerate(names):
    im=np.array(Image.open(f'raw_{i:02d}.png').convert('RGBA')).astype(float)
    H,W=im.shape[:2]; yy,xx=np.mgrid[:H,:W]; rr=np.hypot(yy-H/2,xx-W/2)/(min(H,W)/2)
    rgb=im[...,:3]; base=np.median(rgb[rr<0.8],axis=0)
    lum=rgb.mean(-1); bl=base.mean()
    dark=((lum<bl-55)|(lum>bl+45))&(rr<0.86)
    dark=nd.binary_opening(dark,iterations=1)
    lab,k=nd.label(dark); sz=nd.sum(dark,lab,range(1,k+1))
    keep=np.isin(lab,np.where(sz>=150)[0]+1)
    m=nd.binary_fill_holes(nd.binary_closing(keep,iterations=4))
    m=nd.binary_dilation(m,iterations=1)
    a=nd.gaussian_filter(m.astype(float),0.8)
    out=np.zeros((H,W,4),np.uint8); out[...,:3]=rgb.astype(np.uint8); out[...,3]=(np.clip(a,0,1)*255).astype(np.uint8)
    Image.fromarray(out).save(f'feat_{n}.png')
print('ok')
