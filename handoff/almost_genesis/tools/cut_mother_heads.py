"""M-02 人形の顔（頭4つ）を切る → parts/mother_head_{futsu,warai,odoroki,hana}.png"""
import os, numpy as np
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..')
im = np.array(Image.open(os.path.join(R, 'assets', 'mother_heads_v1.png')).convert('RGB')).astype(int)
white = (im.min(2) > 232) & (im.max(2) - im.min(2) < 14)
lab, n = ndimage.label(white); sizes = ndimage.sum(white, lab, range(1, n + 1))
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge) + [i + 1 for i, s in enumerate(sizes) if s > 150])
fg = ndimage.binary_erosion(~bg, iterations=1)
W = im.shape[1]
for k, name in enumerate(['futsu', 'warai', 'odoroki', 'hana']):
    x0, x1 = W * k // 4, W * (k + 1) // 4
    a = np.zeros_like(fg); a[:, x0:x1] = fg[:, x0:x1]
    l2, m = ndimage.label(a); s2 = ndimage.sum(a, l2, range(1, m + 1)); a = l2 == (np.argmax(s2) + 1)
    a = ndimage.binary_fill_holes(a) & ~bg | (l2 == (np.argmax(s2) + 1))
    o = Image.fromarray(np.dstack([im, a * 255]).astype(np.uint8), 'RGBA'); o = o.crop(o.getbbox())
    o.save(os.path.join(R, 'parts', f'mother_head_{name}.png')); print(name, o.size)
