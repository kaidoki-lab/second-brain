"""P-02 つみ石の囲い（26話目）を切り抜き、石を1こずつに分ける。
使い方: python cut_stone_ring.py  （assets/stone_ring_v1.png → parts/prop_stone_ring.png、parts/stone_ring_labels.png）
  白い背景（外とつながる白）をぬく。石は線（こい茶色）でかこまれた明るい所を1こずつラベルにする。
  ラベル画像は R=石の番号（1〜）、線はいちばん近い石の番号にふる。
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
im = Image.open('assets/stone_ring_v1.png').convert('RGB'); a = np.array(im).astype(int)
white = a.min(-1) > 232
lab, n = nd.label(white); bg = np.isin(lab, np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
bg &= lab > 0
fg = ~bg; fg = nd.binary_opening(fg, iterations=1)
alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert('RGBA'); out.putalpha(alpha)
ys, xs = np.where(fg); box = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
out.crop(box).save('parts/prop_stone_ring.png')
# 石を分ける：線（こい茶）でない所
lum = a.mean(-1); line = (lum < 125) | ~fg
inner = nd.binary_erosion(fg & ~line, iterations=2)
sl, sn = nd.label(inner)
sizes = nd.sum(np.ones_like(sl), sl, range(1, sn + 1))
keep = np.zeros(sn + 1, int); k = 0
for i, s in enumerate(sizes, 1):
    if s > 1500: k += 1; keep[i] = k
sl = keep[sl]
_, (iy, ix) = nd.distance_transform_edt(sl == 0, return_indices=True)
full = sl[iy, ix] * fg
Image.fromarray(full.astype(np.uint8)).crop(box).save('parts/stone_ring_labels.png')
print('stones', k)
