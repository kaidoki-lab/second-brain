"""8話目「ふく」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep08_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
7話目の ep07_render.py（引きの画：ゴッドン左上・木は右下、木のうしろにかくれる、機構を木の前に描く）をそのまま使い、
ゴッドンがつくる服（さびたバケツ、葉っぱ1枚、さびた板のコート）を足す。
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep07_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])

BUCKET = Image.open(os.path.join(PARTS, 'prop_bucket.png')).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)   # さかさまにかぶせる
LEAF = Image.open(os.path.join(PARTS, 'prop_leaf.png')).convert('RGBA')
COAT_A = Image.open(os.path.join(PARTS, 'prop_coat_adamo.png')).convert('RGBA')
COAT_E = Image.open(os.path.join(PARTS, 'prop_coat_eve.png')).convert('RGBA')   # イヴルは eve_kw の coat= で、体といっしょに描く

def put_bucket(lay, ma, drop=1.0):
    """アダモに、さかさまのバケツをかぶせる（頭から腰まで。足だけ見える）。drop：0＝上から落ちてくる途中、1＝かぶさった"""
    w = int(FW * 0.36); b = BUCKET.resize((w, int(BUCKET.height * w / BUCKET.width)), Image.LANCZOS)
    bottom = ma[0][1] + FH * 0.105 - (1 - drop) * FH * 0.35
    lay.alpha_composite(b, (int(ma[0][0] - w / 2), int(bottom - b.height)))
def put_coat_a(lay, ma):
    """アダモのコート：顔の穴から顔が見える（確認用 assets/prop_coat_adamo_check_v1.png の右の大きさ）"""
    x0, y0, c = coat_a_box(ma); lay.alpha_composite(c, (x0, y0))
def put_leaf(lay, pos, ang=0.0, k=1.0):
    """葉っぱ1枚（pos：画面の割合）"""
    w = int(FW * 0.07 * k); l = LEAF.resize((w, int(LEAF.height * w / LEAF.width)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(l, (int(pos[0] * FW - l.width / 2), int(pos[1] * FH - l.height / 2)))

def zoom_to(im, z, cx, cy):
    """カメラで寄る（z倍、画面の割合で中心 cx, cy）。はしは画面の外に出ない"""
    w, h = FW / z, FH / z
    x0 = min(max(cx * FW - w / 2, 0), FW - w); y0 = min(max(cy * FH - h / 2, 0), FH - h)
    T = lambda m: (((m[0][0] - x0) * z, (m[0][1] - y0) * z), (m[1] - y0) * z) if m else None
    return im.transform((FW, FH), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC), T

def compose8(zoom=False, gtext=None, gsize=0.075, atext=None, etext=None, ebx=0.0, mood='heijou', t=0.0, **kw):
    """compose7 に、カメラで寄る（zoom）を足したもの。寄るときは、文字とフキダシを寄ったあとに描く（大きくならないように）"""
    if not zoom: return compose7(t=t, mood=mood, gtext=gtext, gsize=gsize, atext=atext, etext=etext, ebx=ebx, **kw)
    im = compose7(t=t, mood=mood, **kw).convert('RGBA'); ma, me = LAST
    im, T = zoom_to(im, *ZOOM); ma, me = T(ma), T(me)
    if gtext: god_text(im, gtext, mood, size=gsize, t=t)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    if atext: balloon(im, atext, cl(ma), max(ma[1], FH * 0.22), size=bs(atext))
    if etext: balloon(im, etext, cl(me), (FH * ebx if ebx else max(me[1], FH * 0.22)), size=bs(etext))
    return im
ZOOM = (1.7, 0.62, 0.80)     # ふたりに寄る（引きの画の右下）

def props(bucket=False, coatA=False, leaf=None):
    def f(lay, ma, me):
        if coatA: put_coat_a(lay, ma)
        if bucket: put_bucket(lay, ma, 1.0 if bucket is True else bucket)
        if leaf: put_leaf(lay, *leaf)
    return f

_adamo_nocoat = adamo
def adamo(parts, coat=False, **kw):
    """coat=True：コートを着ている。腕はコートの中なので描かない（頭は put_adamo4 でコートの形に合わせてかくす）
    2026-12-14 まろさん「アダモスーツからはみだしてるな」→ 頭と腕をかくす"""
    return _adamo_nocoat(parts, **(dict(kw, arms='') if coat else kw))
def coat_a_box(ma):
    """アダモのコートの位置（左、上）と絵（put_coat_a と同じ）"""
    w = int(FW * 0.322); c = COAT_A.resize((w, int(COAT_A.height * w / COAT_A.width)), Image.LANCZOS)
    return int(ma[0][0] - w / 2), int(ma[0][1] - FH * 0.025 - c.height * 0.24), c
_put_adamo4_nocoat = put_adamo4
def put_adamo4(im, **kw):
    """コートを着ているときは、アダモをいったん別の板に描き、コートの形の外にはみ出たところ（頭のかど）を消してから重ねる。
    コートの下（足）はそのまま。2026-12-14 まろさん「頭が垂直にきれていて」「かどがでてる」"""
    if not kw.get('coat'): return _put_adamo4_nocoat(im, **kw)
    tmp = Image.new('RGBA', im.size); ma = _put_adamo4_nocoat(tmp, **kw)
    x0, y0, c = coat_a_box(ma)
    m = Image.new('L', im.size, 0); from scipy.ndimage import binary_fill_holes
    sil = Image.fromarray((binary_fill_holes(np.array(c.getchannel('A')) > 128) * 255).astype(np.uint8))   # 顔の穴は埋める
    m.paste(sil.filter(ImageFilter.MinFilter(5)), (x0, y0))
    m.paste(255, (0, y0 + int(c.height * 0.85), im.size[0], im.size[1]))
    a = np.array(tmp); a[..., 3] = (a[..., 3].astype(np.uint16) * np.array(m) // 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(a)); return ma

W5 = 0.5                     # 引きの画（ゴッドンが出ている間ずっと）
CE = dict(coat=COAT_E)
BEATS8 = [
  ('1 のぞく', dict(t=1.5, glow=1.0, mood='heijou', eve_kw=dict(expr='odoroki', **PEEK_E), adamo_kw=dict(expr='konwaku', **A1, **PEEK_A), hide=True, wide=W5)),
  ('2 服がいる', dict(t=4.5, glow=1.0, mood='shiko', eve_kw=dict(expr='odoroki', **PEEK_E), adamo_kw=dict(expr='konwaku', **A1, **PEEK_A), hide=True, wide=W5,
                    gtext=[('……ふむ。', 0.09), ('服がいるのである', 0.15)])),
  ('3 ふく？', dict(t=7.0, glow=1.0, mood='heijou', eve_kw=dict(expr='futsu', **PEEK_E), adamo_kw=dict(expr='futsu', **A1, **PEEK_A), hide=True, wide=W5, etext='ふく？')),
  ('4 じぇねる', dict(t=10.0, glow=1.2, mood='tokui', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='odoroki', **A1), wide=W5,
                    gtext=[('着るものである。', 0.09), ('ちょっと、じぇねるのである', 0.15)], gsize=0.065)),
  ('5 ジェネっ！！（バケツ）', dict(zoom=True, t=14.0, glow=1.4, mood='yorokobi', mech='mech_6_hoshutsu', emerge=1.0, active=1.0, eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='futsu', **A1), wide=W5,
                    gtext=[('ジェネっ！！', 0.12)], atext='……くらい', extra=props(bucket=True))),
  ('6 ちいさい', dict(zoom=True, t=18.0, glow=1.2, mood='konwaku', mech='mech_6_hoshutsu', emerge=1.0, active=0.9, eve_kw=dict(expr='akire'), adamo_kw=dict(expr='futsu', **A1), wide=W5,
                   gtext=[('……ちがったのである', 0.09), ('ジェネっ！！', 0.15)], etext='ちいさい', ebx=0.93, extra=props(bucket=True, leaf=((0.66, 0.70), 25, 1.8)))),
  ('7 あったかい', dict(zoom=True, t=23.0, glow=1.8, mood='yorokobi', mech='mech_6_hoshutsu', emerge=1.0, active=1.0, eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(coat=True, expr='futsu', **A1), wide=W5,
                     gtext=[('ジェネっ！！', 0.12)], gsize=0.10, atext='……あったかい', extra=props(coatA=True, leaf=((0.80, 0.92), 80, 1.6)))),
  ('8 神の服', dict(t=27.0, glow=1.2, mood='tokui', mech='mech_4_kaiho', emerge=1.0, active=0.8, eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(coat=True, expr='futsu', **A1), wide=W5,
                  gtext=[('神の服である。', 0.09), ('ありがたく着るのである', 0.15)], gsize=0.065, extra=props(coatA=True, leaf=((0.80, 0.92), 80, 1.6)))),
  ('9 で、あんたは？', dict(zoom=True, t=31.0, glow=1.0, mood='heijou', mech='mech_4_kaiho', emerge=1.0, active=0.8, eve_kw=dict(expr='akire', tilt=12, **CE), adamo_kw=dict(coat=True, expr='futsu', **A1), wide=W5,
                      etext='……で、あんたは？', extra=props(coatA=True, leaf=((0.80, 0.92), 80, 1.6)))),
  ('10 はずかしくない', dict(t=34.5, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='akire', **CE), adamo_kw=dict(coat=True, expr='futsu', **A1), wide=W5,
                       gtext=[('か、神は、', 0.09), ('はずかしくないのである', 0.15)], gsize=0.065, extra=props(coatA=True, leaf=((0.80, 0.92), 80, 1.6)))),
  ('11 みるなって言った', dict(zoom=True, t=37.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='akire', **CE), adamo_kw=dict(coat=True, expr='futsu', **A1), wide=W5,
                         etext='さっき、みるなって言った', extra=props(coatA=True, leaf=((0.80, 0.92), 80, 1.6)))),
  ('12 バッ', dict(t=39.5, glow=1.0, mood='error', mech='mech_1_shuno', emerge=0.08, active=0.8, eve_kw=dict(expr='akire', **CE), adamo_kw=dict(coat=True, expr='futsu', **A1), wide=W5,
                 extra=props(coatA=True, leaf=((0.80, 0.92), 80, 1.6)))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS8):
        if sel and k + 1 not in sel: continue
        im = compose8(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep08_sheet.png')); print('ok')
