"""31話目「かくす」の絵（東の荒れ地、夕方〜夜）。30話目の ep30_render.py（荒れ地・囲い・高いかべ put_wall・ヘビ・泥人形・空のログ）を使う。
使い方: python ep31_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  泥人形3体が石をはこぶ → 地平線から光の帯（ゴッドン）→ ヘビ「あれ、ゴッドンの光だよ。……見つかっちゃうよ？」→ 石を高く
  → 枝と泥の屋根（P-03、parts/prop_roof.png）→ 夜、光がまちの上を通りすぎる → ゴッドン「……なにも、ないのである」、ログは _ だけ
  → 屋根の下に赤い目が3組、ヘビ「ね。見えないでしょ」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep30_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
ROOF = Image.open(os.path.join(PARTS, 'prop_roof.png')).convert('RGBA')

DOLLS31 = []                                                            # 泥人形（put_doll30 の dict のならび）
DOLL_IN = [False]                                                       # True：人形はかべの中（手前の石のうしろ）
def put_dolls(im):
    for d in DOLLS31: DOLL30[0] = d; put_doll30(im)
    DOLL30[0] = None

ROOF31 = [0.0]; ROOF_Y = [0.6]                                                          # 0：なし、0〜1：上からおりてくる、1：かべの上
def wall_top():
    """いちばん上の段の石の、上のはし（画面の割合）"""
    L = ring_layer('back'); k = int(math.ceil(WALL[0])); s = 1.0 - 0.035 * k
    return RING26['feet'] - WALL_STEP * k - L.height * s / FH
def put_roof(im):
    u = ROOF31[0]
    if u <= 0: return
    w = FW * RING26['w'] * (1.0 - 0.035 * math.ceil(WALL[0])) * 1.04; h = ROOF.height * w / ROOF.width
    r = ROOF.resize((int(w), int(h)), Image.LANCZOS)
    y = FH * (wall_top() + 0.165) - h - FH * 0.25 * (1 - u) ** 2                # 屋根のすそが、いちばん上の段の石にかぶる
    ROOF_Y[0] = (y + h * 0.97) / FH + 0.012                                     # すその高さ（赤い目の高さ）
    if u >= 1:                                                          # すその下の暗がり（のき下）
        D = Image.new('L', im.size, 0); dd = ImageDraw.Draw(D); cy = y + h * 0.97 + FH * 0.010
        dd.ellipse((FW * RING26['x'] - w * 0.42, cy - FH * 0.026, FW * RING26['x'] + w * 0.42, cy + FH * 0.026), fill=235)
        D = D.filter(ImageFilter.GaussianBlur(FW * 0.01)); K = Image.new('RGBA', im.size, (12, 8, 10, 255)); K.putalpha(D); im.alpha_composite(K)
    if u < 1: a = np.array(r); a[..., 3] = (a[..., 3] * min(1.0, u * 3)).astype(np.uint8); r = Image.fromarray(a)
    im.alpha_composite(r, (int(FW * RING26['x'] - w / 2), int(y)))

def put_beam(im, x, a=1.0):
    """ゴッドンの光の帯：空の上からななめに地面をなでる。x は地面の光のまん中（画面の割合）"""
    if a <= 0: return
    L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L)
    gy = FH * 0.93; top = (FW * (x + 0.25), -FH * 0.05)
    d.polygon([(top[0] - FW * 0.05, top[1]), (top[0] + FW * 0.05, top[1]), (FW * (x + 0.13), gy), (FW * (x - 0.13), gy)], fill=110)
    d.ellipse((FW * (x - 0.16), gy - FH * 0.035, FW * (x + 0.16), gy + FH * 0.035), fill=170)
    L = L.filter(ImageFilter.GaussianBlur(FW * 0.03)); al = (np.asarray(L).astype(float) * a).astype(np.uint8)
    W = Image.new('RGBA', im.size, (255, 252, 230, 255)); W.putalpha(Image.fromarray(al)); im.alpha_composite(W)

RED31 = [0.0]                                                           # 屋根の下の赤い目（3組）
RED_XY = ((0.36, 0.004), (0.50, 0.0), (0.64, 0.006))                 # x と、のき下からのずれ
def put_red(im, g):
    if g <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for i, (x, y) in enumerate(RED_XY):
        gi = min(1.0, max(0.0, g * 3 - i))                                  # ぽつ、ぽつ、ぽつ
        for s in (-1, 1):
            cx, cy = FW * (x + s * 0.020), FH * (ROOF_Y[0] + y); r = FW * 0.010
            d.ellipse((cx - r * 2.2, cy - r * 2.2, cx + r * 2.2, cy + r * 2.2), fill=(255, 60, 30, int(90 * gi)))
            d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=(255, 120, 60, int(255 * gi)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.2)))

def compose31(kids, sheep=None, ktext=None, stext=None, gtext=None, evening=0.7, night=0.0, dark=0.0, tag=1.0, t=1.0, snake_front=False, log=0.0, cursor=True,
              beam=None, red=0.0):
    setup23(kids, sheep, None)
    FIELD[0] = 0.0; SPROUTS[:] = []; DOLL_ON[0] = False
    set14(D=dict(doll=None), NI=0.0, MO=0.0); ROCK_ON[0] = False
    KID_IMG['K'] = kain_img(dark)
    bg = _bg26().copy()
    if evening > 0: bg = sunset(bg, evening)
    sk = {k: v for k, v in SHEEP17.items() if k not in ('back', 'front', 'far', 'out')}
    put_wall(bg, 'back')
    if SHEEP17: put_sheep(bg, **sk)
    if 'K' in KIDS: put_kid(bg, 'K', **KIDS['K'])
    if DOLL_IN[0]: put_dolls(bg)
    if not snake_front: put_snake30(bg)
    put_held(bg); put_wall(bg, 'front')
    if not DOLL_IN[0]: put_dolls(bg)
    put_roof(bg)
    if snake_front: put_snake30(bg)
    KID_IMG['K'] = _K0
    im = bg
    if night > 0:
        n0 = NIGHT[0]; NIGHT[0] = NIGHT22 * night; im = graded(im); NIGHT[0] = n0
    im = im.convert('RGBA')
    if beam: put_beam(im, *beam)
    put_red(im, red)
    if ROOF31[0] < 1: name_tag(im, tag)                                   # 屋根の下では札も見えない
    if ktext:
        (m, top) = KID_LAST['K']; KID_LAST['K'] = (m, top - FH * 0.06); kid_balloon(im, 'K', ktext)
    if stext and SNAKE_LAST[0]:
        (mx, my), top = SNAKE_LAST[0]; balloon(im, stext, (min(max(mx, FW * 0.30), FW * 0.70), my), max(top, FH * 0.30), size=min(0.06, 0.80 / len(stext)))
    if gtext: balloon(im, gtext, (FW * 0.62, FH * 0.30), FH * 0.30, size=0.055)     # 空からの声
    im = log_empty(im, log, cursor)
    return im

# ---- 31話目の静止画 ----
K31 = dict(x=0.42, feet=0.90)
SH31 = dict(x=0.62, feet=0.87, flip=True, k=0.85)
DL = lambda x, feet=0.975, **k: dict(dict(x=x, feet=feet, h=0.10), **k)
D3 = [DL(0.80, rot=4), DL(0.18, feet=0.985, h=0.095, rot=-4), DL(0.64, feet=0.99, h=0.105)]
D3_IN = [DL(0.30, feet=0.905, h=0.09), DL(0.56, feet=0.90, h=0.09), DL(0.70, feet=0.905, h=0.09)]
PEEK31 = dict(pts=SN(0.86, 0.64, [(0.865, 0.67), (0.88, 0.70), (0.90, 0.73), (0.93, 0.76)]), expr='warudakumi')   # 屋根の右はしから
BEATS31 = [
  ('1 はこぶ', dict(kids=dict(K=dict(K31, rot=8)), sheep=SH31, evening=0.55, dolls=D3, held=(0.47, 0.84))),
  ('2 ひかり', dict(kids=dict(K=dict(K31, rot=-6)), sheep=SH31, evening=0.65, dark=0.3, dolls=D3, beam=(0.92, 0.9))),
  ('3 見つかっちゃう', dict(kids=dict(K=dict(K31, rot=-6)), sheep=SH31, evening=0.7, dark=0.4, dolls=D3, beam=(0.98, 0.8), snake=PEEK, stext='……見つかっちゃうよ？')),
  ('4 たかく', dict(kids=dict(K=dict(K31, rot=10)), sheep=SH31, evening=0.85, dark=0.6, dolls=D3_IN, doll_in=True, wall=2.0, beam=(0.85, 0.8), held=(0.45, 0.72))),
  ('5 やね', dict(kids=dict(K=K31), sheep=SH31, evening=0.95, night=0.4, dark=0.7, dolls=D3_IN, doll_in=True, wall=4.5, roof=0.6)),
  ('6 とおりすぎる', dict(kids=dict(K=K31), sheep=SH31, evening=1.0, night=1.0, dark=0.7, dolls=D3_IN, doll_in=True, wall=4.5, roof=1.0, beam=(0.50, 1.0))),
  ('7 なにもない', dict(kids=dict(K=K31), sheep=SH31, evening=1.0, night=1.0, dark=0.7, dolls=D3_IN, doll_in=True, wall=4.5, roof=1.0, beam=(0.05, 0.5), gtext='……なにも、ないのである', log=1.0)),
  ('8 見えないでしょ', dict(kids=dict(K=K31), sheep=SH31, evening=1.0, night=1.0, dark=0.7, dolls=D3_IN, doll_in=True, wall=4.5, roof=1.0, red=1.0, snake=PEEK31, snake_front=True, stext='ね。見えないでしょ')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS31):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = g.pop('held', None); WALL[0] = g.pop('wall', 0.0); SNAKE30[0] = g.pop('snake', None)
        DOLLS31[:] = g.pop('dolls', []); DOLL_IN[0] = g.pop('doll_in', False); ROOF31[0] = g.pop('roof', 0.0)
        im = compose31(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep31_sheet.png')); print('ok')
