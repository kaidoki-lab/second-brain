"""5話目「そそのかし」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep05_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
4話目の ep04_render.py（楽園、禁断の木と実、緑の地面、アダモの動き）をそのまま使い、蛇（tools/snake_puppet.py）とノイズを足す。
ゴッドンは出ない：光も外殻も消す（GOD_GLOW = 0）。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep04_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from snake_puppet import snake

# 大きな木（2026-12-12 まろさん「もっと大きな木がいい」）：高さを画面の0.55→1.05にし（「もっとおおきくていい」）、上は画面の外へ。実もそのぶん上へ
TREE_X = 0.52; TREE_FEET = 0.78; TREE_H = 1.05

SNAKE_K = 0.62       # 蛇の部品の倍率（2026-12-12 まろさん「へびがおおきい。イブルの顔にかさなってしまうのでちいさくていい」で0.85→0.62）
BRANCH = (0.62, 0.27)  # 蛇がからむ枝（画面の割合）

def snake_path(head, sway=0.0, t=0.0):
    """首（頭の下）から上へ曲がって枝へのぼり、枝にそって右へ。head は首の位置（画面の割合）。点は画面のピクセル"""
    hx, hy = head[0] * FW, head[1] * FH; bx, by = BRANCH[0] * FW, BRANCH[1] * FH
    w = lambda k: math.sin(t * 2.0 + k) * FW * 0.012 * sway
    q = SNAKE_K / 0.85          # 蛇を小さくしたぶん、首の下の曲がりも小さく（イヴルの顔にかからないように）
    pts = [(hx, hy), (hx + 4, hy + FH * 0.045 * q), (hx + FW * 0.06 * q, hy + FH * 0.075 * q), (hx + FW * 0.13 * q + w(0), hy + FH * 0.045 * q),
           ((hx + bx) / 2 + FW * 0.06 + w(1), (hy + by) / 2), (bx + w(2), by + FH * 0.03), (bx + FW * 0.06, by - FH * 0.005),
           (bx + FW * 0.16, by + FH * 0.01), (bx + FW * 0.24, by - FH * 0.02)]
    return pts

def put_snake(im, head=(0.50, 0.51), expr='futsu', head_rot=0.0, tongue=0.0, sway=0.0, t=0.0, pts=None):
    """蛇を描く。返り値は口（ピクセル）と頭のてっぺん（フキダシ用）"""
    pts = pts or snake_path(head, sway, t)
    k = SNAKE_K; p = [(x / k, y / k) for x, y in pts]
    img, an = snake(PARTS, p, expr=expr, head_rot=head_rot, tongue=tongue)
    img = img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)
    ox, oy = an['off'][0] * k, an['off'][1] * k
    im.alpha_composite(img, (int(ox), int(oy)))
    return (ox + an['mouth'][0] * k, oy + an['mouth'][1] * k), oy + an['top'] * k

def glitch(im, s, seed=0):
    """1話目と同じノイズ（帯のずれ、色ずれ、砂あらし、走査線）。s は強さ 0〜1"""
    if s <= 0: return im
    rg = np.random.default_rng(seed)
    a = np.array(im.convert('RGB')).astype(np.float32)
    for _ in range(int(6 + 10 * s)):
        y0 = rg.integers(0, FH); h = rg.integers(8, 120); dx = int(rg.normal(0, 90 * s))
        a[y0:y0 + h] = np.roll(a[y0:y0 + h], dx, axis=1)
    sh = int(18 * s); a[..., 0] = np.roll(a[..., 0], sh, 1); a[..., 2] = np.roll(a[..., 2], -sh, 1)
    st = rg.random((FH // 4, FW // 4)).astype(np.float32)
    st = np.array(Image.fromarray((st * 255).astype(np.uint8)).resize((FW, FH), Image.NEAREST)).astype(np.float32)[..., None]
    a = a * (1 - 0.65 * s) + st * 0.65 * s
    a[::4] *= 1 - 0.35 * s
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def compose5(t, snake_kw=None, adamo_kw=None, eve_kw=None, atext=None, etext=None, stext=None,
             fruit='tree', fruit_at=None, noise=0.0, drool_on=False):
    """fruit：'tree'（木になっている）、'air'（落ちている途中、fruit_at の位置）、'eve'（イヴルの口もと）"""
    global sprouts, world_bg
    _orig = sprouts
    def _sp(im, *a, **k):
        far_trees(im); grass(im); _orig(im, *a, **k)
        r = put_tree(im, 1.0)
        if fruit == 'tree': put_fruit(im, r[0], 1.0, 1.0, t)
    sprouts = _sp; world_bg = world_bg_para
    try:
        im = compose3(t, 'heijou', glow=GOD_GLOW, adamo_kw=None, eve_kw=None)
    finally:
        sprouts = _orig; world_bg = _world_bg_orig
    me = put_eve(im, **(eve_kw or dict(expr='futsu')))
    ak = dict(adamo_kw or dict(expr='futsu')); ak.setdefault('arms', 'L')
    ma = put_adamo4(im, **ak)
    if drool_on: drool(im, ma[0])
    ms = put_snake(im, t=t, **snake_kw) if snake_kw is not None else None
    if fruit == 'air' and fruit_at: put_fruit(im, (fruit_at[0] * FW, fruit_at[1] * FH), 1.0, 1.2, t)
    if fruit == 'eve': put_fruit(im, (me[0][0] + FW * 0.02, me[0][1] - FW * 0.02), 0.9, 1.0, t)
    light_motes(im, t, amt=0.6)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))   # 長いセリフは字を小さくして画面に収める
    if atext: balloon(im, atext, ma[0], ma[1], size=bs(atext))
    if etext: balloon(im, etext, me[0], me[1], size=bs(etext))
    if stext and ms: balloon(im, stext, ms[0], ms[1], size=bs(stext))
    if noise: im = glitch(im, noise, seed=int(t * 100))
    return im

GOD_GLOW = 0.0   # ゴッドンの光と外殻：0で消える（案A。2026-12-12 まろさん「うしろにゴッドンみえてていいの？」）
S0 = dict(head=(0.50, 0.51))
BEATS5 = [
  ('1 やあ', dict(t=0.5, snake_kw=dict(head=(0.52, 0.43)), stext='やあ')),
  ('2 だれ？', dict(t=4.0, snake_kw=dict(**S0), eve_kw=dict(expr='akire'), etext='……だれ？')),
  ('3 とおりすがり', dict(t=7.0, snake_kw=dict(**S0, sway=1.0), eve_kw=dict(expr='akire'), stext='ただの、とおりすがりさ')),
  ('4 食べないのかい', dict(t=10.5, snake_kw=dict(head=(0.34, 0.45), expr='warudakumi', tongue=0.7), stext='その実、食べないのかい？')),
  ('5 食べるなって', dict(t=14.0, snake_kw=dict(head=(0.42, 0.50), expr='futsu'), etext='食べるなって')),
  ('6 どうして？', dict(t=17.0, snake_kw=dict(**S0, head_rot=14), stext='どうして？')),
  ('7 そういうこと', dict(t=19.5, snake_kw=dict(**S0, expr='akire'), eve_kw=dict(expr='akire'), etext='……そういうことになってるって')),
  ('8 ははっ', dict(t=23.5, snake_kw=dict(**S0, expr='oowarai', sway=1.6), eve_kw=dict(expr='akire'),
                  stext='ははっ。あいつ、なんにも知らないのさ')),
  ('9 食べれば', dict(t=27.5, snake_kw=dict(head=(0.55, 0.47), expr='warudakumi', tongue=0.8), eve_kw=dict(expr='warudakumi'),
                    stext='食べれば、わかるよ')),
  ('10 うまそう', dict(t=31.0, snake_kw=dict(**S0, expr='warudakumi'), adamo_kw=dict(expr='hoshigaru', armL=(-170, -20, 0)),
                     atext='うまそう', drool_on=True)),
  ('11 つつく', dict(t=33.5, snake_kw=dict(head=(0.27, 0.37), expr='warudakumi'), fruit='air', fruit_at=(0.42, 0.36),
                   eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='odoroki'))),
  ('12 いただきます', dict(t=36.0, snake_kw=dict(**S0, expr='warudakumi', tongue=0.6), fruit='eve', eve_kw=dict(expr='warudakumi'),
                       adamo_kw=dict(expr='odoroki'), etext='……いただきます', noise=0.25)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS5):
        if sel and k + 1 not in sel: continue
        im = compose5(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep05_sheet.png')); print('ok')
