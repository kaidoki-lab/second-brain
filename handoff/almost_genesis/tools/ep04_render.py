"""4話目「きんだんのくだもの」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep04_render.py 部品フォルダ 出力フォルダ [--scale 0.5]
3話目の ep03_render.py をそのまま使い、禁断の木（parts/tree.png）と禁断の実（parts/forbidden_fruit.png）を足す。
木は二人の後ろに大きく立つ。実は左の大きな葉の下（アダモの頭の上）にぶらさがり、コードで金色に光らせる。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep03_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from PIL import ImageFilter

TREE = Image.open(os.path.join(PARTS, 'tree.png')).convert('RGBA')
FRUIT = Image.open(os.path.join(PARTS, 'forbidden_fruit.png')).convert('RGBA')
TREE_X = 0.52; TREE_FEET = 0.78; TREE_H = 1.05       # 木の根もとと高さ（画面の割合）。2026-12-12 まろさん「もっとおおきくていい」「四話目もつくりなおし」で 0.45/0.74/0.55 から変更（5話目と同じ）
FRUIT_AT = (0.29, 0.49)                              # 木の絵の中で、実がぶらさがる所（左の大きな葉の下。アダモの頭の上）
FRUIT_W = 0.10                                       # 実の幅（画面の割合）

def put_tree(im, grow=1.0, sway=0.0):
    """grow：0〜1で根もとから伸びる。返り値は実の位置（ピクセル）と、実の大きさの倍率。"""
    if grow <= 0: return None
    th = int(FH * TREE_H * grow); tw = int(TREE.width * th / TREE.height)
    tr = TREE.resize((max(tw, 1), max(th, 1)), Image.LANCZOS)
    if sway: tr = tr.rotate(sway, center=(tw // 2, th), resample=Image.BICUBIC)
    x = int(FW * TREE_X - tw / 2); y = int(FH * TREE_FEET - th)
    im.alpha_composite(tr, (x, y))
    return (x + tw * FRUIT_AT[0], y + th * FRUIT_AT[1]), grow

def put_fruit(im, pos, k=1.0, glow=1.0, t=0.0, swing=0.0):
    """実を枝の先にぶらさげ、内側から金色に光らせる。glow は光の強さ。"""
    w = int(FW * FRUIT_W * k); h = int(FRUIT.height * w / FRUIT.width)
    fr = FRUIT.resize((max(w, 1), max(h, 1)), Image.LANCZOS)
    if swing: fr = fr.rotate(swing, center=(w // 2, 0), resample=Image.BICUBIC, expand=False)
    x = int(pos[0] - w / 2); y = int(pos[1] - h * 0.08)
    if glow > 0:
        pul = 0.85 + 0.15 * math.sin(t * 3.1)
        r = int(w * 1.8); size = r * 2
        yy, xx = np.mgrid[-r:r, -r:r] / r
        d = np.sqrt(xx ** 2 + yy ** 2)
        a = np.clip(1 - d, 0, 1) ** 1.6 * 0.95 * glow * pul
        halo = np.zeros((size, size, 4), np.uint8); halo[..., 0] = 255; halo[..., 1] = 220; halo[..., 2] = 90
        halo[..., 3] = (a * 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(halo), (x + w // 2 - r, y + h // 2 - r))
    im.alpha_composite(fr, (x, y))
    if glow > 0:   # 実そのものも少し明るく
        lit = fr.copy(); arr = np.array(lit).astype(np.float32)
        arr[..., :3] = np.clip(arr[..., :3] * (1 + 0.25 * glow), 0, 255); arr[..., 3] *= 0.45 * glow
        im.alpha_composite(Image.fromarray(arr.astype(np.uint8)), (x, y))
    return (x + w / 2, y + h / 2)

def drool(im, mouth):
    """アダモのよだれ（水色のしずく）"""
    d = ImageDraw.Draw(im); x, y = mouth; s = FW * 0.012
    d.ellipse([x + s * 0.3, y + s * 0.6, x + s * 1.5, y + s * 2.2], fill=(170, 215, 240, 230), outline=(90, 140, 175, 255), width=2)

# ---- 楽園っぽさ（2026-12-11 まろさん「もう少し楽園っぽくしたい」→「奥に木や茂み」「明るい空と光の粒」） ----
# 空：上は少し明るい水色、地平線の近くはあたたかい桃色がかった黄色にする
SKY_PARA = paper((0, 0, 0), amp=3) + _grad((120, 170, 222), (250, 222, 188), 0, HORIZON)
# 地面：楽園らしく草の緑にする（2026-12-12 まろさん「地面が茶色すぎるか？」→ Claude案。4話目だけ）
LAND_PARA = paper((0, 0, 0), amp=7, seed=5) + _grad((150, 182, 92), (92, 132, 62), HORIZON, 1.0)
def world_bg_para(sky, land):
    global SKY, LAND
    _s, _l = SKY, LAND; SKY, LAND = SKY_PARA, LAND_PARA
    try: return _world_bg_orig(sky, land)
    finally: SKY, LAND = _s, _l

_GRASS = None
def grass(im):
    """草の葉：地面に短い線をたくさん描く（奥ほど小さく、淡く）。一度だけ作って使い回す"""
    global _GRASS
    if _GRASS is None:
        g = Image.new('RGBA', (FW, FH)); d = ImageDraw.Draw(g); rng = np.random.default_rng(21)
        for i in range(1400):
            y = FH * (HORIZON + 0.01 + (1 - HORIZON - 0.01) * rng.random() ** 0.8); x = FW * rng.random()
            depth = (y / FH - HORIZON) / (1 - HORIZON); L = FH * (0.006 + 0.016 * depth) * rng.uniform(0.6, 1.2)
            c = [(80, 128, 52), (112, 158, 66), (160, 196, 100), (70, 112, 48)][rng.integers(4)]
            for k in (-1, 0, 1):
                a = math.radians(rng.uniform(-25, 25) + k * 22)
                d.line([(x, y), (x + math.sin(a) * L, y - math.cos(a) * L)], fill=c + (int(150 + 100 * depth),), width=max(1, int(1 + 3 * depth)))
        _GRASS = g
    im.alpha_composite(_GRASS)

def put_adamo4(im, sx=1.0, sy=1.0, dy=0.0, rot=0.0, dx=0.0, **kw):
    """put_adamo に、足もとを中心にした傾き（rot、度）と横のずれ（dx）を足したもの。アダモにも動きを（2026-12-12 まろさん）"""
    a, an = adamo(PARTS, **kw)
    s = FH * ADAMO_H / 1100
    a = a.crop((0, 0, a.width, an['feet']))
    w, h = int(a.width * s * sx), int(a.height * s * sy)
    x0, y0 = int(FW * (ADAMO_X + dx) - an['cx'] * s * sx), int(FH * ADAMO_FEET - h + FH * dy)
    a = a.resize((w, h), Image.LANCZOS)
    mouth = (x0 + an['mouth'][0] * s * sx, y0 + an['mouth'][1] * s * sy); top = y0 + an['top'] * s * sy
    if rot:
        px, py = an['cx'] * s * sx, h
        a = a.rotate(rot, resample=Image.BICUBIC, center=(px, py))
        r = math.radians(rot); mx, my = mouth[0] - (x0 + px), mouth[1] - (y0 + py)
        mouth = (x0 + px + mx * math.cos(r) + my * math.sin(r), y0 + py - mx * math.sin(r) + my * math.cos(r))
        top = mouth[1] - (an['mouth'][1] - an['top']) * s * sy
    im.alpha_composite(a, (x0, y0))
    return mouth, top
_world_bg_orig = world_bg

def _far(img, k):
    """遠くの木は、空の色に少し溶かして淡くする"""
    arr = np.array(img).astype(np.float32)
    arr[..., :3] = arr[..., :3] * (1 - k) + np.array([205, 222, 200], np.float32) * k
    return Image.fromarray(arr.astype(np.uint8))
_BUSH = TREE.crop((0, 0, TREE.width, int(TREE.height * 0.52)))   # 木の葉の所だけを茂みに使う
# 奥の木と茂み：（x、高さ、左右反転、淡さ、種類）。地平線の上に並べる
FAR = [(0.05, 0.15, True, 0.38, 't'), (0.20, 0.07, False, 0.30, 'b'), (0.33, 0.11, True, 0.42, 't'),
       (0.62, 0.08, False, 0.30, 'b'), (0.80, 0.17, False, 0.36, 't'), (0.95, 0.10, True, 0.42, 't'),
       (0.50, 0.06, True, 0.34, 'b'), (0.72, 0.06, True, 0.30, 'b')]
_FAR_CACHE = {}
def far_trees(im):
    for i, (x, h, flip, k, kind) in enumerate(FAR):
        if i not in _FAR_CACHE:
            src = TREE if kind == 't' else _BUSH
            hh = int(FH * h); ww = int(src.width * hh / src.height)
            img = src.resize((ww, hh), Image.LANCZOS)
            if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
            _FAR_CACHE[i] = _far(img, k)
        img = _FAR_CACHE[i]
        base = FH * (HORIZON + 0.012) if kind == 't' else FH * (HORIZON + 0.018)
        im.alpha_composite(img, (int(FW * x - img.width / 2), int(base - img.height)))

_DOT = None
def light_motes(im, t, n=60, amt=1.0):
    """光の粒：金色のやわらかい粒が、ゆっくり上へ漂う"""
    global _DOT
    if _DOT is None:
        r = 40; yy, xx = np.mgrid[-r:r, -r:r] / r; d = np.sqrt(xx ** 2 + yy ** 2)
        a = np.clip(1 - d, 0, 1) ** 2.5 + np.clip(1 - d * 4, 0, 1) * 0.8
        dot = np.zeros((2 * r, 2 * r, 4), np.uint8); dot[..., 0] = 255; dot[..., 1] = 236; dot[..., 2] = 160
        dot[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8); _DOT = Image.fromarray(dot)
    rng = np.random.default_rng(44)
    for i in range(n):
        x0, y0, sz, sp, ph = rng.random(), rng.random(), rng.uniform(0.45, 1.15), rng.uniform(0.012, 0.03), rng.uniform(0, 6.28)
        y = (y0 - sp * t) % 1.0
        x = x0 + 0.02 * math.sin(t * 0.8 + ph)
        tw = (0.55 + 0.45 * math.sin(t * 2.3 + ph)) * amt
        w = int(_DOT.width * sz)
        d = _DOT.resize((w, w), Image.BILINEAR)
        if tw < 1:
            arr = np.array(d); arr[..., 3] = (arr[..., 3] * max(tw, 0)).astype(np.uint8); d = Image.fromarray(arr)
        im.alpha_composite(d, (int(x * FW - w / 2), int(y * FH * 0.9 - w / 2)))

def compose4(t, mood, tree=1.0, fglow=1.0, drool_on=False, motes=1.0, **kw):
    """3話目の compose3 に、楽園の空、奥の木と茂み、禁断の木と実、光の粒を足す。
    木は空の後、芽とキャラの前に描きたいので、compose3 の sprouts と world_bg を一時的に差し替える。"""
    global sprouts, world_bg
    _orig = sprouts
    def _sp(im, *a, **k):
        far_trees(im); grass(im)
        _orig(im, *a, **k)
        r = put_tree(im, tree)
        if r and tree >= 0.999: put_fruit(im, r[0], 1.0, fglow, t)
    sprouts = _sp; world_bg = world_bg_para
    try:
        im = compose3(t, mood, **kw)
    finally:
        sprouts = _orig; world_bg = _world_bg_orig
    if drool_on and kw.get('adamo_kw') is not None:
        ad = dict(kw['adamo_kw']); ad.pop('munch', None)
        tmp = Image.new('RGBA', im.size); m = put_adamo(tmp, **ad)
        drool(im, m[0])
    if motes > 0: light_motes(im, t, amt=motes)
    return im

A1 = dict(arms='L')   # 3話目で腕を抜かれたまま
BEATS4 = [
  ('1 楽園', dict(t=0.5, mood='tokui', tree=0, adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='futsu'),
                gtext=[('楽園を', 0.33), ('つくったのである', 0.41)])),
  ('2 にょき', dict(t=5.0, mood='yorokobi', mech='mech_3_tosshutsu', emerge=1, active=0.9, tree=0.6,
                  adamo_kw=dict(expr='odoroki', **A1), eve_kw=dict(expr='futsu'))),
  ('3 なにを食べても', dict(t=9.0, mood='tokui', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='futsu'),
                        gtext=[('なにを', 0.09), ('食べてもよい', 0.15)])),
  ('4 あの実だけは', dict(t=13.0, mood='shiko', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='futsu'),
                       gtext=[('ただし、あの実だけは', 0.09), ('食べてはならぬ', 0.15)])),
  ('5 なんで？', dict(t=17.0, mood='heijou', adamo_kw=dict(expr='konwaku', **A1), eve_kw=dict(expr='futsu'), atext='なんで？')),
  ('6 そういうこと', dict(t=20.0, mood='konwaku', adamo_kw=dict(expr='konwaku', **A1), eve_kw=dict(expr='futsu'),
                       gtext=[('……そういうことに', 0.09), ('なっている', 0.15)])),
  ('7 なんで置いたの', dict(t=24.0, mood='konwaku', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='akire'),
                         etext='じゃあ、なんで置いたの？')),
  ('8 かざり', dict(t=28.0, mood='konwaku', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='akire'),
                  gtext=[('……かざりである', 0.12)])),
  ('9 うまそう', dict(t=31.0, mood='heijou', adamo_kw=dict(expr='hoshigaru', armL=(-80, 0, 0), **A1), eve_kw=dict(expr='akire'),
                    atext='うまそう', drool_on=True)),
  ('10 だめである', dict(t=34.0, mood='ikari', glow=1.2, adamo_kw=dict(expr='odoroki', **A1), eve_kw=dict(expr='akire'),
                     gtext=[('だめである', 0.12)])),
  ('11 泣く', dict(t=36.0, mood='heijou', adamo_kw=dict(expr='naki', **A1), eve_kw=dict(expr='futsu'))),
  ('12 ふーん', dict(t=38.0, mood='heijou', fglow=1.4, adamo_kw=dict(expr='naki', **A1), eve_kw=dict(expr='warudakumi'), etext='ふーん')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS4):
        if sel and k + 1 not in sel: continue
        im = compose4(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep04_sheet.png')); print('ok')
