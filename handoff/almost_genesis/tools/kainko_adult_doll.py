"""大人のカインコ（32話から）を部品から組む。parts/kainko2_*.png（tools/cut_kainko_adult.py で切る）
doll2(parts, face='futsu', armL=0, armR=0, handL='open', handR='open', head=0) → RGBA（足が下のはし）
  armL / armR：腕の角度（0 で下にたれる、+ で外へ上げる）。armL は画面の左の腕
"""
import os, math
from PIL import Image
_C = {}
def _p(parts, n):
    k = (parts, n)
    if k not in _C: _C[k] = Image.open(os.path.join(parts, f'kainko2_{n}.png')).convert('RGBA')
    return _C[k]
W, H = 1100, 1120
ARM_TILT = {'l': -14, 'r': 12}                                          # 部品シートの腕のかたむき（まっすぐにたらすために、もどす角度）
AK = 1.22                                                               # 腕と手の大きさ（見本の全身図に合わせて太く）
def _sc(im, k): return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
def _arm(parts, side, ang, hand):
    a = _sc(_p(parts, 'arm_' + side), AK); hd = _sc(_p(parts, f'hand_{side}_{hand}'), AK)
    S = 2 * (a.height + hd.height); L = Image.new('RGBA', (S, S)); cx = cy = S // 2        # 肩（腕の上のはし）がまん中
    L.alpha_composite(a, (cx - a.width // 2, cy - 18))
    L.alpha_composite(hd, (cx - hd.width // 2 + (-10 if side == 'l' else 10), cy - 18 + a.height - 36))
    r = ARM_TILT[side] + (ang if side == 'r' else -ang)
    L = L.rotate(r, resample=Image.BICUBIC, center=(cx, cy))
    return L, (cx, cy)
def doll2(parts, face='futsu', armL=0.0, armR=0.0, handL='open', handR='open', head=0.0):
    c = Image.new('RGBA', (W, H))
    def put(im, x, y): c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    ll = _p(parts, 'leg_l'); lr = _p(parts, 'leg_r')
    c.alpha_composite(ll, (int(W / 2 - 78 - ll.width / 2), H - ll.height)); c.alpha_composite(lr, (int(W / 2 + 78 - lr.width / 2), H - lr.height))
    for side, ang, hand, x in (('l', armL, handL, W / 2 - 168), ('r', armR, handR, W / 2 + 168)):
        L, (px, py) = _arm(parts, side, ang, hand); c.alpha_composite(L, (int(x - px), int(455 - py)))
    body = _sc(_p(parts, 'body'), 1.12); put(body, W / 2, H - 340 - body.height / 2 + 40)
    hd = _p(parts, 'head'); f = _p(parts, 'face_' + face)
    g = Image.new('RGBA', (hd.width + 80, hd.height + 160)); gx = 40; gy = 120
    sp = _p(parts, 'sprout'); g.alpha_composite(sp, (int(gx + hd.width / 2 - sp.width / 2), gy - sp.height + 60))
    g.alpha_composite(hd, (gx, gy)); g.alpha_composite(f, (int(gx + 157 - f.width / 2), int(gy + 222 - f.height / 2)))
    if head: g = g.rotate(head, resample=Image.BICUBIC, center=(g.width / 2, g.height - 20))
    top = H - 340 - body.height + 40 + 105
    c.alpha_composite(g, (int(W / 2 - g.width / 2), int(top - (gy + hd.height))))
    for side, x in (('l', W / 2 - 160), ('r', W / 2 + 160)):
        s = _sc(_p(parts, 'shoulder_' + side), 1.25); put(s, x + (-8 if side == 'l' else 8), 448)
        lf = _p(parts, 'leaf_b' if side == 'l' else 'leaf_a'); put(lf.resize((lf.width * 2 // 3, lf.height * 2 // 3)), x + (-14 if side == 'l' else 14), 385)
    return c.crop(c.getbbox())
