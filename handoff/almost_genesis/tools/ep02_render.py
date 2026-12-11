"""2話目「つちから」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep02_render.py 部品フォルダ 出力フォルダ [--scale 0.5]
ゴッドン・背景・光る文字は ep01_render.py をそのまま使う。空と陸と芽、アダモ、フキダシを足す。
ゴッドンの光と背景は --scale の大きさで作って 1080x1920 に拡大し、芽・アダモ・フキダシ・文字は 1080x1920 で描く。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep01_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from adamo_puppet import adamo
FW, FH = 1080, 1920
HORIZON = 0.66                      # 空と陸のさかい（画面の高さに対する位置）

def _grad(top, bot, y0, y1):
    g = np.clip((np.arange(H)[:, None, None] / H - y0) / max(1e-6, y1 - y0), 0, 1)
    return np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g
SKY = paper((0, 0, 0), amp=3) + _grad((84, 132, 196), (176, 208, 232), 0, HORIZON)   # 光が見えるよう少し濃いめ
LAND = paper((0, 0, 0), amp=7, seed=5) + _grad((150, 112, 72), (112, 80, 52), HORIZON, 1.0)
_yy = np.arange(H)[:, None] / H; _xx = np.arange(W)[None, :] / W
LAND_MASK = (_yy > HORIZON + 0.008 * np.sin(_xx * 9.0) + 0.005 * np.sin(_xx * 23 + 1)).astype(np.float32)[..., None]

def world_bg(sky, land):
    """白い紙 → 空（上から下へ染まる）→ 陸（下からせり上がる）"""
    sky_m = np.clip((sky * 1.3 - _yy / HORIZON * 0.3), 0, 1)[..., None] * (1 - LAND_MASK) if sky > 0 else 0
    bg = WHITE * (1 - sky_m) + SKY * sky_m if sky > 0 else WHITE.copy()
    if land > 0:
        rise = (_yy > 1 - (1 - HORIZON) * land).astype(np.float32)[..., None] * LAND_MASK
        bg = bg * (1 - rise) + LAND * rise
    return bg

SPROUTS = [(0.12, 0.745), (0.30, 0.705), (0.74, 0.715), (0.90, 0.76), (0.20, 0.86), (0.84, 0.88), (0.64, 0.95)]
EATEN = 2   # アダモが食べる芽
SP = Image.open(os.path.join(PARTS, 'prop_sprout.png')).convert('RGBA')
def sprouts(im, n, grow=1.0, eaten=False):
    for k, (x, y) in enumerate(SPROUTS[:n]):
        if eaten and k == EATEN: continue
        g = grow[k] if isinstance(grow, (list, tuple)) else grow   # 芽ごとの育ち具合（動画で1本ずつ生やす）
        s = g * (0.75 + 0.45 * (y - HORIZON) / (1 - HORIZON))    # 手前ほど大きい
        w = int(FW * 0.085 * s); h = int(SP.height * w / SP.width)
        if w < 2: continue
        im.alpha_composite(SP.resize((w, h), Image.LANCZOS), (int(FW * x - w / 2), int(FH * y - h)))

ADAMO_H = 0.27   # アダモの背（画面の高さに対する割合）
ADAMO_X, ADAMO_FEET = 0.5, 0.93
def put_adamo(im, mound=None, sx=1.0, sy=1.0, dy=0.0, **kw):
    """mound：土のかたまりの盛り上がり（0〜1）。None ならアダモ本人"""
    if mound is not None:
        a, an = adamo(PARTS, face=False, limbs=0)
    else:
        a, an = adamo(PARTS, **kw)
    full_h = an['feet'] - an['top'] if mound is None else 1100
    s = FH * ADAMO_H / 1100
    a = a.crop((0, 0, a.width, an['feet']))
    if mound is not None:   # 体だけを、つぶした形で地面から盛り上げる
        a = a.crop(a.getbbox()); w = int(a.width * s * (1.15 - 0.15 * mound) * sx); h = max(2, int(a.height * s * (0.25 + 0.75 * mound) * 0.8))
        im.alpha_composite(a.resize((w, h), Image.LANCZOS), (int(FW * ADAMO_X - w / 2), int(FH * ADAMO_FEET - h)))
        return None
    # sx, sy：横と縦の伸び縮み（しゃべる・生まれる時のはずみ）。dy：上下のずれ（画面の高さに対する割合）
    w, h = int(a.width * s * sx), int(a.height * s * sy)
    x0, y0 = int(FW * ADAMO_X - an['cx'] * s * sx), int(FH * ADAMO_FEET - h + FH * dy)
    im.alpha_composite(a.resize((w, h), Image.LANCZOS), (x0, y0))
    return (x0 + an['mouth'][0] * s * sx, y0 + an['mouth'][1] * s * sy), y0 + an['top'] * s * sy

def balloon(im, text, mouth, top, size=0.06):
    """アダモのフキダシ：白い角丸、黒いふち、しっぽは口へ（2026-12-11 まろさん「フキダシで」、形はClaude案）"""
    f = ImageFont.truetype(FONT, int(FW * size)); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=f); th = FW * size
    pw, ph = th * 0.8, th * 0.55; bw, bh = tw + 2 * pw, th + 2 * ph
    bx = min(FW - bw - FW * 0.04, max(FW * 0.04, mouth[0] + FW * 0.06)); by = top - bh - FH * 0.035
    lw = max(3, int(FW * 0.006))
    tail = [(bx + bw * 0.22, by + bh - lw), (bx + bw * 0.42, by + bh - lw), (mouth[0] + FW * 0.03, top + FH * 0.01)]
    d.polygon(tail, fill=(255, 255, 255, 255), outline=(30, 26, 24, 255), width=lw)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh * 0.45, fill=(255, 255, 255, 255), outline=(30, 26, 24, 255), width=lw)
    d.polygon([(tail[0][0] + lw, tail[0][1] - lw * 0.5), (tail[1][0] - lw, tail[1][1] - lw * 0.5), (tail[2][0], tail[2][1] - lw * 2.2)], fill=(255, 255, 255, 255))
    d.text((bx + pw, by + ph - th * 0.08), text, font=f, fill=(30, 26, 24, 255), stroke_width=max(1, int(FW * size * BOLD)), stroke_fill=(30, 26, 24, 255))

def god_text(im, lines, mood, size=0.075, shake=0.0, t=0.0):
    global W, H
    W0, H0 = W, H; W, H = FW, FH
    try:
        for txt, y in lines: glow_text(im, txt, C(mood), y=y, size=size, shake=shake, t=t)
    finally:
        W, H = W0, H0

def compose(t, mood, glow=1.0, white=0.0, sky=0.0, land=0.0, grass=0, grass_grow=1.0, eaten=False,
            mech='mech_1_shuno', emerge=0.0, active=0.0, mound=None, adamo_kw=None, gtext=None, gsize=0.075, atext=None):
    bg = world_bg(sky, land)
    im = scene(t, bg, mood, mech, emerge, active, glow=glow, white=white)
    if sky > 0 and white < 1:   # 明るい空の下では光が見えにくいので、1話目の白い世界と同じく体の色で染める
        cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
        gl = glow_body(t, mood, cx, cy, R) * GLOW_GAIN * glow
        tint = np.clip(gl.mean(-1, keepdims=True) * 1.6, 0, 1) * 0.55 * min(1.0, sky) * (1 - white)
        arr = np.array(im.convert('RGB')).astype(np.float32)
        arr = arr * (1 - tint) + np.array(MOODS[mood]['col'], np.float32) * tint
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    im = im.convert('RGB').resize((FW, FH), Image.BICUBIC).convert('RGBA')
    sprouts(im, grass, grass_grow, eaten)
    mt = None
    if mound is not None: put_adamo(im, mound=mound)
    if adamo_kw is not None:
        kw = dict(adamo_kw); munch = kw.pop('munch', False); mt = put_adamo(im, **kw)
        if munch:   # 口に草をくわえている
            w = int(FW * 0.06); sp = SP.resize((w, int(SP.height * w / SP.width)), Image.LANCZOS).rotate(70, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(sp, (int(mt[0][0] - sp.width * 0.15), int(mt[0][1] - sp.height * 0.55)))
    if gtext: god_text(im, gtext, mood, size=gsize, t=t)
    if atext and mt: balloon(im, atext, mt[0], mt[1])
    return im

BEATS2 = [
  ('1 つづき', dict(t=0.5, mood='heijou', white=0.9, gtext=[('世界づくりの', 0.33), ('つづきである', 0.41)])),
  ('2 空、あれ', dict(t=3.5, mood='yorokobi', sky=1, mech='mech_3_tosshutsu', emerge=1, active=0.8, gtext=[('空、あれ', 0.56)], gsize=0.09)),
  ('3 陸、あれ', dict(t=5.5, mood='yorokobi', sky=1, land=1, mech='mech_3_tosshutsu', emerge=1, active=0.8, gtext=[('陸、あれ', 0.56)], gsize=0.09)),
  ('4 草、あれ', dict(t=7.5, mood='yorokobi', sky=1, land=1, grass=7, mech='mech_3_tosshutsu', emerge=1, active=0.8, gtext=[('草、あれ', 0.56)], gsize=0.09)),
  ('5 つかれた', dict(t=10.0, mood='fuman', glow=0.7, sky=1, land=1, grass=7, gtext=[('……つかれたのである', 0.40)])),
  ('6 手伝い', dict(t=13.0, mood='tokui', sky=1, land=1, grass=7, gtext=[('手伝いをつくるのだ', 0.40)])),
  ('7 土をこねる', dict(t=17.0, mood='yorokobi', sky=1, land=1, grass=7, mech='mech_6_hoshutsu', emerge=1, active=1.0, mound=0.6)),
  ('8 アダモ誕生', dict(t=20.0, mood='heijou', sky=1, land=1, grass=7, adamo_kw=dict(expr='odoroki'), atext='……だれ？')),
  ('9 神である', dict(t=23.0, mood='tokui', sky=1, land=1, grass=7, adamo_kw=dict(expr='futsu'),
                    gtext=[('神である。', 0.30), ('おまえは世界の', 0.37), ('つづきをつくるのだ', 0.44)], gsize=0.07)),
  ('10 はらへった', dict(t=26.0, mood='tokui', sky=1, land=1, grass=7, adamo_kw=dict(expr='hoshigaru', armR=(-80, 0, 0), armL=(-80, 0, 0)), atext='はらへった')),
  ('11 うまい！', dict(t=30.0, mood='heijou', sky=1, land=1, grass=7, eaten=True,
                     adamo_kw=dict(expr='oowarai', armR=(-150, -10, 0), armL=(-150, -10, 0), hand='hand_fist', munch=True), atext='うまい！')),
  ('12 さっきの草', dict(t=34.0, mood='konwaku', sky=1, land=1, grass=7, eaten=True, adamo_kw=dict(expr='oowarai'),
                      gtext=[('それは、', 0.33), ('さっきつくった草である', 0.41)], gsize=0.07)),
  ('13 仕様である', dict(t=38.0, mood='heijou', glow=0.8, sky=1, land=1, grass=7, eaten=True, adamo_kw=dict(expr='futsu'),
                      gtext=[('……仕様である', 0.40)])),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    shots = []
    for name, kw in BEATS2:
        im = compose(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{len(shots)+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep02_sheet.png')); print('ok')
