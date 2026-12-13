"""6話目「つんつん」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep06_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
5話目の ep05_render.py（楽園、大きな木、蛇、ゴッドンを消す）をそのまま使い、
ふたりを近づけて、指でつつく手、転がる、アダモの一瞬の変身（頭がふくらんで上に伸びる）を足す。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep05_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from PIL import ImageDraw, ImageFilter

# ふたりを近づける（3話目からの位置はアダモ0.30、イヴル0.68。つつき合えるように寄せる）
ADX, EDX = 0.04, -0.05

# ---- アダモの一瞬の変身（2026-12-12 まろさん「アダモが一瞬だけ男性器のかたちになる 本当に一瞬だけ 土の部分が」→「モザイクをかける方で」→ 2026-12-13「モザイクじゃなくて頭がふくらんで上に伸びるようにできない？」）----
# 頭（土の体）がふくらんで上に伸びる。モザイクはやめた（2026-12-13 まろさん）
_adamo_orig = adamo
def _clay():
    import adamo_puppet; P, J, body, F = adamo_puppet._load(PARTS)
    b = np.array(body); a = b[..., 3] > 200
    ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    return body.crop((x0 + (x1 - x0) // 4, y0 + (y1 - y0) // 2, x1 - (x1 - x0) // 4, y1 - (y1 - y0) // 8))
PAD = 900            # 上に伸びるぶん、部品の絵を上に広げる
def adamo(parts, morph=0.0, **kw):
    """morph：0〜1。土の体（頭）が、ぷくっとふくらんでから、上へにゅーっと伸びる。てっぺんは丸くふくらみ、まんなかは少し細い
    2026-12-13 まろさん「アダモ変形するの頭の部分にしたい」→「モザイクじゃなくて頭がふくらんで上に伸びるようにできない？」"""
    if morph <= 0: return _adamo_orig(parts, **kw)
    import adamo_puppet
    P, J, body, F = adamo_puppet._load(parts)
    adamo_puppet._cache[parts] = (P, J, Image.new('RGBA', body.size), F)      # 土の体を消して、手足だけ描く
    try: can0, an = _adamo_orig(parts, **dict(kw, face=False))
    finally: adamo_puppet._cache[parts] = (P, J, body, F)
    O_ = an['top'] - 12; bx, by = 170 + O_, 12 + O_; bw, bh = body.size
    # 土の体（顔はあとで乗せる）
    hb = body.copy(); expr = kw.get('expr', 'futsu')
    # ふくらむ（0〜0.35）→ 伸びて形になる（0.35〜1）
    sw = 1 + 0.18 * min(1, morph / 0.35)
    st = max(0.0, (morph - 0.35) / 0.65); st = st * st * (3 - 2 * st)
    nh = int(bh * (1 + 1.0 * st))
    capH, capW, shW = bh * 0.66, bw * 1.30, bw * 0.62        # 形：大きくふくらんだ丸い先、くびれ、太い棒（2026-12-13 まろさん「あたまのさきをふくらませてほしい」）
    def target(y):                                            # y：上からのピクセル。幅（ピクセル）を返す
        c = capH * 0.52; r = capH * 0.52
        if y < capH:
            w = capW * math.sqrt(max(0.0, 1 - ((y - c) / r) ** 2))   # まるい玉
            return max(w, shW) if y > c else w
        v = (y - capH) / (nh - capH)
        return shW + (bw * sw - shW) * max(0.0, (v - 0.75) / 0.25) ** 2      # 足もとに向かって元の幅にもどる
    src = np.array(hb); a_src = src[..., 3] > 128
    W2 = int(max(bw * sw, capW) * 1.08) + 2; out = np.zeros((nh, W2, 4), np.uint8)
    ys_src = np.nonzero(a_src.any(1))[0]
    for y in range(nh):
        u = y / nh
        sy0 = min(bh - 1, int(u * bh))                                  # ふくらむだけのとき
        sy1 = int(bh * (0.28 + 0.6 * (y / nh)))                         # 形のとき：体のまんなかの土をつかう
        sy = int(sy0 + (sy1 - sy0) * st)
        row = src[sy]; xs = np.nonzero(row[:, 3] > 128)[0]
        if len(xs) == 0: continue
        w0 = (xs[-1] - xs[0] + 1) * sw if st < 1 else 0
        w = int(w0 + (target(y) - w0) * st) if st > 0 else int(w0)
        if w < 2: continue
        seg = Image.fromarray(row[xs[0]:xs[-1] + 1][None]).resize((w, 1), Image.BILINEAR)
        x0 = (W2 - w) // 2; out[y, x0:x0 + w] = np.array(seg)[0]
    o = Image.fromarray(out)
    if st > 0:                                                # ふちをなめらかに、輪郭の線
        al = o.getchannel('A').filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 120 else 0)
        edge = al.filter(ImageFilter.MaxFilter(1)).point(lambda v: v)
        o.putalpha(al)
        ring = Image.fromarray(((np.array(al.filter(ImageFilter.MaxFilter(7))) > 0) & (np.array(al.filter(ImageFilter.MinFilter(7))) == 0)).astype(np.uint8) * 255)
        line = Image.new('RGBA', o.size, (110, 55, 25, 0)); line.putalpha(ring.point(lambda v: int(v * 0.75)))
        o = Image.composite(o, Image.new('RGBA', o.size), al); o.alpha_composite(line)
        # かさのふち（くびれ）の線
        d = ImageDraw.Draw(o); cx2 = W2 / 2
        d.arc((cx2 - shW * 0.62, capH * 0.86, cx2 + shW * 0.62, capH * 1.06), 15, 165, fill=(110, 55, 25, 200), width=6)
    if expr in F:                                             # 顔は、てっぺんの丸い所に乗せる
        f = F[expr]; k = 282 / (f.width / 2) * (1 - 0.15 * st); f = f.resize((int(f.width * k), int(f.height * k)), Image.LANCZOS)
        fy = (292 - 12) * (1 - st) + capH * 0.50 * st
        o.alpha_composite(f, (int(W2 / 2 - f.width / 2), int(fy - f.height / 2)))
    out = np.array(o)
    hb2 = Image.fromarray(out)
    can = Image.new('RGBA', (can0.width, can0.height + PAD)); can.alpha_composite(can0, (0, PAD))
    can.alpha_composite(hb2, (int(bx + bw / 2 - W2 / 2), int(PAD + by + bh - nh)))
    an = dict(an); an['feet'] += PAD; an['top'] = an['top'] + PAD - (nh - bh)
    an['mouth'] = (an['mouth'][0], an['mouth'][1] + PAD - (nh - bh) * 0.5)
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
  ('10 にゅーっ', dict(t=27.0, eve_kw=dict(expr='warai', **POKE_E), adamo_kw=dict(expr='oowarai', morph=1.0))),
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
