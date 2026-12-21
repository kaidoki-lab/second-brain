"""20話目「にせの光」の絵（夕方の岩かげの前）。19話目の ep19_render.py を使う。
使い方: python ep20_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  イヴルがひとりで空を見る → 緑っぽい光（ヘビのにせもの）→ 「らくえんに、もどしてやるのである」→ アダモ「そんな色だったっけ？」
  → 「……さあね」→ 光がぷつっと消える。ふたりのうしろの川を、ヘビがわざとらしくながれていく（ふたりは気がつかない）
  場所は岩かげから少し歩いた川のほとり（遠くに岩かげ）。v3（2026-12-21）
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep19_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

# ---- 夕方：あたたかく、少し暗く（夜の grade に足す）
EVENING = [0.0]
_grade14 = grade
def grade(im):
    im = _grade14(im); e = EVENING[0]
    if e <= 0: return im
    a = np.array(im.convert('RGB')).astype(np.float32)
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    ev = a * (np.array([0.96, 0.82, 0.80]) - 0.15 * yy) + np.array([14, 2, 22])        # 少し暗く、うすむらさき
    return Image.fromarray(np.clip(a * (1 - e) + ev * e, 0, 255).astype(np.uint8))

# ---- にせの光：ヘビの色（緑っぽい）。ゴッドンの光とまちがえそうで、少しちがう
MOODS['nise'] = dict(MOODS['heijou'], col=(170, 235, 140))

# ---- ヘビが川をながれていく（8）：ふたりは気がつかない。わざとらしくていい（2026-12-21 まろさん）
FLOAT20 = [None]                        # ヘビの頭のx（画面の割合）。None＝いない
def put_float(im, t=0.0):
    hx = FLOAT20[0]
    if hx is None: return
    y = RIVER20['y'] + 0.01
    xy = [(hx - 0.075 * k, y + 0.010 * math.sin(t * 2.5 + k * 1.1)) for k in range(8)]       # 頭が右、体は左へ。ぷかぷか
    L = Image.new('RGBA', (FW * 3, FH))
    put_snake(L, head=xy[0], pts=[((x + 1) * FW, yy * FH) for x, yy in xy], expr='futsu', head_rot=-6 + 4 * math.sin(t * 2))
    im.alpha_composite(graded(L.crop((FW, 0, FW * 2, FH))))

# ---- にせの光：空から緑っぽい光。文字も緑（夕方の色をかけたあとに描く）
def put_nise(im, g, t=0.0):
    if g <= 0: return
    a = np.array(im).astype(np.float32); yy = np.linspace(1, 0, a.shape[0])[:, None, None] ** 1.5
    k = 0.30 * g * yy; a[..., :3] = a[..., :3] * (1 - k) + np.array([150, 235, 130]) * k     # 上から緑がかる
    im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for k in range(6):
        r = FW * (0.25 + 0.18 * k)
        d.ellipse((FW * 0.5 - r, -r * 0.9, FW * 0.5 + r, r * 0.9), fill=(170, 245, 150, int(40 * g)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.05)))

# ---- 川のほとり（2026-12-21 まろさん「いわかげという同じ場所とわかるところに川を流す」→ OK）
# 楽園から流れ出る川（創世記2章10節）が荒れ地を細く通っている。岩かげから少し歩いたところ。遠くに岩かげが小さく見える
RIVER = Image.open(os.path.join(PARTS, 'prop_river_wide.png')).convert('RGBA')   # R-02 はばの広い川（2026-12-21 まろさん「まだまだまだほっそい」）
Z20 = (2.0, 0.50, 0.80)             # 足もとを少し上に（川を太く見せるため、2026-12-21 まろさん「かわほっそいな」）
RIVER20 = dict(y=0.745, w=2.7, x=0.50, sy=1.0)   # sy：たてにのばして、川を太く          # 川の真ん中の高さ、はば（画面の割合）、真ん中のx
FARROCK20 = dict(x=0.16, feet=0.452, h=0.055)      # 遠くの岩かげ（地平線の近く）
def graded(L):
    """板（RGBA）に夕方の色をかける。すきとおりは残す"""
    a = L.split()[3]; g = grade(L.convert('RGB')).convert('RGBA'); g.putalpha(a); return g
def put_place(im):
    r = FARROCK20; h = FH * r['h']; w = ROCK.width * h / ROCK.height
    rk = ROCK.resize((int(w), int(h)), Image.LANCZOS)
    a = np.array(rk).astype(np.float32); a[..., :3] = a[..., :3] * 0.75 + np.array([205, 170, 150]) * 0.25   # 遠いので少しかすむ
    rk = graded(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(rk, (int(FW * r['x'] - w / 2), int(FH * r['feet'] - h)))
    v = RIVER20; w = FW * v['w']; h = RIVER.height * w / RIVER.width * v.get('sy', 1.0)
    rv = graded(RIVER.resize((int(w), int(h)), Image.LANCZOS))
    pad = Image.new('RGBA', (FW * 3, FH * 2)); pad.alpha_composite(rv, (int(FW + FW * v['x'] - w / 2), int(FH * v['y'] - h / 2)))
    im.alpha_composite(pad.crop((FW, 0, FW * 2, FH)))
    put_float(im, T20[0])

T20 = [0.0]
def compose20(evening=0.7, tail=None, **kw):
    EVENING[0] = evening; FLOAT20[0] = tail; T20[0] = kw.get('t', 0.0)
    gt = kw.pop('gtext', None); gs = kw.pop('gsize', 0.075)
    ROCK_ON[0] = False                                                   # 岩かげは遠くに小さく（put_place）
    k0 = {x: v for x, v in kw.items() if x not in ('atext', 'etext')}
    g0 = dict(k0, glow=0.0)
    im = compose19(**g0)                                                 # ゴッドンの光は使わない（ゴッドンは出ない）
    # 川はふたりのうしろ（ふたりは手前の岸に立つ）：ふたりのいない画に川と岩をおいて、ふたりを上に重ねる
    no = compose19(**dict(g0, eve_kw=dict(g0['eve_kw'], dx=3.0), adamo_kw=dict(g0['adamo_kw'], dx=3.0)))
    who = Image.fromarray((np.abs(np.array(im.convert('RGB')).astype(np.int16) - np.array(no.convert('RGB')).astype(np.int16)).sum(2) > 18).astype(np.uint8) * 255)
    who = who.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    put_place(no); no.paste(im, (0, 0), who); im = no
    if any(kw.get(x) for x in ('atext', 'etext')):                       # フキダシは、いちばん上に
        full = compose19(**dict(kw, glow=0.0))
        b = np.array(full.convert('RGB')).astype(np.int16); a0 = np.array(compose19(**g0).convert('RGB')).astype(np.int16)
        m = Image.fromarray(((np.abs(a0 - b).sum(2) > 24)).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))
        im.paste(full, (0, 0), m)
    if kw.get('mood') == 'nise': put_nise(im, kw.get('glow', 0.0), kw.get('t', 0.0))
    if gt: god_text(im, gt, kw.get('mood', 'heijou'), size=gs, t=kw.get('t', 0.0))
    return im

# ---- 20話目の静止画 ----
def G20(glow=0.0, mood='heijou', **k): return dict(zoom=Z20, t=1.0, glow=glow, mood=mood, **k)
AOUT = dict(dx=3.0)                                                    # アダモはまだいない
AIN = dict(dx=-0.02)                                                   # 横から来た
PRAY = dict(armR=(-60, 95, 0), armL=(-60, 95, 0))                      # 両手をあわせる
STEP = dict(dx=0.05)
BEATS20 = [
  ('1 らくえん', dict(etext='……らくえん、いまごろどうなってるのかな', eve_kw=E('futsu', tilt=-6), adamo_kw=A('futsu', **AOUT)), None),
  ('2 光（緑）', dict(glow=0.7, mood='nise', eve_kw=E('odoroki'), adamo_kw=A('futsu', **AOUT)), None),
  ('3 もどしてやる', dict(glow=1.0, mood='nise', eve_kw=E('odoroki'), adamo_kw=A('futsu', **AOUT), gtext=[('イヴルよ……らくえんに、', 0.09), ('もどしてやるのである', 0.15)], gsize=0.06), None),
  ('4 ほんとう！？', dict(glow=1.0, mood='nise', etext='ほんとう！？', eve_kw=E('warai', **PRAY), adamo_kw=A('futsu', **AOUT)), None),
  ('5 ついてくる', dict(glow=1.0, mood='nise', eve_kw=E('uttori', **STEP), adamo_kw=A('futsu', **AOUT), gtext=[('ついてくるのである', 0.12)]), None),
  ('6 これ、ゴッドン？', dict(glow=0.9, mood='nise', atext='……これ、ゴッドン？', eve_kw=E('futsu', **STEP), adamo_kw=A('konwaku', **AIN)), None),
  ('7 さあね', dict(glow=0.6, mood='nise', eve_kw=E('odoroki', **STEP), adamo_kw=A('konwaku', **AIN), gtext=[('……さあね', 0.12)]), None),
  ('8 いまの、だれ？', dict(etext='……いまの、だれ？', eve_kw=E('akire', tilt=-6, **STEP), adamo_kw=A('konwaku', **AIN)), 0.94),   # うしろの川をヘビがながれていく。ふたりは空を見ていて気がつかない
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw, tail) in enumerate(BEATS20):
        if sel is not None and k not in sel: continue
        set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=1.5); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
        KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); BEAM19[0] = None; SPARK19[0] = None
        im = compose20(tail=tail, **G20(**kw)).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep20_sheet.png')); print('ok')
