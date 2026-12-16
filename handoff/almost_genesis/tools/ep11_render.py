"""11話目「アクセスきんし」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep11_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2] [--check]
10話目の ep10_render.py（引きの画、寄り、コートのふたり、イヴルの花、蛇がのぞく）をそのまま使い、
楽園の外（荒れ地、プログラムでつくる）と、さびた楽園の門（parts/prop_gate.png）を足す。
"""
import sys, os, math
from PIL import ImageChops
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
GATE_H = 0.85               # 門の高さ（画面の割合）。2026-12-16 まろさん「大きくて絶望なかんじにしたい」→ 門はこの大きさで、番の機械を大きくして画面からはみ出させる（まろさん「写真みたいに大き過ぎて一部しかみえなくていい」）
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
    view = v.crop((0, vy - int(FH * 0.26), FW, FH)).resize((gw, gh))   # 楽園の地平線が、門の下から6割くらいに来る
    m = Image.fromarray((gate_inside() * 255).astype(np.uint8)).resize((gw, gh))
    view.putalpha(m); im.alpha_composite(view, (x, y))
    im.alpha_composite(GATE.resize((gw, gh), Image.LANCZOS), (x, y))
    put_guards(im); put_eye(im); put_spike(im)                               # 目玉は門の真ん中、いちばん前からこっちを見る
    return None

# ---- 門の番の機械（P-11b。何に使うかわからない、こわそうな機械。まろさん「なににつかうかよくわからないけど怖そうなものにしてもらうのはどう？」）----
# 炎の剣のかわり。ふたつは門柱の上、四つは門の前の地面。前（顔）は絵では右向き。GUARD_LOOK の x（ふたりの絵の座標、画面の割合）のほうを向く
GUARDS = {n: Image.open(os.path.join(PARTS, f'guard_{n}.png')).convert('RGBA') for n in ('eye', 'spike', 'claw', 'tube', 'gear', 'mouth')}
#            名前      x      足もと  高さ（画面の割合。門の位置からの相対）
# 2026-12-16 まろさん「小さすぎて門番になってない めちゃめちゃでかくして」→ 門と同じくらいの大きさに
# 2026-12-16 まろさん「歯車と管もしたに下ろす」「ハサミと口の下において」→ 門の左右に2段：下に歯車と管、その上にハサミと口
# まろさん「目玉は土台をカット正面を向いているやつを使用」「トゲトゲは振り子のように時折頭上を素通りする」「ほかのは基本横向き」
# まろさん「土台がみえてる」「ハサミと歯を斜めに角度つけて」→ 土台を切った絵（parts/guard_*_head.png）を使い、切り口は画面の外へ。ハサミと口はふたりへ向けて斜めに
#             名前    ずれ   足もと  高さ  うしろ  かたむき（度、ふたりのほうへ下向き）。高さと足もとは、土台を切る前の絵の大きさで
GUARD_AT = [('gear',  -0.42, 1.22, 0.66, False, 0), ('tube',   0.44, 1.22, 0.66, False, 0),   # 門の左右の下（下半分は画面の外）
            ('claw',  -0.40, 0.80, 0.64, False, 28), ('mouth',  0.40, 0.84, 0.66, False, 24)] # その上から、ふたりへ斜めに
GUARDS_H = {n: Image.open(os.path.join(PARTS, f'guard_{n}_head.png')).convert('RGBA') for n in ('claw', 'mouth', 'gear', 'tube')}
EYE = Image.open(os.path.join(PARTS, 'guard_eye_head.png')).convert('RGBA')
SPIKE = Image.open(os.path.join(PARTS, 'guard_spike_ball.png')).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)  # まろさん「トゲトゲを上下反転」
EYE_AT = (0.0, 0.16, 0.30)   # 目玉：門の真ん中。門が大きく上が画面の外なので、門の内がわから鉄の棒ごしに見る（ずれ、下のはしの高さ、高さ。門の高さの割合）
SPIKE_SWING = [None]         # トゲトゲの振り子の角度（度、0＝真下）。None なら画面の外（いない）
SPIKE_PIVOT, SPIKE_LEN, SPIKE_H = (0.0, -0.85), 1.20, 0.70
SPIKE_CUT = 1/3   # 真上を通るとき、玉の上 1/3 は画面の外（まろさん「さんぶんのにぐらいしかみえないくらいでかい」）      # 振り子の支点（門の上のはしから）、長さ、玉の高さ（門の高さの割合）。ひもは見せない（まろさん「振り子はひもがいらない」）。玉は1.5倍（まろさん「いってんごばい」）
def put_eye(im):
    gh = FH * GATE_H; gx = FW * TREE_X; gtop = FH * TREE_FEET - gh
    dx, fy, h = EYE_AT; hh = int(gh * h); ww = int(EYE.width * hh / EYE.height)
    x0, y0 = int(gx + dx * gh - ww / 2), int(gtop + fy * gh - hh)
    im.alpha_composite(EYE.resize((ww, hh), Image.LANCZOS), (x0, y0))
    if EYE_RED[0] > 0: eye_dot(im, x0 + EYE_LENS[0] * ww, y0 + EYE_LENS[1] * hh, EYE_LENS[2] * ww)

# ---- 目玉のレンズの中の、光る赤い丸（2026-12-16 まろさん「カメラのなかに発光する赤い丸」「ギョロキョロと二人をみてる感じでうごくようにして」）----
EYE_LENS = (150 / 302, 200 / 298, 54 / 302)   # レンズの中心と半径（目玉の絵の幅の割合）
EYE_LOOK = [(-0.55, 0.55)]                    # 赤い丸の向き（-1〜1）。(-,+)＝左下のアダモ、(+,+)＝右下のイヴル
EYE_RED = [1.0]                                # 光の強さ（0で消える）
def eye_dot(im, cx, cy, R):
    pr = R * 0.46; lx, ly = EYE_LOOK[0]               # 大きめ（まろさん「赤いまるもっとおおきくして」）
    px, py = cx + lx * R * 0.42, cy + ly * R * 0.42
    x0, y0, S = int(cx - R * 1.6), int(cy - R * 1.6), int(R * 3.2)
    lay = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(lay); qx, qy = px - x0, py - y0; k = EYE_RED[0]
    d.ellipse((cx - x0 - R, cy - y0 - R, cx - x0 + R, cy - y0 + R), fill=(20, 30, 20, int(120 * k)))        # レンズを少し暗く
    glow = Image.new('RGBA', (S, S)); g = ImageDraw.Draw(glow)
    g.ellipse((qx - pr * 2.4, qy - pr * 2.4, qx + pr * 2.4, qy + pr * 2.4), fill=(255, 30, 20, int(170 * k)))
    lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(pr * 0.9)))
    d = ImageDraw.Draw(lay)
    d.ellipse((qx - pr, qy - pr, qx + pr, qy + pr), fill=(235, 25, 20, int(255 * k)))
    d.ellipse((qx - pr * 0.45, qy - pr * 0.45, qx + pr * 0.45, qy + pr * 0.45), fill=(255, 190, 160, int(255 * k)))
    m = Image.new('L', (S, S)); ImageDraw.Draw(m).ellipse((cx - x0 - R, cy - y0 - R, cx - x0 + R, cy - y0 + R), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel('A'), m.filter(ImageFilter.GaussianBlur(1))))
    im.alpha_composite(lay, (x0, y0))
EYE_TARGETS = [(-0.55, 0.55), (0.5, 0.6), (-0.5, 0.45), (0.0, 0.7), (0.55, 0.5), (-0.6, 0.6), (0.45, 0.65)]
def eye_dart(t, start=0.0):
    """ギョロッ、キョロッ：ふたりを交互に見る。止まって（0.4〜0.9秒）、すばやく動く（0.08秒、少し行きすぎて戻る）"""
    import random
    tt, i, prev = start, 0, EYE_TARGETS[-1]
    while True:
        rnd = random.Random(i * 7 + 3); hold = 0.4 + 0.5 * rnd.random(); cur = EYE_TARGETS[i % len(EYE_TARGETS)]
        if t < tt + 0.08:
            u = max(0.0, (t - tt) / 0.08); u = u * u * (3 - 2 * u) * 1.12
            return (prev[0] + (cur[0] - prev[0]) * u, prev[1] + (cur[1] - prev[1]) * u)
        if t < tt + hold:
            u = min(1.0, (t - tt - 0.08) / 0.06); o = 1.12 - 0.12 * u
            return (prev[0] + (cur[0] - prev[0]) * o, prev[1] + (cur[1] - prev[1]) * o)
        tt += hold; prev = cur; i += 1
def put_spike(im):
    """トゲトゲの玉だけが、振り子の弧をえがいて頭の上を通りすぎる。ひもはなし、切り口は下向きのまま（まろさん「かっとした方を下向きにして」）。
    通った瞬間がわかるように、うしろに残像を残す（まろさん「振り子がとおった瞬間をみせたい」）"""
    if SPIKE_SWING[0] is None: return
    gh = FH * GATE_H; gx = FW * TREE_X; gtop = FH * TREE_FEET - gh
    px, py = gx + SPIKE_PIVOT[0] * gh, gtop + SPIKE_PIVOT[1] * gh
    hh = int(gh * SPIKE_H); ww = int(SPIKE.width * hh / SPIKE.height); b = SPIKE.resize((ww, hh), Image.LANCZOS)
    py = gtop - 0.04 * gh + hh * (0.5 - SPIKE_CUT) - SPIKE_LEN * gh  # 真下にきたとき、上 1/3 が画面（ZOOM_OUT の上はし≒門の上はし）の外
    sp = SPIKE_SPEED[0]
    for k in range(4, -1, -1):                                       # 残像（うすい）→ 本体
        a = math.radians(SPIKE_SWING[0] - sp * k * 4.0)
        cx, cy = px + math.sin(a) * SPIKE_LEN * gh, py + math.cos(a) * SPIKE_LEN * gh
        bi = b if k == 0 else Image.fromarray((np.array(b) * np.array([1, 1, 1, 0.45 - 0.08 * k])).astype(np.uint8))
        im.alpha_composite(bi, (int(cx - ww / 2), int(cy - hh / 2)))
SPIKE_SPEED = [1.0]          # 残像の向きと長さ（右へ動くとき＋、左へ動くとき−、止まっているとき0）
GUARD_LOOK = [None]          # 向く先の x。None なら門の真ん中
GUARD_TURN = {}              # 名前 → -1〜1（1＝右向き、-1＝左向き）。動画で、くるっと向きを変えるとき
GUARDS_F = {n: Image.open(os.path.join(PARTS, f'guard_{n}_front.png')).convert('RGBA') for n in GUARDS}
GUARD_FRONT = {}             # 名前 → 0〜1。1＝正面（こっち）を向く。横向きから、くるっと正面へ（2026-12-16 まろさん「横向き→正面に切りかえ」）
GUARD_FRONT_ALL = [0.0]      # 全部まとめて正面を向く度合い（GUARD_FRONT にない機械）
GUARDS_SHUT = {n: Image.open(os.path.join(PARTS, f'guard_{n}_closed_head.png')).convert('RGBA') for n in ('claw', 'mouth')}
GUARD_SHUT = {}              # 名前 → True で閉じた絵（2026-12-16 まろさん「ハサミと歯の差分を用意した」「ひらいて閉じるを繰り返すようにかさねて」）
def chomp(t, period=0.9, phase=0.0, shut=0.3):
    """ガシャン、ガシャン：period 秒ごとに shut 秒だけ閉じる"""
    return ((t + phase) % period) < shut
# 足もとの2体は、首の下に柱をのばして画面の下まで（まろさん「足元の歯車と管をもっとうえにして」：上げても宙に浮かない）
GUARD_POST = ('gear', 'tube')  # 足もとの2体は、寄ったあとの画面に描く（キャンバスの下で切れて、地面にうまって見えたので。まろさん「じめんにうまっているからなおして」）
def put_guards(im, back=False, post=None):
    """post=None：門といっしょに（GUARD_POST 以外）。post=(S, map)：寄ったあとの画面に GUARD_POST だけ。S は倍率、map は門の座標→画面の座標"""
    gh = FH * GATE_H; gx = FW * TREE_X; gtop = FH * TREE_FEET - gh
    S, mp = post if post else (1.0, lambda x, y: (x, y))
    for n, dx, fy, h, bk, tilt in GUARD_AT:
        if bk != back or ((n in GUARD_POST) != bool(post)): continue
        x = gx + dx * gh; y = gtop + fy * gh
        u = GUARD_FRONT.get(n, GUARD_FRONT_ALL[0])
        look = GUARD_LOOK[0] * FW if GUARD_LOOK[0] is not None else gx
        f = GUARD_TURN.get(n, 1.0 if look >= x else -1.0)
        full = GUARDS[n]                                                    # 大きさは土台を切る前の絵で決める
        if u > 0.5 and n != 'claw': g, k = GUARDS_F[n], (u - 0.5) * 2; f = 1.0; full = g
        else: g, k = (GUARDS_SHUT[n] if GUARD_SHUT.get(n) else GUARDS_H.get(n, GUARDS[n])), (1 - u * 2 if n != 'claw' else 1.0)
        s_ = gh * h / full.height * S; hh = max(2, int(g.height * s_)); ww = int(g.width * s_)
        w2 = max(2, int(ww * abs(f) * max(0.05, k))); gi = g.resize((w2, hh), Image.LANCZOS)
        if f < 0: gi = gi.transpose(Image.FLIP_LEFT_RIGHT)
        if tilt: gi = gi.rotate(-tilt if f > 0 else tilt, expand=True, resample=Image.BICUBIC)
        top = y - gh * h                                                   # 絵の上のはし（土台を切る前と同じ）
        sx, sy = mp(x, top)
        im.alpha_composite(gi, (int(sx - gi.width / 2), int(sy + hh / 2 - gi.height / 2)))

def gate_bars_over(lay, box):
    """門の鉄の棒を、box（画面の割合 x0, y0, x1, y1）の中だけ、もう一度上に描く。蛇が棒のすきまを通っているように見せる"""
    gh = int(FH * GATE_H); gw = int(GATE.width * gh / GATE.height); gx = int(FW * TREE_X - gw / 2); gy = int(FH * TREE_FEET - gh)
    g = GATE.resize((gw, gh), Image.LANCZOS)
    x0, y0, x1, y1 = int(box[0] * FW), int(box[1] * FH), int(box[2] * FW), int(box[3] * FH)
    lay.alpha_composite(g.crop((x0 - gx, y0 - gy, x1 - gx, y1 - gy)), (x0, y0))

# ---- 命の木：楽園の遠くの木の1本が金色に光る（3）----
LIFE = [0.0]          # 光の強さ 0〜1
FAR.append((0.17, 0.12, False, 0.40, 't')); LIFE_TREE = len(FAR) - 1   # 命の木：左の奥に1本たす（大きな木にかくれない所）
_far0 = far_trees
def far_trees(im):
    _far0(im)
    if LIFE[0] <= 0: return
    x, h, flip, k, kind = FAR[LIFE_TREE]; img = _FAR_CACHE[LIFE_TREE]
    ox, oy = int(FW * x - img.width / 2), int(FH * (HORIZON + 0.012) - img.height)
    a = np.array(img).astype(np.float32); u = LIFE[0]
    gold = np.array([255, 205, 90], np.float32)
    a[..., :3] = a[..., :3] * (1 - 0.7 * u) + gold * 0.7 * u
    t_img = Image.fromarray(a.astype(np.uint8))
    pad = int(img.height * 0.5); halo = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad))
    hl = Image.new('RGBA', halo.size, (255, 215, 110, 0)); m = Image.new('L', halo.size); m.paste(img.getchannel('A'), (pad, pad))
    m = m.filter(ImageFilter.GaussianBlur(pad * 0.35)).point(lambda v: int(min(255, v * 2.4 * u)))
    hl.putalpha(m); im.alpha_composite(hl, (ox - pad, oy - pad)); im.alpha_composite(t_img, (ox, oy))

# ---- 地面ごとすべる（6）：ふたりの足もとの地面がめくれて、ふたりを乗せたまま右へ ----
def slide_ground(u):
    """u：すべった量（画面の割合）。ふたりの足もとに草つきの地面の板、うしろに速さの線"""
    def f(lay, ma, me):
        d = ImageDraw.Draw(lay); y = FH * 0.915; x0 = FW * (0.24 + u); x1 = FW * (0.82 + u)
        d.polygon([(x0 - FW * 0.05, y - FH * 0.03), (x1 + FW * 0.03, y - FH * 0.015), (x1, y + FH * 0.06), (x0 + FW * 0.02, y + FH * 0.07)], fill=(112, 80, 52, 255), outline=(70, 48, 30, 255), width=6)
        d.polygon([(x0 - FW * 0.05, y - FH * 0.03), (x1 + FW * 0.03, y - FH * 0.015), (x1 + FW * 0.03, y), (x0 - FW * 0.05, y - FH * 0.012)], fill=(96, 160, 70, 255))
        for i in range(6):
            yy = y - FH * (0.03 + 0.06 * i); L = FW * (0.18 + 0.10 * (i % 3))
            d.line([(x0 - FW * 0.06 - L, yy), (x0 - FW * 0.06, yy)], fill=(255, 255, 255, 200), width=max(3, int(FW * 0.012)))
    return f

# ---- 楽園の外で描く：compose7 の中の、背景・草・芽・木を、荒れ地と門に入れかえる ----
_C9 = compose9
def compose11(outside=False, slide=None, **kw):
    global world_bg_para, far_trees, grass, sprouts, put_tree, props9
    if not outside:
        if slide is None: return _C9(**kw)
        p9 = props9
        def _ps(s=None, t=0.0, leaf=((0.80, 0.92), 80, 1.6)):
            f = p9(s, t, leaf); g = slide_ground(slide)
            return lambda lay, ma, me: (g(lay, ma, me), f(lay, ma, me))
        props9 = _ps
        try: return _C9(**kw)
        finally: props9 = p9
    saved = world_bg_para, far_trees, grass, sprouts, put_tree, props9
    p9 = props9
    global TREE_WIDE_DX
    saved_dx = TREE_WIDE_DX; TREE_WIDE_DX = 0.0                                # 引きの画で、門を画面の真ん中に（番の機械が切れないように）
    world_bg_para = world_bg_waste; far_trees = lambda im: None; grass = waste_ground
    sprouts = lambda *a, **k: None; put_tree = put_gate
    def _p(s=None, t=0.0, leaf=None):                                # 楽園の外には、落ち葉はない
        s = dict(s) if s else None; cov = s.pop('bars', None) if s else None
        f = p9(s, t, None)
        def g(lay, ma, me):
            f(lay, ma, me)
            if cov: gate_bars_over(lay, cov)
        return g
    props9 = _p
    try:
        TX = ('atext', 'etext', 'stext', 'gtext')
        im = _C9(**kw).convert('RGBA')
        if any(kw.get(k) for k in TX):          # フキダシは足もとの機械より前に：文字なしでもう一度描き、ちがう所（フキダシ）だけを最後にのせる
            im0 = _C9(**{k: v for k, v in kw.items() if k not in TX}).convert('RGBA')
            dm = (np.abs(np.array(im).astype(np.int16) - np.array(im0).astype(np.int16)).max(-1) > 2)
            dm = Image.fromarray((dm * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
            txt, im = im, im0
        else: txt = None
        wide = kw.get('wide', 0.5); cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH
        zm = kw.get('zoom'); zm = ZOOM if zm is True else zm
        if zm:
            z = zm[0]; w, h = FW / z, FH / z
            x0 = min(max(zm[1] * FW - w / 2, 0), FW - w); y0 = min(max(zm[2] * FH - h / 2, 0), FH - h)
        else: z, x0, y0 = 1.0, 0.0, 0.0
        mp = lambda x, y: (((cx + (x - cx) * wide) - x0) * z, ((cy + (y - cy) * wide) - y0) * z)
        put_guards(im, post=(wide * z, mp))
        if txt is not None: im.paste(txt, (0, 0), dm)
        return im
    finally: world_bg_para, far_trees, grass, sprouts, put_tree, props9 = saved; TREE_WIDE_DX = saved_dx

paradise_view()                  # 楽園の景色は、荒れ地に入れかえる前につくっておく
CA = dict(coat=True, **A1)
CEF = dict(bloom=1.0, **CE)      # イヴルの頭の花は、10話目から咲いたまま
ZOOM_OUT = (1.7, 0.53, 0.80)     # 楽園の外は引きの画を使わない（まろさん「ひきの絵はつかわない」「これぐらいアップが基本」）。番の機械は画面のはしで切れる

# ---- 11話目の静止画（台本の流れ 1〜11）----
SNAKE_GATE = dict(head=(0.675, 0.36), pts=P((0.675, 0.36), (0.675, 0.31), (0.68, 0.25), (0.69, 0.20), (0.715, 0.18), (0.74, 0.20), (0.76, 0.24)), bars=(0.725, 0.195, 0.80, 0.30))   # 門の上から、にゅるっとぶらさがる（まろさん「へびは上のほうがいい」「門の上からにゅるっとでるかんじ」）。しっぽは門のうしろ
SL = 0.22       # 6：すべった量
G_RESET = dict(GUARD_SHUT={}, EYE_LOOK=(-0.55, 0.55), SPIKE_SWING=None, LIFE=0.0, GUARD_LOOK=None)
def setg(**g):
    for k, v in {**G_RESET, **g}.items():
        o = globals()[k]
        if isinstance(o, dict): o.clear(); o.update(v)
        else: o[0] = v
OUTK = dict(outside=True, zoom=ZOOM_OUT, glow=0.0, mood='heijou')
BEATS11 = [
  ('1 ばつを考えた', {}, dict(t=1.5, glow=1.0, mood='shiko', eve_kw=dict(expr='futsu', **CEF), adamo_kw=dict(expr='futsu', **CA),
                 gtext=[('ばつを、', 0.09), ('考えたのである', 0.15)])),
  ('2 やっと？', {}, dict(zoom=True, t=4.5, glow=1.0, mood='shiko', eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='futsu', **CA), etext='……やっと？')),
  ('3 命の木', dict(LIFE=1.0), dict(t=8.0, glow=1.4, mood='tokui', eve_kw=dict(expr='odoroki', **CEF), adamo_kw=dict(expr='futsu', **CA),
                 gtext=[('あっちの木の実まで食べられたら、', 0.08), ('神はこまるのである', 0.14)], gsize=0.055)),
  ('4 あれも、うまい？', dict(LIFE=1.0), dict(zoom=True, t=11.5, glow=1.4, mood='tokui', eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='hoshigaru', **CA), atext='あれも、うまい？')),
  ('5 アクセス禁止', {}, dict(t=15.0, glow=1.6, mood='ikari', mech='mech_6_hoshutsu', emerge=1.0, active=1.0, eve_kw=dict(expr='odoroki', **CEF), adamo_kw=dict(expr='odoroki', **CA),
                 gtext=[('おまえたちは、楽園アクセス禁止である！', 0.08), ('ジェネっ！！', 0.15)], gsize=0.05)),
  ('6 すべる', {}, dict(t=19.0, glow=1.2, mood='ikari', mech='mech_6_hoshutsu', emerge=1.0, active=0.6, slide=SL,
                 eve_kw=dict(expr='odoroki', dx=SL, **CEF), adamo_kw=dict(expr='odoroki', dx=SL, **CA), atext='……あ', etext='ちょっと')),
  ('7 楽園の外', dict(GUARD_SHUT=dict(claw=True, mouth=True), EYE_LOOK=(0.0, 0.7)), dict(t=23.0, eve_kw=dict(expr='odoroki', **CEF), adamo_kw=dict(expr='odoroki', **CA), **OUTK)),
  ('8 ちり、しかない', dict(EYE_LOOK=(-0.55, 0.6)), dict(t=27.0, eve_kw=dict(expr='futsu', **CEF), adamo_kw=dict(expr='futsu', **CA), atext='ちり、しかない', **OUTK)),
  ('9 食べないで', dict(EYE_LOOK=(0.5, 0.6), SPIKE_SWING=4, GUARD_SHUT=dict(mouth=True)), dict(t=30.5, eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='odoroki', **CA), etext='……食べないで', **OUTK)),
  ('10 出入り自由', dict(EYE_LOOK=(0.7, 0.6)), dict(t=34.5, snake_kw=dict(**SNAKE_GATE, expr='warudakumi'), eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='futsu', **CA),
                 stext='ぼくは、出入り自由なんだけどね', **OUTK)),
  ('11 じとっ', dict(EYE_LOOK=(0.7, 0.6), GUARD_SHUT=dict(claw=True)), dict(t=39.0, snake_kw=dict(**SNAKE_GATE, expr='futsu'), eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='konwaku', **CA), **OUTK)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if '--check' in sys.argv:        # 門と荒れ地の確認用：引き、寄り
        a = compose11(outside=True, zoom=ZOOM_OUT, t=24.0, glow=0.0, mood='heijou', eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        EYE_LOOK[0] = (0.5, 0.6)
        b = compose11(outside=True, zoom=ZOOM_OUT, t=24.0, glow=0.0, mood='heijou', eve_kw=dict(expr='akire', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        SPIKE_SWING[0] = 4; GUARD_SHUT.update(claw=True, mouth=True)
        d = compose11(outside=True, zoom=ZOOM_OUT, t=24.0, glow=0.0, mood='heijou', eve_kw=dict(expr='odoroki', **CEF), adamo_kw=dict(expr='odoroki', **CA)).convert('RGB')
        SPIKE_SWING[0] = None; GUARD_SHUT.clear(); EYE_LOOK[0] = (-0.55, 0.55)
        c = Image.new('RGB', (FW * 3 + 40, FH), (40, 40, 46)); c.paste(a, (0, 0)); c.paste(d, (FW + 20, 0)); c.paste(b, (FW * 2 + 40, 0))
        c.save(os.path.join(OUT, 'gate_check.png')); print('ok'); sys.exit()
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g, kw) in enumerate(BEATS11):
        if sel and k + 1 not in sel: continue
        setg(**g)
        im = compose11(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    setg()
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep11_sheet.png')); print('ok')
