"""アダモの人形（部品を関節でつないで、表情をのせる）。ほかのコードから import して使う。
  from adamo_puppet import adamo
  im, anchors = adamo(parts_dir, expr='futsu', armR=(0,0,0), armL=(0,0,0), hand='hand_open', handL=None,
                      legR=(0,0,0), legL=(0,0,0), face=True, limbs=1.0)
  im：全身図の座標に余白240をつけた絵（RGBA、1496x1548）。anchors：'mouth'（口の位置）、'feet'（足の裏の高さ）、'top'（頭のてっぺん）
数値は HANDOFF の「測った数値」（全身図 1016x1168 の座標、本体 幅678 を (170,12)、肩 (128,345)/(890,345)、股 (335,705)/(681,705)、
手足 K=0.9 LF=0.7/0.9、顔 中心(500,292) 半径282）。
armR/armL：上腕・前腕・手の角度（度、反時計回り。左は鏡写しで自動）。limbs：手足の出具合（0〜1、生まれる所で使う）
"""
import os, math
import numpy as np
from PIL import Image

NAMES = ['arm_upper', 'arm_fore', 'hand_open', 'hand_fist', 'hand_point', 'leg_thigh', 'leg_shin', 'foot']
O = 240
_cache = {}

def _ball(a):
    Hh, Ww = a.shape; w = a.sum(1); top = int(np.argmax(w > 0)); mw = 0; y = top
    while y < Hh and (w[y] >= 0.85 * mw or y - top < 10): mw = max(mw, w[y]); y += 1
    ys, xs = np.where(a[top:y]); r = mw / 2; return (xs.mean(), top + min(r, y - top), r)

def _load(parts):
    if parts in _cache: return _cache[parts]
    P = {n: Image.open(os.path.join(parts, f'adamo_R_{n}.png')).convert('RGBA') for n in NAMES}
    J = {}
    for n in NAMES:
        a = np.array(P[n])[..., 3] > 60
        t = _ball(a); bx, by, br = _ball(a[::-1]); J[n] = (t, (bx, a.shape[0] - 1 - by, br))
    J['arm_upper'] = ((110, 120, 60), J['arm_upper'][1]); J['leg_thigh'] = ((115, 45, 60), J['leg_thigh'][1])
    body = Image.open(os.path.join(parts, 'adamo_body.png')).convert('RGBA')
    body = body.resize((678, int(body.height * 678 / body.width)), Image.LANCZOS)
    F = {}
    for f in os.listdir(parts):
        if f.startswith('adamo_face_'): F[f[11:-4]] = Image.open(os.path.join(parts, f)).convert('RGBA')
    _cache[parts] = (P, J, body, F); return _cache[parts]

def adamo(parts, expr='futsu', armR=(0, 0, 0), armL=(0, 0, 0), hand='hand_open', handL=None,
          legR=(0, 0, 0), legL=(0, 0, 0), face=True, limbs=1.0, K=0.9, LF=0.7 / 0.9, arms='RL', only_arm=False):
    """arms：描く腕（'RL'、'R'＝画面の左の腕だけ、など。3話目で片腕を抜かれる）。only_arm：画面の左の腕だけを描く（抜かれた腕の小道具）"""
    P, J, body, F = _load(parts)
    can = Image.new('RGBA', (1016 + 2 * O, 1168 + O + 140))
    def place(n, piv, ang, m, k):
        im = P[n]; (tx, ty, _), (bx, by, _) = J[n]
        if m: im = im.transpose(Image.FLIP_LEFT_RIGHT); tx = im.width - tx; bx = im.width - bx
        s = K * k; im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s)))); tx, ty, bx, by = tx * s, ty * s, bx * s, by * s
        D = int(2 * math.hypot(*im.size)) + 4; big = Image.new('RGBA', (D, D)); big.paste(im, (int(D / 2 - tx), int(D / 2 - ty)))
        big = big.rotate(ang, resample=Image.BICUBIC, center=(D / 2, D / 2)); can.alpha_composite(big, (int(piv[0] - D / 2), int(piv[1] - D / 2)))
        a = math.radians(-ang); vx, vy = (bx - tx) * LF, (by - ty) * LF
        return (piv[0] + vx * math.cos(a) - vy * math.sin(a), piv[1] + vx * math.sin(a) + vy * math.cos(a))
    def chain(ns, piv, angs, m):
        t = 0
        for n, a in zip(ns, angs): t += a; piv = place(n, piv, t, m, limbs)
    if only_arm:
        chain(['arm_upper', 'arm_fore', hand], (128 + O, 345 + O), armR, False)
        return can.crop(can.getbbox()), {}
    if limbs > 0.01:
        chain(['leg_thigh', 'leg_shin', 'foot'], (335 + O, 705 + O), legR, False)
        chain(['leg_thigh', 'leg_shin', 'foot'], (681 + O, 705 + O), [-a for a in legL], True)
    can.alpha_composite(body, (170 + O, 12 + O))
    if limbs > 0.01:
        if 'R' in arms: chain(['arm_upper', 'arm_fore', hand], (128 + O, 345 + O), armR, False)
        if 'L' in arms: chain(['arm_upper', 'arm_fore', handL or hand], (890 + O, 345 + O), [-a for a in armL], True)
    CX, CY, R = 500, 292, 282
    if face and expr in F:
        f = F[expr]; k = R / (f.width / 2); f = f.resize((int(f.width * k), int(f.height * k)), Image.LANCZOS)
        can.alpha_composite(f, (int(CX + O - f.width / 2), int(CY + O - f.height / 2)))
    bb = can.getbbox()
    return can, {'mouth': (CX + O, CY + O + R * 0.45), 'feet': bb[3] if bb else 1168 + O, 'top': 12 + O, 'cx': CX + O}
