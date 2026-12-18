"""14話目「よる」の絵（夜の岩かげ＝ふたりの家）。13話目の ep13_render.py（つぼみ、土の人形、しゃがむ足）をそのまま使う。
使い方: python ep14_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  まろさん「子供つけるのギリギリのえろでいきたい」→ 見せない。ふたりが岩かげの奥へ入ったあとは、外の岩だけ（音、ゆれ、湯気、花びら、黒い幕）
  夜の色・月・湯気・花びら・黒い幕・朝の色はコード（新しい絵なし）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep13_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
ROCK_ON[0] = True
put_home = put_rock               # 12話目と同じ、岩かげの中（compose13 の「うしろの岩」を、ふつうの岩にもどす）

# ---- 夜と朝 ----
NIGHT = [1.0]                     # 1＝夜、0＝昼。0〜1 のあいだで朝になっていく
MORNING = [0.0]                   # 朝の色（あたたかく）
_wbg = world_bg_waste
def world_bg_waste(*a, **k):
    im0 = _wbg(*a, **k)
    if NIGHT[0] <= 0.01: return im0
    arr = isinstance(im0, np.ndarray)
    im = Image.fromarray(np.clip(im0, 0, 255).astype(np.uint8)).convert('RGBA') if arr else im0
    if True:                       # 月（空の右上）
        L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); x, y, r = im.width * 0.76, im.height * 0.10, im.width * 0.05
        d.ellipse((x - r * 2.6, y - r * 2.6, x + r * 2.6, y + r * 2.6), fill=(255, 250, 220, int(70 * NIGHT[0])))
        L = L.filter(ImageFilter.GaussianBlur(r * 0.9)); d = ImageDraw.Draw(L)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 248, 215, int(255 * NIGHT[0])))
        d.ellipse((x - r * 0.35, y - r * 0.45, x - r * 0.05, y - r * 0.15), fill=(232, 222, 190, int(255 * NIGHT[0])))
        im = im.convert('RGBA'); im.alpha_composite(L)
    if arr: return np.array(im.convert('RGB')).astype(im0.dtype)
    return im
def grade(im):
    """夜：暗く、青く。朝：あたたかく、明るく"""
    a = np.array(im.convert('RGB')).astype(np.float32)
    n = NIGHT[0]
    if n > 0:
        night = a * np.array([0.38, 0.45, 0.70]) + np.array([4, 8, 26])
        a = a * (1 - n) + night * n
    m = MORNING[0]
    if m > 0:
        a = a * (1 - 0.25 * m) + (a * np.array([1.02, 1.0, 0.96]) + 14) * 0.25 * m
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---- 蛇：岩のせり出しの上から、にゅるっとぶらさがる ----
def scr2pre(xy, zoom, wide=0.5):
    """画面の割合（カメラで寄ったあと）→ 蛇の座標（寄る前、引きの画で小さくなる前）"""
    z, cx, cy = zoom; w, h = 1 / z, 1 / z
    x0 = min(max(cx - w / 2, 0), 1 - w); y0 = min(max(cy - h / 2, 0), 1 - h)
    return [(WIDE_C[0] + (x / z + x0 - WIDE_C[0]) / wide, WIDE_C[1] + (y / z + y0 - WIDE_C[1]) / wide) for x, y in xy]
# 岩かげの天井からぶらさがって、アダモの左に（2026-12-17 まろさん「ヘビのでかたがわからない」：前は頭がアダモの肩にのって、アダモの頭に見えていた）
SNAKE_ROCK_SCR = [(0.10, 0.555), (0.105, 0.595), (0.135, 0.61), (0.16, 0.575), (0.165, 0.50), (0.16, 0.40), (0.15, 0.28), (0.14, 0.14), (0.13, 0.0), (0.12, -0.14)]
def snake_rock(e=1.0, t=0.0, lean=0.0, zoom=None):
    """e：0＝上の画面の外、1＝ぶらさがった。lean：アダモのほうへ頭を寄せる（0〜1）"""
    d = (1 - e) * 0.62; n = len(SNAKE_ROCK_SCR)
    xy = [(x + 0.006 * math.sin(t * 2.2 + k * 0.7) * (1 - k / n) + lean * 0.05 * (1 - k / n) ** 2, y - d) for k, (x, y) in enumerate(SNAKE_ROCK_SCR)]
    pre = scr2pre(xy, zoom or ZR14)
    return dict(head=pre[0], pts=P(*pre))
SNAKE_TOP = dict(head=(0.74, 0.25), pts=P((0.74, 0.25), (0.75, 0.29), (0.78, 0.32), (0.82, 0.33), (0.86, 0.335)))   # 外の画で、岩のてっぺん（wide=0.5 なので、画面では半分の大きさ・位置）   # 外から見た岩の上（7）

# ---- ごにょごにょ（耳もとのささやき）：小さな文字をふわっと ----
WHISPER = [None]                  # (x, y) 画面の割合（ズームのあと）
def put_whisper(im, t=0.0):
    if not WHISPER[0]: return
    x, y = WHISPER[0]; f = ImageFont.truetype(FONT, int(FW * 0.06))
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for i, ch in enumerate('ごにょごにょ'):
        d.text((FW * x + FW * 0.055 * i, FH * y + FH * 0.008 * math.sin(t * 9 + i)), ch, font=f, fill=(255, 250, 235, 230), stroke_width=4, stroke_fill=(90, 70, 60, 230), anchor='mm')
    im.alpha_composite(L)

# ---- 岩の外：湯気と花びら（くぼみの口から）、黒い幕 ----
MOUTH14 = (0.55, 0.78)            # 外から見た、くぼみの口（画面の割合、ZOUT14 のとき）
STEAM = [0.0]; PETALS = [0.0]; CURTAIN = [0.0]
def put_steam(im, t=0.0):
    if STEAM[0] <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); x0, y0 = FW * MOUTH14[0], FH * MOUTH14[1]
    for i in range(5):
        u = ((t * 0.5 + i / 5) % 1.0); r = FW * (0.04 + 0.08 * u)
        x = x0 + FW * 0.05 * math.sin(i * 2.1 + t) + FW * 0.06 * (i - 2) * 0.4; y = y0 - FH * 0.20 * u
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(170 * STEAM[0] * (1 - u))))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.015)))
def put_petals(im, t=0.0):
    if PETALS[0] <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); x0, y0 = FW * MOUTH14[0], FH * MOUTH14[1]
    rng = np.random.default_rng(5)
    for i in range(14):
        ph = rng.random(); u = ((t * 0.35 + ph) % 1.0); dx = (rng.random() - 0.5) * 0.7
        x = x0 + FW * dx * u + FW * 0.02 * math.sin(t * 3 + i); y = y0 - FH * 0.25 * u + FH * 0.10 * u * u
        r = FW * 0.02; a = math.radians((t * 200 + i * 40) % 360)
        pts = [(x + r * math.cos(a + k * 2.6) * (1.6 if k % 2 == 0 else 0.8), y + r * math.sin(a + k * 2.6) * (1.6 if k % 2 == 0 else 0.8)) for k in range(5)]
        d.polygon(pts, fill=(255, 238, 225, int(230 * PETALS[0] * min(1, (1 - u) * 3))), outline=(170, 110, 80, int(200 * PETALS[0] * min(1, (1 - u) * 3))))
    im.alpha_composite(L)
def put_curtain(im):
    if CURTAIN[0] <= 0: return
    h = int(FH * CURTAIN[0]); d = ImageDraw.Draw(im); d.rectangle((0, 0, FW, h), fill=(8, 6, 10, 255))

INSIDE = [0.0]                    # 0〜1：ふたりがくぼみの奥へ入っていく（小さく、暗くなって消える）

_C13 = compose13
def compose14(snake_kw=None, **kw):
    """夜の岩かげ。蛇、ささやき、湯気、花びら、黒い幕。夜の色はフキダシ以外にかける"""
    global props9
    p9 = props9; t = kw.get('t', 0.0)
    def _p(s=None, tt=0.0, leaf=None):
        return p9(snake_kw, tt, None)
    props9 = _p
    try:
        k0 = {x: v for x, v in kw.items() if x not in ('atext', 'etext', 'stext')}
        base = _C13(**k0).convert('RGBA')
        has_text = any(kw.get(x) for x in ('atext', 'etext', 'stext'))
        full = _C13(**kw).convert('RGBA') if has_text else base
    finally:
        props9 = p9
    if has_text:                                                   # フキダシは夜の色をかけない（11話目と同じやり方）
        a, b = np.array(base.convert('RGB')).astype(np.int16), np.array(full.convert('RGB')).astype(np.int16)
        m = (np.abs(a - b).sum(2) > 24).astype(np.uint8) * 255
        m = Image.fromarray(m).filter(ImageFilter.MaxFilter(5))
    put_steam(base, t)
    out = grade(base).convert('RGBA'); put_petals(out, t)       # 花びらは夜の色をかけずに、目立たせる
    put_curtain(out)                                              # 黒い幕（フキダシはその上に）
    if has_text: out.paste(full, (0, 0), m)
    put_whisper(out, t)
    return out

# ---- 「ここから先は、見せられない」：中をのぞこうと寄ったところへ、蛇の顔だけ画面いっぱいに横から飛び出てくる ----
# （2026-12-18 まろさん「もっとアップでなかをのぞこうとしたとき ヘビの顔だけ画面いっぱいによこから飛び出てくる」）
ZPEEK14 = (3.2, 0.55, 0.76)             # くぼみの口へ寄る（外の画で、中をのぞく）
BIG = [0.0]                             # 0＝右の画面の外、1＝まんなか
BIG_K = 3.7                             # 頭の絵の倍率（1080 の画面で、頭が横いっぱいくらい）
def put_bigsnake(im, e, t=0.0, expr='warudakumi', tongue=0.0):
    """画面のあとから貼る（カメラの外）。返り値は口（ピクセル）と頭のてっぺん（フキダシ用）"""
    if e <= 0.001: return None
    k = BIG_K * FW / 1080
    path = [(0, 0), (60, 90), (200, 150), (420, 170), (700, 175), (1000, 175)]   # 首から右下へ体（画面の外へ）
    img, an = snake(PARTS, path, expr=expr, tongue=tongue, head_rot=-4 + 3 * math.sin(t * 3))
    img = img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)
    nx, ny = an['neck'][0] * k, an['neck'][1] * k
    X = FW * (0.40 + 1.3 * (1 - e)); Y = FH * 0.80 + FH * 0.006 * math.sin(t * 2.3)
    ox, oy = X - nx, Y - ny
    L = Image.new('RGBA', im.size); L.alpha_composite(img, (int(ox), int(oy)))
    if NIGHT[0] > 0:                     # 夜の色を少しだけ（まわりになじむように、でも目立つように）
        n0 = NIGHT[0]; NIGHT[0] = n0 * 0.45; g = grade(L).convert('RGBA'); NIGHT[0] = n0
        g.putalpha(L.getchannel('A')); L = g
    im.alpha_composite(L)
    mx, my = an['mouth'][0] * k + ox, an['mouth'][1] * k + oy
    return (mx, my), an['top'] * k + oy

# ---- 14話目の静止画 ----
ZR14 = (2.1, 0.52, 0.76)                # 岩かげの中のふたり
ZH14 = (2.8, 0.50, 0.74)                # 耳もと
ZOUT14 = (1.0, 0.50, 0.50)              # 外から岩と月（ふたりは奥へ入った）。wide=OUT_WIDE、岩は OUT_CX へ
ZTOP14 = (1.8, 0.58, 0.62)              # 外の画で、岩の上の蛇に寄る
OUT_WIDE = 0.5; OUT_CX = 0.50; OUT_H = 0.70   # 外の画は岩を小さく（全体が入るように）
DOLLHEAD = dict(doll=0, made=1.0, head=1.0)
G14 = dict(t=1.0, glow=0.0, mood='heijou')
BEATS14 = [
  ('1 よる', dict(D=DOLLHEAD), dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G14)),
  ('2 ごにょごにょ', dict(D=DOLLHEAD, WH=(0.24, 0.555)), dict(zoom=ZR14, snake_kw=dict(**snake_rock(), expr='warudakumi'), eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu', rot=-6), **G14)),
  ('3 え？', dict(D=DOLLHEAD), dict(zoom=ZR14, snake_kw=dict(**snake_rock(), expr='warudakumi'), eve_kw=E('futsu', **SIT_E), adamo_kw=A('odoroki'), atext='……え？', **G14)),
  ('4 え？', dict(D=DOLLHEAD, WH=(0.42, 0.40)), dict(zoom=ZH14, eve_kw=E('odoroki', blush=1.0, **SIT_E), adamo_kw=A('futsu', dx=0.03, rot=10), etext='……え？', **G14)),
  ('5 ちょっとだけ', dict(D=DOLLHEAD), dict(zoom=ZH14, eve_kw=E('akire', blush=1.0, tilt=-14, **SIT_E), adamo_kw=A('konwaku'), etext='……ちょっとだけ、なら', **G14)),
  ('6 岩の外', dict(D=DOLLHEAD, IN=1.0, ST=1.0, PE=1.0), dict(zoom=ZOUT14, **G14)),
  ('7 見せられない', dict(D=DOLLHEAD, IN=1.0, ST=1.0, PE=1.0), dict(zoom=ZPEEK14, big='……ここから先は、見せられない', **G14)),   # のぞこうと寄ったら、蛇の顔が横から画面いっぱいに
  ('8 あさ', dict(D=DOLLHEAD, NI=0.0, MO=1.0), dict(zoom=ZR14, eve_kw=E('uttori', blush=0.6, buds=(1.6, 1.4), **SIT_E), adamo_kw=A('konwaku', rot=-12, dy=0.01), atext='……つかれた', **G14)),
]
def set14(D=None, WH=None, IN=0.0, ST=0.0, PE=0.0, CU=0.0, NI=1.0, MO=0.0):
    set13(**(D or {})); WHISPER[0] = WH; INSIDE[0] = IN; STEAM[0] = ST; PETALS[0] = PE; CURTAIN[0] = CU; NIGHT[0] = NI; MORNING[0] = MO

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g, kw) in enumerate(BEATS14):
        if sel is not None and k not in sel: continue
        set14(**g)
        if INSIDE[0] >= 1: kw = dict(kw, eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0), wide=OUT_WIDE)   # ふたりは奥（画面の外へ出しておく）
        ROCK_CX, ROCK_H = (OUT_CX, OUT_H) if INSIDE[0] >= 1 else (0.555, 1.05)
        big = kw.pop('big', None)
        im = compose14(**kw).convert('RGBA')
        if big:
            r = put_bigsnake(im, 1.0, 1.0); balloon(im, big, (min(r[0][0], FW * 0.75), r[0][1]), max(r[1], FH * 0.22), size=0.06)
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    set14()
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep14_sheet.png')); print('ok')
