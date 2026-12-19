"""17話目「しごと」の絵（昼の岩かげの前）。16話目の ep16_render.py（兄弟、泥人形）をそのまま使う。
使い方: python ep17_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  カインコが畑を作る、アベルンに羊がなつく、羊が芽を食べる。アダモとイヴルは出ない（画面の外）。畑・芽・土はコード、羊は H-01 の絵
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep16_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

SHEEP = (lambda im: im.crop(im.getbbox()))(Image.open(os.path.join(PARTS, 'sheep_fullbody.png')).convert('RGBA'))
SHEEP_H = 0.15                         # 画面の高さの割合（アベルンの半分くらい）
SHEEP17 = {}                            # dict(x, feet, flip, rot, k)。空なら出さない
FIELD = [0.0]                           # 0〜1：畑（ほりかえした土）
FIELD_BOX = (0.24, 0.855, 0.86, 0.985)  # 畑（左、上、右、下。画面の割合）
SPROUTS = []                            # [(x, 大きさ 0〜1)]
SPROUT_Y = 0.915
DIRT = []                               # [(x, y, r)] 飛んでいる土
MEE = [None]                            # (x, y)「メェ」の文字

def put_field(im):
    if FIELD[0] <= 0: return
    l, t, r, b = FIELD_BOX; cx = (l + r) / 2; a = FIELD[0]
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    w = (r - l) * (0.3 + 0.7 * a) / 2
    d.ellipse((FW * (cx - w), FH * t, FW * (cx + w), FH * b), fill=(118, 78, 46, 235), outline=(86, 54, 30, 255), width=max(1, int(FW * 0.003)))
    for k in range(3):                                                    # うね
        yy = FH * (t + (b - t) * (0.3 + 0.22 * k))
        d.arc((FW * (cx - w * 0.85), yy - FH * 0.006, FW * (cx + w * 0.85), yy + FH * 0.012), 200, 340, fill=(90, 58, 32, 255), width=max(1, int(FW * 0.004)))
    im.alpha_composite(L)
def put_sprouts(im):
    if not SPROUTS: return
    d = ImageDraw.Draw(im)
    for x, g in SPROUTS:
        if g <= 0: continue
        X, Y = FW * x, FH * SPROUT_Y; h = FH * 0.05 * g; lw = FW * 0.03 * g
        d.line((X, Y, X, Y - h), fill=(90, 140, 60, 255), width=max(1, int(FW * 0.004)))
        d.ellipse((X - lw * 1.9, Y - h - lw * 0.6, X, Y - h + lw * 0.4), fill=(140, 190, 90, 255), outline=(80, 120, 50, 255))
        d.ellipse((X, Y - h - lw * 0.6, X + lw * 1.9, Y - h + lw * 0.4), fill=(140, 190, 90, 255), outline=(80, 120, 50, 255))
def put_dirt(im):
    if not DIRT: return
    d = ImageDraw.Draw(im)
    for x, y, r in DIRT: d.ellipse((FW * x - FW * r, FH * y - FW * r, FW * x + FW * r, FH * y + FW * r), fill=(120, 80, 48, 255), outline=(80, 50, 28, 255))
def put_sheep(im, x=0.85, feet=0.965, flip=True, rot=0.0, k=1.0, sy=1.0):
    h = FH * SHEEP_H * k; w = SHEEP.width * h / SHEEP.height
    img = SHEEP.resize((max(2, int(w)), max(2, int(h * sy))), Image.LANCZOS)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)               # もとの絵は左向き。flip で右向き
    ya = 0
    if rot:
        h0 = img.height; img = img.rotate(rot, resample=Image.BICUBIC, expand=True); ya = (img.height - h0) / 2
    im.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * feet - img.height + ya)))
def put_mee(im):
    if not MEE[0]: return
    x, y = MEE[0]; f = ImageFont.truetype(FONT, int(FW * 0.06)); d = ImageDraw.Draw(im)
    d.text((FW * x, FH * y), 'メェ', font=f, fill=(255, 250, 235, 240), stroke_width=4, stroke_fill=(90, 70, 60, 230), anchor='mm')

# 地面に寄ったカメラ（17話目は親が出ないので、背景だけ寄せる。兄弟・人形・羊は画面の割合で大きく描く）
Z17 = (3.2, 0.55, 0.88)
KID_H.update(K=0.32, B=0.34); DOLL16_H = 0.19
HIDE = dict(dx=3.0)                     # アダモとイヴルは画面の外
def compose17(**kw):
    kw = dict(kw, eve_kw=E('futsu', **HIDE), adamo_kw=A('futsu', **HIDE))
    im = compose14(**kw).convert('RGBA')
    put_field(im); put_sprouts(im)
    put_doll16(im) if DOLL_ON[0] else None
    if SHEEP17 and SHEEP17.get('back'): put_sheep(im, **{k: v for k, v in SHEEP17.items() if k != 'back'})
    for who in ('B', 'K'):
        if who in KIDS: put_kid(im, who, **KIDS[who])
    if SHEEP17 and not SHEEP17.get('back'): put_sheep(im, **SHEEP17)
    put_dirt(im); put_mee(im)
    return im
DOLL_ON = [True]

# ---- 17話目の静止画 ----
G17 = dict(t=1.0, glow=0.0, mood='heijou')
SC = dict(mode='on', rot=0.0)                                           # かかし（首はつるで止まったまま）
DOLL17 = dict(x=0.55, feet=0.935)
K17 = dict(x=0.17, feet=0.975); B17 = dict(x=0.86, feet=0.94)
SPR = [0.36, 0.44, 0.66, 0.74]
BEATS17 = [
  ('1 ぼくのはたけ', dict(kt=('K', 'ここ、ぼくのはたけ！'), field=0.7, spr=[], dirt=[(0.33, 0.76, 0.02), (0.41, 0.71, 0.015), (0.29, 0.68, 0.017), (0.37, 0.65, 0.012)], doll=False),
                    dict(K=dict(K17, rot=-14, sy=0.95), B=B17), {}),
  ('2 でた！', dict(kt=('K', 'でた！'), field=1.0, spr=[(x, 1.0) for x in SPR], doll=False), dict(K=dict(K17, feet=0.95, sy=1.06), B=B17), {}),
  ('3 かかし', dict(field=1.0, spr=[(x, 1.0) for x in SPR]), dict(K=K17, B=B17), {}),
  ('4 メェ', dict(field=1.0, spr=[(x, 1.0) for x in SPR], mee=(0.90, 0.81)), dict(K=K17, B=dict(B17, rot=8)), dict(x=1.03, feet=0.97, flip=False)),
  ('5 ついてくる', dict(kt=('B', '……ついてくる'), field=1.0, spr=[(x, 1.0) for x in SPR]), dict(K=K17, B=dict(B17, rot=-8)), dict(x=0.80, feet=0.985, flip=False, rot=-6)),
  ('6 あっ', dict(kt=('K', 'あっ'), field=1.0, spr=[(0.36, 1.0), (0.44, 1.0), (0.66, 1.0), (0.74, 0.0)]), dict(K=dict(K17, sy=1.05), B=B17), dict(x=0.70, feet=0.96, flip=False, rot=-14)),
  ('7 ごめん', dict(kt=('B', '……ごめん'), field=1.0, spr=[(0.36, 1.0), (0.44, 1.0), (0.66, 1.0)]), dict(K=K17, B=dict(B17, rot=-12)), dict(x=0.72, feet=0.985, flip=False)),
  ('8 いいよ', dict(kt=('K', '……いいよ'), field=1.0, spr=[(0.36, 1.0), (0.44, 1.0), (0.66, 1.0)]), dict(K=dict(K17, rot=4), B=B17), dict(x=0.72, feet=0.985, flip=False)),
]
def set17(g):
    FIELD[0] = g.get('field', 0.0); SPROUTS[:] = g.get('spr', []); DIRT[:] = g.get('dirt', []); MEE[0] = g.get('mee'); DOLL_ON[0] = g.get('doll', True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(DOLL17); set16(SC, 1.0, False)
    for k, (name, g, kids, sheep) in enumerate(BEATS17):
        if sel is not None and k not in sel: continue
        KIDS.clear(); KIDS.update(kids); BURST[0] = None; SHEEP17.clear(); SHEEP17.update(sheep); set17(g)
        im = compose17(zoom=Z17, **G17)
        if 'kt' in g: kid_balloon(im, *g['kt'])
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep17_sheet.png')); print('ok')
