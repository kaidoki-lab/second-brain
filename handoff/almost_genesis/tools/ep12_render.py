"""12話目「きょうみ」の絵（岩かげ）。11話目の荒れ地に、大きな岩（parts/prop_rock.png）を置く。
使い方: python ep12_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2] [--check]
  まろさん「いわかげ」：ふたりは岩のせり出した下（くぼみ）に立つ。かげの暗さはコードで足す。門と番の機械は出ない
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep11_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

ROCK = Image.open(os.path.join(PARTS, 'prop_rock.png')).convert('RGBA')
ROCK_H = 1.05                 # 岩の高さ（画面の割合、引きの画で小さくなる前）
ROCK_HOLLOW = (0.45, 0.88, 0.56, 0.97)   # くぼみ（岩の絵の中の割合：左、右、上、下）
ROCK_CX = 0.555               # くぼみの真ん中を、ふたりの真ん中に
SHADE = [0.3]                # 岩かげの暗さ
def rock_rect():
    rh = FH * ROCK_H; rw = ROCK.width * rh / ROCK.height
    hx = (ROCK_HOLLOW[0] + ROCK_HOLLOW[1]) / 2
    x = FW * (TREE_X + ROCK_CX - 0.52) - rw * hx; y = FH * TREE_FEET - rh * ROCK_HOLLOW[3]   # TREE_X は門と同じ 0.52（tree_on でずれても合うように）
    return x, y, rw, rh
ROCK_ON = [True]            # False：岩を出さない（向こうから歩いてくる画）
def put_rock(im, grow=1.0, sway=0.0):
    if not ROCK_ON[0]: return
    ground_shade(im); x, y, rw, rh = rock_rect()
    im.alpha_composite(ROCK.resize((int(rw), int(rh)), Image.LANCZOS), (int(x), int(y)))
def rock_shade(lay):
    """くぼみの中を、ふたりごと少し暗く（せり出した岩のかげ）。上ほど暗い"""
    x, y, rw, rh = rock_rect()
    l, r, t, b = ROCK_HOLLOW
    X0, X1, Y0, Y1 = x + rw * (l - 0.03), x + rw * (r + 0.02), y + rh * (t - 0.02), FH * TREE_FEET + FH * 0.01
    m = Image.new('L', lay.size); d = ImageDraw.Draw(m)
    d.rounded_rectangle((X0, Y0, X1, Y1), radius=int((X1 - X0) * 0.12), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(FW * 0.02))
    g = np.linspace(1.0, 0.55, lay.height)[:, None]
    a = (np.array(m).astype(np.float32) * g * SHADE[0]).astype(np.uint8)
    sh = Image.new('RGBA', lay.size, (60, 34, 20, 0)); sh.putalpha(Image.fromarray(a))
    cut = Image.new('RGBA', lay.size); cut.alpha_composite(sh)
    src = np.array(lay); al = src[..., 3:4].astype(np.float32) / 255     # ふたりの上だけに暗さをのせる
    c = np.array(cut).astype(np.float32); k = c[..., 3:4] / 255 * al
    src[..., :3] = (src[..., :3] * (1 - k) + c[..., :3] * k).astype(np.uint8)
    lay.paste(Image.fromarray(src))

def ground_shade(im):
    """地面の上の岩かげ"""
    x, y, rw, rh = rock_rect(); l, r, t, b = ROCK_HOLLOW
    m = Image.new('L', im.size); d = ImageDraw.Draw(m)
    X0, X1 = x + rw * (l - 0.08), x + rw * (r + 0.06); Y = FH * TREE_FEET
    d.ellipse((X0, Y - FH * 0.02, X1, Y + FH * 0.05), fill=int(255 * SHADE[0] * 1.2))
    m = m.filter(ImageFilter.GaussianBlur(FW * 0.02))
    sh = Image.new('RGBA', im.size, (60, 34, 20, 0)); sh.putalpha(m); im.alpha_composite(sh)

# 遠くを歩くとき（小さく描く）も、アダモのコートを体と同じ大きさに（8話目のコートは大きさが決まっていた）
COAT_SC = [1.0]
def coat_a_box(ma):
    k = COAT_SC[0]; w = int(FW * 0.322 * k); c = COAT_A.resize((max(2, w), max(2, int(COAT_A.height * w / COAT_A.width))), Image.LANCZOS)
    return int(ma[0][0] - w / 2), int(ma[0][1] - FH * 0.025 * k - c.height * 0.24), c
_pa4 = put_adamo4
def put_adamo4(im, **kw):
    COAT_SC[0] = kw.get('sx', 1.0); return _pa4(im, **kw)

# ♪：トボトボ歩いてくるけど、なんだか楽しそう（2026-12-16 まろさん「向こうの方からトボトボ歩いてくる絵がほしい」「なんだか楽しそう」）
NOTES = [0.0]                # 0〜1：♪の出かた。t で上へ流れる
def put_notes(lay, ma, me, t=0.0):
    if NOTES[0] <= 0: return
    k = COAT_SC[0]; f = ImageFont.truetype(FONT, max(8, int(FW * 0.09 * k)))
    for i, (m, dx, ph) in enumerate(((ma, -0.06, 0.0), (me, 0.05, 1.3), (ma, 0.04, 2.6))):
        u = ((t * 0.6 + ph / 3.0) % 1.0)
        x = m[0][0] + FW * dx * k + FW * 0.02 * k * math.sin(t * 3 + ph); y = m[1] - FH * (0.03 + 0.10 * u) * k
        a = int(255 * NOTES[0] * min(1.0, u * 4, (1 - u) * 3))
        tl = Image.new('RGBA', lay.size); d = ImageDraw.Draw(tl)
        d.text((x, y), '♪' if i % 2 == 0 else '♫', font=f, fill=(255, 250, 235, a), stroke_width=max(1, int(4 * k)), stroke_fill=(150, 95, 50, a), anchor='mm')
        lay.alpha_composite(tl)

# 遠くの砂の丘（もう一段高く）：引きの画で見える地平線の白いぬけと点々をかくす。11話目は門でかくれていた
_HILL = [None]
def far_hills(im):
    if _HILL[0] is None:
        L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
        xs = np.linspace(0, FW, 60); hy = HORIZON * FH
        top = [(x, hy - FH * (0.016 + 0.014 * (0.5 + 0.5 * math.sin(x / FW * 5.0 + 0.4)) + 0.006 * math.sin(x / FW * 17 + 2))) for x in xs]
        d.polygon(top + [(FW, hy + FH * 0.01), (0, hy + FH * 0.01)], fill=(200, 170, 128, 255))
        d.line(top, fill=(160, 126, 90, 180), width=max(1, int(FW * 0.002)))
        _HILL[0] = L
    im.alpha_composite(_HILL[0])
def waste_ground12(im):
    far_hills(im); waste_ground(im)

_C9b = compose9
def compose12(**kw):
    """荒れ地に岩。ふたりは岩かげ。門・番の機械・命の木・落ち葉・蛇はなし"""
    global world_bg_para, far_trees, grass, sprouts, put_tree, props9, TREE_WIDE_DX
    saved = world_bg_para, far_trees, grass, sprouts, put_tree, props9, TREE_WIDE_DX
    p9 = props9
    world_bg_para = world_bg_waste; far_trees = lambda im: None; grass = waste_ground12
    sprouts = lambda *a, **k: None; put_tree = put_rock; TREE_WIDE_DX = 0.0
    def _p(s=None, t=0.0, leaf=None):
        f = p9(None, t, None)
        def g(lay, ma, me):
            f(lay, ma, me)
            if ROCK_ON[0]: rock_shade(lay)
            put_notes(lay, ma, me, t)
        return g
    props9 = _p
    try:
        return _C9b(**kw)
    finally:
        world_bg_para, far_trees, grass, sprouts, put_tree, props9, TREE_WIDE_DX = saved


# ---- コートをぬぐ（9）：まろさん「アダモのコート完全にぬげていいや」→ コートは足もとにばさっと落ちている ----
COAT_OPEN = [0.0]            # 1：ぬいだ（アダモは coat=False で描き、コートは足もとの地面に）
def put_coat_a(lay, ma):
    x0, y0, c = coat_a_box(ma)
    if COAT_OPEN[0] <= 0: lay.alpha_composite(c, (x0, y0)); return
    k = COAT_SC[0]; w = int(c.width * 1.05); h = int(c.height * 0.38)                  # ぺしゃんこにつぶして、横にたおす
    f = c.resize((w, h), Image.LANCZOS).rotate(4, expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(f, (int(ma[0][0] - FW * 0.16 * k - f.width / 2), int(FH * TREE_FEET - f.height * 0.8)))

# ---- 12話目の静止画 ----
ZR = (2.1, 0.55, 0.76)                 # 岩かげ（11話目の門の前と同じ寄り）
ZH = (2.6, 0.57, 0.66)                 # ふたりの顔に寄る
ZW = (1.5, 0.48, 0.70)                 # 向こうから歩いてくる（岩は出さない）
AX = dict(**CA)
def A(expr='futsu', **k): return dict(expr=expr, **dict(CA, **k))
def E(expr='futsu', **k): return dict(expr=expr, **dict(CEF, **k))
P_EVE = (-150, -15, 0)                 # イヴルを指さす（10話目の蛇を指す角度）
G12 = dict(t=1.0, glow=0.0, mood='heijou')
BEATS12 = [
  ('0 トボトボ', dict(ROCK=False, NOTES=1.0), dict(zoom=ZW, eve_kw=E('warai', **depth(0.755, 0.53, BASE_E), legR=(-14, 0, 0), legL=(16, 0, 0), rot=-5),
                 adamo_kw=A('oowarai', **depth(0.76, 0.44, BASE_A), legR=(18, 0, 0), legL=(-14, 0, 0), rot=-4), **G12)),
  ('1 ……なに？', {}, dict(zoom=ZR, eve_kw=E('futsu', rot=-4), adamo_kw=A('futsu', dx=0.08, rot=12), etext='……なに？', **G12)),
  ('2 どうなってるの？', {}, dict(zoom=ZR, eve_kw=E('akire'), adamo_kw=A('konwaku', dx=0.04, rot=-8), atext='イヴルは、どうなってるの？', **G12)),
  ('3 いいにおい', {}, dict(zoom=ZH, eve_kw=E('futsu'), adamo_kw=A('futsu', dx=0.10, dy=-0.22, rot=14), atext='……いいにおい', **G12)),
  ('4 くすぐったい', {}, dict(zoom=ZR, eve_kw=E('kusuguttai', rot=6), adamo_kw=A('futsu', dx=0.03, arm_out=P_EVE), etext='く、くすぐったい', **G12)),
  ('5 この中は？', {}, dict(zoom=ZR, eve_kw=E('odoroki'), adamo_kw=A('futsu', dx=0.05, arm_out=(-160, -40, 0)), atext='この中は？', **G12)),
  ('6 だめ！', {}, dict(zoom=ZR, eve_kw=E('ikari', blush=1.0, rot=-6), adamo_kw=A('odoroki', dx=-0.02, rot=-10), etext='だめ！', **G12)),
  ('7 なんで？', {}, dict(zoom=ZR, eve_kw=E('ikari', blush=1.0, tilt=-12), adamo_kw=A('konwaku'), atext='なんで？', **G12)),
  ('8 ……なんでも', {}, dict(zoom=ZH, eve_kw=E('akire', blush=1.0, tilt=-14), adamo_kw=A('futsu'), etext='……なんでも', **G12)),
  ('9 ぼくは、いいよ', dict(COAT_OPEN=1.0), dict(zoom=ZR, eve_kw=E('odoroki', blush=0.6), adamo_kw=A('oowarai', coat=False), atext='ぼくは、いいよ', **G12)),
  ('10 見せなくていい！', dict(COAT_OPEN=1.0), dict(zoom=ZR, eve_kw=E('odoroki', blush=1.0, armR=(-120, -110, -20), armL=(-120, -110, -20), front=True), adamo_kw=A('futsu', coat=False), etext='見せなくていい！', **G12)),
]
def set12(ROCK=True, NOTES=0.0, COAT_OPEN=0.0):
    ROCK_ON[0] = ROCK; globals()['NOTES'][0] = NOTES; globals()['COAT_OPEN'][0] = COAT_OPEN

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if '--check' in sys.argv:        # 岩かげの確認用：引き、寄り
        a = compose12(t=1.0, glow=0.0, mood='heijou', eve_kw=dict(expr='futsu', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        b = compose12(zoom=ZOOM_OUT, t=1.0, glow=0.0, mood='heijou', eve_kw=dict(expr='futsu', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        c = Image.new('RGB', (FW * 2 + 20, FH), (40, 40, 46)); c.paste(a, (0, 0)); c.paste(b, (FW + 20, 0))
        c.save(os.path.join(OUT, 'rock_check.png')); print('ok')
    else:
        only = [a for a in sys.argv if a.startswith('--only=')]
        sel = [int(x) for x in only[0][7:].split(',')] if only else None
        shots = []
        for k, (name, g, kw) in enumerate(BEATS12):
            if sel is not None and k not in sel: continue
            set12(**g)
            im = compose12(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
        set12()
        cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
        f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
        for k, (name, im) in enumerate(shots):
            x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
            d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
        sheet.save(os.path.join(OUT, 'ep12_sheet.png')); print('ok')
