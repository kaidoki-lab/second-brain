"""年をとったアダモの顔（A-05c）を、コートの顔の穴に目と口がおさまるようにする。
顔の絵の内側（ふちを除く）を、土の色でうめた大きな四角の上にのせる → adamo_puppet は顔を半径282にのばすので、目と口は小さく見える
使い方: python fit_old_faces.py 部品フォルダ [縮み 0.62] [上下のずれ -0.04]"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
P = sys.argv[1]; K = float(sys.argv[2]) if len(sys.argv) > 2 else 0.62; DY = float(sys.argv[3]) if len(sys.argv) > 3 else -0.04
for n in ('futsu', 'oowarai', 'odoroki', 'konwaku', 'hoshigaru', 'naki'):
    f = Image.open(os.path.join(P, f'adamo_oldface_{n}.png')).convert('RGBA'); S = f.width
    a = np.array(f).astype(np.float32); yy, xx = np.mgrid[0:S, 0:S]; rr = np.hypot(xx - S / 2, yy - S / 2) / (S / 2)
    clay = np.median(a[rr < 0.6][:, :3], axis=0)
    T = int(S / K); can = np.zeros((T, T, 4), np.float32); can[..., :3] = clay; can[..., 3] = 255
    m = np.clip((0.86 - rr) / 0.08, 0, 1)[..., None]                    # ふち（こげ茶の線）を消して、土の色になじませる
    ox, oy = (T - S) // 2, int((T - S) / 2 + DY * T)
    can[oy:oy + S, ox:ox + S, :3] = can[oy:oy + S, ox:ox + S, :3] * (1 - m) + a[..., :3] * m
    Image.fromarray(can.clip(0, 255).astype(np.uint8)).save(os.path.join(P, f'adamo_oldface_fit_{n}.png'))
print('ok')
