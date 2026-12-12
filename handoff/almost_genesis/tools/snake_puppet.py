"""蛇（スネク／ヘヴィ：仮名）の人形。S-02 の部品（parts/snake_*.png）を曲線にそって並べる。
使い方: from snake_puppet import snake
  img, an = snake(PARTS, path=[(x, y), ...], head_rot=0, tongue=0.0)
  path：首の付け根から、しっぽへ向かう点の列（部品の絵のピクセル単位）。最初の点が首。点はなめらかな曲線でつなぐ
  体は「蛇腹→リング→ケーブル→リング」のくり返しで、最後にしっぽのプラグ。長さが足りない分は最後の部品を短く切る
  まっすぐな部品を細い短冊に切り、曲線の向きに合わせて回して貼る（曲げる）。リングは管の上に重ねる
  返り値 an：neck（首）、mouth（口のあたり、仮）、top、cx、tail（しっぽの先）
"""
import os, math
import numpy as np
from PIL import Image

_P = {}
def _load(parts):
    if parts not in _P:
        d = {n: Image.open(os.path.join(parts, f'snake_{n}.png')).convert('RGBA') for n in ('head', 'ring', 'tongue', 'cable', 'bellows', 'tail')}
        a = np.array(d['head'])[..., 3]; ys = np.where(a.max(1) > 128)[0]; yb = ys.max()
        xs = np.where(a[yb - 6] > 128)[0]                     # 首のリングの下のはしの、まんなか
        d['_neck'] = ((xs.min() + xs.max()) / 2, yb)
        # 節のリング：S-02 のリング（横から見た形）は穴が見えて曲がりにくいので、頭の首のリング（帯）を切り出して使う
        d['band'] = d['head'].crop((100, 266, 265, 333))
        # 表情（S-03）：顔の部品の絵（419x412前後）の目と口を、0.75倍にして頭の前の面に乗せる
        d['face'] = {f[11:-4]: Image.open(os.path.join(parts, f)).convert('RGBA') for f in os.listdir(parts) if f.startswith('snake_face_')}
        # 口：表情ごとに、いちばん下のかたまりを口とみなし、口だけの絵と、口の中心（顔の部品の座標）を持っておく
        from scipy import ndimage as nd
        d['mouth'] = {}
        for k, f in d['face'].items():
            a = np.array(f); m = a[..., 3] > 60; lab, n = nd.label(nd.binary_dilation(m, iterations=3))
            cs = nd.center_of_mass(m, lab, range(1, n + 1)); sz = nd.sum(m, lab, range(1, n + 1))
            j = max((i for i in range(n) if sz[i] > 40), key=lambda i: cs[i][0])
            mm = (lab == j + 1) & m; ys, xs = np.where(mm)
            only = a.copy(); only[..., 3] = np.where(mm, a[..., 3], 0)
            d['mouth'][k] = (Image.fromarray(only), (xs.mean(), ys.mean()), (xs.min(), xs.max()))
        _P[parts] = d
    return _P[parts]

def _spline(pts, step=1.0):
    """Catmull-Rom で点をなめらかにつなぎ、step ピクセルごとに並べ直す"""
    p = np.array(pts, np.float64); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, 40, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2]); out = np.array(out)
    seg = np.hypot(*np.diff(out, axis=0).T); s = np.r_[0, np.cumsum(seg)]
    ss = np.arange(0, s[-1], step)
    return np.c_[np.interp(ss, s, out[:, 0]), np.interp(ss, s, out[:, 1])]

def _bend(can, piece, curve, s0, sw=4):
    """まっすぐな部品（横向き、左はしが s0）を、curve にそって曲げて can に貼る"""
    w, h = piece.size
    for c in range(0, w, sw):
        i = int(s0 + c + sw / 2)
        if i >= len(curve) - 1: break
        j = min(i + 3, len(curve) - 1); k = max(i - 3, 0)
        ang = math.degrees(math.atan2(curve[j][1] - curve[k][1], curve[j][0] - curve[k][0]))
        sl = piece.crop((c, 0, min(w, c + sw + 2), h))
        r = sl.rotate(-ang, resample=Image.BICUBIC, expand=True)
        can.alpha_composite(r, (int(curve[i][0] - r.width / 2), int(curve[i][1] - r.height / 2)))

FACE_K, FACE_OFF, MOUTH = 0.75, (104, -4), (232, 166)
TONGUE_OK = ('warudakumi', 'oowarai', 'odoroki')   # 舌は口が開いている表情のときだけ出す（2026-12-12 まろさん「口がひらいていないときにでてるのがきになる」）     # 顔の大きさと位置、口（頭の絵の座標）
def snake(parts, path, expr='futsu', head_rot=0.0, tongue=0.0, order=None, pad=260):
    P = _load(parts)
    pts = np.array(path, np.float64)
    x0, y0 = pts.min(0) - pad; x1, y1 = pts.max(0) + pad
    hd = P['head']; nx, ny = P['_neck']
    # 頭のぶん、上を広げる
    y0 = min(y0, pts[0][1] - hd.height - 40); x0 = min(x0, pts[0][0] - hd.width); x1 = max(x1, pts[0][0] + hd.width)
    W, H = int(x1 - x0), int(y1 - y0)
    can = Image.new('RGBA', (W, H)); off = np.array([x0, y0])
    curve = _spline(pts - off)
    L = len(curve)
    seq = order or ['bellows', 'cable'] * 8
    tubes, rings = [], []
    s = -18                                                 # 首のリングの下にもぐりこませる
    tail_w = P['tail'].width
    for n in seq:
        pc = P[n]
        if s + pc.width > L - tail_w * 0.8:                 # しっぽの手前で切る
            cut = int(L - tail_w * 0.8 - s)
            if cut > 30: tubes.append((pc.crop((0, 0, cut, pc.height)), s)); s += cut - 6
            rings.append(s - P['ring'].width / 2 + 3)       # しっぽとのつなぎ目にもリング
            break
        tubes.append((pc, s)); s += pc.width - 6
        rings.append(s - P['ring'].width / 2 + 3)
    tubes.append((P['tail'], s - 6))
    for pc, st in tubes: _bend(can, pc, curve, max(st, 0) if st >= 0 else 0, sw=4) if st >= 0 else _bend(can, pc.crop((-st, 0, pc.width, pc.height)), curve, 0)
    for st in rings:
        if st > L - 10: continue
        i = int(min(max(st + P['ring'].width / 2, 0), L - 2)); j = min(i + 4, L - 1); k = max(i - 4, 0)
        ang = math.degrees(math.atan2(curve[j][1] - curve[k][1], curve[j][0] - curve[k][0]))
        b = P['band']; b = b.resize((int(b.width * 0.85), int(b.height * 0.85)), Image.LANCZOS)
        r = b.rotate(-(ang - 90), resample=Image.BICUBIC, expand=True)
        can.alpha_composite(r, (int(curve[i][0] - r.width / 2), int(curve[i][1] - r.height / 2)))
    # 頭：首の付け根を曲線の最初の点に合わせ、最初の向きに合わせて少し傾ける
    hx, hy = curve[0]
    if expr and expr in P['face']:
        f = P['face'][expr]; f = f.resize((int(f.width * FACE_K), int(f.height * FACE_K)), Image.LANCZOS)
        hd = hd.copy(); hd.alpha_composite(f, FACE_OFF)
    big = Image.new('RGBA', (hd.width + 220, hd.height + 160)); big.alpha_composite(hd)
    mo = None
    if expr in P['mouth']:
        ml, (mcx, mcy), (mx0, mx1) = P['mouth'][expr]
        mo = (FACE_OFF[0] + mcx * FACE_K, FACE_OFF[1] + mcy * FACE_K)
    if tongue > 0 and expr in TONGUE_OK and mo:
        # 舌：根もとを口の中心に置き、右下へのばす。そのあと口だけをもう一度上に重ねて、口の中から出ているように見せる
        tg = P["tongue"]; tg = tg.resize((int(tg.width * 0.55), int(tg.height * 0.6)), Image.LANCZOS)
        tw = int(tg.width * min(1.0, tongue))
        if tw > 4:
            t2 = tg.crop((tg.width - tw, 0, tg.width, tg.height))
            R = tg.width + 10; pad = Image.new('RGBA', (2 * R, 2 * R)); pad.alpha_composite(t2, (R, int(R - t2.height / 2)))
            pad = pad.rotate(-18, resample=Image.BICUBIC, center=(R, R))
            big.alpha_composite(pad, (int(mo[0] - R), int(mo[1] - R)))
            mlr = ml.resize((int(ml.width * FACE_K), int(ml.height * FACE_K)), Image.LANCZOS)
            big.alpha_composite(mlr, FACE_OFF)
    im = big.rotate(head_rot, resample=Image.BICUBIC, center=(nx, ny), expand=False)
    can.alpha_composite(im, (int(hx - nx), int(hy - ny)))
    mo = mo or MOUTH
    an = dict(off=(x0, y0), neck=(hx, hy), mouth=(hx - nx + mo[0], hy - ny + mo[1]), top=hy - ny,
              cx=hx, tail=tuple(curve[-1]))
    return can, an

if __name__ == '__main__':
    import sys
    parts, out = sys.argv[1], sys.argv[2]
    poses = {
        'S字': [(300, 0), (300, 120), (180, 330), (330, 560), (480, 760), (300, 980), (200, 1160), (360, 1330)],
        '枝にからむ': [(300, 0), (310, 150), (420, 260), (600, 240), (760, 300), (900, 260), (1050, 330), (1180, 300)],
        'とぐろ': [(300, 0), (300, 160), (380, 330), (600, 360), (700, 260), (560, 180), (380, 240), (300, 420), (520, 520), (780, 470)],
    }
    ims = []
    for k, (name, p) in enumerate(poses.items()):
        im, an = snake(parts, p, expr=['futsu', 'warudakumi', 'oowarai'][k], tongue=0.8 if k == 0 else 0.0)
        im = im.crop(im.getbbox()); ims.append(im); print(name, im.size)
    h = 700; ims = [i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
    sheet = Image.new('RGB', (sum(i.width for i in ims) + 40 * (len(ims) + 1), h + 80), (255, 255, 255))
    x = 40
    for i in ims: sheet.paste(i, (x, 40), i); x += i.width + 40
    sheet.save(out)
