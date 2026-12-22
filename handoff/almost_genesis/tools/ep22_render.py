"""22話目「ささやき」の絵（夜の畑）。21話目の ep21_render.py（20話目、17〜19話目の畑・泥人形・カブ・ヘビ）を使う。
使い方: python ep22_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  夜の畑にカインコひとり → 上からヘビ「カブは、しらないってさ」「羊は、つくったんだって」「アベルンは、いいよねえ」
  → カブをぎゅっ → 空が少し光る「……カインコ、なにか、こまっているのであるか？」→「……しらない」→ 泥人形の首がころっ
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep21_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

KID_H.update(K=0.32, B=0.34); DOLL16_H = 0.19                         # 17話目の畑と同じ大きさ
NIGHT22 = 0.85                          # 夜の色（畑・人形・カインコにまとめてかける）
# ---- 上からぶらさがるヘビ（頭が下、体は画面の上の外へ）
HANG22 = [None]                         # dict(x=頭のx, y=頭のy, expr, head_rot) または None
def put_hang(im, t=0.0):
    k = HANG22[0]
    if not k: return None
    hx, hy = k['x'], k['y']
    side = 1 if hx < 0.5 else -1                                          # 上へのびて、画面の外（遠いほうの横）へ
    xy = [(hx + 0.012 * math.sin(t * 2 + i * 0.7) * (i / 8), hy - 0.07 * i) for i in range(5)]
    xy += [(hx + side * 0.10 * (i + 1) + 0.01 * math.sin(t * 2 + i), hy - 0.30 - 0.05 * i) for i in range(10)]
    L = Image.new('RGBA', (FW * 3, FH * 2))
    r = put_snake(L, head=xy[0], pts=[((x + 1) * FW, (y + 1) * FH) for x, y in xy], expr=k.get('expr', 'warudakumi'), head_rot=k.get('head_rot', 0.0))
    a = L.crop((FW, FH, FW * 2, FH * 2)); n0 = NIGHT[0]; NIGHT[0] = NIGHT22 * 0.6
    g = graded(a); NIGHT[0] = n0; im.alpha_composite(g)
    (mx, my), top = r
    return ((mx - FW, my - FH), max(top - FH, FH * 0.05))
# ---- ゴッドンの光（夜空がうすく光る。こまりの色）
def put_godglow(im, g):
    if g <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); c = MOODS['konwaku']['col']
    for k in range(6):
        r = FW * (0.25 + 0.18 * k); d.ellipse((FW * 0.5 - r, -r * 0.9, FW * 0.5 + r, r * 0.9), fill=c + (int(45 * g),))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.05)))

# ---- カインコが黒くなる（ヘビの話を聞くたびに。2026-12-22 まろさん「色が黒くなっていく」）
DARK22 = [0.0]                          # 0 = もとの色、1 = まっくろ
_K0 = KID_IMG['K']; _DK = {}
def dark_kid(d):
    q = round(d * 40) / 40
    if q not in _DK:
        a = np.array(_K0.convert('RGBA')).astype(np.float32)
        ink = np.array([12, 10, 14], np.float32)                           # 影絵の黒（最後はまっくろ）
        a[..., :3] = a[..., :3] * (1 - q) + ink * q
        _DK[q] = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return _DK[q]

def compose22(hang=None, stext=None, ktext=None, god=0.0, gtext=None, t=1.0, dark=None, **kw):
    set14(D=dict(doll=None), NI=0.0, MO=0.0)
    KID_IMG['K'] = dark_kid(DARK22[0] if dark is None else dark)
    im = compose17(zoom=Z17, t=t, glow=0.0, mood='heijou')
    KID_IMG['K'] = _K0
    put_turnip(im)
    n0 = NIGHT[0]; NIGHT[0] = NIGHT22; im = graded(im); NIGHT[0] = n0        # 夜
    put_godglow(im, god)
    HANG22[0] = hang; m = put_hang(im, t)
    if ktext: kid_balloon(im, 'K', ktext)
    if stext: say(im, stext, m)
    if gtext: god_text(im, gtext, 'konwaku', size=0.06, t=t)
    return im

# ---- 22話目の静止画 ----
K22 = dict(x=0.30, feet=0.975)
TN22 = (0.40, 0.875, 8)                                                 # かかえたカブ
TN22G = (0.39, 0.89, 26)                                               # ぎゅっ（少し下へ、かたむく）
DOLL22 = dict(x=0.74, feet=0.935)
HG = dict(x=0.52, y=0.66)                                              # ヘビの頭（カインコの耳もと）
HEAD_ON = dict(mode='on', rot=0.0)
BEATS22 = [
  ('1 夜の畑', dict(kid=dict(K22, rot=-4), tn=TN22, head=HEAD_ON)),
  ('2 しらないってさ', dict(dark=0.33, kid=dict(K22, rot=-4), tn=TN22, head=HEAD_ON, hang=dict(HG, expr='warudakumi'), stext='カブは、しらないってさ')),
  ('3 つくったんだって', dict(dark=0.67, kid=dict(K22, rot=-6), tn=TN22, head=HEAD_ON, hang=dict(HG, x=0.10, expr='futsu', head_rot=10), stext='羊は、つくったんだって')),
  ('4 いいよねえ', dict(dark=1.0, kid=dict(K22, rot=-8), tn=TN22, head=HEAD_ON, hang=dict(HG, expr='oowarai'), stext='アベルンは、いいよねえ')),
  ('5 ぎゅっ', dict(dark=1.0, kid=dict(K22, rot=-10, sy=0.97), tn=TN22G, head=HEAD_ON)),
  ('6 こまっているのであるか', dict(dark=1.0, kid=dict(K22, rot=-10, sy=0.97), tn=TN22G, head=HEAD_ON, god=1.0, gtext=[('……カインコ、なにか、', 0.09), ('こまっているのであるか？', 0.15)])),
  ('7 しらない', dict(dark=1.0, kid=dict(K22, rot=8, sy=0.97), tn=TN22G, head=HEAD_ON, god=0.5, ktext='……しらない')),
  ('8 カブをぶつけて、ころっ', dict(dark=1.0, kid=dict(K22, rot=12), tn=(0.66, 0.955, 140), head=dict(mode='off', x=0.80, y=0.96, rot=-100))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS22):
        if sel is not None and k not in sel: continue
        DOLL16.update(DOLL22); set16(g['head'], 0.0, False); NECK17[0] = 1.0 if g['head'].get('mode') == 'on' else 0.0
        KIDS.clear(); KIDS.update(K=g['kid']); BURST[0] = None; SHEEP17.clear(); TURNIP18[0] = g['tn']
        FIELD[0] = 1.0; SPROUTS[:] = [(x, 1.0) for x in (0.30, 0.56, 0.64)]; DIRT[:] = []; MEE[0] = None; DOLL_ON[0] = True; EATEN17[0] = None if 'EATEN17' in globals() else None
        kw = {x: v for x, v in g.items() if x not in ('kid', 'tn', 'head')}
        im = compose22(**kw).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep22_sheet.png')); print('ok')
