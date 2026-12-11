"""3話目「ふたりめ」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep03_render.py 部品フォルダ 出力フォルダ [--scale 0.5]
空・陸・芽・アダモ・フキダシ・ゴッドンは ep02_render.py をそのまま使う。イヴルと、抜かれた腕を足す。
イヴルの背はアダモの1.6倍（2026-12-11 まろさん）。背は頭の花の先から足の裏まで。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep02_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
from eve_puppet import eve
from adamo_puppet import adamo as _adamo_raw

ADAMO_X = 0.30; EVE_X = 0.68; EVE_FEET = 0.93
_a, _an = _adamo_raw(PARTS)
ADAMO_PX = (_an['feet'] - _a.getbbox()[1]) * FH * ADAMO_H / 1100    # 画面でのアダモの背（ピクセル）
EVE_PX = ADAMO_PX * 1.6

def put_eve(im, sx=1.0, sy=1.0, dy=0.0, alpha=1.0, rot=0.0, dx=0.0, **kw):
    """rot：足もとを中心に体ごと傾ける角度（度）。dx：横のずれ（画面の幅に対する割合）。フラフラさせるのに使う"""
    e, en = eve(PARTS, **kw)
    s = EVE_PX / (en['feet'] - en['top'])
    e = e.crop((0, 0, e.width, en['feet']))
    w, h = int(e.width * s * sx), int(e.height * s * sy)
    x0, y0 = int(FW * (EVE_X + dx) - en['cx'] * s * sx), int(FH * EVE_FEET - h + FH * dy)
    e = e.resize((w, h), Image.LANCZOS)
    mouth = (x0 + en['mouth'][0] * s * sx, y0 + en['mouth'][1] * s * sy); top = y0 + en['top'] * s * sy
    if rot:
        px, py = en['cx'] * s * sx, h   # 足もと
        e = e.rotate(rot, resample=Image.BICUBIC, center=(px, py))
        r = math.radians(rot); mx, my = mouth[0] - (x0 + px), mouth[1] - (y0 + py)
        mouth = (x0 + px + mx * math.cos(r) + my * math.sin(r), y0 + py - mx * math.sin(r) + my * math.cos(r))
        top = mouth[1] - (en['mouth'][1] - en['top']) * s * sy
    if alpha < 1:
        arr = np.array(e); arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8); e = Image.fromarray(arr)
    im.alpha_composite(e, (x0, y0))
    return mouth, top

_ARM = None
def put_arm(im, x, y, ang=0, glow=0.0):
    """抜かれたアダモの腕（小道具）。x, y は画面に対する割合。glow：光に包まれる度合い"""
    global _ARM
    if _ARM is None: _ARM = _adamo_raw(PARTS, only_arm=True)[0]
    s = FH * ADAMO_H / 1100
    a = _ARM.resize((int(_ARM.width * s), int(_ARM.height * s)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
    if glow > 0:
        arr = np.array(a).astype(np.float32); arr[..., :3] = arr[..., :3] * (1 - 0.6 * glow) + np.array([255, 240, 190]) * 0.6 * glow
        a = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        halo = a.filter(ImageFilter.GaussianBlur(FW * 0.03)); h = np.array(halo).astype(np.float32)
        h[..., :3] = [255, 240, 190]; h[..., 3] *= 1.6 * glow
        im.alpha_composite(Image.fromarray(np.clip(h, 0, 255).astype(np.uint8)), (int(FW * x - a.width / 2), int(FH * y - a.height / 2)))
    im.alpha_composite(a, (int(FW * x - a.width / 2), int(FH * y - a.height / 2)))

def sparkles(im, cx, cy, r, t, n=40, amt=1.0):
    d = ImageDraw.Draw(im); rg = np.random.default_rng(int(t * 7))
    for i in range(int(n * amt)):
        ph = (t * 0.8 + i * 0.137) % 1.0; ang = i * 2.399
        px = FW * cx + math.cos(ang) * FW * r * (0.2 + ph); py = FH * cy + math.sin(ang) * FW * r * (0.2 + ph)
        rr = max(2, FW * 0.008 * (1 - ph)); a = int(255 * (1 - ph) * amt)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 245, 200, a))

def compose3(t, mood, glow=1.0, mech='mech_1_shuno', emerge=0.0, active=0.0, adamo_kw=None, eve_kw=None, arm=None,
             spark=0.0, gtext=None, gsize=0.075, atext=None, etext=None, eaten=True):
    global ADAMO_X
    bg = world_bg(1, 1)
    im = scene(t, bg, mood, mech, emerge, active, glow=glow, white=0)
    cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
    g = glow_body(t, mood, cx, cy, R) * GLOW_GAIN * glow
    tint = np.clip(g.mean(-1, keepdims=True) * 1.6, 0, 1) * 0.55
    arr = np.array(im.convert('RGB')).astype(np.float32)
    im = Image.fromarray(np.clip(arr * (1 - tint) + np.array(MOODS[mood]['col'], np.float32) * tint, 0, 255).astype(np.uint8))
    im = im.resize((FW, FH), Image.BICUBIC).convert('RGBA')
    sprouts(im, 7, 1.0, eaten)
    ma = me = None
    if eve_kw is not None: me = put_eve(im, **eve_kw)
    if adamo_kw is not None:
        kw = dict(adamo_kw); munch = kw.pop('munch', False); ma = put_adamo(im, **kw)
        if munch:
            w = int(FW * 0.06); sp = SP.resize((w, int(SP.height * w / SP.width)), Image.LANCZOS).rotate(70, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(sp, (int(ma[0][0] - sp.width * 0.15), int(ma[0][1] - sp.height * 0.55)))
    if arm: put_arm(im, **arm)
    if spark > 0: sparkles(im, 0.5, 0.42, 0.12, t, amt=spark)
    if gtext: god_text(im, gtext, mood, size=gsize, t=t)
    if atext and ma: balloon(im, atext, ma[0], ma[1])
    if etext and me: balloon(im, etext, me[0], me[1])
    return im

A1 = dict(arms='L')   # 片腕になったアダモ（画面の左の腕を抜かれる。残った右の腕でイヴルに手をのばす）
BEATS3 = [
  ('1 さびしかろう', dict(t=0.5, mood='heijou', adamo_kw=dict(expr='oowarai', munch=True), gtext=[('ひとりでは、', 0.33), ('さびしかろう', 0.41)])),
  ('2 べつに', dict(t=4.0, mood='heijou', adamo_kw=dict(expr='futsu', munch=True), atext='べつに')),
  ('3 二号機', dict(t=8.0, mood='tokui', mech='mech_3_tosshutsu', emerge=1, active=0.8, adamo_kw=dict(expr='futsu'),
                  gtext=[('二号機を', 0.09), ('つくるのである', 0.15)])),
  ('4 材料は', dict(t=11.0, mood='shiko', mech='mech_3_tosshutsu', emerge=1, active=0.6, adamo_kw=dict(expr='konwaku'),
                  gtext=[('材料は……', 0.12)])),
  ('5 あっ', dict(t=14.0, mood='yorokobi', mech='mech_3_tosshutsu', emerge=1, active=0.9, adamo_kw=dict(expr='odoroki', **A1),
                arm=dict(x=0.44, y=0.52, ang=-30), atext='あっ')),
  ('6 こねる', dict(t=18.0, mood='yorokobi', mech='mech_6_hoshutsu', emerge=1, active=1.0, adamo_kw=dict(expr='odoroki', **A1),
                  arm=dict(x=0.5, y=0.45, ang=80, glow=0.8), spark=1.0)),
  ('7 あんた、だれ？', dict(t=21.0, mood='heijou', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='futsu'), etext='……あんた、だれ？')),
  ('8 神である', dict(t=25.0, mood='tokui', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='futsu'), gtext=[('神である', 0.33)])),
  ('9 ふーん', dict(t=28.0, mood='heijou', adamo_kw=dict(expr='futsu', **A1), eve_kw=dict(expr='akire'), etext='ふーん')),
  ('10 かえして', dict(t=31.0, mood='heijou', adamo_kw=dict(expr='naki', armL=(-80, 0, 0), **A1), eve_kw=dict(expr='akire'), atext='それ、かえして')),
  ('11 やだ', dict(t=34.0, mood='heijou', adamo_kw=dict(expr='naki', armL=(-80, 0, 0), **A1), eve_kw=dict(expr='warudakumi'), etext='やだ')),
  ('12 なかよく', dict(t=38.0, mood='konwaku', adamo_kw=dict(expr='naki', **A1), eve_kw=dict(expr='warudakumi'),
                    gtext=[('……なかよく', 0.30), ('するのである', 0.37)])),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    shots = []
    for name, kw in BEATS3:
        im = compose3(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{len(shots)+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep03_sheet.png')); print('ok')
