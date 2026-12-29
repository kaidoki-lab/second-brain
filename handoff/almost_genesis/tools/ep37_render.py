"""37話目「よばれる」の絵（夜の岩かげの家の前、ゴッドン）。36話目の ep36_render.py を使う（年をとったアダモのまま）
使い方: python ep37_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2] [--test]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep36_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("FSHEET = '--faces' in sys.argv")])

_put_wall36 = put_wall35
def put_wall35(im, **kw):
    """夜は、かべも岩と同じように暗く青くして、窓と入り口にあかりをともす（LIGHT37）"""
    if NIGHT[0] <= 0: return _put_wall36(im, **kw)
    lay = Image.new('RGBA', im.size); _put_wall36(lay, **kw); a = np.array(lay).astype(np.float32); n = NIGHT[0]
    a[..., :3] = a[..., :3] * (1 - 0.6 * n) + np.array([40, 48, 95]) * 0.6 * n
    if LIGHT37[0] > 0:
        yy, xx = np.mgrid[0:FH, 0:FW]
        for (wx, wy, r) in ((0.530, 0.745, 0.035), (0.300, 0.805, 0.06)):     # 窓、入り口（ZW の画面の割合）
            g = np.exp(-((xx / FW - wx) ** 2 + ((yy / FH - wy) * 0.56) ** 2) / (r * r)) * LIGHT37[0]
            a[..., :3] = a[..., :3] * (1 - 0.7 * g[..., None]) + np.array([255, 190, 110]) * 0.7 * g[..., None]
    im.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
LIGHT37 = [1.0]                                                         # 家のあかり

def put_god37(im, cx, cy, R, glow=1.0, t=1.0, mood='heijou', shell=1.0):
    """ゴッドンを好きな位置と大きさで（画面の割合）。夜空から下りてくる。殻をうすく、光はスクリーン合成"""
    cx, cy, R = cx * W, cy * H, R * W                                   # ゴッドンの関数は W×H の大きさで描くので、あとで画面の大きさにのばす
    if shell > 0:
        SHELL_VIS[0] = 1.0; sh, pos = _shell_layer0(t, cx, cy, R, mood, 0.0)
        a = np.array(sh); a[..., 3] = np.clip(a[..., 3] * 1.6 * shell, 0, 255).astype(np.uint8)   # 殻は夜空でも見えるように濃く
        c = Image.new('RGBA', (W, H)); c.alpha_composite(Image.fromarray(a), dest=(max(pos[0], 0), max(pos[1], 0)), source=(max(-pos[0], 0), max(-pos[1], 0)))
        im.alpha_composite(c.resize(im.size, Image.LANCZOS))
    g = np.clip(_glow_body0(t, mood, cx, cy, R) * glow, 0, 1)
    g = np.array(Image.fromarray((g * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR)).astype(np.float32) / 255
    bg = np.array(im.convert('RGB')).astype(np.float32)
    out = 255 - (255 - bg) * (1 - g)
    return Image.fromarray(out.astype(np.uint8)).convert('RGBA')

_RS = np.random.default_rng(37); STARS = [(_RS.random(), _RS.random() * 0.45, 0.5 + _RS.random() * 1.5, _RS.random() * 6.28) for _ in range(70)]
def put_stars(im, t=1.0):
    """空（青いところ）だけに星"""
    a = np.array(im).astype(np.float32); sky = (a[..., 2] - a[..., 0]) > 45
    d = Image.new('RGBA', im.size); dr = ImageDraw.Draw(d)
    for x, y, r, ph in STARS:
        r = r * FW / 540; al = int(255 * (0.55 + 0.45 * math.sin(t * 2.2 + ph)))
        dr.ellipse([x * FW - r, y * FH - r, x * FW + r, y * FH + r], fill=(255, 245, 210, al))
    b = np.array(d); b[..., 3] = b[..., 3] * sky; im.alpha_composite(Image.fromarray(b))

def compose37(god=None, **g):
    im = compose35(**g)
    if god: im = put_god37(im, **god)
    if g.get('gtext'): pass
    return im

def kid_balloon37(im, st):
    m, top = KID_LAST['Z']; balloon(im, st, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=min(0.06, 0.80 / len(st)))

def gtext37(im, txt, t=1.0, mood='heijou', size=0.06):
    god_text(im, txt, mood, size=size, t=t)

N37 = dict(scene='out', house=dict(build=1.0), zoom=ZW, eve_kw=E('futsu', **OFF), adamo_kw=A('futsu', **OFF), t=1.0, glow=0.0, mood='heijou')
ZS = dict(ZW35, x=0.50)
BEATS37 = [
  ('1 よる', dict(kids=dict(Z=dict(ZS, pose=dict(head=-12))), **N37), None, None),
  ('2 ゴッドン', dict(kids=dict(Z=dict(ZS, pose=dict(head=-14))), stext='……ゴッドン', **N37), None, None),
  ('3 よんだ？', dict(kids=dict(Z=dict(ZS, pose=dict(head=-12))), **N37), dict(cx=0.5, cy=0.07, R=0.45, glow=0.9, mood='konwaku'),
        [('……いま、わたしを、', 0.12), ('よんだ？', 0.18)]),
  ('4 よばれた！', dict(kids=dict(Z=dict(ZS, pose=dict(face='odoroki', head=-14))), **N37), dict(cx=0.60, cy=0.30, R=0.45, glow=1.0, mood='yorokobi'),
        [('よばれた！', 0.10), ('わたしが、よばれたのである！', 0.16)]),
  ('5 おやすみ', dict(kids=dict(Z=dict(ZS, x=0.42, pose=dict(head=14))), stext='……おやすみ', **N37), dict(cx=0.68, cy=0.42, R=0.30, glow=0.6, mood='heijou'), None),
  ('6 おやすみ、なのだ', dict(kids={}, **N37), dict(cx=0.62, cy=0.44, R=0.30, glow=0.75, mood='heijou'), [('……おやすみ、なのだ', 0.12)]),
]

if __name__ == '__main__' and '--test' in sys.argv:
    os.makedirs(OUT, exist_ok=True); outs = []
    for name, ni, z, gl, off in (('ZW', 1.0, ZW, 1.0, (0.0, 0.0)), ('ZW down', 1.0, ZW, 1.0, (0.15, 0.30)), ('ZW down2', 1.0, ZW, 1.0, (0.05, 0.45))):
        set14(D=DOLLHEAD, NI=ni, MO=0.0 if ni else 1.0); GOD_OFF[:] = list(off)
        g = dict(scene='out', kids=dict(Z=dict(ZW35, x=0.50)), house=dict(build=1.0), zoom=z, eve_kw=E('futsu', **OFF), adamo_kw=A('futsu', **OFF), t=1.0, glow=gl, mood='heijou')
        outs.append(compose35(**g).convert('RGB'))
    sh = Image.new('RGB', (FW // 3 * 3, FH // 3))
    for k, im in enumerate(outs): sh.paste(im.resize((FW // 3, FH // 3)), (k * FW // 3, 0))
    sh.save(os.path.join(OUT, 'test.png')); print('ok'); sys.exit()

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g, god, gt) in enumerate(BEATS37):
        if sel is not None and k not in sel: continue
        set14(D=DOLLHEAD, NI=1.0, MO=0.0)
        g = dict(g); st = g.pop('stext', None)
        im = compose35(**g); put_stars(im)
        if god: im = put_god37(im, **god)
        if gt: god_text(im, gt, god['mood'], size=0.06, t=1.0)
        if st: kid_balloon37(im, st)
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 3; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep37_sheet.png')); print('ok')
