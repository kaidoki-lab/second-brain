"""10話目「なまえ」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep10_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
9話目の ep09_render.py（引きの画、カメラで寄る、コートを着たふたり、蛇）をそのまま使い、
イヴルの頭のつぼみが咲く花（parts/prop_flower_eve.png）と、コートの前から出すアダモの片腕を足す。
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep09_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])

# ---- イヴルの頭の左のつぼみが咲く（2026-12-15 まろさん「つぼみのところをさかせてほしい」）。以後ずっと咲いたまま ----
FLOWER = Image.open(os.path.join(PARTS, 'prop_flower_eve.png')).convert('RGBA')
BLOOM_OFF, BLOOM_W = (-128.0, -278.0), 110      # 口からの位置と花のはば（イヴルの絵の座標）。左のつぼみをかくす
_eve_nobloom = eve
def eve(parts, bloom=0.0, **kw):
    """bloom：0＝つぼみのまま、1＝咲いた。1より大きいとふくらんで見える（ぽんと咲くとき）"""
    im, an = _eve_nobloom(parts, **kw)
    if bloom > 0.01:
        a = math.radians(kw.get('tilt', 0)); dx, dy = BLOOM_OFF; mx, my = an['mouth']
        x = mx + dx * math.cos(a) + dy * math.sin(a); y = my - dx * math.sin(a) + dy * math.cos(a)
        w = max(2, int(BLOOM_W * bloom)); f = FLOWER.resize((w, max(2, int(FLOWER.height * w / FLOWER.width))), Image.LANCZOS)
        f = f.rotate(kw.get('tilt', 0), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(f, (int(x - f.width / 2), int(y - f.height / 2)))
    return im, an

# ---- イヴルが照れる：ほっぺを赤くする（照れ顔の絵がないので、いまの顔に赤みを足す。Claudeが足したこと）----
BLUSH_OFF, BLUSH_R = (78.0, -30.0), 34          # 口からのほっぺの位置（左右）と大きさ（イヴルの絵の座標）
_eve_noblush = eve
def eve(parts, blush=0.0, **kw):
    im, an = _eve_noblush(parts, **kw)
    if blush > 0.01:
        a = math.radians(kw.get('tilt', 0)); mx, my = an['mouth']
        L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
        for sx in (-1, 1):
            dx, dy = sx * BLUSH_OFF[0], BLUSH_OFF[1]
            x = mx + dx * math.cos(a) + dy * math.sin(a); y = my - dx * math.sin(a) + dy * math.cos(a)
            d.ellipse((x - BLUSH_R * 1.3, y - BLUSH_R * 0.8, x + BLUSH_R * 1.3, y + BLUSH_R * 0.8), fill=(240, 110, 110, int(150 * blush)))
        L = L.filter(ImageFilter.GaussianBlur(BLUSH_R * 0.35))
        la = np.array(L); la[..., 3] = np.minimum(la[..., 3], np.array(im)[..., 3]); im.alpha_composite(Image.fromarray(la))
    return im, an

# ---- アダモ：コートの前から、残っている片腕（画面の右の腕）だけ出す。コートの上に描く ----
ARM = [None]
_put_adamo4_ep8 = put_adamo4
def put_adamo4(im, arm_out=None, **kw):
    """arm_out：腕の角度（上腕、前腕、手）。指さしの手。コートを着ていても、腕だけはコートの上に出す"""
    ma = _put_adamo4_ep8(im, **kw); ARM[0] = None
    if arm_out and kw.get('coat'):
        k2 = dict(kw); k2.pop('coat')
        A = Image.new('RGBA', im.size); B = Image.new('RGBA', im.size)
        _put_adamo4_nocoat(A, **dict(k2, arms='L', armL=arm_out, handL='hand_point')); _put_adamo4_nocoat(B, **dict(k2, arms=''))
        a, b = np.array(A).astype(np.int16), np.array(B).astype(np.int16)
        m = (np.abs(a - b).sum(-1) > 24) & (a[..., 3] > 0)
        a[..., 3] = np.where(m, a[..., 3], 0); ARM[0] = Image.fromarray(a.astype(np.uint8))
    return ma
# ---- 蛇の胴体を木のうしろに：枝から顔だけニュッと出す（2026-12-15 まろさん「胴体をきのうしろに配置して、木の枝からニュッと顔だすようにできないか？」）----
_TREE = [None]
def tree_mask():
    """木の絵（ふたりの絵の座標）の不透明なところ"""
    if _TREE[0] is None:
        c = Image.new('RGBA', (FW, FH)); put_tree(c, 1.0); _TREE[0] = np.array(c)[..., 3] > 40
    return _TREE[0]
HIDE_D = 0.07                # かくれるとき、頭が木の中へ引っこむ長さ（ぶらさがる所は上へ、幹のはしは左へ）
def put_snake_peek(lay, t, half=False, out=1.0, **kw):
    """蛇を別の板に描き、木に重なるところは消す（胴体が木のうしろ）。頭のまわりだけは木の前に残す。half：頭も木のうしろ（はしから半分のぞく）
    out：0＝木の中にかくれている、1＝出ている（動画でニュッと出し入れする）"""
    if out < 0.999:
        u = 1 - out; d = HIDE_D * u
        hx, hy = kw['head']; pts = list(kw['pts'])
        if half: kw = dict(kw, head=(hx - d, hy)); pts[0] = (pts[0][0] - d * FW, pts[0][1])
        else: kw = dict(kw, head=(hx, hy - d)); pts[0] = (pts[0][0], pts[0][1] - d * FH); pts[1] = (pts[1][0], pts[1][1] - d * FH * 0.5)
        kw['pts'] = pts
    S = Image.new('RGBA', lay.size); r = put_snake(S, t=t, **kw)
    (mx, my), top = r; cx, cy = mx, (my + top) / 2; R = FW * 0.085 * SNAKE_K / 0.62 * min(1.0, out * 1.3)
    yy, xx = np.ogrid[:lay.size[1], :lay.size[0]]
    keep = ~tree_mask() if half else (~tree_mask() | ((xx - cx) ** 2 + (yy - cy) ** 2 < R * R))   # 木に重なるところは消す（頭のまわりは残す）
    a = np.array(S); a[..., 3] = np.where(keep, a[..., 3], 0)
    if out < 0.35: a[..., 3] = (a[..., 3] * max(0.0, out / 0.35)).astype(np.uint8)   # かくれきる直前はうすく消す（木のすきまから見えないように）
    lay.alpha_composite(Image.fromarray(a))
    return r
_props9_ep9 = props9
def props9(snake_kw=None, t=0.0, leaf=((0.80, 0.92), 80, 1.6)):
    peek = bool(snake_kw and snake_kw.get('peek'))
    base = _props9_ep9(None if peek else snake_kw, t, leaf)
    def f(lay, ma, me):
        base(lay, ma, me)
        if peek: SN[0] = put_snake_peek(lay, t, **{k: v for k, v in snake_kw.items() if k != 'peek'})
        if ARM[0] is not None: lay.alpha_composite(ARM[0])      # コートの上に腕
    return f

# ---- フキダシ：蛇とアダモ（イヴルより左にいる）のフキダシは、口から左上へ出す（2026-12-15 まろさん「ヘビとアダモの台詞でイブルの顔が隠れてしまっている」） ----
EVE_LINES = {'なにしてるの', '……じゃあ、わたしは？', '……イヴル！'}   # イヴルのフキダシは、いつもの右
BAL_LEFT_X = 0.52            # 口がこれより左（画面の割合）なら、フキダシを左へ
def balloon(im, text, mouth, top, size=0.06):
    f = ImageFont.truetype(FONT, int(FW * size)); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=f); th = FW * size
    pw, ph = th * 0.8, th * 0.55; bw, bh = tw + 2 * pw, th + 2 * ph
    left = mouth[0] < FW * BAL_LEFT_X and text not in EVE_LINES
    if left: bx = max(FW * 0.04, min(FW - bw - FW * 0.04, mouth[0] - bw + FW * 0.02))
    else: bx = min(FW - bw - FW * 0.04, max(FW * 0.04, mouth[0] + FW * 0.06))
    by = top - bh - FH * 0.035
    lw = max(3, int(FW * 0.006))
    t0, t1 = (0.58, 0.78) if left else (0.22, 0.42)
    tail = [(bx + bw * t0, by + bh - lw), (bx + bw * t1, by + bh - lw), (mouth[0] - (FW * 0.01 if left else -FW * 0.03), top + FH * 0.01)]
    d.polygon(tail, fill=(255, 255, 255, 255), outline=(30, 26, 24, 255), width=lw)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh * 0.45, fill=(255, 255, 255, 255), outline=(30, 26, 24, 255), width=lw)
    d.polygon([(tail[0][0] + lw, tail[0][1] - lw * 0.5), (tail[1][0] - lw, tail[1][1] - lw * 0.5), (tail[2][0], tail[2][1] - lw * 2.2)], fill=(255, 255, 255, 255))
    d.text((bx + pw, by + ph - th * 0.08), text, font=f, fill=(30, 26, 24, 255), stroke_width=max(1, int(FW * size * BOLD)), stroke_fill=(30, 26, 24, 255))

def branch_pts(hx, hy):
    """左の枝の下から、首がまっすぐ上へ枝の中にのびる道すじ（ふたりの絵の座標、ピクセル）"""
    return [(hx * FW, hy * FH), (hx * FW, (hy - 0.03) * FH), (hx * FW + 4, 0.355 * FH), (0.28 * FW, 0.335 * FH), (0.18 * FW, 0.325 * FH), (0.08 * FW, 0.33 * FH)]
# 蛇はしゃべるたびに別の所からニュッと出る。しゃべらない間は木のうしろにかくれる（2026-12-16 まろさん「しゃべるたびに別のところからでる方が蛇のあまのじゃく感がでる？」→「おけ」）
def P(*xy): return [(x * FW, y * FH) for x, y in xy]
SPOTS = {
  'A': dict(head=(0.36, 0.43), pts=P((0.36, 0.43), (0.36, 0.40), (0.362, 0.355), (0.28, 0.335), (0.18, 0.325), (0.08, 0.33)), peek=True),   # 左の枝の下からぶらさがる
  'B': dict(head=(0.61, 0.485), pts=P((0.61,0.485),(0.58,0.50),(0.55,0.52),(0.52,0.55)), peek=True, half=True),   # 幹の右のはしから半分
  'C': dict(head=(0.80, 0.49), pts=P((0.80, 0.49), (0.80, 0.46), (0.805, 0.41), (0.84, 0.37), (0.92, 0.36)), peek=True),                    # 右の葉っぱの下からぶらさがる
}
SR = SPOTS['A']  # 10〜12：蛇はイヴルの上から見下ろす（左のつぼみが蛇の体でかくれないように）
ZE = (3.2, 0.62, 0.69)       # 12：イヴルの顔に大きく寄る（花が咲くのが見えるように）
W5 = 0.5
CA = dict(coat=True, **A1)
P_GRASS, P_TREE, P_SNAKE = (-25, -35, 0), (-100, -10, 0), (-150, -15, 0)     # 指さす腕の角度
PDX = -0.08                 # 指さすときは、アダモを少し左へ（腕がイヴルに重ならないように）
BEATS10 = [
  ('1 うまい', dict(zoom=True, t=1.5, glow=1.0, mood='heijou', snake_kw=None, eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='futsu', arm_out=P_GRASS, dx=PDX, **CA),
                 atext='これは、うまい')),
  ('2 かたい', dict(zoom=True, t=5.0, glow=1.0, mood='heijou', eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='futsu', arm_out=P_TREE, dx=PDX, **CA),
                 atext='これは、かたい')),
  ('3 ぼくは？', dict(zoom=ZS, t=8.0, glow=1.0, mood='heijou', snake_kw=dict(**SPOTS['A']), eve_kw=dict(expr='akire', **CE), adamo_kw=dict(expr='futsu', **CA),
                  stext='ぼくは？')),
  ('4 ひも', dict(zoom=ZS, t=10.5, glow=1.0, mood='heijou', snake_kw=dict(**SPOTS['A']), eve_kw=dict(expr='akire', **CE), adamo_kw=dict(expr='futsu', arm_out=P_SNAKE, dx=PDX, **CA),
               atext='ひも')),
  ('5 ……ひも', dict(zoom=ZS, t=13.0, glow=1.0, mood='heijou', snake_kw=dict(**SPOTS['B'], expr='konwaku'), eve_kw=dict(expr='akire', **CE), adamo_kw=dict(expr='futsu', **CA),
                  stext='……ひも')),
  ('6 なにしてるの', dict(zoom=True, t=16.0, glow=1.0, mood='heijou', snake_kw=None, eve_kw=dict(expr='akire', **CE),
                     adamo_kw=dict(expr='futsu', **CA), etext='なにしてるの', atext='なまえ、つけてる', ebx=0.50)),
  ('7 神は？', dict(t=19.5, glow=1.7, mood='tokui', snake_kw=None, eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='futsu', **CA),
                gtext=[('神は？', 0.09), ('神はなんであるか？', 0.15)])),
  ('8 まぶしい', dict(zoom=True, t=23.0, glow=1.7, mood='tokui', snake_kw=None, eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='konwaku', **CA),
                  atext='まぶしい')),
  ('9 明るさを下げる', dict(t=26.0, glow=0.45, mood='konwaku', snake_kw=None, eve_kw=dict(expr='akire', **CE), adamo_kw=dict(expr='futsu', **CA),
                      gtext=[('……明るさを、', 0.09), ('下げるのである', 0.15)], gsize=0.07)),
  ('10 わたしは？', dict(zoom=True, t=29.5, glow=0.6, mood='heijou', snake_kw=None, eve_kw=dict(expr='futsu', tilt=-12, **CE), adamo_kw=dict(expr='futsu', **CA),
                    etext='……じゃあ、わたしは？')),
  ('11 やわらかい', dict(zoom=True, t=33.0, glow=0.6, mood='heijou', snake_kw=None, eve_kw=dict(expr='odoroki', tilt=-12, **CE), adamo_kw=dict(expr='futsu', **CA),
                  atext='……やわらかい')),
  ('12 イヴル！', dict(zoom=ZE, t=37.0, glow=0.6, mood='heijou', snake_kw=None, eve_kw=dict(expr='uttori', tilt=-12, bloom=1.0, blush=1.0, **CE),
                   adamo_kw=dict(expr='futsu', **CA), etext='……イヴル！')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS10):
        if sel and k + 1 not in sel: continue
        im = compose9(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep10_sheet.png')); print('ok')
