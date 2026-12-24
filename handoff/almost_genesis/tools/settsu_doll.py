"""セッツの人形（部品を組む）。cut_settsu_parts.py で切った parts/settsu_*.png を使う。
  doll(face='futsu', armL=0, armR=0, handL='open', handR='open', head=0, leaf=0) → RGBA の全身（足もとが下はし）
  armL / armR は腕の角度（度、0＝下にたらす、プラス＝外へ上げる）。L は画面の左の腕。head は頭のかたむき（度）
"""
import os, math
from PIL import Image
_P = {}
def _p(parts, n):
    if n not in _P: _P[n] = Image.open(os.path.join(parts, f'settsu_{n}.png')).convert('RGBA')
    return _P[n]
def _sc(im, k): return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
W, H = 520, 740
CRYSTAL_XY = (0.50, 0.647)                         # 胸の結晶（全身の中の割合）
def doll(parts, face='futsu', armL=0.0, armR=0.0, handL='open', handR='open', head=0.0, leaf=0.0, k=0.66, kh=0.98):
    c = Image.new('RGBA', (W, H))
    def put(im, cx, cy): c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    def arm(side, ang, hand):
        a = _sc(_p(parts, f'arm_{side}'), k); hd = _sc(_p(parts, f'hand_{side}_{hand}'), k)
        sx = W / 2 + (-1 if side == 'l' else 1) * 84; sy = 382
        L = Image.new('RGBA', (a.width * 3, a.height * 3)); ox, oy = L.width // 2, L.height // 2
        L.alpha_composite(a, (int(ox - a.width / 2), oy - 6)); L.alpha_composite(hd, (int(ox - hd.width / 2 + (-4 if side == 'l' else 4)), oy + a.height - 18))
        L = L.rotate(-ang if side == 'l' else ang, resample=Image.BICUBIC, center=(ox, oy))
        c.alpha_composite(L, (int(sx - ox), int(sy - oy)))
    for side, dx in (('l', -46), ('r', 46)):
        g = _sc(_p(parts, f'leg_{side}'), k); c.alpha_composite(g, (int(W / 2 + dx - g.width / 2), H - g.height))
    body = _sc(_p(parts, 'body'), k); put(body, W / 2, 455)
    arm('l', armL, handL); arm('r', armR, handR)
    for side, dx in (('l', -80), ('r', 80)): put(_sc(_p(parts, f'shoulder_{side}'), k), W / 2 + dx, 385)
    hd = Image.new('RGBA', (300, 330)); hx, hy = 150, 200
    h = _sc(_p(parts, 'head'), kh); lf = _sc(_p(parts, 'leaf'), kh).rotate(leaf, resample=Image.BICUBIC, expand=True)
    hd.alpha_composite(lf, (int(hx - lf.width / 2 + 14), int(hy - h.height / 2 - lf.height + 18)))
    hd.alpha_composite(h, (int(hx - h.width / 2), int(hy - h.height / 2)))
    f = _sc(_p(parts, f'face_{face}'), 1.35); hd.alpha_composite(f, (int(hx - f.width / 2), int(hy - f.height / 2 + 14)))
    hd = hd.rotate(head, resample=Image.BICUBIC, center=(hx, hy + h.height / 2))
    c.alpha_composite(hd, (int(W / 2 - hx), int(250 - hy)))
    return c
