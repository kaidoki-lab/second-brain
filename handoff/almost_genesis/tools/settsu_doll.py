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
def _glow(im, g, rmin, gmin):
    """29話目：体のひび（金色の線）が光る。g は 0〜1"""
    import numpy as np
    from PIL import ImageFilter
    q = np.asarray(im).astype(int); mx = q[..., :3].max(-1); mn = q[..., :3].min(-1); sat = (mx - mn) / np.maximum(mx, 1)
    m = (sat > 0.5) & (q[..., 0] > rmin) & (q[..., 1] > gmin) & (q[..., 3] > 200)
    pad = 16; L = np.zeros((q.shape[0] + pad * 2, q.shape[1] + pad * 2, 4), np.uint8); L[..., :3] = (255, 240, 160); L[pad:-pad, pad:-pad, 3] = m * 255
    G = Image.fromarray(L); out = Image.new('RGBA', G.size); out.alpha_composite(im, (pad, pad))
    gl = L.copy(); gl[..., 3] = np.clip(np.asarray(Image.fromarray(L[..., 3]).filter(ImageFilter.GaussianBlur(5))).astype(int) * 2.5 * g, 0, 255)
    out.alpha_composite(Image.fromarray(gl.astype(np.uint8))); li = L.copy(); li[..., 3] = (li[..., 3] * g).astype(np.uint8); out.alpha_composite(Image.fromarray(li))
    return out.crop((pad, pad, pad + im.width, pad + im.height))
W, H = 520, 740
CRYSTAL_XY = (0.50, 0.647)                         # 胸の結晶（全身の中の割合）
def doll(parts, face='futsu', armL=0.0, armR=0.0, handL='open', handR='open', head=0.0, leaf=0.0, k=0.66, kh=0.98, crack=0.0):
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
    body = _sc(_p(parts, 'body'), k)
    if crack > 0: body = _glow(body, crack, 225, 175)
    put(body, W / 2, 455)
    arm('l', armL, handL); arm('r', armR, handR)
    for side, dx in (('l', -80), ('r', 80)): put(_sc(_p(parts, f'shoulder_{side}'), k), W / 2 + dx, 385)
    hd = Image.new('RGBA', (300, 330)); hx, hy = 150, 200
    h = _sc(_p(parts, 'head'), kh); lf = _sc(_p(parts, 'leaf'), kh).rotate(leaf, resample=Image.BICUBIC, expand=True)
    hd.alpha_composite(lf, (int(hx - lf.width / 2 + 14), int(hy - h.height / 2 - lf.height + 18)))
    if crack > 0: h = _glow(h, crack, 200, 0)
    hd.alpha_composite(h, (int(hx - h.width / 2), int(hy - h.height / 2)))
    f = _sc(_p(parts, f'face_{face}'), 1.35); hd.alpha_composite(f, (int(hx - f.width / 2), int(hy - f.height / 2 + 14)))
    hd = hd.rotate(head, resample=Image.BICUBIC, center=(hx, hy + h.height / 2))
    c.alpha_composite(hd, (int(W / 2 - hx), int(250 - hy)))
    return c
