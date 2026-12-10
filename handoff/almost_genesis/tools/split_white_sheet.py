# 白背景の部品シートを、透過PNGの部品に切り分ける。
# 使い方: python split_white_sheet.py シート.png  （作業フォルダに raw_00.png ... を書き出す）
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
src=sys.argv[1]
im=np.array(Image.open(src).convert('RGB')).astype(np.float32)
H,W,_=im.shape
# color-to-alpha against white
a=np.max((255-im)/255.0,axis=2)
# near-white pixels connected to border = background
nearwhite=(im.min(axis=2)>238)
lab,n=ndi.label(nearwhite)
border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
bg=np.isin(lab,list(border))
# enclosed neutral-white pockets (e.g. inside rings) are background too
neutral=(im.min(axis=2)>=246)&((im.max(axis=2)-im.min(axis=2))<=8)&~bg
lab3,n3=ndi.label(neutral)
sz=ndi.sum(neutral,lab3,range(n3+1))
keep=[]
for i in range(1,n3+1):
    if sz[i]<40: continue
    m=lab3==i; rg=ndi.binary_dilation(m,iterations=6)&~m
    if ((a[rg]>0.04)&(a[rg]<0.35)).mean()<0.6: keep.append(i)  # glow cores (soft surroundings) stay opaque
holes=np.isin(lab3,keep)
# grow holes into surrounding near-white halo
holes=ndi.binary_dilation(holes,iterations=3)&nearwhite
bg|=holes
print('holes',int((sz>=300).sum()-(sz[0]>=300)))
alpha=np.where(bg,a,1.0)
alpha[alpha<0.04]=0
# components on significant pixels, merge nearby
sig=alpha>0.08
grp=cv2.dilate(sig.astype(np.uint8),np.ones((3,3),np.uint8))
lab2,n2=ndi.label(grp)
sizes=ndi.sum(sig,lab2,range(n2+1))
big=[i for i in range(1,n2+1) if sizes[i]>=3000]
small=[i for i in range(1,n2+1) if sizes[i]<3000]
# assign small comps to nearest big comp (by distance transform of big mask)
bigmask=np.isin(lab2,big)
d,(iy,ix)=ndi.distance_transform_edt(~bigmask,return_indices=True)
nearest=lab2[iy,ix]
for i in small:
    m=lab2==i
    dd=d[m].min()
    if dd<60:
        lab2[m]=np.bincount(nearest[m]).argmax()
    else: lab2[m]=0
remap=np.zeros(n2+1,int)
for k,i in enumerate(big,1): remap[i]=k
lab2=remap[lab2]; n2=len(big)
objs=ndi.find_objects(lab2)
print('components',n2)
safe=np.clip(alpha,1e-3,1)[...,None]
col=np.where(bg[...,None],(im-255*(1-safe))/safe,im)
col=np.clip(col,0,255)
out=[]
for i,sl in enumerate(objs,1):
    ys,xs=sl
    h=ys.stop-ys.start; w=xs.stop-xs.start
    if h*w<300: continue
    m=(lab2[sl]==i)
    rgba=np.dstack([col[sl],(alpha[sl]*m*255)]).astype(np.uint8)
    out.append((ys.start,xs.start,w,h,rgba))
out.sort(key=lambda o:(o[0]//120,o[1]))
for k,(y,x,w,h,rgba) in enumerate(out):
    Image.fromarray(rgba,'RGBA').save(f'raw_{k:02d}.png')
    print(k,'x',x,'y',y,'w',w,'h',h)
