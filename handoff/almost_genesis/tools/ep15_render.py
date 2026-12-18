"""15話目「うまれる」の絵（朝の岩かげ）。14話目の ep14_render.py（岩かげ、朝の色、つぼみ）をそのまま使う。
使い方: python ep15_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  イヴルのつぼみがはじけて、カインコ（兄）とアベルン（弟）が生まれる。兄弟は全身の絵をそのまま使う（はねる・ゆれる・かたむける）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep14_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

KID_IMG = {k: (lambda im: im.crop(im.getbbox()))(Image.open(os.path.join(PARTS, f'{n}_fullbody.png')).convert('RGBA'))
           for k, n in (('K', 'kainko'), ('B', 'aberun'))}
KID_H = {'K': 0.200, 'B': 0.212}       # 画面の高さの割合（ZR14 のとき）。アダモの6割くらい
KIDS = {}                              # 'K'/'B' → dict(x, feet, rot, sy, air)。画面の割合（ZR14 のとき）
KID_LAST = {}                          # 口（ピクセル）と頭のてっぺん（フキダシ用）
def put_kid(im, who, x=0.5, feet=0.90, rot=0.0, sy=1.0, k=1.0):
    src = KID_IMG[who]; h = FH * KID_H[who] * k; w = src.width * h / src.height
    img = src.resize((max(1, int(w)), max(1, int(h * sy))), Image.LANCZOS)
    if rot:
        h0 = img.height; img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        Y_ADJ = (img.height - h0) / 2
    else: Y_ADJ = 0
    X, Y = FW * x, FH * feet
    L = Image.new('RGBA', im.size); L.alpha_composite(img, (int(X - img.width / 2), int(Y - img.height + Y_ADJ)))
    if MORNING[0] > 0 or NIGHT[0] > 0:          # 朝の色をそろえる
        g = grade(L).convert('RGBA'); g.putalpha(L.getchannel('A')); L = g
    im.alpha_composite(L)
    KID_LAST[who] = ((X, Y - h * sy * (0.62 if who == 'K' else 0.66)), Y - h * sy)

# ---- つぼみがはじける：花びらがぱっと散る（イヴルの頭のまわり） ----
BURST = [None]                         # (x, y, u) 画面の割合、u は 0〜1（散っていく）
def put_burst(im):
    if not BURST[0]: return
    x0, y0, u = BURST[0]; L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    rng = np.random.default_rng(3)
    for i in range(18):
        a = rng.random() * 2 * math.pi; sp = 0.06 + 0.08 * rng.random()
        x = FW * (x0 + math.cos(a) * sp * u); y = FH * (y0 + math.sin(a) * sp * u * 0.6 + 0.05 * u * u)
        r = FW * 0.018; b = a + u * 6
        pts = [(x + r * math.cos(b + k * 2.6) * (1.6 if k % 2 == 0 else 0.8), y + r * math.sin(b + k * 2.6) * (1.6 if k % 2 == 0 else 0.8)) for k in range(5)]
        al = int(240 * min(1.0, (1 - u) * 2.5))
        d.polygon(pts, fill=(255, 236, 228, al), outline=(190, 120, 100, al))
    im.alpha_composite(L)

def compose15(**kw):
    """compose14 のあとに、兄弟と花びら（カメラは ZR14 から動かさない前提）"""
    im = compose14(**kw).convert('RGBA')
    for who in ('B', 'K'):
        if who in KIDS: put_kid(im, who, **KIDS[who])
    put_burst(im)
    return im

def kid_balloon(im, who, txt, size=0.06):
    m, top = KID_LAST[who]
    balloon(im, txt, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=size)

# ---- 15話目の静止画 ----
G15 = dict(t=1.0, glow=0.0, mood='heijou')
TIRED_A = dict(rot=-12, dy=0.01)
K_GROUND = dict(x=0.33, feet=0.965); B_GROUND = dict(x=0.66, feet=0.965)
BUD_HEAD = (0.66, 0.53)                # イヴルの頭のつぼみのあたり（画面の割合、ZR14 のとき）
BEATS15 = [
  ('1 むずむず', dict(), {}, dict(zoom=ZR14, eve_kw=E('konwaku', blush=0.4, buds=(1.6, 1.4), tilt=-8, **SIT_E), adamo_kw=A('konwaku', **TIRED_A), etext='……むずむずする', **G15)),
  ('2 ぽんっ', dict(burst=0.35), dict(K=dict(x=0.58, feet=0.50, rot=25, k=0.8), B=dict(x=0.74, feet=0.47, rot=-20, k=0.8)),
                dict(zoom=ZR14, eve_kw=E('odoroki', buds=(0.0, 0.0), tilt=6, **SIT_E), adamo_kw=A('odoroki'), **G15)),
  ('3 ころん', dict(), dict(K=dict(K_GROUND, rot=18, sy=0.92), B=dict(B_GROUND, rot=-14, sy=0.92)), dict(zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), **G15)),
  ('4 かたまる', dict(), dict(K=K_GROUND, B=B_GROUND), dict(zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), **G15)),
  ('5 おなかすいた', dict(kt=('K', 'おなか、すいた！')), dict(K=dict(K_GROUND, feet=0.92, sy=1.06), B=B_GROUND), dict(zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), **G15)),
  ('6 おはよう', dict(kt=('B', '……おはよう')), dict(K=K_GROUND, B=dict(B_GROUND, rot=-22)), dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('odoroki'), **G15)),
  ('7 うごいてる', dict(), dict(K=K_GROUND, B=B_GROUND), dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu', rot=8), atext='……うごいてる', **G15)),
  ('8 はえた', dict(), dict(K=K_GROUND, B=B_GROUND), dict(zoom=ZR14, eve_kw=E('uttori', armR=PICK_ARM, front=True, **SIT_E), adamo_kw=A('futsu'), etext='……はえた', **G15)),
  ('9 つくってない', dict(), dict(K=K_GROUND, B=B_GROUND), dict(zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), t=1.0, glow=1.0, mood='konwaku',
                                                              gtext=[('……神、', 0.09), ('つくってないのである', 0.15)])),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    for k, (name, g, kids, kw) in enumerate(BEATS15):
        if sel is not None and k not in sel: continue
        KIDS.clear(); KIDS.update(kids)
        BURST[0] = (BUD_HEAD[0], BUD_HEAD[1], g['burst']) if 'burst' in g else None
        im = compose15(**kw)
        if 'kt' in g: kid_balloon(im, *g['kt'])
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep15_sheet.png')); print('ok')
