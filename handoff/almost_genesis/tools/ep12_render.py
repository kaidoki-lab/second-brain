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
SHADE = [0.5]                # 岩かげの暗さ
def rock_rect():
    rh = FH * ROCK_H; rw = ROCK.width * rh / ROCK.height
    hx = (ROCK_HOLLOW[0] + ROCK_HOLLOW[1]) / 2
    x = FW * (TREE_X + ROCK_CX - 0.52) - rw * hx; y = FH * TREE_FEET - rh * ROCK_HOLLOW[3]   # TREE_X は門と同じ 0.52（tree_on でずれても合うように）
    return x, y, rw, rh
def put_rock(im, grow=1.0, sway=0.0):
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

_C9b = compose9
def compose12(**kw):
    """荒れ地に岩。ふたりは岩かげ。門・番の機械・命の木・落ち葉・蛇はなし"""
    global world_bg_para, far_trees, grass, sprouts, put_tree, props9, TREE_WIDE_DX
    saved = world_bg_para, far_trees, grass, sprouts, put_tree, props9, TREE_WIDE_DX
    p9 = props9
    world_bg_para = world_bg_waste; far_trees = lambda im: None; grass = waste_ground
    sprouts = lambda *a, **k: None; put_tree = put_rock; TREE_WIDE_DX = 0.0
    def _p(s=None, t=0.0, leaf=None):
        f = p9(None, t, None)
        def g(lay, ma, me):
            f(lay, ma, me); rock_shade(lay)
        return g
    props9 = _p
    try:
        return _C9b(**kw)
    finally:
        world_bg_para, far_trees, grass, sprouts, put_tree, props9, TREE_WIDE_DX = saved


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if '--check' in sys.argv:        # 岩かげの確認用：引き、寄り
        a = compose12(t=1.0, glow=0.0, mood='heijou', eve_kw=dict(expr='futsu', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        b = compose12(zoom=ZOOM_OUT, t=1.0, glow=0.0, mood='heijou', eve_kw=dict(expr='futsu', **CEF), adamo_kw=dict(expr='futsu', **CA)).convert('RGB')
        c = Image.new('RGB', (FW * 2 + 20, FH), (40, 40, 46)); c.paste(a, (0, 0)); c.paste(b, (FW + 20, 0))
        c.save(os.path.join(OUT, 'rock_check.png')); print('ok')
