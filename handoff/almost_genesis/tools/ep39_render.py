"""39話目「とりこむ」の絵（屋根の下のまちの中）。38話目の ep38_render.py を使う。
人形の形がなくなった母は M-06（parts/mother_mound.png）、つるは M-05（parts/mother_vine_1〜3.png）
使い方: python ep39_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  朝、つるにつつまれてねむるカインコ → 母の顔がしずみ、丘のような姿に → 「……あったかい」
  → つるがカインコを穴へひきこむ → 札 Kainko 🔒 だけがうかんで、ちかちか → しずむ、夜、赤い目 → ドン
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep38_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
MOUND_IMG = Image.open(os.path.join(PARTS, 'mother_mound.png')).convert('RGBA')
MOUND_W = 2.9                                                           # 画面の幅の何倍（画面からはみだすほど大きい）
MOUND_H = MOUND_W * FW * MOUND_IMG.height / MOUND_IMG.width / FH
HOLE = (0.50, 1.0 - MOUND_H * (1 - 0.70))                                # 正面の大きな穴（画面の割合）
DARK39 = [0.0]                                                          # 夜は母も暗く
MOUND = [0.0]                                                           # 0＝38話の姿 → 1＝人形の形がない姿
_MO38 = put_mother
def put_mother(im, x=0.60, feet=0.95, grow=1.0, rot=0.0, a=1.0):
    m = MOUND[0]
    if m < 1:                                                           # 38話の姿は、少ししずみながら消える
        n = NEST[0]
        if n: NEST[0] = (n[0], n[1], n[2], n[3] + 0.10 * m)
        _MO38(im, x, feet, grow, rot, a * (1 - m)); NEST[0] = n
    if m > 0:
        w = int(FW * MOUND_W); img = MOUND_IMG.resize((w, int(MOUND_IMG.height * w / MOUND_IMG.width)), Image.LANCZOS)
        p = np.array(img); p[..., 3] = (p[..., 3] * min(1.0, m) * a).astype(np.uint8)
        if DARK39[0] > 0: p[..., :3] = (p[..., :3] * (1 - 0.6 * DARK39[0]) + np.array([10, 12, 24]) * 0.6 * DARK39[0]).astype(np.uint8)
        im.alpha_composite(Image.fromarray(p), (int(FW * 0.5 - w / 2), int(FH * 1.0 - img.height)))

VINE_IMG = {}
def vine_img(k):
    """M-05 のつるを、体にまきつくように、まん中を下へまげる（太めに、暗いふちどり）"""
    if k not in VINE_IMG:
        src = Image.open(os.path.join(PARTS, f'mother_vine_{k + 1}.png')).convert('RGBA')
        w = int(FW * 0.66); h = int(src.height * w / src.width * 1.8); src = src.resize((w, h), Image.LANCZOS)
        A = int(FH * 0.022); a = np.array(src); out = np.zeros((h + A, w, 4), np.uint8)
        for x in range(w):
            dy = int(A * math.sin(math.pi * x / w)); out[dy:dy + h, x] = a[:, x]
        sh = Image.fromarray(out).getchannel('A').filter(ImageFilter.MaxFilter(5)); dark = Image.new('RGBA', sh.size, (55, 45, 25, 0)); dark.putalpha(sh)
        dark.alpha_composite(Image.fromarray(out)); VINE_IMG[k] = dark
    return VINE_IMG[k]
VINE_POS = ((0.69, -6), (0.76, 5), (0.83, -3))
def vines39(im, u, cx=0.47, feet=0.95, k=1.0, t=0.0, glow=0.0):
    """つる（u 0〜1 ののび）。cx、dy、k でカインコといっしょに動いて小さくなる。glow：あたたかく光る"""
    if u <= 0: return
    L = Image.new('RGBA', im.size)
    for j, (y, r) in enumerate(VINE_POS):
        uj = min(1.0, max(0.0, u * 1.4 - 0.2 * j))
        if uj <= 0: continue
        img = vine_img(j); w = img.width; vis = int(w * uj)
        c = img.crop((w - vis, 0, w, img.height)); full = Image.new('RGBA', img.size); full.paste(c, (w - vis, 0))
        if k != 1.0: full = full.resize((max(1, int(full.width * k)), max(1, int(full.height * k))), Image.LANCZOS)
        full = full.rotate(r + 1.0 * math.sin(t * 0.9 + j), expand=True, resample=Image.BICUBIC)
        yy = feet - (0.95 - y) * k
        L.alpha_composite(full, (int(FW * cx - full.width / 2), int(FH * yy - full.height / 2)))
    if glow > 0:
        g = L.getchannel('A').filter(ImageFilter.GaussianBlur(FW * 0.02)); G = Image.new('RGBA', im.size, (255, 210, 120, 0)); G.putalpha(g.point(lambda v: int(v * 0.8 * glow)))
        im.alpha_composite(G)
    im.alpha_composite(L)

def tag39(im, x, y, u):
    """札 Kainko 🔒 だけ（カインコのいない所に）"""
    if u <= 0: return
    KIDS['K'] = dict(x=x); KID_LAST['K'] = ((FW * x, FH * y), FH * y + FH * 0.035)
    name_tag(im, u); KIDS.pop('K', None)

def seal(im, u, t=0.0):
    """穴がとじる：つるが穴の前に3本わたる（u 0〜1）"""
    if u <= 0: return
    for j, (dy, r) in enumerate(((-0.05, -8), (0.0, 6), (0.05, -3))):
        uj = min(1.0, max(0.0, u * 1.4 - 0.2 * j))
        if uj <= 0: continue
        img = vine_img(j); img = img.resize((int(img.width * 0.55), int(img.height * 0.7)), Image.LANCZOS)
        w = img.width; vis = int(w * uj); c = img.crop((0, 0, vis, img.height)) if j % 2 else img.crop((w - vis, 0, w, img.height))
        full = Image.new('RGBA', img.size); full.paste(c, (0 if j % 2 else w - vis, 0)); full = full.rotate(r, expand=True, resample=Image.BICUBIC)
        if DARK39[0] > 0: q = np.array(full); q[..., :3] = (q[..., :3] * (1 - 0.6 * DARK39[0]) + np.array([10, 12, 24]) * 0.6 * DARK39[0]).astype(np.uint8); full = Image.fromarray(q)
        im.alpha_composite(full, (int(FW * HOLE[0] - full.width / 2), int(FH * (HOLE[1] + dy) - full.height / 2)))

KID_EYES = {0: [[0.46, 0.515, 0.0262], [0.794, 0.517, 0.0269]], 1: [[0.315, 0.495, 0.0341], [0.597, 0.487, 0.0317]], 2: [[0.57, 0.714, 0.0318], [0.807, 0.713, 0.0304]], 3: [[0.156, 0.507, 0.0335], [0.405, 0.507, 0.034]]}   # 子の目（絵の幅と高さに対する割合、半径）
REDEYE = [()]                                                           # 子ごとの赤い目の強さ（0〜1）
def put_kids38(im, kids):
    """生まれた子（38話と同じ）。REDEYE が入っていれば、目が赤く光る"""
    glow = Image.new('RGBA', im.size)
    for n, (i, x, f, h, r, fl) in enumerate(kids):
        img = fit(KIDS38[i], h).copy(); e = REDEYE[0][n] if n < len(REDEYE[0]) else 0.0
        if e > 0:
            d = ImageDraw.Draw(img)
            for ex, ey, er in KID_EYES[i]:
                cx, cy, rr = ex * img.width, ey * img.height, er * img.height * 1.05
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(int(40 + 215 * e), int(25 + 20 * e), int(20 + 10 * e), 255))
                d.ellipse((cx - rr * 0.35, cy - rr * 0.6, cx + rr * 0.05, cy - rr * 0.2), fill=(255, 190, 150, int(200 * e)))
        if fl: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        if r: img = img.rotate(r, expand=True, resample=Image.BICUBIC)
        pos = (int(FW * x - img.width / 2), int(FH * f - img.height))
        im.alpha_composite(img, pos)
        if e > 0:                                                         # 目のまわりの赤い光
            gd = ImageDraw.Draw(glow)
            for ex, ey, er in KID_EYES[i]:
                exx = (1 - ex) if fl else ex; w0, h0 = fit(KIDS38[i], h).size
                cx = pos[0] + (img.width - w0) / 2 + exx * w0; cy = pos[1] + (img.height - h0) / 2 + ey * h0; rr = er * h0 * 3.0
                gd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(255, 40, 20, int(110 * e)))
    if REDEYE[0]: im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(FW * 0.012)))

def compose39(mound=0.0, vine=None, tag=None, sealed=0.0, **g):
    MOUND[0] = mound; DARK39[0] = g.get('night', 0.0)
    im = compose38(**g)
    if vine: vines39(im, **vine)
    seal(im, sealed, g.get('t', 0.0))
    if tag: tag39(im, *tag)
    return im

# ---- 39話目の静止画 ----
NEST38 = (1.0, 0.86, 0.60, 0.99)
LEAN39 = dict(K=dict(K33, x=0.46, rot=-10))
FRONT = dict(K=dict(K33, x=0.50, feet=0.97))                            # 穴の前
PULL = dict(K=dict(K33, x=0.50, feet=HOLE[1] + 0.07, k=0.45))           # 穴へひきこまれる
KIDS39 = [(0, 0.16, 0.985, 0.09, 0, False), (1, 0.84, 0.985, 0.09, 0, True), (2, 0.06, 0.995, 0.095, 0, False), (3, 0.94, 0.995, 0.095, 0, True),
          (1, 0.28, 0.995, 0.085, 0, False), (0, 0.72, 0.995, 0.085, 0, True)]
NEAR39 = [(0, 0.36, 0.975, 0.09, 0, False), (1, 0.64, 0.975, 0.09, 0, True), (2, 0.22, 0.99, 0.095, 0, False), (3, 0.78, 0.99, 0.095, 0, True),
          (1, 0.44, 0.995, 0.085, 0, True), (0, 0.56, 0.995, 0.085, 0, False)]
V1 = dict(u=1.0)
BEATS39 = [
  ('1 ねむる', dict(kids=LEAN39, pose=dict(face='warai', head=-8), sheep=SIT33, dolls=D_WORK, mother=SIDE, nest=NEST38, kids38=KIDS39, vine=V1)),
  ('2 顔がしずむ', dict(kids=LEAN39, pose=dict(face='warai', head=-8), sheep=SIT33, dolls=D_WORK, mother=SIDE, nest=NEST38, mound=0.5, kids38=KIDS39, vine=V1)),
  ('3 あったかい', dict(kids=FRONT, pose=dict(face='futsu', head=-4), sheep=SIT33, dolls=D_WORK, mother=SIDE, nest=NEST38, mound=1.0, kids38=KIDS39, vine=dict(u=1.0, cx=0.51, feet=0.97, glow=1.0), ktext='……あったかい')),
  ('4 ひきこむ', dict(kids=PULL, pose=dict(face='warai', head=-4), sheep=SIT33, dolls=D_WORK, mother=SIDE, nest=NEST38, mound=1.0, kids38=KIDS39, vine=dict(u=1.0, cx=0.51, feet=HOLE[1] + 0.07, k=0.45, glow=0.6))),
  ('5 札', dict(kids={}, sheep=SIT33, dolls=D_WORK, mother=SIDE, nest=NEST38, mound=1.0, kids38=KIDS39, sealed=1.0, tag=(0.50, HOLE[1], 1.0))),
  ('6 赤い目', dict(kids={}, sheep=SIT33, dolls=D_NIGHT, night=1.0, mother=SIDE, nest=NEST38, mound=1.0, sealed=1.0, kids38=NEAR39, eye=(0.10, 0.36, 1.0))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS39):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; SNAKE30[0] = g.pop('snake', None)
        DOLLS31[:] = g.pop('dolls', []); ROOF31[0] = 1.0; POSE32[0] = g.pop('pose', {})
        im = compose39(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 3; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep39_sheet.png')); print('ok')
