"""20話目「にせの光」の絵（夕方の岩かげの前）。19話目の ep19_render.py を使う。
使い方: python ep20_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  イヴルがひとりで空を見る → 緑っぽい光（ヘビのにせもの）→ 「らくえんに、もどしてやるのである」→ アダモ「そんな色だったっけ？」
  → 「……さあね」→ 光がぷつっと消えて、岩の上でヘビのしっぽが引っこむ
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep19_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

# ---- 夕方：あたたかく、少し暗く（夜の grade に足す）
EVENING = [0.0]
_grade14 = grade
def grade(im):
    im = _grade14(im); e = EVENING[0]
    if e <= 0: return im
    a = np.array(im.convert('RGB')).astype(np.float32)
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    ev = a * (np.array([0.96, 0.82, 0.80]) - 0.15 * yy) + np.array([14, 2, 22])        # 少し暗く、うすむらさき
    return Image.fromarray(np.clip(a * (1 - e) + ev * e, 0, 255).astype(np.uint8))

# ---- にせの光：ヘビの色（緑っぽい）。ゴッドンの光とまちがえそうで、少しちがう
MOODS['nise'] = dict(MOODS['heijou'], col=(170, 235, 140))

# ---- ヘビのしっぽ：岩の上（画面の上のはし）から、しっぽだけ垂れている。頭は画面の外
TAIL20 = [0.0]                          # 1＝垂れている、0＝引っこんだ
def put_tail(im, t=0.0):
    e = TAIL20[0]
    if e <= 0.001: return
    d = (1 - e) * 0.32
    xy = [(0.20 + 0.010 * math.sin(t * 3 + k * 0.8) * k / 7, y - d) for k, y in enumerate((-0.30, -0.20, -0.10, -0.02, 0.06, 0.13, 0.19, 0.24))]
    L = Image.new('RGBA', (FW, FH * 2))                                  # 頭が画面の上の外なので、上にのばした板に描いて切りとる
    put_snake(L, head=xy[0], pts=[(x * FW, (y + 1) * FH) for x, y in xy], expr='futsu')
    im.alpha_composite(L.crop((0, FH, FW, FH * 2)))

# ---- にせの光：空から緑っぽい光。文字も緑（夕方の色をかけたあとに描く）
def put_nise(im, g, t=0.0):
    if g <= 0: return
    a = np.array(im).astype(np.float32); yy = np.linspace(1, 0, a.shape[0])[:, None, None] ** 1.5
    k = 0.30 * g * yy; a[..., :3] = a[..., :3] * (1 - k) + np.array([150, 235, 130]) * k     # 上から緑がかる
    im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for k in range(6):
        r = FW * (0.25 + 0.18 * k)
        d.ellipse((FW * 0.5 - r, -r * 0.9, FW * 0.5 + r, r * 0.9), fill=(170, 245, 150, int(40 * g)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.05)))

def compose20(evening=0.7, tail=0.0, **kw):
    EVENING[0] = evening; TAIL20[0] = tail
    gt = kw.pop('gtext', None); gs = kw.pop('gsize', 0.075)
    im = compose19(**dict(kw, glow=0.0))                                 # ゴッドンの光は使わない（ゴッドンは出ない）
    if kw.get('mood') == 'nise': put_nise(im, kw.get('glow', 0.0), kw.get('t', 0.0))
    put_tail(im, kw.get('t', 0.0))
    if gt: god_text(im, gt, kw.get('mood', 'heijou'), size=gs, t=kw.get('t', 0.0))
    return im

# ---- 20話目の静止画 ----
def G20(glow=0.0, mood='heijou', **k): return dict(zoom=Z18, t=1.0, glow=glow, mood=mood, **k)
AOUT = dict(dx=3.0)                                                    # アダモはまだいない
AIN = dict(dx=-0.02)                                                   # 横から来た
PRAY = dict(armR=(-60, 95, 0), armL=(-60, 95, 0))                      # 両手をあわせる
STEP = dict(dx=0.05)
BEATS20 = [
  ('1 らくえん', dict(etext='……らくえん、いまごろどうなってるのかな', eve_kw=E('futsu', tilt=-6), adamo_kw=A('futsu', **AOUT)), 0.0),
  ('2 光（緑）', dict(glow=0.7, mood='nise', eve_kw=E('odoroki'), adamo_kw=A('futsu', **AOUT)), 0.0),
  ('3 もどしてやる', dict(glow=1.0, mood='nise', eve_kw=E('odoroki'), adamo_kw=A('futsu', **AOUT), gtext=[('イヴルよ……らくえんに、', 0.09), ('もどしてやるのである', 0.15)], gsize=0.06), 0.0),
  ('4 ほんとう！？', dict(glow=1.0, mood='nise', etext='ほんとう！？', eve_kw=E('warai', **PRAY), adamo_kw=A('futsu', **AOUT)), 0.0),
  ('5 ついてくる', dict(glow=1.0, mood='nise', eve_kw=E('uttori', **STEP), adamo_kw=A('futsu', **AOUT), gtext=[('ついてくるのである', 0.12)]), 0.0),
  ('6 そんな色？', dict(glow=0.9, mood='nise', atext='……かみさまの字、そんな色だったっけ？', eve_kw=E('futsu', **STEP), adamo_kw=A('konwaku', **AIN)), 0.0),
  ('7 さあね', dict(glow=0.6, mood='nise', eve_kw=E('odoroki', **STEP), adamo_kw=A('konwaku', **AIN), gtext=[('……さあね', 0.12)]), 0.0),
  ('8 いまの、だれ？', dict(etext='……いまの、だれ？', eve_kw=E('akire', **STEP), adamo_kw=A('konwaku', **AIN)), 0.85),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw, tail) in enumerate(BEATS20):
        if sel is not None and k not in sel: continue
        set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(DOLL18, x=0.93); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
        KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); BEAM19[0] = None; SPARK19[0] = None
        im = compose20(tail=tail, **G20(**kw)).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep20_sheet.png')); print('ok')
