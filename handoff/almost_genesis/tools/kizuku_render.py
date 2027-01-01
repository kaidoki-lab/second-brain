"""（保留、もとは40話目）「きづく」の絵（屋根とかべにおおわれたまちと、夜空の大きなゴッドン）。37話目の ep37_render.py を使う
背景は ep40_bg.py（31話目のまち）で書き出して使う
使い方: python kizuku_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  夜空のゴッドン、ログ → 赤い ERROR「……カインコ？」→ 光をむけても中にとどかない
  → すきまをのぞく「……なにを、かくしておる」→ 赤い目がたくさん → unknown のログでうまる「……わたしは、つくっておらぬ」→ ドン
"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep37_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("\nif __name__ == '__main__' and '--test' in sys.argv:")])

_BGF = os.path.join(OUT, f'_town40_{FW}.png')
if not os.path.exists(_BGF):
    os.makedirs(OUT, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, 'ep40_bg.py'), PARTS, _BGF] + (['--scale', str(SCALE)] if SCALE != 1.0 else []), check=True)
_T = np.array(Image.open(_BGF).convert('RGB').resize((FW, FH))).astype(np.float32)
_T = _T * 0.50 + np.array([8, 10, 34]) * 0.50                          # もっと夜に
TOWN40 = Image.fromarray(_T.clip(0, 255).astype(np.uint8)).convert('RGBA')

GAP = (0.69, 0.22, 0.78)                                                # 屋根とかべのすきま（y、左右のはし）
_RE = random.Random(40); EYES40 = [(0.24 + 0.52 * _RE.random(), GAP[0] + 0.012 * (_RE.random() - 0.5), 0.6 + 0.5 * _RE.random()) for _ in range(14)]
def put_eyes40(im, n, t=1.0):
    """すきまの奥の赤い目（n：いくつひらいたか。小数でひらきかけ）"""
    if n <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); G = Image.new('RGBA', im.size); g = ImageDraw.Draw(G)
    for k, (x, y, s) in enumerate(EYES40):
        o = min(1.0, max(0.0, n - k))
        if o <= 0: continue
        r = FW * 0.011 * s; gap = FW * 0.028 * s; bl = 1.0 if (math.sin(t * 1.3 + k * 2.1) < 0.97) else 0.15
        for dx in (-gap / 2, gap / 2):
            cx, cy = FW * x + dx, FH * y
            d.ellipse((cx - r, cy - r * o * bl, cx + r, cy + r * o * bl), fill=(255, 50, 30, 255))
            g.ellipse((cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3), fill=(255, 30, 10, int(140 * o)))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(FW * 0.01))); im.alpha_composite(L)

# ---- まちの外まであふれる子たち（まろさん「洪水を起こすには数が少なくないか？もっと溢れていないと」→ まちの外まであふれる）
KID_EYES40 = {0: [[0.46, 0.515, 0.0262], [0.794, 0.517, 0.0269]], 1: [[0.315, 0.495, 0.0341], [0.597, 0.487, 0.0317]],
              2: [[0.57, 0.714, 0.0318], [0.807, 0.713, 0.0304]], 3: [[0.156, 0.507, 0.0335], [0.405, 0.507, 0.034]]}   # ep39 と同じ
KIDS40 = []
for _i in range(4):
    _k = Image.open(os.path.join(PARTS, f'mother_kid_{_i + 1}.png')).convert('RGBA'); _a = np.array(_k).astype(np.float32)
    _a[..., :3] = _a[..., :3] * 0.45 + np.array([10, 12, 30]) * 0.55          # 夜の色
    _k = Image.fromarray(_a.clip(0, 255).astype(np.uint8)); _d = ImageDraw.Draw(_k)
    for ex, ey, er in KID_EYES40[_i]:
        cx, cy, rr = ex * _k.width, ey * _k.height, er * _k.height * 1.15
        _d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(255, 50, 30, 255))
    KIDS40.append(_k)
_RC = random.Random(400); CROWD = []
for _ in range(520):
    y = 0.42 + 0.58 * _RC.random() ** 0.8; x = _RC.random() * 1.2 - 0.1
    CROWD.append((x, y, _RC.randrange(4), _RC.random() < 0.5, _RC.random() * 6.28))
_RJ = random.Random(401); CROWD.sort(key=lambda c: math.hypot((c[0] - 0.5) * 0.55, (c[1] - GAP[0]) * 1.6) + 0.35 * _RJ.random())   # 少しずつ、ばらばらに出てくる（まろさん「いきなりあふれかえるんじゃなくて」）  # すきまに近い順にあふれ出す
_SPR = {}
def put_crowd(im, u, t=1.0):
    """u 0〜1：すきまから出て、まちの外の荒れ地までうめつくす"""
    n = int(len(CROWD) * u)
    if n <= 0: return
    L = Image.new('RGBA', im.size); G = Image.new('RGBA', im.size); g = ImageDraw.Draw(G)
    for x, y, i, fl, ph in sorted(CROWD[:n], key=lambda c: c[1]):
        h = FH * (0.018 + 0.075 * (y - 0.40) / 0.60); key = (i, fl, int(h))
        if key not in _SPR:
            sp = KIDS40[i].resize((max(1, int(KIDS40[i].width * h / KIDS40[i].height)), max(1, int(h))), Image.LANCZOS)
            _SPR[key] = sp.transpose(Image.FLIP_LEFT_RIGHT) if fl else sp
        sp = _SPR[key]; hop = abs(math.sin(t * 5 + ph)) * h * 0.12
        X, Y = int(FW * (x + 0.006 * math.sin(t * 2 + ph)) - sp.width / 2), int(FH * y - sp.height - hop)
        L.alpha_composite(sp, (max(-sp.width, min(FW, X)), Y)) if -sp.width < X < FW else None
        r = h * 0.09; g.ellipse((X + sp.width / 2 - r * 4, Y + sp.height * 0.5 - r * 3, X + sp.width / 2 + r * 4, Y + sp.height * 0.5 + r * 3), fill=(255, 30, 10, 70))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(FW * 0.006))); im.alpha_composite(L)

def put_beam40(im, a, tx=0.5, ty=0.47, t=1.0):
    """ゴッドンの光の帯：まっすぐ下へ。屋根ではねかえって、外へちらばる"""
    if a <= 0: return
    L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L)
    d.polygon([(FW * (tx - 0.06), 0), (FW * (tx + 0.06), 0), (FW * (tx + 0.17), FH * ty), (FW * (tx - 0.17), FH * ty)], fill=120)
    for k in range(3):                                                  # はねかえる光の輪
        u = (t * 0.8 + k / 3) % 1.0; rw = FW * (0.18 + 0.30 * u); rh = FH * (0.02 + 0.03 * u)
        d.ellipse((FW * tx - rw, FH * ty - rh, FW * tx + rw, FH * ty + rh), outline=int(200 * (1 - u)), width=max(2, int(FW * 0.012)))
    L = L.filter(ImageFilter.GaussianBlur(FW * 0.02)); al = (np.asarray(L).astype(float) * a).astype(np.uint8)
    Wt = Image.new('RGBA', im.size, (255, 252, 230, 255)); Wt.putalpha(Image.fromarray(al)); im.alpha_composite(Wt)

LOGC = {'ok': (240, 240, 240), 'err': (255, 80, 70), 'unk': (200, 120, 255)}
def log40(im, lines, rows=4, t=1.0, a=1.0, big=0.0):
    """左下のログ。lines：(名まえ, 文, 色)。big：unknown で画面がうまっていく（0〜1）"""
    if a <= 0 or not lines: return im
    rows = int(rows + big * 7)
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.80); h = lh * min(rows, len(lines)) + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, int(140 * a)))
    for i, (who, msg, c) in enumerate(reversed(lines[-rows:])):
        y = y1 - int(lh * 0.35) - lh * i; tag = f'[{who}] '
        d.text((x0 + lh * 0.3, y), tag, font=f, fill=(255, 214, 90, int(255 * a)), anchor='ls')
        xm = x0 + lh * 0.3 + d.textlength(tag, font=f)
        for j, part in enumerate(msg.split('🔒')):
            if j:                                                           # 金色のかぎ（フォントに🔒がないので絵で）
                s_ = lh * 0.34; cx = xm + s_ * 0.9; cy = y - s_ * 0.55; gold = (255, 205, 80, int(255 * a))
                d.arc((cx - s_ * 0.4, cy - s_ * 1.05, cx + s_ * 0.4, cy - s_ * 0.2), 180, 360, fill=gold, width=max(2, int(s_ * 0.18)))
                d.line((cx - s_ * 0.4, cy - s_ * 0.62, cx - s_ * 0.4, cy - s_ * 0.3), fill=gold, width=max(2, int(s_ * 0.18))); d.line((cx + s_ * 0.4, cy - s_ * 0.62, cx + s_ * 0.4, cy - s_ * 0.3), fill=gold, width=max(2, int(s_ * 0.18)))
                d.rounded_rectangle((cx - s_ * 0.6, cy - s_ * 0.35, cx + s_ * 0.6, cy + s_ * 0.5), radius=s_ * 0.12, fill=gold); xm += s_ * 1.8
            d.text((xm, y), part, font=f, fill=LOGC[c] + (int(255 * a),), anchor='ls'); xm += d.textlength(part, font=f)
    return Image.alpha_composite(im.convert('RGBA'), L)

OK_LOG = [('SYSTEM', 'Adamo + Evru : ok', 'ok'), ('SYSTEM', 'Settsu : ok', 'ok'), ('SYSTEM', 'sheep x12 : ok', 'ok')]
ERR_LOG = OK_LOG + [('SYSTEM', 'Kainko 🔒 : protect … ERROR', 'err')]
def unk_log(n): return ERR_LOG + [('SYSTEM', '??? : unknown', 'unk')] * n

def compose40(god=None, beam=0.0, eyes=0.0, crowd=0.0, log=None, logbig=0.0, gt=None, t=1.0):
    im = TOWN40.copy(); put_stars(im, t)
    if god: im = put_god37(im, t=t, **god)
    put_beam40(im, beam, t=t)
    put_eyes40(im, eyes, t); put_crowd(im, crowd, t)                    # 赤い目とあふれる子たちは
    if log: im = log40(im, log, t=t, big=logbig)                        # ログはいちばん上、ゴッドンの光やログの上にも見える
    if gt: god_text(im, gt, god['mood'] if god else 'heijou', size=0.06, t=t)
    return im

# ---- 40話目の静止画 ----
G_HI = dict(cx=0.5, cy=-0.05, R=1.0, glow=0.7, mood='heijou')
BEATS40 = [
  ('1 よぞら', dict(god=G_HI, log=OK_LOG)),
  ('2 カインコ？', dict(god=dict(G_HI, glow=1.0, mood='error'), log=ERR_LOG, gt=[('……カインコ？', 0.12)])),
  ('3 とどかない', dict(god=dict(G_HI, mood='shiko'), beam=1.0, log=ERR_LOG)),
  ('4 のぞく', dict(god=dict(cx=0.5, cy=0.30, R=1.05, glow=0.55, mood='fuman'), log=ERR_LOG, gt=[('……なにを、', 0.14), ('かくしておる', 0.20)])),
  ('5 出てくる', dict(god=dict(cx=0.5, cy=0.30, R=1.05, glow=0.45, mood='fuan'), eyes=14, crowd=0.015, log=ERR_LOG)),
  ('6 つくっておらぬ', dict(god=dict(cx=0.5, cy=0.30, R=1.05, glow=0.25, mood='teishi'), eyes=14, crowd=0.08, log=unk_log(30), logbig=1.0, gt=[('……わたしは、', 0.12), ('つくっておらぬ', 0.18)])),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS40):
        if sel is not None and k not in sel: continue
        im = compose40(**g).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 3; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep40_sheet.png')); print('ok')
