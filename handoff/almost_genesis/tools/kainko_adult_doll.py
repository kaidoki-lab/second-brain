"""大人のカインコ（32話から）を部品から組む。parts/kainko2_*.png（tools/cut_kainko_adult.py で切る）
doll2(parts, face='futsu', armL=0, armR=0, handL='open', handR='open', head=0) → RGBA（足が下のはし）
  部品の大きさと位置は、シートの全身図（parts/kainko2_fullbody.png、373x617）に合わせてある（座標は全身図のピクセル × Q）
  armL / armR：腕の角度（0 で全身図と同じ、+ で外へ上げる）。armL は画面の左の腕
"""
import os, math
from PIL import Image
_C = {}
def _p(parts, n):
    k = (parts, n)
    if k not in _C: _C[k] = Image.open(os.path.join(parts, f'kainko2_{n}.png')).convert('RGBA')
    return _C[k]
Q = 2.0                                                                 # 全身図の何倍で組むか
def _sc(im, k): k *= Q; return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
# 全身図に合わせた、部品ごとの倍率（部品シートのピクセル → 全身図のピクセル）
S_HEAD, S_BODY, S_SHO, S_ARM, S_HAND, S_LEG, S_FACE = 0.70, 0.62, 0.80, 0.72, 0.80, 0.61, 0.85
PORT = (161, 238)                                                       # 頭の部品の、丸窓のまん中
PLATE = (148, 212)                                                      # 胴の部品の、前の板のまん中
ARM_PIV = {'l': (0.62, 0.05), 'r': (0.58, 0.06)}                        # 腕の部品の、肩（割合）
ARM_END = {'l': (0.30, 0.95), 'r': (0.66, 0.95)}                        # 腕の部品の、手首（割合）
W0, H0 = 373, 640
def _arm(parts, side, ang, hand):
    a = _sc(_p(parts, 'arm_' + side), S_ARM); hd = _sc(_p(parts, f'hand_{side}_{hand}'), S_HAND)
    S = 2 * (a.height + hd.height); L = Image.new('RGBA', (S, S)); cx = cy = S // 2
    px, py = ARM_PIV[side][0] * a.width, ARM_PIV[side][1] * a.height; ox, oy = cx - px, cy - py
    ex, ey = ox + ARM_END[side][0] * a.width, oy + ARM_END[side][1] * a.height
    L.alpha_composite(hd, (int(ex - hd.width / 2), int(ey - hd.height * 0.25)))
    L.alpha_composite(a, (int(ox), int(oy)))
    r = ang if side == 'r' else -ang
    if r: L = L.rotate(r, resample=Image.BICUBIC, center=(cx, cy))
    return L, (cx, cy)
def doll2(parts, face='futsu', armL=0.0, armR=0.0, handL='open', handR='open', head=0.0):
    c = Image.new('RGBA', (int(W0 * Q * 1.8), int(H0 * Q)))
    X0 = (c.width - W0 * Q) / 2
    P = lambda x, y: (X0 + x * Q, y * Q)
    def put(im, x, y): X, Y = P(x, y); c.alpha_composite(im, (int(X - im.width / 2), int(Y - im.height / 2)))
    for n, x in (('leg_l', 133), ('leg_r', 250)):                       # 足（下のはしは 617）
        lg = _sc(_p(parts, n), S_LEG); X, Y = P(x, 617); c.alpha_composite(lg, (int(X - lg.width / 2), int(Y - lg.height)))
    for side, ang, hand, (x, y) in (('l', armL, handL, (70, 222)), ('r', armR, handR, (306, 225))):
        L, (px, py) = _arm(parts, side, ang, hand); X, Y = P(x, y); c.alpha_composite(L, (int(X - px), int(Y - py)))
    b = _sc(_p(parts, 'body'), S_BODY); X, Y = P(191, 322); c.alpha_composite(b, (int(X - PLATE[0] * S_BODY * Q), int(Y - PLATE[1] * S_BODY * Q)))
    hd = _sc(_p(parts, 'head'), S_HEAD); f = _sc(_p(parts, 'face_' + face), S_FACE)
    g = Image.new('RGBA', (hd.width, hd.height)); g.alpha_composite(hd)
    fx, fy = PORT[0] * S_HEAD * Q, PORT[1] * S_HEAD * Q; g.alpha_composite(f, (int(fx - f.width / 2), int(fy - f.height / 2)))
    if head: g = g.rotate(head, resample=Image.BICUBIC, center=(fx, g.height))
    X, Y = P(187, 183); c.alpha_composite(g, (int(X - fx), int(Y - fy)))
    for n, (x, y), lf, (lx, ly) in (('shoulder_l', (72, 200), 'leaf_b', (75, 150)), ('shoulder_r', (302, 205), 'leaf_a', (300, 150))):
        put(_sc(_p(parts, lf), 0.8), lx, ly); put(_sc(_p(parts, n), S_SHO), x, y)
    return c.crop(c.getbbox())
