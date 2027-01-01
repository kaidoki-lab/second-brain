"""40話目「おとなになる」の絵（岩かげの家の中、日だまり）。36話目の ep36_render.py を使う
大人のセッツは S-02（parts/settsu_adult_fullbody.png）を settsu_adult_doll.py で動かす
使い方: python ep40_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  企画 v2：子どものセッツ「……おぼえた」→ 胸の結晶のかけらを、かべの棚におく → 棚の寄り、かけらが年ごとにふえ、おく手が大きくなる
  → 引くと大人のセッツ → アダモがすわりこむ、ふたりを日だまりへ → 夕方、うとうと「……おぼえた」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep36_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("FSHEET = '--faces' in sys.argv")])
sys.path.insert(0, HERE)
from settsu_adult_doll import SettsuAdult
SA = SettsuAdult(PARTS)
SA_H = 0.44                                                             # 大人のセッツの背の高さ（画面の高さに対する割合）
SA_LAST = [None]
def put_adult(im, x, feet, rot=0.0, k=1.0, dark=0.0, **pose):
    """大人のセッツ。x, feet：足もと（画面の割合）。rot：体ごとたおす（ねころぶ）。pose：settsu_adult_doll の draw へ"""
    img, (fx, fy) = SA.draw(**pose); s = FH * SA_H * k / SA.H
    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS); fx, fy = fx * s, fy * s
    if rot:
        c = (fx, fy - SA.H * s * 0.5); img = img.rotate(rot, resample=Image.BICUBIC, center=c); fy = fy - SA.H * s * 0.5; X, Y = FW * x - c[0], FH * feet - c[1]
    else: X, Y = FW * x - fx, FH * feet - fy
    if dark > 0:
        a = np.array(img).astype(np.float32); a[..., :3] *= 1 - dark; img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im.alpha_composite(img, (int(X), int(Y)))
    SA_LAST[0] = ((FW * x, FH * feet - FH * SA_H * k * 0.62), FH * feet - FH * SA_H * k)

# ---- おぼえた結晶のかけらを、石のかべのすきまにうめる（企画 v2、まろさん「棚がおかしい」→ かべのすきま）----
def _slots(n=40):
    """かべ（画面の右半分）の石と石のすきま（暗いところ）から、かけらをうめる場所をえらぶ。セッツの手がとどくあたりから外へ"""
    from scipy import ndimage
    g = np.array(HOUSE_IN.convert('L').resize((FW, FH))).astype(np.float32)
    loc = ndimage.uniform_filter(g, int(FW * 0.05)); gap = (g < loc - 18)
    yy, xx = np.mgrid[0:FH, 0:FW]; area = (xx > FW * 0.46) & (xx < FW * 0.97) & (yy > FH * 0.50) & (yy < FH * 0.70)
    area &= ((xx - FW * 0.83) ** 2 + ((yy - FH * 0.46) * 0.56) ** 2) > (FW * 0.11) ** 2      # 窓はさける
    ys, xs = np.where(gap & area); rnd = np.random.default_rng(40); pick = []
    for i in rnd.permutation(len(xs)):
        x, y = xs[i], ys[i]
        if all((x - a) ** 2 + (y - b) ** 2 > (FW * 0.055) ** 2 for a, b in pick): pick.append((x, y))
        if len(pick) >= n: break
    pick.sort(key=lambda q: math.hypot(q[0] - FW * 0.70, (q[1] - FH * 0.66) * 1.3))
    return [(x / FW, y / FH, int(rnd.integers(-25, 25))) for x, y in pick]
SLOTS = _slots()
N_ALL = len(SLOTS)
def put_shelf(im, n, dark=0.0, glow=0.5):
    """かべのすきまに、かけら n こ。すきまの暗い穴にさしこんで、下半分はかべの中にかくれる"""
    n = min(int(n), N_ALL)
    if n <= 0: return
    G = Image.new('RGBA', im.size); gd = ImageDraw.Draw(G); S = Image.new('RGBA', im.size); sd = ImageDraw.Draw(S); P = Image.new('RGBA', im.size)
    for i in range(n):
        x, y, r = SLOTS[i]; X, Y = FW * x, FH * y; h = FH * 0.024
        sd.ellipse((X - h * 0.32, Y - h * 0.10, X + h * 0.32, Y + h * 0.22), fill=(40, 22, 14, 200))          # すきまの穴
        p = PIECE.resize((max(2, int(PIECE.width * h / PIECE.height)), max(2, int(h))), Image.LANCZOS)
        p = p.crop((0, 0, p.width, int(p.height * 0.62)))                                                     # 下はかべの中
        p = p.rotate(r * 0.6, resample=Image.BICUBIC, expand=True); P.alpha_composite(p, (int(X - p.width / 2), int(Y - p.height + h * 0.08)))
        R = FW * 0.018; gd.ellipse((X - R, Y - R * 1.5, X + R, Y + R * 0.6), fill=(150, 255, 245, int(120 * glow)))
    im.alpha_composite(S.filter(ImageFilter.GaussianBlur(FW * 0.002)))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(FW * 0.008))); im.alpha_composite(P)

def zoom_at(im, cx, cy, z):
    """画面の (cx, cy) を中心に z 倍に寄る"""
    if z <= 1.0: return im
    w, h = FW / z, FH / z; x0 = min(max(FW * cx - w / 2, 0), FW - w); y0 = min(max(FH * cy - h / 2, 0), FH - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((FW, FH), Image.LANCZOS)

HAND_C = Image.open(os.path.join(PARTS, 'settsu_arm_r.png')).convert('RGBA')   # 子どもの腕（手まで）
_lo = Image.open(os.path.join(PARTS, 'settsu2_lower_R.png')).convert('RGBA'); HAND_A = _lo.crop(_lo.getbbox())   # 大人の腕（ひじから手まで）
def put_hand(im, kind, x, y, h, rot=0.0):
    """寄りの画で棚にかけらをおく手（x, y は手の先、画面の割合。h は腕の長さ）。下から上へのばす"""
    src = HAND_A                                                        # 子どもの手も大人の腕を小さくして使う（手の形が同じ）
    img = src.resize((max(1, int(src.width * FH * h / src.height)), max(1, int(FH * h))), Image.LANCZOS).rotate(180 + rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * y - img.height * 0.08)))

def put_adult_crystal(im, g):
    """大人のセッツの胸の結晶が光る"""
    if g <= 0 or not SA_LAST[0]: return
    (mx, my), top = SA_LAST[0]; hgt = FH * SA_H; x = mx; y = top + hgt * (515 - 30) / 1504
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for s_, a in ((0.06, 70), (0.034, 130), (0.015, 240)):
        R = FW * s_; d.ellipse((x - R, y - R * 1.2, x + R, y + R * 1.2), fill=(150, 255, 245, int(a * g)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.01)))

_HOUSE0 = HOUSE_IN
def compose40(adult=None, atext40=None, shelf=0, crystal=0.0, acrystal=0.0, hand=None, close=None, piece=None, **g):
    global HOUSE_IN
    hb = _HOUSE0.copy().convert('RGBA'); put_shelf(hb, shelf); HOUSE_IN = hb.convert(_HOUSE0.mode)   # 棚はかべの絵に入れる（キャラのうしろ）
    if g.pop('out', False):                                             # 家の外（入り口の前、35・37話の引いた画）
        g = dict(g, zoom=ZW); [g.pop(k, None) for k in ('sun', 'dusk', 'night', 'lying', 'ltext')]
        wm = g.pop('warm', 0.0); im = compose35(scene='out', house=dict(build=1.0), **g)
        if wm > 0:                                                      # 夕方の色
            a = np.array(im.convert('RGB')).astype(np.float32); a = a * (1 - 0.3 * wm) + np.array([255, 140, 70]) * 0.3 * wm; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    else: im = compose36(**g)
    HOUSE_IN = _HOUSE0
    if crystal: put_crystal(im, crystal)
    if piece: put_piece(im, **piece)
    if adult: put_adult(im, dark=0.25 * g.get('dusk', 0.0), **adult); put_adult_crystal(im, acrystal)
    if close: im = zoom_at(im, *close)
    if hand: put_hand(im, **hand)
    if atext40 and SA_LAST[0] and not close:
        m, top = SA_LAST[0]; balloon(im, atext40, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=min(0.06, 0.80 / len(atext40)))
    return im

# ---- 40話目の静止画（企画 v3：結晶はふやさない。セッツは出ていき、大人になってもどる）----
SUN = (0.30, 0.95, 0.60, 0.09)
BEATS40 = [
  ('1 おぼえた', dict(sun=SUN, kids=dict(Z=dict(ZIN, x=0.74, pose=dict(head=8))), crystal=1.0, stext='……おぼえた',
                    adamo_kw=A('futsu', dx=-0.10, **SIT), eve_kw=E('warai', dx=-0.20), **G36)),
  ('2 いってきます', dict(out=True, kids=dict(Z=dict(ZW35, x=0.52, rot=-6, pose=dict(face='warai', head=-6, armL=20, armR=150))), adamo_kw=A('oowarai', dx=-0.02), eve_kw=E('warai', dx=-0.14), **G36)),
  ('3 ただいま（少し大きく）', dict(out=True, warm=0.6, kids={}, adamo_kw=A('oowarai', dx=-0.02, rot=-3), eve_kw=E('warai', dx=-0.14), adult=dict(x=0.56, feet=0.975, k=0.58, face='warai', arm_R=(120, 10)), **G36)),
  ('4 ただいま（大人）', dict(out=True, warm=0.6, kids={}, adamo_kw=A('oowarai', dx=-0.02, rot=-7), eve_kw=E('uttori', dx=-0.14), adult=dict(x=0.58, feet=0.975, k=0.67, face='warai', arm_R=(120, 10)), **G36)),
  ('5 すわりこむ', dict(sun=SUN, kids={}, adamo_kw=A('konwaku', dx=-0.10, rot=-8, **SIT), eve_kw=E('futsu', dx=-0.24, tilt=-8),
                      adult=dict(x=0.70, feet=0.975, face='warai', arm_L=(-55, -10)), **G36)),
  ('6 おぼえた', dict(sun=(0.32, 0.95, 0.60, 0.09, 1.0, 1.0), dusk=1.0, kids={}, adamo_kw=A('uttori', dx=0.0, **SIT), eve_kw=E('uttori', dx=-0.08, tilt=-10),
                    adult=dict(x=0.80, feet=0.975, face='futsu', head=8), acrystal=1.0, atext40='……おぼえた', **G36)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS40):
        if sel is not None and k not in sel: continue
        set14(D=DOLLHEAD, NI=0.0, MO=1.0)
        im = compose40(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 3; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep40_sheet.png')); print('ok')
