"""大人のカインコ（部品シート v2：assets/kainko_adult_parts_v2.png、1536x1024）を切る → parts/kainko2_*.png
  v1（kainko_adult_parts_v1.png）は大きさがばらばらで組めなかった（2026-12-27 まろさん「ダメだ、できてない」）→ v2 は全身図と同じ大きさ
使い方: python tools/cut_kainko_adult.py（almost_genesis で）
  ふちとつながった白をぬき、箱の中のいちばん大きな部品だけをのこす（cut_settsu_parts.py と同じやり方）
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
a = np.array(Image.open('assets/kainko_adult_parts_v2.png').convert('RGB')).astype(int)
white = (a.min(-1) > 228) & ((a.max(-1) - a.min(-1)) < 28)
def cut(name, box, fill=True):
    x, y, w, h = box; c = a[y:y + h, x:x + w]; wh = white[y:y + h, x:x + w]
    lab, n = nd.label(~wh); ids, cnt = np.unique(lab, return_counts=True); cnt[ids == 0] = 0
    m = lab == ids[cnt.argmax()]
    if fill:                                                            # 部品の中の白（目のハイライトなど）はのこす。外とつながる白だけぬく
        bl, _ = nd.label(~m); edge = set(np.unique(np.r_[bl[0], bl[-1], bl[:, 0], bl[:, -1]])) - {0}; m = ~np.isin(bl, list(edge))
    al = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    im = Image.fromarray(np.dstack([c, al]).astype(np.uint8)); bb = im.getbbox(); im = im.crop(bb)
    im.save(f'parts/kainko2_{name}.png'); print(name, im.size, (x + bb[0], y + bb[1]))
P = dict(fullbody=(8, 48, 500, 928), body=(496, 12, 342, 590),
         shoulder_l=(1199, 79, 149, 205), shoulder_r=(1368, 75, 155, 208),
         arm_l=(851, 303, 149, 276), arm_l2=(1023, 306, 113, 276), arm_r=(1225, 307, 143, 276), arm_r2=(1386, 305, 113, 274),
         hand_l_open=(837, 586, 112, 101), hand_l_fist=(955, 594, 86, 87), hand_l_point=(1047, 590, 111, 89),
         hand_r_open=(1193, 589, 111, 103), hand_r_fist=(1312, 595, 88, 88), hand_r_point=(1406, 591, 114, 93),
         leg_l=(549, 618, 136, 282), leg_r=(709, 617, 136, 282), foot_l=(512, 894, 179, 121), foot_r=(702, 894, 181, 121))
for k, v in P.items(): cut(k, v)
FACES = dict(futsu=(847, 62, 113, 112), warai=(959, 61, 111, 112), odoroki=(1069, 61, 112, 113),
             kanashii=(847, 180, 112, 113), ikari=(959, 180, 111, 113), naki_warai=(1069, 181, 113, 114))
for k, v in FACES.items(): cut('face_' + k, v)
