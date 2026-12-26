"""S-01 セッツの部品シート（まろさん作、assets/settsu_parts_v1.png）を部品に切り分ける。
使い方: python tools/cut_settsu_parts.py  → parts/settsu_*.png
  白い背景（外とつながる白）をぬいて、つながった形ごとに切り出す。顔は、まるい顔の絵から目と口だけをぬく。
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
im = Image.open('assets/settsu_parts_v1.png').convert('RGB'); a = np.array(im).astype(int)
white = (a.min(-1) > 228) & ((a.max(-1) - a.min(-1)) < 25)
lab, _ = nd.label(white); bg = np.isin(lab, np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) & (lab > 0)
fg = ~bg
alpha = np.array(Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8)))
rgba = np.dstack([a, alpha]).astype(np.uint8)
flab, _ = nd.label(nd.binary_dilation(fg, iterations=2))
def cut(name, box, pad=4, extra=()):
    """box の中でいちばん大きい形だけ（となりの部品がまじらないように）。extra は足すほかの box"""
    keep = np.zeros(fg.shape, bool)
    for x, y, w, h in (box,) + tuple(extra):
        ids, cnt = np.unique(flab[y:y + h, x:x + w], return_counts=True); cnt[ids == 0] = 0
        keep |= flab == ids[cnt.argmax()]
    out = rgba.copy(); out[..., 3] = np.where(keep, out[..., 3], 0)
    p = Image.fromarray(out); p = p.crop(p.getbbox()); p.save(f'parts/settsu_{name}.png'); print(name, p.size)
    return p
# 部品（シート上の位置 x, y, 幅, 高さ）
cut('head', (376, 141, 266, 233)); cut('leaf', (497, 30, 111, 106)); cut('body', (389, 392, 243, 289))
cut('arm_l', (686, 557, 121, 227)); cut('arm_r', (970, 559, 144, 227))           # 画面の左の腕、右の腕（葉っぱつき、ひじから先まで）
cut('shoulder_l', (679, 479, 79, 69)); cut('shoulder_r', (1048, 482, 79, 68))
for side, xs in (('l', (357, 474, 570)), ('r', (819, 933, 1044))):
    for kind, x in zip(('open', 'fist', 'point'), xs):
        y = {357: 759, 474: 759, 570: 751, 819: 765, 933: 768, 1044: 794}[x]
        w = {357: 100, 474: 77, 570: 97, 819: 93, 933: 83, 1044: 109}[x]; h = {357: 96, 474: 83, 570: 82, 819: 95, 933: 81, 1044: 67}[x]
        cut(f'hand_{side}_{kind}', (x, y, w, h))
cut('leg_l', (286, 900, 155, 376))
cut('leg_r', (782, 899, 126, 279), extra=((765, 1178, 154, 98),))          # 右足（すねと足先が別れている）をつなげて1本に
# 顔：まるい顔の絵から、目・口・なみだ（こい色、赤、水色）だけをぬく
FACES = dict(futsu=(686, 93), warai=(856, 91), odoroki=(1026, 92), kanashii=(683, 262), ikari=(854, 261), naki_warai=(1024, 264))
for name, (x, y) in FACES.items():
    c = a[y:y + 152, x:x + 152]; h, w = c.shape[:2]
    yy, xx = np.mgrid[:h, :w]; r = np.hypot(xx - w / 2, yy - h / 2)
    lum = c.mean(-1); red = (c[..., 0] > 170) & (c[..., 1] < 140); blue = (c[..., 2] > c[..., 0] + 20)
    m = ((lum < 120) | red | blue) & (r < w * 0.40) & (yy > h * 0.28)
    ml, mn = nd.label(m); sz = nd.sum(m, ml, range(1, mn + 1)); m = np.isin(ml, 1 + np.where(sz >= 25)[0])   # 小さいごみをとる
    m = nd.binary_dilation(m, iterations=1)
    al = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    f = Image.fromarray(np.dstack([c, al]).astype(np.uint8)); f.save(f'parts/settsu_face_{name}.png'); print('face', name, f.size)
# 29話目：体から出てくる結晶（光る部品の、水色の結晶）
c = a[905:1025, 960:1030]; cbg = (c.min(-1) > 225) & ((c.max(-1) - c.min(-1)) < 25)
cl, _ = nd.label(~cbg); ids, cnt = np.unique(cl, return_counts=True); cnt[ids == 0] = 0; cm = nd.binary_fill_holes(cl == ids[cnt.argmax()])
cal = np.array(Image.fromarray((cm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
cp = Image.fromarray(np.dstack([c, cal]).astype(np.uint8)); cp = cp.crop(cp.getbbox()); cp.save('parts/settsu_crystal_piece.png'); print('crystal_piece', cp.size)
