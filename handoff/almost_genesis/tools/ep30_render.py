"""30話目「じゅうにん」の絵（東の荒れ地、夕方）。26話目の ep26_render.py（荒れ地・石の囲い・カインコ・羊・札）を使う。
使い方: python ep30_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  案2（2026-12-26）：ヘビ「りっぱな、まちだねえ。……でも、だれもいない」→ 黒がじわっ →「つくれば、いいじゃない。ゴッドンみたいに」
  → 泥人形をこねる（黒がのぼる）→ ヘビが息をふきかける、目がぱちっ → 立ち上がる、ログは _ だけ →「……ぼくの、まち」
  案1「かべ」の put_wall（囲いを上へ重ねる）は、次のカインコの回（まちをかくす）で使う
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep26_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
_s5 = open(os.path.join(HERE, 'ep05_render.py'), encoding='utf-8').read()
_s5 = _s5[_s5.index("SNAKE_K = "):_s5.index("def glitch(")]
exec(_s5)                                                                # ヘビ（put_snake）
SNAKE_K = 0.50

WALL = [0.0]                                                            # かべの高さ：0 = 26話の囲い、1 = 1段ふえる（小数はつんでいる途中）
WALL_STEP = 0.045                                                       # 1段の高さ（画面の割合）
def put_wall(im, which):
    """囲いの上に、同じ石を上へずらして重ねる（下の段ほど先）。高くするときは入り口もふさぐ（石を左右にずらして、れんがのように）"""
    if WALL[0] <= 0 or STONES[0] <= 0: put_ring(im, which); return
    L = ring_layer(which); w, h = L.size
    full = int(WALL[0]); part = WALL[0] - full
    for k in range(0, full + 2):
        u = 1.0 if k <= full else part
        if u <= 0: break
        s = 1.0 - 0.035 * k                                             # 上の段ほど、ほんの少し小さく
        a = np.array(L); a[..., 3] = (a[..., 3] * u).astype(np.uint8)
        Lk = Image.fromarray(a).resize((int(w * s), int(h * s)), Image.LANCZOS)
        y = int(FH * (RING26['feet'] - WALL_STEP * k) - Lk.height - FH * 0.03 * (1 - u))
        offs = (0,) if (k == 0 and which == 'back') else ((0, FW * 0.07, -FW * 0.07) if which == 'front' else (0, FW * 0.05 * (1 if k % 2 else -1)))
        for dx in offs: im.alpha_composite(Lk, (int(FW * RING26['x'] - Lk.width / 2 + dx), y))

SNAKE30 = [None]                                                        # dict(pts=[(x, y)...], expr, head_rot, tongue)：ヘビ（pts は画面の割合、最初が頭）
SNAKE_LAST = [None]
def put_snake30(im):
    s = SNAKE30[0]
    if not s: SNAKE_LAST[0] = None; return
    pts = [(x * FW, y * FH) for x, y in s['pts']]
    SNAKE_LAST[0] = put_snake(im, head=s['pts'][0], pts=pts, expr=s.get('expr', 'futsu'), head_rot=s.get('head_rot', 0.0), tongue=s.get('tongue', 0.0))

# ---- 泥人形（16話目の兄弟のおもちゃ、首つきの絵）。made：こねている途中（下から形になる）、rot：-90 で寝ている、eyes：目の光（ヘビと同じ赤）
MUD = Image.open(os.path.join(PARTS, 'prop_mud_doll.png')).convert('RGBA')
MUD_EYES = ((352, 228), (577, 245))
DOLL30 = [None]                                                         # dict(x, feet, h, made, rot, eyes, sy)
def put_doll30(im):
    d = DOLL30[0]
    if not d: return
    h = FH * d.get('h', 0.075); k = h / MUD.height; src = MUD.copy()
    e = d.get('eyes', 0.0)
    if e > 0:                                                           # 目の穴に赤い光
        L = Image.new('RGBA', src.size); dr = ImageDraw.Draw(L)
        for ex, ey in MUD_EYES:
            for r, a in ((60, 70), (34, 150), (16, 255)): dr.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 70, 40, int(a * e)))
        src.alpha_composite(L.filter(ImageFilter.GaussianBlur(6)))
    m = d.get('made', 1.0)
    if m < 1:                                                           # こねている途中：下から形になる、上はまだ土のかたまり
        a = np.array(src); cut = int(src.height * (1 - m)); a[:cut, :, 3] = 0; src = Image.fromarray(a)
    img = src.resize((max(2, int(src.width * k)), max(2, int(src.height * k * d.get('sy', 1.0)))), Image.LANCZOS)
    rot = d.get('rot', 0.0); ya = 0
    if rot: h0 = img.height; img = img.rotate(rot, resample=Image.BICUBIC, expand=True); ya = (img.height - h0) / 2 if abs(rot) < 45 else 0
    X, Y = FW * d['x'], FH * d['feet']
    im.alpha_composite(img, (int(X - img.width / 2), int(Y - img.height + ya)))

def log_empty(im, a=1.0, cursor=True):
    """左下のログの枠。何も書かれない（カーソル _ がちかちかするだけ）"""
    if a <= 0: return im
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.66); h = lh * 3 + int(lh * 0.5)
    L = Image.new('RGBA', im.size); dr = ImageDraw.Draw(L)
    dr.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, int(120 * a)))
    if cursor: dr.text((x0 + lh * 0.3, y1 - int(lh * 0.35)), '[SYSTEM] _', font=f, fill=(255, 214, 90, int(255 * a)), anchor='ls')
    return Image.alpha_composite(im.convert('RGBA'), L)

BREATH = [None]                                                         # (x0, y0, x1, y1, u)：ヘビの息（ふうっ）
def put_breath(im):
    if not BREATH[0]: return
    x0, y0, x1, y1, u = BREATH[0]; L = Image.new('RGBA', im.size); dr = ImageDraw.Draw(L)
    for i in range(14):
        v = (u * 1.4 - i * 0.05)
        if not (0 < v < 1): continue
        x = FW * (x0 + (x1 - x0) * v); y = FH * (y0 + (y1 - y0) * v + 0.01 * math.sin(i * 1.7 + v * 6)); r = FW * (0.008 + 0.012 * v)
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(220, 255, 245, int(230 * (1 - v * 0.7))))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.004)))

def compose30(kids, sheep=None, mee=None, ktext=None, stext=None, evening=0.7, night=0.0, dark=0.0, tag=1.0, t=1.0, snake_front=False, log=0.0, cursor=True):
    """26話目の compose26 と同じ順に描く。ヘビは手前の石のうしろ（snake_front で石の上）、人形はカインコの手前"""
    setup23(kids, sheep, mee)
    FIELD[0] = 0.0; SPROUTS[:] = []; DOLL_ON[0] = False
    set14(D=dict(doll=None), NI=0.0, MO=0.0); ROCK_ON[0] = False
    KID_IMG['K'] = kain_img(dark)
    bg = _bg26().copy()
    if evening > 0: bg = sunset(bg, evening)
    sk = {k: v for k, v in SHEEP17.items() if k not in ('back', 'front', 'far', 'out')}
    put_wall(bg, 'back')
    if SHEEP17: put_sheep(bg, **sk)
    if 'K' in KIDS: put_kid(bg, 'K', **KIDS['K'])
    if not snake_front: put_snake30(bg)
    put_held(bg); put_wall(bg, 'front')
    put_doll30(bg)                                                     # 人形は囲いの手前（よく見えるように）
    if snake_front: put_snake30(bg)
    put_breath(bg); put_mee(bg)
    KID_IMG['K'] = _K0
    im = bg
    if night > 0:
        n0 = NIGHT[0]; NIGHT[0] = NIGHT22 * night; im = graded(im); NIGHT[0] = n0
    im = im.convert('RGBA'); name_tag(im, tag)
    if ktext:
        (m, top) = KID_LAST['K']; KID_LAST['K'] = (m, top - FH * 0.06); kid_balloon(im, 'K', ktext)
    if stext and SNAKE_LAST[0]:
        (mx, my), top = SNAKE_LAST[0]; balloon(im, stext, (min(max(mx, FW * 0.30), FW * 0.70), my), max(top, FH * 0.30), size=min(0.06, 0.80 / len(stext)))
    im = log_empty(im, log, cursor)
    return im

# ---- 30話目の静止画 ----
K30 = dict(x=0.40, feet=0.90)
SH30 = dict(x=0.66, feet=0.87, flip=True, k=0.85)                         # 羊は囲いの中（奥）
def SN(hx, hy, body): return [(hx, hy)] + body
PEEK = dict(pts=SN(0.80, 0.83, [(0.805, 0.86), (0.82, 0.89), (0.84, 0.92), (0.86, 0.95)]), expr='futsu', tongue=0.6)        # 石のすきまから
EAR = dict(pts=SN(0.56, 0.66, [(0.57, 0.70), (0.60, 0.74), (0.64, 0.77), (0.70, 0.80), (0.76, 0.82), (0.84, 0.84)]), expr='warudakumi', head_rot=-10, tongue=0.4)   # 耳もとへ
BLOW = dict(pts=SN(0.74, 0.84, [(0.76, 0.87), (0.80, 0.885), (0.85, 0.89), (0.90, 0.90), (0.96, 0.91)]), expr='warudakumi', head_rot=-20)   # 人形に息
D_LIE = dict(x=0.60, feet=0.985, h=0.11, rot=-90)                       # 地面に寝かせた人形
D_UP = dict(x=0.80, feet=0.975, h=0.11)
BEATS30 = [
  ('1 ふたりだけ', dict(kids=dict(K=K30), sheep=SH30, evening=0.6)),
  ('2 だれもいない', dict(kids=dict(K=K30), sheep=SH30, evening=0.65, snake=PEEK, stext='りっぱな、まちだねえ。……でも、だれもいない')),
  ('3 じわっ', dict(kids=dict(K=dict(K30, rot=6)), sheep=SH30, evening=0.7, dark=0.35, snake=dict(PEEK, expr='warudakumi'))),
  ('4 ゴッドンみたいに', dict(kids=dict(K=dict(K30, rot=6)), sheep=SH30, evening=0.75, dark=0.4, snake=EAR, snake_front=True, stext='つくれば、いいじゃない。ゴッドンみたいに')),
  ('5 こねる', dict(kids=dict(K=dict(K30, x=0.36, rot=16)), sheep=SH30, evening=0.8, dark=0.7, doll=dict(D_LIE, made=0.6))),
  ('6 ぱちっ', dict(kids=dict(K=dict(K30, x=0.36)), sheep=SH30, evening=0.85, dark=0.75, doll=dict(D_LIE, eyes=1.0), snake=BLOW, snake_front=True, breath=(0.71, 0.86, 0.62, 0.955, 0.8))),
  ('7 たちあがる', dict(kids=dict(K=dict(K30, x=0.36)), sheep=SH30, evening=0.9, dark=0.75, doll=dict(D_UP, eyes=1.0), log=1.0)),
  ('8 ぼくの、まち', dict(kids=dict(K=dict(K30, x=0.36, rot=-4)), sheep=dict(SH30, x=0.70), evening=0.95, dark=0.75, doll=dict(D_UP, eyes=0.7), log=1.0, ktext='……ぼくの、まち')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS30):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = g.pop('held', None); WALL[0] = g.pop('wall', 0.0); SNAKE30[0] = g.pop('snake', None)
        DOLL30[0] = g.pop('doll', None); BREATH[0] = g.pop('breath', None)
        im = compose30(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep30_sheet.png')); print('ok')
