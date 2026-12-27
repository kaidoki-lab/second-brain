"""大人のカインコ（32話から）を部品から組む。腕はひじで分けた版（K-02c）。elbowL / elbowR：ひじの角度（+ で手が体のまん中のほうへ上がる）
parts/kainko2_*.png（tools/cut_kainko_adult.py で部品シート v2 から切る）
doll2(parts, face='futsu', armL=0, armR=0, handL='open', handR='open', head=0) → RGBA（足が下のはし）
  位置はシートの全身図（parts/kainko2_fullbody.png）に合わせてある。座標は全身図のあるシートのピクセル（左上が 0,0）
  armL / armR：腕の角度（0 で全身図と同じ、+ で外へ上げる）。armL は画面の左の腕。head：体ごと少しかたむける
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
_C = {}
def _p(parts, n):
    k = (parts, n)
    if k not in _C: _C[k] = Image.open(os.path.join(parts, f'kainko2_{n}.png')).convert('RGBA')
    return _C[k]
def _sc(im, k): return im if k == 1 else im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
W, H = 560, 1000
PORT = (265, 330); FACE_K = 1.27; HAND_K = 1.28
LEG_SX, ARM_SX = 1.3, 1.0                                               # 横の倍率（1 でシートのまま）
LEG = {'l': (119, 615), 'r': (304, 619)}; LEG_CORE = {'l': 86, 'r': 41};   # 足の部品の、つつのまん中（横にふとらせるときの軸）
FOOT = {'l': (167, 968), 'r': (365, 968)}; FOOT_K = 1.07      # 足先は (まん中, 下のはし)
ARM = {'l': ((87, 25), (84, 384)), 'r': ((83, 21), (449, 380))}; ARM_BASE = {'l': -3, 'r': 5}; ARM_SY = 1.2   # (部品の肩の玉のまん中, 全身図での位置)。腕は全身図のほうが長いので縦にのばす
HAND = {'l': (70, 660), 'r': (420, 662)}
# 腕（ひじで分けた版 K-02c、parts/kainko2_armup_*/armlo_*）。点は部品のピクセル：上の腕 (肩の玉のまん中, ひじ)、ひじから先 (ひじの玉のまん中, 手首)
ARM2_K = 0.53; ARM2_SY = 0.85                                          # 腕の太さと、縦のちぢめ（まろさん「うでを少し短く」）
ARM2_UP = {'l': ((150, 42), (145, 268)), 'r': ((87, 42), (85, 268))}
ARM2_LO = {'l': ((121, 49), (122, 330)), 'r': ((67, 49), (73, 324))}
HAND_OFF = {'l': (-4, -12), 'r': (4, -12)}                              # 手首から手の上のはしまで
def _hand(parts, s, hand):
    # シートの手は左右とも同じ向き（親指が画面の右）。画面の左の腕はそのまま、右の腕は左右反転（まろさん「左手が2本ある感じ」）
    # ゆびさす手は、指が腕の先の向き（たらすと下）になるように回す
    k = ('hand', parts, s, hand)
    if k not in _C:
        h = _sc(_p(parts, f'hand_l_{hand}'), HAND_K)
        if hand == 'point':                                              # 腕を外へ上げたとき、人さし指が上がわに来るように（まろさん「長い指は上をむくべき」）
            h = h.rotate(-90, expand=True, resample=Image.BICUBIC)       # 指が下、指は手の画面の右がわ
            if s == 'l': h = h.transpose(Image.FLIP_LEFT_RIGHT)          # 画面の左の腕は、指を外がわ（左）へ
        elif s == 'r': h = h.transpose(Image.FLIP_LEFT_RIGHT)
        _C[k] = h
    return _C[k]
ELB_BASE = {'l': 0, 'r': 0}
SHO = {'l': (42, 212), 'r': (358, 212)}
HOLE = {'l': (72, 178, 50, 17), 'r': (76, 180, 56, 17)}               # 肩あての下の暗いあな（まん中 x, y, 横半径, 縦半径）。腕の玉はここに入る
HOLE_DARK, HOLE_COL = 150, (45, 22, 12, 255)                            # あなの中の影（こさ 0-255、色）
def _front(parts, s):
    k = ('front', parts, s)
    if k not in _C:
        sh = _p(parts, 'shoulder_' + s); a = np.array(sh).astype(float); hx, hy, rx, ry = HOLE[s]
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; ell = ((xx - hx) / rx) ** 2 + ((yy - hy) / ry) ** 2 < 1
        lum = a[..., :3].mean(-1); hole = (ell & (lum < 120)).astype(float)
        from scipy import ndimage as nd
        hole = nd.binary_opening(hole > 0, iterations=2).astype(float); hole = nd.gaussian_filter(hole, 1.2)
        b = a.copy(); b[..., 3] *= (1 - hole); _C[k] = (Image.fromarray(b.astype(np.uint8)), hole)
    return _C[k]
BODY = (90, 54)
# 重なりの順（うしろ → 前）。body：胴と顔、pad：肩あて、arms：腕と手、padfront：肩あての前（あなをぬいて影をつける）
ORDER = 'body pad arms'                                                 # B（まろさんがえらんだ：腕が肩あての前）
def doll2(parts, face='futsu', armL=0.0, armR=0.0, handL='open', handR='open', head=0.0, elbowL=0.0, elbowR=0.0, pad=260, raw=False, order=ORDER):
    c = Image.new('RGBA', (W + pad * 2, H + pad)); O = (pad, pad)
    at = lambda im, x, y: c.alpha_composite(im, (int(O[0] + x), int(O[1] + y)))
    def wide(im, k): return im.resize((int(im.width * k), im.height), Image.LANCZOS)
    for s in 'lr':
        lg = _p(parts, 'leg_' + s); lw = wide(lg, LEG_SX); cx = LEG_CORE[s]; at(lw, LEG[s][0] + cx - cx * LEG_SX, LEG[s][1])
    for s in 'lr':
        ft = _sc(_p(parts, 'foot_' + s), FOOT_K); at(ft, FOOT[s][0] - ft.width / 2, FOOT[s][1] - ft.height)
    def L_body():
        at(_p(parts, 'body'), *BODY)
        f = _sc(_p(parts, 'face_' + face), FACE_K); at(f, PORT[0] - f.width / 2, PORT[1] - f.height / 2)
    def L_pad():
        for s in 'lr': at(_p(parts, 'shoulder_' + s), *SHO[s])
    def L_arms():
        for s, ang, elb, hand in (('l', armL, elbowL, handL), ('r', armR, elbowR, handR)):
            k = ARM2_K; ky = k * ARM2_SY; sq = lambda im: im.resize((int(im.width * k), int(im.height * ky)), Image.LANCZOS)
            up = sq(_p(parts, 'armup_' + s)); lo = sq(_p(parts, 'armlo_' + s)); hd = _hand(parts, s, hand)
            (ux, uy), (ex, ey) = [(x * k, y * ky) for x, y in ARM2_UP[s]]; (lx, ly), (wx, wy) = [(x * k, y * ky) for x, y in ARM2_LO[s]]
            R = 600; F = Image.new('RGBA', (R * 2, R * 2))                 # ひじから先（ひじの玉がまん中）
            F.alpha_composite(hd, (int(R + wx - lx - hd.width / 2 + HAND_OFF[s][0]), int(R + wy - ly + HAND_OFF[s][1])))   # 手の上のはしを手首に
            F.alpha_composite(lo, (int(R - lx), int(R - ly)))
            e = ELB_BASE[s] + (elb if s == 'l' else -elb)                   # elbow +：手が体のまん中のほうへ上がる
            if e: F = F.rotate(e, resample=Image.BICUBIC, center=(R, R))
            Lr = 900; L = Image.new('RGBA', (Lr * 2, Lr * 2))               # 腕ぜんぶ（肩の玉がまん中）
            L.alpha_composite(up, (int(Lr - ux), int(Lr - uy)))
            L.alpha_composite(F, (int(Lr + ex - ux - R), int(Lr + ey - uy - R)))
            r = ARM_BASE[s] + (ang if s == 'r' else -ang)
            if r: L = L.rotate(r, resample=Image.BICUBIC, center=(Lr, Lr))
            tx, ty = ARM[s][1]; c.alpha_composite(L, (int(O[0] + tx - Lr), int(O[1] + ty - Lr)))
    def L_padfront():
        for s in 'lr':                                                       # 肩あて（前）：あなの暗いところだけぬいて、腕の玉を影の色にして見せる
            sh, hole = _front(parts, s); x, y = SHO[s]
            shade = Image.new('RGBA', sh.size, HOLE_COL); shade.putalpha(Image.fromarray((hole * HOLE_DARK).astype(np.uint8)))
            at(shade, x, y); at(sh, x, y)
    LAYER = dict(body=L_body, pad=L_pad, arms=L_arms, padfront=L_padfront)
    for k in order.split(): LAYER[k]()
    if head: c = c.rotate(head, resample=Image.BICUBIC, center=(O[0] + W / 2, O[1] + H))
    return c if raw else c.crop(c.getbbox())
