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

# ---- かべの棚と、おぼえた結晶のかけら（企画 v2）----
SHELF_X = (0.44, 0.96); SHELF_Y = (0.705, 0.625, 0.545)               # 棚板（左はし、右はし）と3段の高さ
PER_ROW = 11
def put_shelf(im, n, dark=0.0, glow=0.5):
    """棚板3段と、かけら n こ（下の段から左→右へ）"""
    d = ImageDraw.Draw(im); th = FH * 0.010
    col = tuple(int(c * (1 - dark)) for c in (128, 82, 48)); edge = tuple(int(c * (1 - dark)) for c in (80, 48, 26))
    for y in SHELF_Y:
        d.rectangle((FW * SHELF_X[0], FH * y, FW * SHELF_X[1], FH * y + th), fill=col + (255,), outline=edge + (255,), width=2)
        for bx in (SHELF_X[0] + 0.03, SHELF_X[1] - 0.03):                  # ささえ
            d.polygon([(FW * bx, FH * y + th), (FW * (bx + 0.012), FH * y + th), (FW * bx, FH * y + th + FH * 0.02)], fill=edge + (255,))
    step = (SHELF_X[1] - SHELF_X[0] - 0.06) / (PER_ROW - 1)
    for i in range(int(n)):
        r, c = divmod(i, PER_ROW)
        if r >= len(SHELF_Y): break
        put_piece(im, SHELF_X[0] + 0.03 + step * c, SHELF_Y[r] - 0.020, h=0.036, rot=(i * 37 % 11) - 5, glow=glow * (1 - 0.5 * dark))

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
    im = compose36(**g); HOUSE_IN = _HOUSE0
    if crystal: put_crystal(im, crystal)
    if piece: put_piece(im, **piece)
    if adult: put_adult(im, dark=0.25 * g.get('dusk', 0.0), **adult); put_adult_crystal(im, acrystal)
    if close: im = zoom_at(im, *close)
    if hand: put_hand(im, **hand)
    if atext40 and SA_LAST[0] and not close:
        m, top = SA_LAST[0]; balloon(im, atext40, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=min(0.06, 0.80 / len(atext40)))
    return im

# ---- 40話目の静止画（企画 v2）----
ZSH = dict(ZIN, x=0.78)                                                 # 棚の前のセッツ
ZOOM_SHELF = (0.70, 0.62, 2.6)
BEATS40 = [
  ('1 おぼえた', dict(sun=(0.30, 0.95, 0.60, 0.09), kids=dict(Z=dict(ZIN, x=0.74, pose=dict(head=8))), crystal=1.0, stext='……おぼえた',
                    adamo_kw=A('futsu', dx=-0.10, **SIT), eve_kw=E('warai', dx=-0.20), **G36)),
  ('2 棚におく', dict(sun=(0.30, 0.95, 0.60, 0.09), kids=dict(Z=dict(ZSH, pose=dict(head=-14, armL=140, armR=20))), shelf=1, **WA, **G36)),
  ('3 ふえていく', dict(sun=(0.30, 0.95, 0.60, 0.09, 1.0, 0.6), dusk=0.5, kids={}, shelf=17, close=ZOOM_SHELF, hand=dict(kind='c', x=0.62, y=0.50, h=0.30, rot=-10), eve_kw=NOE, adamo_kw=NOA, **G36)),
  ('4 大人の手', dict(sun=(0.30, 0.95, 0.60, 0.09), kids={}, shelf=32, close=ZOOM_SHELF, hand=dict(kind='a', x=0.70, y=0.24, h=0.48, rot=-8), eve_kw=NOE, adamo_kw=NOA, **G36)),
  ('5 ひく', dict(sun=(0.30, 0.95, 0.60, 0.09), kids={}, shelf=33, adult=dict(x=0.78, feet=0.975, face='futsu', head=-6, arm_L=(-150, -10)), **WA, **G36)),
  ('6 すわりこむ', dict(sun=(0.30, 0.95, 0.60, 0.09), kids={}, shelf=33, adamo_kw=A('konwaku', dx=-0.10, rot=-7, **SIT), eve_kw=E('futsu', dx=-0.24, tilt=-8),
                      adult=dict(x=0.70, feet=0.975, face='warai', arm_L=(-55, -10)), **G36)),
  ('7 おぼえた', dict(sun=(0.32, 0.95, 0.60, 0.09, 1.0, 1.0), dusk=1.0, kids={}, shelf=33, adamo_kw=A('uttori', dx=0.0, **SIT), eve_kw=E('uttori', dx=-0.08, tilt=-10),
                    adult=dict(x=0.80, feet=0.975, face='warai', head=8), acrystal=1.0, atext40='……おぼえた', **G36)),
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
