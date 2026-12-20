"""19話目「ささげもの」の絵（昼の岩かげの前）。18話目の ep18_render.py（家族、羊、カブ）を使う。
使い方: python ep19_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  兄弟がカブと羊をささげる → 空の光（ゴッドン）→ 羊「わたしがつくったのである！」→ カブ「……しらないのである」→ カインコ、顔を伏せる
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep18_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
from PIL import ImageFilter

BEAM19 = [None]                         # (x, y, つよさ)：空から、そこへ光の柱
SPARK19 = [None]                        # (x, y, 0〜1)：きらきら
def put_beam(im):
    if not BEAM19[0]: return
    x, y, g = BEAM19[0]
    if g <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for k in range(5):
        w0 = FW * (0.05 + 0.03 * k); w1 = FW * (0.10 + 0.05 * k)
        d.polygon([(FW * 0.5 - w0, 0), (FW * 0.5 + w0, 0), (FW * x + w1, FH * y), (FW * x - w1, FH * y)], fill=(255, 250, 225, int(60 * g)))
        d.ellipse((FW * x - w1 * 1.1, FH * y - FW * 0.03, FW * x + w1 * 1.1, FH * y + FW * 0.03), fill=(255, 250, 225, int(30 * g)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.02)))
def put_spark(im):
    if not SPARK19[0]: return
    x, y, g = SPARK19[0]
    if g <= 0: return
    d = ImageDraw.Draw(im)
    for i in range(7):
        a = i * 2.4 + g * 3; r = FW * (0.05 + 0.025 * (i % 3)); s = FW * 0.018 * (1 - abs(0.5 - (g + i * 0.13) % 1) * 1.2)
        cx, cy = FW * x + r * math.cos(a), FH * y + r * math.sin(a) * 0.8
        d.polygon([(cx, cy - s * 2), (cx + s * 0.5, cy - s * 0.5), (cx + s * 2, cy), (cx + s * 0.5, cy + s * 0.5), (cx, cy + s * 2), (cx - s * 0.5, cy + s * 0.5), (cx - s * 2, cy), (cx - s * 0.5, cy - s * 0.5)], fill=(255, 248, 210, 230))
def compose19(**kw):
    im = compose18(**kw)
    put_beam(im); put_spark(im)
    return im

# ---- 19話目の静止画 ----
K19 = dict(x=0.36, feet=0.965); B19 = dict(x=0.63, feet=0.965)
TN = (0.43, 0.715, 6)                                                  # カインコがもちあげるカブ
SH = dict(held=True, x=0.83, feet=0.985, flip=False, rot=0, k=0.95)   # アベルンのとなりの羊（人形より手前）
SH_UP = dict(SH, feet=0.74, rot=-20)
TN_UP = (0.43, 0.62, -6)
def G19(glow=0.0, mood='heijou', **k): return dict(zoom=Z18, t=1.0, glow=glow, mood=mood, **k)
LOOK = dict(rot=-4)                                                    # 空を見上げる（かたむける）
BEATS19 = [
  ('1 みてー', dict(kt=('K', 'かみさまー！みてー！')), dict(K=dict(K19, sy=1.04, rot=-6), B=dict(B19, rot=4)), TN, SH, None, None, G19(eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'))),
  ('2 光', dict(), dict(K=dict(K19, rot=-6), B=dict(B19, rot=4)), TN, SH, (0.5, 0.80, 0.7), None, G19(0.6, 'heijou', eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'))),
  ('3 わたしがつくった', dict(), dict(K=dict(K19, rot=-4), B=dict(B19, rot=6)), TN, SH_UP, (0.83, 0.70, 1.0), (0.83, 0.66, 0.3), G19(1.0, 'yorokobi', eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), gtext=[('おお……これは、', 0.09), ('わたしがつくったのである！', 0.15)], gsize=0.055)),
  ('4 よかったね', dict(kt=('B', '……よかったね')), dict(K=dict(K19, rot=-4), B=dict(B19, rot=-6)), TN, SH, (0.83, 0.88, 0.5), (0.83, 0.88, 0.7), G19(0.6, 'yorokobi', eve_kw=E('warai', **SIT_E), adamo_kw=A('futsu'))),
  ('5 これは', dict(), dict(K=dict(K19, sy=1.03, rot=-6), B=B19), TN_UP, SH, (0.43, 0.62, 1.0), None, G19(1.0, 'konwaku', eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), gtext=[('……これは……', 0.12)])),
  ('6 しらない', dict(), dict(K=dict(K19, rot=-2), B=B19), TN, SH, (0.43, 0.72, 0.4), None, G19(0.5, 'konwaku', eve_kw=E('odoroki', **SIT_E), adamo_kw=A('konwaku'), gtext=[('……しらないのである', 0.12)])),
  ('7 ……', dict(), dict(K=dict(K19, rot=0), B=dict(B19, rot=-8)), TN, SH, None, None, G19(eve_kw=E('futsu', **SIT_E), adamo_kw=A('konwaku'))),
  ('8 顔を伏せる', dict(NI=0.25), dict(K=dict(K19, rot=-10, sy=0.96), B=dict(B19, rot=-8)), (0.42, 0.75, 20), SH, None, None, G19(eve_kw=E('futsu', **SIT_E), adamo_kw=A('konwaku'))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g, kids, tn, sheep, beam, spark, kw) in enumerate(BEATS19):
        if sel is not None and k not in sel: continue
        set14(D=dict(doll=None), NI=g.get('NI', 0.0), MO=0.0); DOLL16.update(DOLL18); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
        KIDS.clear(); KIDS.update(kids); BURST[0] = None
        TURNIP18[0] = tn; SHEEP18.clear(); SHEEP18.update(sheep); BEAM19[0] = beam; SPARK19[0] = spark
        im = compose19(**kw)
        if 'kt' in g: kid_balloon(im, *g['kt'])
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep19_sheet.png')); print('ok')
