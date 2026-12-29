"""36話目「ひだまり」の絵（家の中の一日）。35話目の ep35_render.py を使う
使い方: python ep36_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  朝、床の日だまりでアダモ「……ぽかぽか」→ 日だまりが動く、ごろんとついていく → イブル、セッツも入る
  → ぎゅうぎゅう、セッツ「……せまい」→ 日だまりがかべをのぼる、ぼうぜん → 夕方、きえる、3人でねむる、アダモ「……あした」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep35_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("REF = '--ref' in sys.argv")])
WIN36 = (0.83, 0.46)
# ---- 年をとったアダモ（36話から、まろさん「アダモとしとらせたい」「36話から」2026-12-28）----
OLD_ADAMO = '--young' not in sys.argv
if OLD_ADAMO:
    _c = Image.open(os.path.join(PARTS, 'prop_coat_adamo_old.png')).convert('RGBA'); COAT_A = _c.resize(COAT_A.size, Image.LANCZOS)   # A-05b コート
    import adamo_puppet; _F = adamo_puppet._load(PARTS)[3]                 # A-05c 顔：ひびの入った土の顔ごと（顔の穴から見える土も古くなる）
    for _n in ('futsu', 'oowarai', 'odoroki', 'konwaku', 'hoshigaru', 'naki'):
        _F[_n] = Image.open(os.path.join(PARTS, f'adamo_oldface_fit_{_n}.png')).convert('RGBA')
    _F['uttori'] = _F['futsu']                                          # うっとり（目をほそめる）は「ふだん」の顔
    _P = adamo_puppet._load(PARTS)[0]                                   # A-05d 脚：いまの部品と同じ大きさ・位置にそろえてある（関節はそのまま）
    for _n in ('leg_thigh', 'leg_shin', 'foot'): _P[_n] = Image.open(os.path.join(PARTS, f'adamo_R_{_n}_old.png')).convert('RGBA')                                                   # 家の中の絵の窓（画面の割合）

def sun_patch(bg, x, y, w, h, a=1.0, warm=0.0):
    """日だまり：窓からさす光の帯と、床（かべ）の明るいところ。x, y はまん中、w, h は大きさ（画面の割合）"""
    if a <= 0: return bg
    L = Image.new('L', (FW, FH)); d = ImageDraw.Draw(L)
    d.ellipse((FW * (x - w / 2), FH * (y - h / 2), FW * (x + w / 2), FH * (y + h / 2)), fill=255)
    wx, wy = WIN36; r = FW * 0.045                                      # 窓から日だまりへの光の帯
    d.polygon([(FW * wx - r, FH * wy), (FW * wx + r, FH * wy), (FW * (x + w * 0.45), FH * y), (FW * (x - w * 0.45), FH * y)], fill=70)
    m = np.asarray(L.filter(ImageFilter.GaussianBlur(FW * 0.02)), np.float32)[..., None] / 255 * a * 1.4
    col = np.array([255, 225, 150]) * (1 - warm) + np.array([255, 150, 70]) * warm
    return bg * (1 - 0.55 * m) + col * 0.55 * m + 30 * m
SPRITE = {}
def sprite(who, expr='uttori', pose=None):
    """立ったキャラ1人だけをぬき出した絵（ねころぶとき、これを横にたおして置く）"""
    key = (who, expr, str(pose))
    if key not in SPRITE:
        g1 = dict(G36, kids={}, eve_kw=E('futsu', **OFF), adamo_kw=A('futsu', **OFF))
        if who == 'A': g1['adamo_kw'] = A(expr)
        if who == 'E': g1['eve_kw'] = E(expr)
        if who == 'Z': g1['kids'] = dict(Z=dict(ZIN, x=0.5, pose=pose or dict(face='futsu')))
        full, m, _ = chars_only(g1); full = full.copy(); full.putalpha(m); SPRITE[key] = full.crop(m.getbbox())
    return SPRITE[key]
def put_lying(im, who, expr, sx, sy, rot, pose=None, squash=1.0):
    """sx, sy：ねころんだ体のまん中（画面の割合）。rot＋で頭が画面の左。squash：体をまるめる（縦にちぢめてから横にたおす）"""
    sp = sprite(who, expr, pose)
    if squash != 1.0: sp = sp.resize((int(sp.width * (1 + (1 - squash) * 0.5)), int(sp.height * squash)), Image.LANCZOS)
    sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(sp, (int(FW * sx - sp.width / 2), int(FH * sy - sp.height / 2)))
def compose_inside36(g, sun=None, dusk=0.0, night=0.0, lying=()):
    lay = Image.new('RGBA', (FW, FH))
    for l in lying: put_lying(lay, *l)
    full, m, _ = chars_only(g)
    bg = np.array(HOUSE_IN).astype(np.float32)
    bg = bg * (1 - 0.25 * dusk) + np.array([120, 60, 40]) * 0.25 * dusk     # 夕方
    if sun: bg = sun_patch(bg, *sun)
    if night > 0: bg = bg * (1 - 0.55 * night) + np.array([20, 22, 40]) * 0.55 * night
    out = Image.fromarray(bg.clip(0, 255).astype(np.uint8)).convert('RGBA')
    if lying:
        la = np.array(lay).astype(np.float32); k = 1 - 0.25 * dusk - 0.55 * night   # ねころんだキャラも、夕方・夜は暗く
        la[..., :3] *= k; out.alpha_composite(Image.fromarray(la.clip(0, 255).astype(np.uint8)))
    out.paste(full, (0, 0), m)
    return out
def compose36(sun=None, dusk=0.0, night=0.0, stext=None, lying=(), ltext=None, **g):
    im = compose_inside36(dict(g), sun=sun, dusk=dusk, night=night, lying=lying)
    if ltext:                                                           # ねころんだアダモのフキダシ（txt, 頭の x, y）
        txt, hx, hy = ltext; balloon(im, txt, (FW * hx, FH * hy), FH * (hy - 0.06), size=min(0.06, 0.80 / len(txt)))
    if stext and 'Z' in KID_LAST:                                       # セッツのフキダシ
        m, top = KID_LAST['Z']; balloon(im, stext, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=min(0.06, 0.80 / len(stext)))
    return im

# ---- 36話目の静止画 ----
G36 = dict(t=1.0, glow=0.0, mood='heijou', zoom=ZR14)
ZIN = dict(x=0.76, feet=0.975)                                          # セッツ（家の中）
LIE_Z = dict(rot=82)                                                    # セッツがねころぶ
OFF = dict(dx=3.0)                                                      # 画面の外
def P(sx, sy):                                                          # 画面の位置 → 寄る前の位置（lie、dx は寄る前の割合）
    z, cx, cy = ZR14; return cx + (sx - 0.5) / z, cy + (sy - 0.5) / z
def LIE(sx, sy, r): x, y = P(sx, sy); return (x, y, r)
NOA = A('futsu', **OFF)                                                 # アダモは画面の外
NOE = E('futsu', **OFF)
WA = dict(adamo_kw=A('futsu', dx=-0.12, **SIT), eve_kw=E('warai', dx=-0.18))   # 見守るアダモとイブル（画面の左にすわる）
ZL = lambda face, x, y, r, sq=1.0: ('Z', None, x, y, r, dict(face=face), sq)          # ねころぶセッツ
BEATS36 = [
  ('1 ぽかぽか', dict(sun=(0.60, 0.91, 0.66, 0.10), kids={}, eve_kw=NOE, adamo_kw=NOA, lying=[ZL('warai', 0.60, 0.885, 88)], ltext=('……ぽかぽか', 0.40, 0.85), **G36)),
  ('2 ごろん', dict(sun=(0.70, 0.91, 0.60, 0.10), kids={}, lying=[ZL('odoroki', 0.70, 0.885, -88)], **WA, **G36)),
  ('3 はみでる', dict(sun=(0.74, 0.91, 0.30, 0.07), kids={}, lying=[ZL('warai', 0.70, 0.885, 88)], **WA, **G36)),
  ('4 まって', dict(sun=(0.86, 0.62, 0.22, 0.24, 1.4), kids=dict(Z=dict(ZIN, x=0.72, pose=dict(face='odoroki', head=-14, armL=150, armR=150))), stext='……まって', **WA, **G36)),
  ('5 きえた', dict(sun=(0.83, 0.46, 0.05, 0.05, 0.6), kids=dict(Z=dict(ZIN, x=0.74, pose=dict(face='kanashii', head=10))), adamo_kw=A('futsu', dx=0.30), eve_kw=E('futsu', dx=-0.18), **G36)),
  ('6 あしたも、くるよ', dict(sun=(0.83, 0.46, 0.05, 0.05, 0.5, 1.0), dusk=1.0, kids=dict(Z=dict(ZIN, x=0.62, rot=10, pose=dict(face='warai', head=12))),
                    adamo_kw=A('futsu', dx=0.10, **SIT), eve_kw=E('uttori', dx=0.22, tilt=-10), atext='……あしたも、くるよ', **G36)),
]

FSHEET = '--faces' in sys.argv                                         # 確認用：年をとったアダモの表情6つ
if __name__ == '__main__' and FSHEET:
    os.makedirs(OUT, exist_ok=True); set14(D=DOLLHEAD, NI=0.0, MO=1.0); ims = [sprite('A', n) for n in ('futsu', 'oowarai', 'odoroki', 'konwaku', 'hoshigaru', 'naki')]
    w = max(i.width for i in ims); h = max(i.height for i in ims); sh = Image.new('RGB', (w * 3, h * 2), 'white')
    for k, i in enumerate(ims): sh.paste(i, ((k % 3) * w, (k // 3) * h), i)
    sh.save(os.path.join(OUT, 'adamo_old_faces_check.png')); print('ok'); sys.exit()
ADREF = '--adref' in sys.argv                                          # 依頼用：いまのアダモ（コートあり）を白い背景に
if __name__ == '__main__' and ADREF:
    os.makedirs(OUT, exist_ok=True); set14(D=DOLLHEAD, NI=0.0, MO=1.0); sp = sprite('A', 'futsu')
    from scipy import ndimage; a = np.array(sp); a[..., 3] = ndimage.binary_fill_holes(a[..., 3] > 0) * 255; sp = Image.fromarray(a)   # 白っぽいところのあなをうめる
    bg = Image.new('RGBA', (sp.width + 80, sp.height + 80), 'white'); bg.alpha_composite(sp, (40, 40)); bg.convert('RGB').save(os.path.join(OUT, 'adamo_coat_ref.png')); print('ok'); sys.exit()
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS36):
        if sel is not None and k not in sel: continue
        set14(D=DOLLHEAD, NI=0.0, MO=1.0)
        im = compose36(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 3; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep36_sheet.png')); print('ok')
