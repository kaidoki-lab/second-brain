"""大人のカインコ（部品シート assets/kainko_adult_parts_v1.png、1199x1312）を切る → parts/kainko2_*.png
使い方: python tools/cut_kainko_adult.py（almost_genesis で）
  ふちとつながった白をぬき、箱の中のいちばん大きな部品だけをのこす（cut_settsu_parts.py と同じやり方）
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
a = np.array(Image.open('assets/kainko_adult_parts_v1.png').convert('RGB')).astype(int)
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
P = dict(fullbody=(8, 12, 383, 624), head=(393, 8, 323, 337), body=(401, 343, 300, 339),
         shoulder_l=(700, 400, 129, 105), shoulder_r=(1059, 401, 130, 103), shoulder_side_l=(831, 404, 106, 111), shoulder_side_r=(948, 403, 103, 114),
         joint1=(729, 513, 71, 58), joint2=(805, 513, 73, 58),
         arm_l=(717, 571, 142, 249), arm_r=(971, 573, 190, 240),
         hand_l_open=(371, 766, 112, 101), hand_l_fist=(487, 766, 85, 89), hand_l_point=(579, 765, 110, 91),
         hand_r_open=(821, 767, 104, 98), hand_r_fist=(931, 765, 90, 92), hand_r_point=(1040, 790, 125, 85),
         sprout=(47, 683, 294, 137), leaf_a=(48, 834, 143, 86), leaf_b=(218, 834, 105, 87), dirt=(102, 918, 172, 51),
         plate_a=(45, 992, 156, 96), plate_b=(218, 991, 111, 93), plate_c=(59, 1091, 142, 105), plate_d=(226, 1099, 106, 82),
         leg_l=(366, 867, 203, 419), leg_plain=(624, 868, 83, 296), leg_r=(767, 867, 207, 419))
for k, v in P.items(): cut(k, v)
FACES = dict(futsu=(728, 66, 151, 156), warai=(883, 65, 152, 157), odoroki=(1035, 66, 153, 156),
             kanashii=(725, 226, 153, 158), ikari=(881, 225, 157, 160), naki_warai=(1035, 225, 156, 160))
for k, v in FACES.items(): cut('face_' + k, v)
