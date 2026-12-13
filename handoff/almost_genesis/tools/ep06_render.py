"""6話目「つんつん」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep06_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
5話目の ep05_render.py（楽園、大きな木、蛇、ゴッドンを消す）をそのまま使い、
ふたりを近づけて、指でつつく手、転がる、アダモの一瞬の変身（モザイク）を足す。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep05_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from PIL import ImageDraw, ImageFilter

# ふたりを近づける（3話目からの位置はアダモ0.30、イヴル0.68。つつき合えるように寄せる）
ADX, EDX = 0.04, -0.05

# ---- アダモの一瞬の変身（2026-12-12 まろさん「アダモが一瞬だけ男性器のかたちになる 本当に一瞬だけ 土の部分が」→「モザイクをかける方で」）----
# 土の体の下のほうが、イヴルのほう（画面の右）へにゅっと伸びる。形が出ている間は必ずモザイクをかける
_adamo_orig = adamo
MOSAIC = 64          # モザイクの目の大きさ（アダモの部品の座標。画面では約30ピクセル）
def _clay():
    import adamo_puppet; P, J, body, F = adamo_puppet._load(PARTS)
    b = np.array(body); a = b[..., 3] > 200
    ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    return body.crop((x0 + (x1 - x0) // 4, y0 + (y1 - y0) // 2, x1 - (x1 - x0) // 4, y1 - (y1 - y0) // 8))
def adamo(parts, morph=0.0, **kw):
    can, an = _adamo_orig(parts, **kw)
    if morph <= 0 or not an: return can, an
    O_ = an['top'] - 12                       # 部品の余白
    bx, by = 170 + O_, 12 + O_                # 体の部品の左上
    L = 330 * morph; Wd = 118                 # 伸びる長さと太さ
    root = (bx + 640, by + 600)               # 体の右下から
    ang = math.radians(-28)                   # 少し上向き
    sh = Image.new('L', can.size, 0); d = ImageDraw.Draw(sh)
    ex, ey = root[0] + L * math.cos(ang), root[1] + L * math.sin(ang)
    nx, ny = -math.sin(ang) * Wd / 2, math.cos(ang) * Wd / 2
    d.polygon([(root[0] + nx, root[1] + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (root[0] - nx, root[1] - ny)], fill=255)
    r = Wd * 0.62; d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=255)
    rb = 78 * min(1, morph * 1.5)
    for k in (-1, 1): d.ellipse((root[0] - 20 - rb, root[1] + k * 55 - rb + 30, root[0] - 20 + rb, root[1] + k * 55 + rb + 30), fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    tex = _clay().resize((can.width // 3, can.height // 3))
    big = Image.new('RGBA', can.size)
    for yy in range(0, can.height, tex.height):
        for xx in range(0, can.width, tex.width): big.paste(tex, (xx, yy))
    big.putalpha(sh)
    can = can.copy(); can.alpha_composite(big)
    # モザイク：伸びた所とそのまわりを、粗い四角にする（形がはっきり見えないように）
    x0 = int(min(root[0], ex) - r - 40); x1 = int(max(root[0], ex) + r + 40)
    y0 = int(min(root[1], ey) - r - 60); y1 = int(max(root[1], ey) + rb + 140)
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(can.width, x1), min(can.height, y1)
    reg = can.crop((x0, y0, x1, y1))
    sm = reg.resize((max(1, (x1 - x0) // MOSAIC), max(1, (y1 - y0) // MOSAIC)), Image.BILINEAR)
    reg = sm.resize(reg.size, Image.NEAREST)
    a = np.array(reg); a[..., 3] = np.where(a[..., 3] > 40, 255, 0)   # 四角のふちをはっきり
    can.paste(Image.fromarray(a), (x0, y0))
    return can, an


# ---- 転がる：体ごと大きく傾けても切れないように、回した絵を広げてから置く ----
_put_adamo4_orig, _put_eve_orig = put_adamo4, put_eve
def _lay(im, pup, s, an, lie):
    cx, cy, ang = lie
    pup = pup.crop((0, 0, pup.width, an['feet'])); pup = pup.resize((int(pup.width * s), int(pup.height * s)), Image.LANCZOS)
    mo = (an['mouth'][0] * s - pup.width / 2, an['mouth'][1] * s - pup.height / 2)
    r = pup.rotate(ang, resample=Image.BICUBIC, expand=True)
    x0, y0 = int(cx * FW - r.width / 2), int(cy * FH - r.height / 2)
    im.alpha_composite(r, (x0, y0))
    a = math.radians(ang); mx = mo[0] * math.cos(a) + mo[1] * math.sin(a); my = -mo[0] * math.sin(a) + mo[1] * math.cos(a)
    m = (cx * FW + mx, cy * FH + my); return m, m[1] - FH * 0.08
def put_adamo4(im, lie=None, **kw):
    if not lie: return _put_adamo4_orig(im, **kw)
    k = {x: v for x, v in kw.items() if x not in ('sx', 'sy', 'dy', 'rot', 'dx')}
    a, an = adamo(PARTS, **k); return _lay(im, a, FH * ADAMO_H / 1100, an, lie)
def put_eve(im, lie=None, **kw):
    if not lie: return _put_eve_orig(im, **kw)
    k = {x: v for x, v in kw.items() if x not in ('sx', 'sy', 'dy', 'rot', 'dx', 'alpha')}
    e, en = eve(PARTS, **k); return _lay(im, e, EVE_PX / (en['feet'] - en['top']), en, lie)

# ---- つつく手のかたち ----
POKE_A = dict(arms='L', handL='hand_point', armL=(-75, -20, 0))     # アダモ：残った腕（画面の右）でイヴルのほうへ
POKE_E = dict(hand='hand_point', armR=(-65, -15, 0))                 # イヴル：画面の左の腕（armR）でアダモのほうへ

def compose6(t, adamo_kw=None, eve_kw=None, **kw):
    a = dict(adamo_kw or dict(expr='futsu')); a['dx'] = a.get('dx', 0) + ADX
    e = dict(eve_kw or dict(expr='futsu')); e['dx'] = e.get('dx', 0) + EDX
    return compose5(t, adamo_kw=a, eve_kw=e, **kw)

SNAKE_TOP = dict(head=(0.74, 0.30), expr='akire')    # 木の上からながめる蛇
BEATS6 = [
  ('1 ぼんやり', dict(t=1.0, noise=0.15, fruit='eve', eve_kw=dict(expr='futsu'))),
  ('2 つん', dict(t=4.5, eve_kw=dict(expr='futsu', **POKE_E), adamo_kw=dict(expr='odoroki'))),
  ('3 なに？', dict(t=7.5, adamo_kw=dict(expr='futsu'), atext='なに？')),
  ('4 べつに', dict(t=10.5, eve_kw=dict(expr='akire', tilt=-10), etext='べつに。')),
  ('5 もう一度', dict(t=13.0, eve_kw=dict(expr='warudakumi', **POKE_E), adamo_kw=dict(expr='konwaku'))),
  ('6 ひゃっ', dict(t=15.5, adamo_kw=dict(expr='futsu', **POKE_A), eve_kw=dict(expr='kusuguttai', dy=-0.02), etext='ひゃっ！')),
  ('7 おもしろい', dict(t=18.5, adamo_kw=dict(expr='oowarai', **POKE_A), atext='おもしろい。')),
  ('8 やめろ', dict(t=21.5, eve_kw=dict(expr='ikari'), etext='やめろ。')),
  ('9 つつき返す', dict(t=24.0, eve_kw=dict(expr='warudakumi', **POKE_E), adamo_kw=dict(expr='odoroki'))),
  ('10 ぽよん（モザイク）', dict(t=27.0, eve_kw=dict(expr='warai', **POKE_E), adamo_kw=dict(expr='oowarai', morph=1.0))),
  ('10b 転がる', dict(t=29.5, eve_kw=dict(expr='warai', lie=(0.58, 0.79, -82), **POKE_E), adamo_kw=dict(expr='oowarai', lie=(0.30, 0.88, 78), **POKE_A))),
  ('11 知恵を', dict(t=33.0, snake_kw=SNAKE_TOP, stext='知恵をあたえたんだけどなぁ……。',
                    eve_kw=dict(expr='kusuguttai', **POKE_E), adamo_kw=dict(expr='oowarai', **POKE_A))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS6):
        if sel and k + 1 not in sel: continue
        im = compose6(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep06_sheet.png')); print('ok')
