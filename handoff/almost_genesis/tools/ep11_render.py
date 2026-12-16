"""11話目「アクセスきんし」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep11_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2] [--check]
10話目の ep10_render.py（引きの画、寄り、コートのふたり、イヴルの花、蛇がのぞく）をそのまま使い、
楽園の外（荒れ地、プログラムでつくる）と、さびた楽園の門（parts/prop_gate.png）を足す。
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep10_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from scipy import ndimage

# ---- 楽園の外：荒れ地（2026-12-16 まろさん「OK」→ 楽園の背景と同じく、プログラムでつくる）----
# 空は楽園と同じ。地面は草のない、かわいた土の色
LAND_WASTE = paper((0, 0, 0), amp=8, seed=11) + _grad((196, 160, 112), (150, 112, 74), HORIZON, 1.0)
def world_bg_waste(sky, land):
    global SKY, LAND
    _s, _l = SKY, LAND; SKY, LAND = SKY_PARA, LAND_WASTE
    try: return _world_bg_orig(sky, land)
    finally: SKY, LAND = _s, _l

_WASTE = [None]
def waste_ground(im):
    """地面のひびわれと小石（奥ほど小さく、淡く）。一度だけ作って使い回す"""
    if _WASTE[0] is None:
        L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); rng = np.random.default_rng(21)
        y0 = HORIZON * FH
        for _ in range(26):                                   # ひびわれ：折れ線が枝分かれする
            y = y0 + (FH - y0) * rng.uniform(0.04, 1.0) ** 0.8; x = rng.uniform(0, FW); k = (y - y0) / (FH - y0)
            pts = [(x, y)]; a = rng.uniform(0, math.pi)
            for _ in range(rng.integers(3, 7)):
                a += rng.uniform(-0.9, 0.9); L_ = FW * 0.05 * (0.3 + k)
                x, y = x + math.cos(a) * L_, y + math.sin(a) * L_ * 0.35; pts.append((x, y))
            d.line(pts, fill=(96, 66, 44, int(90 + 110 * k)), width=max(1, int(FW * 0.004 * (0.3 + k))))
        for _ in range(70):                                   # 小石
            y = y0 + (FH - y0) * rng.uniform(0.02, 1.0) ** 0.7; k = (y - y0) / (FH - y0)
            x = rng.uniform(0, FW); r = FW * 0.008 * (0.3 + 1.4 * k) * rng.uniform(0.6, 1.4)
            d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(150, 128, 104, 230), outline=(96, 70, 50, 230), width=max(1, int(r * 0.25)))
        # 遠くの低い丘（地平線のつなぎ目をかくす）
        xs = np.linspace(0, FW, 40); hy = HORIZON * FH + FH * 0.004
        top = [(x, hy - FH * (0.006 + 0.010 * (0.5 + 0.5 * math.sin(x / FW * 9.0 + 1.3)) + 0.006 * math.sin(x / FW * 23))) for x in xs]
        d.polygon(top + [(FW, hy + FH * 0.012), (0, hy + FH * 0.012)], fill=(178, 146, 108, 255))
        d.line(top, fill=(140, 108, 78, 200), width=max(1, int(FW * 0.002)))
        _WASTE[0] = L
    im.alpha_composite(_WASTE[0])

# ---- さびた楽園の門（P-11a）。木と同じ場所（木の根もと）に、木のかわりに立てる。すきまから楽園の緑が見える ----
GATE = Image.open(os.path.join(PARTS, 'prop_gate.png')).convert('RGBA')
GATE_H = 0.85               # 門の高さ（画面の割合）。ふたりよりずっと高い
_GATE_IN = [None]
def gate_inside():
    """門の内側（すきまの所）：門の絵の穴を埋めた形 − 門の絵"""
    if _GATE_IN[0] is None:
        a = np.array(GATE)[..., 3] > 128
        _GATE_IN[0] = ndimage.binary_fill_holes(a) & ~a
    return _GATE_IN[0]
_PARA = [None]
def paradise_view():
    """門のすきまから見える楽園（楽園の空と、奥の木と、草）。一度だけ作る"""
    if _PARA[0] is None:
        bg = world_bg_para(1, 1); im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
        if im.size != (FW, FH): im = im.resize((FW, FH), Image.BICUBIC)
        far_trees(im); grass(im); _PARA[0] = im
    return _PARA[0]
def put_gate(im, grow=1.0, sway=0.0):
    gh = int(FH * GATE_H); gw = int(GATE.width * gh / GATE.height)
    x = int(FW * TREE_X - gw / 2); y = int(FH * TREE_FEET - gh)
    v = paradise_view(); vy = int(HORIZON * FH)                               # 門の下のはしを楽園の地平線の少し下に合わせる
    view = v.crop((int(FW * 0.5 - gw / 2), vy - int(FH * 0.26), int(FW * 0.5 + gw / 2), FH)).resize((gw, gh))   # 楽園の地平線が、門の下から6割くらいに来る
    m = Image.fromarray((gate_inside() * 255).astype(np.uint8)).resize((gw, gh))
    put_eye(im)                                                               # 目玉は門のうしろから、門の上に顔を出す
    view.putalpha(m); im.alpha_composite(view, (x, y))
    im.alpha_composite(GATE.resize((gw, gh), Image.LANCZOS), (x, y))
    put_guards(im); put_spike(im)
    return None

# ---- 門の番の機械（P-11b。何に使うかわからない、こわそうな機械。まろさん「なににつかうかよくわからないけど怖そうなものにしてもらうのはどう？」）----
# 炎の剣のかわり。ふたつは門柱の上、四つは門の前の地面。前（顔）は絵では右向き。GUARD_LOOK の x（ふたりの絵の座標、画面の割合）のほうを向く
GUARDS = {n: Image.open(os.path.join(PARTS, f'guard_{n}.png')).convert('RGBA') for n in ('eye', 'spike', 'claw', 'tube', 'gear', 'mouth')}
#            名前      x      足もと  高さ（画面の割合。門の位置からの相対）
# 2026-12-16 まろさん「小さすぎて門番になってない めちゃめちゃでかくして」→ 門と同じくらいの大きさに
# 2026-12-16 まろさん「歯車と管もしたに下ろす」「ハサミと口の下において」→ 門の左右に2段：下に歯車と管、その上にハサミと口
# まろさん「目玉は土台をカット正面を向いているやつを使用」「トゲトゲは振り子のように時折頭上を素通りする」「ほかのは基本横向き」
GUARD_AT = [('gear',  -0.43, 1.03, 0.42, False), ('tube',   0.47, 1.03, 0.42, False),  # 門の左右の地面
            ('claw',  -0.52, 0.63, 0.52, False), ('mouth',  0.49, 0.63, 0.54, False)]  # その上に乗る
EYE = Image.open(os.path.join(PARTS, 'guard_eye_head.png')).convert('RGBA')
SPIKE = Image.open(os.path.join(PARTS, 'guard_spike_ball.png')).convert('RGBA')
EYE_AT = (0.0, 0.10, 0.30)   # 目玉：門の真ん中の上。門のうしろから、門の上のはしに乗るように（ずれ、下のはしの高さ、高さ。門の高さの割合）
SPIKE_SWING = [None]         # トゲトゲの振り子の角度（度、0＝真下）。None なら画面の外（いない）
SPIKE_PIVOT, SPIKE_LEN, SPIKE_H = (0.0, -1.10), 1.25, 0.26      # 振り子の支点（門の上のはしから）、ひもの長さ、玉の高さ（門の高さの割合）
def put_eye(im):
    gh = FH * GATE_H; gx = FW * TREE_X; gtop = FH * TREE_FEET - gh
    dx, fy, h = EYE_AT; hh = int(gh * h); ww = int(EYE.width * hh / EYE.height)
    im.alpha_composite(EYE.resize((ww, hh), Image.LANCZOS), (int(gx + dx * gh - ww / 2), int(gtop + fy * gh - hh)))
def put_spike(im):
    if SPIKE_SWING[0] is None: return
    gh = FH * GATE_H; gx = FW * TREE_X; gtop = FH * TREE_FEET - gh
    px, py = gx + SPIKE_PIVOT[0] * gh, gtop + SPIKE_PIVOT[1] * gh; a = math.radians(SPIKE_SWING[0])
    hh = int(gh * SPIKE_H); ww = int(SPIKE.width * hh / SPIKE.height)
    bx, by = px + math.sin(a) * SPIKE_LEN * gh, py + math.cos(a) * SPIKE_LEN * gh             # 玉の上のはし
    d = ImageDraw.Draw(im); n = 18                                                            # さびた鎖
    for i in range(n):
        u0, u1 = i / n, (i + 0.8) / n
        d.line((px + (bx - px) * u0, py + (by - py) * u0, px + (bx - px) * u1, py + (by - py) * u1), fill=(150, 84, 44, 255), width=max(3, int(FW * 0.012)))
        d.line((px + (bx - px) * u0, py + (by - py) * u0, px + (bx - px) * u1, py + (by - py) * u1), fill=(214, 140, 72, 255), width=max(1, int(FW * 0.005)))
    b = SPIKE.resize((ww, hh), Image.LANCZOS).rotate(-SPIKE_SWING[0], expand=True, resample=Image.BICUBIC)
    cx, cy = bx + math.sin(a) * hh * 0.5, by + math.cos(a) * hh * 0.5
    im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
GUARD_LOOK = [None]          # 向く先の x。None なら門の真ん中
GUARD_TURN = {}              # 名前 → -1〜1（1＝右向き、-1＝左向き）。動画で、くるっと向きを変えるとき
GUARDS_F = {n: Image.open(os.path.join(PARTS, f'guard_{n}_front.png')).convert('RGBA') for n in GUARDS}
GUARD_FRONT = {}             # 名前 → 0〜1。1＝正面（こっち）を向く。横向きから、くるっと正面へ（2026-12-16 まろさん「横向き→正面に切りかえ」）
GUARD_FRONT_ALL = [0.0]      # 全部まとめて正面を向く度合い（GUARD_FRONT にない機械）
def put_guards(im, back=False):
    gh = FH * GATE_H; gx = FW * TREE_X; gtop = FH * TREE_FEET - gh
    for n, dx, fy, h, bk in GUARD_AT:
        if bk != back: continue
        x = gx + dx * gh; y = gtop + fy * gh
        u = GUARD_FRONT.get(n, GUARD_FRONT_ALL[0])
        look = GUARD_LOOK[0] * FW if GUARD_LOOK[0] is not None else gx
        f = GUARD_TURN.get(n, 1.0 if look >= x else -1.0)
        if u > 0.5: g, k = GUARDS_F[n], (u - 0.5) * 2; f = 1.0 if n != 'claw' else f   # 正面の絵（ハサミは横向きの絵しかない）
        else: g, k = GUARDS[n], 1 - u * 2
        hh = int(gh * h); ww = int(g.width * hh / g.height)
        w2 = max(2, int(ww * abs(f) * max(0.05, k))); gi = g.resize((w2, hh), Image.LANCZOS)
        if f < 0: gi = gi.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(gi, (int(x - w2 / 2), int(y - hh)))

# ---- 楽園の外で描く：compose7 の中の、背景・草・芽・木を、荒れ地と門に入れかえる ----
_C9 = compose9
def compose11(outside=False, **kw):
    global world_bg_para, far_trees, grass, sprouts, put_tree, props9
    if not outside: return _C9(**kw)
    saved = world_bg_para, far_trees, grass, sprouts, put_tree, props9
    p9 = props9
    global TREE_WIDE_DX
    saved_dx = TREE_WIDE_DX; TREE_WIDE_DX = 0.0                                # 引きの画で、門を画面の真ん中に（番の機械が切れないように）
    world_bg_para = world_bg_waste; far_trees = lambda im: None; grass = waste_ground
    sprouts = lambda *a, **k: None; put_tree = put_gate
    props9 = lambda s=None, t=0.0, leaf=None: p9(s, t, None)        # 楽園の外には、落ち葉はない
    try: return _C9(**kw)
    finally: world_bg_para, far_trees, grass, sprouts, put_tree, props9 = saved; TREE_WIDE_DX = saved_dx

paradise_view()                  # 楽園の景色は、荒れ地に入れかえる前につくっておく
CA = dict(coat=True, **A1)
CEF = dict(bloom=1.0, **CE)
ZOOM_OUT = (1.7, 0.53, 0.80)     # 楽園の外は引きの画を使わない（まろさん「ひきの絵はつかわない」「これぐらいアップが基本」）。番の機械は画面のはしで切れる          # イヴルの頭の花は、10話目から咲いたまま

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if '--check' in sys.argv:        # 門と荒れ地の確認用：引き、寄り
        a = compose11(outside=True, zoom=ZOOM_OUT, t=24.0, glow=0.0, mood='heijou', eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        b = compose11(outside=True, zoom=ZOOM_OUT, t=24.0, glow=0.0, mood='heijou', eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        SPIKE_SWING[0] = 8
        d = compose11(outside=True, zoom=ZOOM_OUT, t=24.0, glow=0.0, mood='heijou', eve_kw=dict(expr='odoroki', **CEF), adamo_kw=dict(expr='odoroki', **CA)).convert('RGB')
        SPIKE_SWING[0] = None
        c = Image.new('RGB', (FW * 3 + 40, FH), (40, 40, 46)); c.paste(a, (0, 0)); c.paste(d, (FW + 20, 0)); c.paste(b, (FW * 2 + 40, 0))
        c.save(os.path.join(OUT, 'gate_check.png')); print('ok')
