"""24話目「しるし」の絵（昼の畑、カインコが去る回）。23話目の ep23_render.py（畑・首のない泥人形・黒いカインコ・羊・ログ）を使う。
使い方: python ep24_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  まっくろのカインコ → 空が光る「……アベルンは、どこであるか？」→「……しらない」→ 地面にノイズ、ログに Aberun : Delete が何度も
  →「……ログは、きえないのである」「カインコは、もう、ここにはいられないのである」→「……だれかに、けされる」
  → 頭の上に名前の札とカギ（しるし）、Kainko : Protected → 左（東）へ去る
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep23_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

def godglow(im, g, mood='konwaku'):
    if g <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); c = MOODS[mood]['col']
    for k in range(6):
        r = FW * (0.25 + 0.18 * k); d.ellipse((FW * 0.5 - r, -r * 0.9, FW * 0.5 + r, r * 0.9), fill=c + (int(55 * g),))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.05)))
def ground_noise(im, g, seed):
    """地面だけにノイズ（ログが土からわきでる）"""
    if g <= 0: return im
    a = np.array(im.convert('RGB')).copy(); H, W = a.shape[:2]; rng = np.random.default_rng(seed); y0 = int(H * 0.80)
    for _ in range(int(3 + 14 * g)):
        y = int(rng.integers(y0, H)); h = int(rng.integers(3, int(6 + 30 * g)))
        a[y:y + h] = np.roll(a[y:y + h], int(rng.integers(-1, 2) * rng.integers(8, int(12 + 120 * g))), axis=1)
    n = rng.integers(0, 255, (H // 4, W // 4), dtype=np.uint8).repeat(4, 0).repeat(4, 1)[:H, :W]
    m = np.zeros((H, W, 1), np.float32); m[y0:] = 0.30 * g
    a = (a * (1 - m) + n[..., None] * m).astype(np.uint8)
    return Image.fromarray(a).convert('RGBA')
def name_tag(im, u, lock=True):
    """しるし：ゲームの名前の札（頭の上）。u は 0〜1（あらわれる）"""
    if u <= 0 or 'K' not in KIDS: return
    (mx, my), top = KID_LAST['K']; x = FW * KIDS['K']['x']; y = top - FH * 0.035
    f = ImageFont.truetype(MONO, int(FW * 0.034)); txt = 'Kainko'
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    tw = d.textlength(txt, font=f); lw = FW * 0.030 if lock else 0; pad = FW * 0.014
    w = tw + lw + pad * (3 if lock else 2); h = FW * 0.052
    x0, y0 = x - w / 2, y - h / 2; a = int(255 * u)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=h * 0.3, fill=(20, 20, 24, int(150 * u)), outline=(255, 214, 90, a), width=max(2, int(FW * 0.003)))
    d.text((x0 + pad, y), txt, font=f, fill=(240, 240, 240, a), anchor='lm')
    if lock:                                                              # カギ
        lx = x0 + pad * 2 + tw; lb = (lx, y - h * 0.05, lx + lw, y + h * 0.32)
        d.arc((lx + lw * 0.18, y - h * 0.38, lx + lw * 0.82, y + h * 0.10), 180, 360, fill=(255, 214, 90, a), width=max(2, int(FW * 0.004)))
        d.rounded_rectangle(lb, radius=lw * 0.15, fill=(255, 214, 90, a))
    glow = L.filter(ImageFilter.GaussianBlur(FW * 0.01)); im.alpha_composite(glow); im.alpha_composite(L)

def compose24(god=0.0, mood='konwaku', gtext=None, gsize=0.06, gnoise=0.0, tag=0.0, beam=0.0, **kw):
    log = kw.pop('log', ()); rows = kw.pop('rows', 3); t = kw.get('t', 1.0); type_on = kw.pop('type_on', False)
    im = compose23(dark=1.0, log=(), **kw).convert('RGBA')
    godglow(im, god, mood)
    if beam > 0 and 'K' in KIDS:                                          # 光がカインコにおりる
        L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); x = FW * KIDS['K']['x']; c = MOODS['heijou']['col']
        for k in range(5):
            w = FW * (0.05 + 0.05 * k); d.polygon([(x - w * 0.3, 0), (x + w * 0.3, 0), (x + w, FH * 0.97), (x - w, FH * 0.97)], fill=c + (int(28 * beam),))
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.03)))
    im = ground_noise(im, gnoise, int(t * 24))
    name_tag(im, tag)
    if gtext: god_text(im, gtext, mood, size=gsize, t=t)
    return log23(im, t, list(log), rows=rows, type_on=type_on)

# ---- 24話目の静止画 ----
K24 = dict(x=0.36, feet=0.975)
SH24 = dict(SH23, x=0.84)
DEL = [(0.0, 'SYSTEM', 'Aberun : Delete')] * 6
BEATS24 = [
  ('1 ひとり', dict(kids=dict(K=dict(K24, rot=-6)), sheep=SH24, god=0.4)),
  ('2 どこであるか', dict(kids=dict(K=dict(K24, rot=-6)), sheep=SH24, god=1.0, gtext=[('……アベルンは、', 0.10), ('どこであるか？', 0.16)])),
  ('3 しらない', dict(kids=dict(K=dict(K24, rot=10)), sheep=SH24, god=1.0, ktext='……しらない')),
  ('4 ログがながれる', dict(kids=dict(K=dict(K24, rot=10)), sheep=SH24, god=1.0, gnoise=1.0, log=DEL, rows=6)),
  ('5 きえないのである', dict(kids=dict(K=dict(K24, rot=4)), sheep=SH24, god=1.0, mood='shiko', gtext=[('……ログは、', 0.10), ('きえないのである', 0.16)], log=DEL, rows=6)),
  ('6 いられないのである', dict(kids=dict(K=dict(K24, rot=0)), sheep=SH24, god=1.0, mood='shiko', gtext=[('カインコは、もう、', 0.10), ('ここにはいられないのである', 0.16)])),
  ('7 けされる', dict(kids=dict(K=dict(K24, rot=-10)), sheep=SH24, god=1.0, mood='shiko', ktext='……だれかに、けされる')),
  ('8 しるし', dict(kids=dict(K=dict(K24, rot=-4)), sheep=SH24, god=1.0, mood='heijou', beam=1.0, tag=1.0, log=[(0.0, 'SYSTEM', 'Kainko : Protected')])),
  ('9 ひがしへ', dict(kids=dict(K=dict(K24, x=0.08, rot=6)), sheep=dict(SH24, x=0.80), tag=1.0)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS24):
        if sel is not None and k not in sel: continue
        im = compose24(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep24_sheet.png')); print('ok')
