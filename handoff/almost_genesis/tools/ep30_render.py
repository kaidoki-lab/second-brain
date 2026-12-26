"""30話目「かべ」の絵（東の荒れ地、夕方〜夜）。26話目の ep26_render.py（荒れ地・石の囲い・カインコ・羊・札）を使う。
使い方: python ep30_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  カインコが石をつみたす → 石のすきまからヘビ「りっぱな、まちだねえ」→ 黒がじわっ →「でも、かべが、ひくいねえ」
  →「……だれか、入ってきちゃうよ？」→ 石をどんどん高く（黒がのぼる）→ 夜、羊は外「メェ」→ 中から「……これで、だいじょうぶ」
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

def compose30(kids, sheep=None, mee=None, ktext=None, stext=None, evening=0.7, night=0.0, dark=0.0, tag=1.0, t=1.0, snake_front=False, tag_y=None):
    """26話目の compose26 と同じ順に描く。囲いは put_wall（高くなる）。ヘビは手前の石のうしろ（snake_front で石の上）"""
    setup23(kids, sheep, mee)
    FIELD[0] = 0.0; SPROUTS[:] = []; DOLL_ON[0] = False
    set14(D=dict(doll=None), NI=0.0, MO=0.0); ROCK_ON[0] = False
    KID_IMG['K'] = kain_img(dark)
    bg = _bg26().copy()
    if evening > 0: bg = sunset(bg, evening)
    sk = {k: v for k, v in SHEEP17.items() if k not in ('back', 'front', 'far', 'out')}
    put_wall(bg, 'back')
    if SHEEP17 and not SHEEP17.get('front') and not SHEEP17.get('out'): put_sheep(bg, **sk)
    if 'K' in KIDS: put_kid(bg, 'K', **KIDS['K'])
    if not snake_front: put_snake30(bg)
    put_held(bg); put_wall(bg, 'front')
    if snake_front: put_snake30(bg)
    if SHEEP17 and SHEEP17.get('out'): put_sheep(bg, **sk)              # かべの外（手前）
    put_mee(bg)
    KID_IMG['K'] = _K0
    im = bg
    if night > 0:
        n0 = NIGHT[0]; NIGHT[0] = NIGHT22 * night; im = graded(im); NIGHT[0] = n0
    im = im.convert('RGBA'); name_tag(im, tag)
    if ktext:
        if WALL[0] >= 2:                                                # かべの中から声だけ：フキダシはかべの上から
            balloon(im, ktext, (FW * 0.50, FH * (RING26['feet'] - WALL_STEP * WALL[0] - 0.12)), FH * 0.50, size=0.055)
        else:
            (m, top) = KID_LAST['K']; KID_LAST['K'] = (m, top - FH * 0.06); kid_balloon(im, 'K', ktext)
    if stext and SNAKE_LAST[0]:
        (mx, my), top = SNAKE_LAST[0]; balloon(im, stext, (min(max(mx, FW * 0.30), FW * 0.70), my), max(top, FH * 0.30), size=min(0.06, 0.80 / len(stext)))
    return im

# ---- 30話目の静止画 ----
K30 = dict(x=0.44, feet=0.90)
SH30 = dict(x=0.62, feet=0.88, flip=True, k=0.85)                         # 羊は囲いの中（奥）
def SN(hx, hy, body):
    return [(hx, hy)] + body
PEEK = dict(pts=SN(0.80, 0.83, [(0.805, 0.86), (0.82, 0.89), (0.84, 0.92), (0.86, 0.95)]), expr='futsu', tongue=0.6)        # 石のすきまから
TOP = dict(pts=SN(0.72, 0.75, [(0.73, 0.78), (0.76, 0.80), (0.80, 0.81), (0.84, 0.82), (0.88, 0.84)]), expr='warudakumi')  # 石の上
EAR = dict(pts=SN(0.60, 0.64, [(0.61, 0.68), (0.64, 0.72), (0.68, 0.75), (0.73, 0.78), (0.78, 0.80), (0.84, 0.82)]), expr='warudakumi', head_rot=-10, tongue=0.4)   # 耳もとへ
BEATS30 = [
  ('1 つみたす', dict(kids=dict(K=dict(K30, x=0.30, rot=10)), sheep=SH30, evening=0.6, held=(0.27, 0.86))),
  ('2 りっぱな', dict(kids=dict(K=dict(K30, x=0.38)), sheep=SH30, evening=0.65, snake=PEEK, stext='りっぱな、まちだねえ')),
  ('3 じわっ', dict(kids=dict(K=dict(K30, x=0.38)), sheep=SH30, evening=0.7, dark=(0.35), snake=dict(PEEK, expr='warudakumi'))),
  ('4 ひくいねえ', dict(kids=dict(K=dict(K30, x=0.38)), sheep=SH30, evening=0.75, dark=0.4, snake=TOP, snake_front=True, stext='でも、かべが、ひくいねえ')),
  ('5 入ってきちゃう', dict(kids=dict(K=dict(K30, x=0.42)), sheep=SH30, evening=0.8, dark=0.55, snake=EAR, snake_front=True, stext='……だれか、入ってきちゃうよ？')),
  ('6 たかく', dict(kids=dict(K=dict(K30, x=0.40, rot=8)), sheep=dict(SH30, x=0.66), evening=0.95, night=0.3, dark=0.85, wall=2.0, held=(0.27, 0.73), snake=dict(TOP, pts=SN(0.88, 0.76, [(0.89, 0.79), (0.92, 0.81), (0.96, 0.82)])), snake_front=True)),
  ('7 メェ', dict(kids=dict(K=dict(K30, x=0.46)), sheep=dict(x=0.84, feet=0.995, flip=True, k=0.9, out=True), evening=1.0, night=1.0, dark=0.9, wall=4.5, mee=(0.82, 0.86))),
  ('8 だいじょうぶ', dict(kids=dict(K=dict(K30, x=0.46)), sheep=dict(x=0.84, feet=0.995, flip=True, k=0.9, out=True), evening=1.0, night=1.0, dark=0.9, wall=4.5, ktext='……これで、だいじょうぶ')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS30):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = g.pop('held', None); WALL[0] = g.pop('wall', 0.0); SNAKE30[0] = g.pop('snake', None)
        im = compose30(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep30_sheet.png')); print('ok')
