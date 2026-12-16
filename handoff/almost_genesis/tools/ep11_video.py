"""11話目「アクセスきんし」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep11_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep11_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  楽園の中（1〜6）：ゴッドンが話すときは引き、ふたりが話すときは寄り。命の木が金色に光る → 楽園アクセス禁止、ジェネっ！！ → 地面ごと右へすべって画面の外へ
  楽園の外（7〜11）：門の前の寄り（ZOOM_OUT）。目玉の赤い丸がギョロキョロ、ハサミと口がガシャンガシャン、ときどきトゲトゲが頭の上を通る
  → 蛇が門の上からにゅるっと → 機械は蛇を見て止まる（なにもしない）→ ふたりじとっ → ドン！
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep11_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 4.6, '03': 6.4, '04': 12.0, '05': 14.4, '06': 20.0, '07': 20.9, '08': 26.6, '09': 28.8, '10': 31.6}
WHO = {'01': 'G', '02': 'E', '03': 'G', '04': 'A', '05': 'G', '06': 'A', '07': 'E', '08': 'A', '09': 'E', '10': 'S'}
TXT = {'02': '……やっと？', '04': 'あれも、うまい？', '06': '……あ', '07': 'ちょっと', '08': 'ちり、しかない', '09': '……食べないで',
       '10': 'ぼくは、出入り自由なんだけどね'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {'01': ([('ばつを、', 0.09), ('考えたのである', 0.15)], 0.075),
      '03': ([('あっちの木の実まで食べられたら、', 0.08), ('神はこまるのである', 0.14)], 0.055),
      '05': ([('おまえたちは、', 0.07), ('楽園アクセス禁止である！', 0.12), ('ジェネっ！！', 0.18)], 0.06)}
SHAKE_T = {'05': 0.6}
OUT_T = 23.0          # 楽園の外へ（場面がかわる）
POP = 19.6            # ポン！ 地面がめくれる
DON = 37.0
BGM_TAIL = 3.0
BGM_START = max(VO['10'] + VLEN['10'] * SPEED, DON + 0.3) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
BTEXTS = [(a, min(b, OUT_T - 0.4) if a < OUT_T else b, w, x) for a, b, w, x in BTEXTS]
GTEXTS = [(t0, t0 + max(1.2, VLEN[k] * SPEED + 0.6), k) for k, t0 in VO.items() if k in GT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
MOODLINE = [(0, 'shiko'), (6.2, 'tokui'), (14.2, 'ikari')]
GLOW = [(0, 1.0), (6.6, 1.0), (7.4, 1.4), (14.0, 1.4), (14.6, 1.6), (99, 1.6)]
LIFEK = [(0, 0.0), (6.9, 0.0), (7.7, 1.0), (14.0, 1.0), (15.0, 0.0)]          # 命の木が金色に光る
EMERGE = [(0, 0.0), (14.3, 0.0), (15.0, 1.0), (99, 1.0)]                         # 殻が開いて機構がにゅっと
WIDE = (1.0, 0.5, 0.5)
CAM = [(0, WIDE), (4.2, WIDE), (4.5, ZOOM), (6.0, ZOOM), (6.3, WIDE), (11.6, WIDE), (11.9, ZOOM), (13.9, ZOOM), (14.2, WIDE), (99, WIDE)]
def cam_at(t):
    for (t0, a), (t1, b) in zip(CAM, CAM[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u)
            # 倍率は対数で（寄り・引きが同じ速さに見えるように）
            z = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * u)
            return (z, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
    return CAM[-1][1]

def moods_at(t):
    cur = MOODLINE[0][1]; prev = None; since = 99
    for tt, m in MOODLINE:
        if t >= tt: prev, cur, since = cur, m, t - tt
    return cur, prev, since

def _env(keys):
    step = 1 / 100; n = int(END / step) + 1; e = np.zeros(n)
    for k in keys:
        with wave.open(os.path.join(VOICE, k + '.wav')) as w:
            sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
        hop = int(sr * step / SPEED)
        r = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v) - hop, hop)])
        i0 = int(VO[k] / step); e[i0:i0 + len(r)] = np.maximum(e[i0:i0 + len(r)], r[:max(0, n - i0)])
    e = e / max(e.max(), 1e-6); kk = np.exp(-np.arange(12) / 4); kk /= kk.sum()
    return np.convolve(e, kk)[:n]
AENV, EENV, SENV, GENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AESG')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))


# ---- 立ち位置（ふたりはコートを着て、木の前に立ったまま） ----
BA, BE = BASE_A, BASE_E
def stand_kw(base): return depth(0.93, base, base)
POINT = [(0.4, 2.6, P_GRASS), (3.2, 5.3, P_TREE), (7.7, 9.3, P_SNAKE)]       # アダモが指さす（始め、終わり、腕の角度）

def adamo_state(t):
    talk = env(AENV, t)
    kw = stand_kw(BA)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] = 2.0 * math.sin(t * 1.3)
    kw.update(expr='futsu', coat=True, **A1)
    for a, b, ang in POINT:
        r = min(1.0, (t - a) / 0.25, (b - t) / 0.25)
        if r > 0:
            kw['dx'] = kw.get('dx', 0.0) + PDX * r * r * (3 - 2 * r)
            if r > 0.5: kw['arm_out'] = (ang[0], ang[1] + 6 * math.sin(t * 5), ang[2])
    if 16.9 <= t < 22.0: kw['expr'] = 'konwaku'                       # まぶしい
    if 30.0 <= t < 32.6: kw['rot'] += 4 * math.sin((t - 30.0) * 1.4)  # じっと見る
    return kw

def eve_state(t):
    talk = env(EENV, t)
    kw = stand_kw(BE)
    kw['sy'] *= (1 + 0.008 * math.sin(t * 2.7 + 1)) * (1 - 0.04 * talk); kw['sx'] *= 1 + 0.03 * talk
    kw['dy'] += -0.008 * talk * abs(math.sin(t * 17))
    kw['rot'] = 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    tilt = 8 * math.sin(t * 1.25 + 0.6)
    r = min(1.0, max(0.0, (t - 25.8) / 0.5)); tilt = tilt * (1 - r) + (-12 + 2 * math.sin(t * 1.3)) * r   # そっぽを向く
    kw.update(expr='futsu', tilt=tilt, armR=swing(0), armL=swing(2.1), coat=COAT_E)
    if 6.6 <= t < 15.4: kw['expr'] = 'akire'
    if 20.2 <= t < 22.0: kw['expr'] = 'akire'
    if 30.9 <= t < 32.4: kw['expr'] = 'odoroki'                      # やわらかい
    if t >= 32.4: kw['expr'] = 'uttori'
    kw['blush'] = min(1.0, max(0.0, (t - 32.4) / 0.4)) * (1 - 0.3 * min(1.0, max(0.0, (t - 36.0) / 1.0)))   # 照れる
    kw['bloom'] = key([(0, 0.0), (33.5, 0.0), (33.75, 1.35), (34.0, 1.0), (99, 1.0)], t)                       # ぽんと咲く
    return kw

# 蛇：しゃべるたびに別の所からニュッと出て、しゃべらない間はかくれる（場所 A/B/C は ep10_render.py）
SNAKE_OUT = [('A', 6.3, 9.0), ('B', 9.4, 11.6), ('C', 35.3, 99)]   # 場所、出る、かくれる
def snake_state(t):
    for sp, a, b in SNAKE_OUT:
        if a <= t < b + 0.3:
            out = min(1.0, (t - a) / 0.3, (b + 0.3 - t) / 0.3); out = out * out * (3 - 2 * out)
            talk = env(SENV, t)
            S = SPOTS[sp]; hx, hy = S['head']
            kw = dict(S, head=(hx, hy - 0.005 * talk * abs(math.sin(t * 15))), out=out, expr='futsu', sway=0.4 + 0.6 * talk,
                      head_rot=4 * math.sin(t * 1.7), tongue=0.7 if math.sin(t * 4.3) > 0.85 else 0.0)
            if sp == 'B': kw['expr'] = 'konwaku'
            if sp == 'C': kw['expr'] = 'akire' if t < 37.0 else 'warudakumi'
            return kw
    return None


# ---- 立ち位置 ----
BA, BE = BASE_A, BASE_E
def stand_kw(base): return depth(0.93, base, base)
def slide_at(t):
    """地面ごと右へ：だんだん速く、画面の外まで"""
    u = min(1.0, max(0.0, (t - POP - 0.2) / 2.8)); return 0.95 * u * u
def outside(t): return t >= OUT_T

def adamo_state(t):
    talk = env(AENV, t)
    kw = stand_kw(BA)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] = 2.0 * math.sin(t * 1.3)
    kw.update(expr='futsu', coat=True, **A1)
    if 11.8 <= t < 14.2: kw['expr'] = 'hoshigaru'
    if 14.5 <= t < 25.6: kw['expr'] = 'odoroki'
    if 26.4 <= t < 28.0: kw['rot'] += -6                                # 地面を見る（ちり）
    if t >= 35.4: kw['expr'] = 'konwaku'
    if not outside(t):
        sl = slide_at(t); kw['dx'] = kw.get('dx', 0.0) + sl
        if sl > 0: kw['rot'] += -5 * min(1.0, sl * 6)                      # うしろにのけぞる
    return kw

def eve_state(t):
    talk = env(EENV, t)
    kw = stand_kw(BE)
    kw['sy'] *= (1 + 0.008 * math.sin(t * 2.7 + 1)) * (1 - 0.04 * talk); kw['sx'] *= 1 + 0.03 * talk
    kw['dy'] += -0.008 * talk * abs(math.sin(t * 17))
    kw['rot'] = 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    kw.update(expr='futsu', tilt=8 * math.sin(t * 1.25 + 0.6), armR=swing(0), armL=swing(2.1), coat=COAT_E, bloom=1.0)
    if 4.4 <= t < 6.4: kw['expr'] = 'akire'
    if 11.8 <= t < 14.2: kw['expr'] = 'akire'
    if 14.5 <= t < 25.6: kw['expr'] = 'odoroki'
    if t >= 28.6: kw['expr'] = 'akire'
    if not outside(t):
        sl = slide_at(t); kw['dx'] = kw.get('dx', 0.0) + sl
        if sl > 0: kw['rot'] += -6 * min(1.0, sl * 6)
    return kw

# ---- 楽園の外の機械 ----
SNAKE_IN, SNAKE_HANG = 30.4, 31.2                 # 蛇が門の上から出はじめる、出おわる
FREEZE = 30.6                                      # 機械は蛇を見て止まる（なにもしない）
GASHA = 23.6                                       # ふたりのほうへ、いっせいにガシャッ
SPIKE_PASS = [(25.0, 1), (29.0, -1)]               # トゲトゲが頭の上を通る（秒、向き）
def guards_at(t):
    """目玉の向き、ハサミと口、トゲトゲ"""
    if t < FREEZE:
        EYE_LOOK[0] = eye_dart(t, start=GASHA) if t >= GASHA else (0.0, 0.2)
        sh = {}
        if GASHA <= t < GASHA + 0.35: sh = dict(claw=True, mouth=True)
        elif t >= GASHA + 0.9: sh = dict(claw=chomp(t, 1.0, 0.0, 0.3), mouth=chomp(t, 0.8, 0.45, 0.25))
    else:
        u = min(1.0, (t - FREEZE) / 0.12); EYE_LOOK[0] = (0.6 * u, 0.6 - 0.25 * u)     # ギョロッと蛇を見る
        sh = {}
    GUARD_SHUT.clear(); GUARD_SHUT.update(sh)
    SPIKE_SWING[0] = None
    for a, d in SPIKE_PASS:
        if a <= t < a + 0.7:
            u = (t - a) / 0.7; SPIKE_SWING[0] = d * (-34 + 68 * u); SPIKE_SPEED[0] = d * 1.0

SNAKE_PATH = [(0.675, 0.36), (0.675, 0.31), (0.68, 0.25), (0.69, 0.20), (0.715, 0.18), (0.74, 0.20), (0.76, 0.24), (0.775, 0.27), (0.79, 0.29)]
def snake_pts(t):
    """蛇は門のうしろから、アーチの上をこえて、にゅるっとぶらさがる。頭が道すじにそって進む"""
    path = SNAKE_PATH
    u = min(1.0, max(0.0, (t - SNAKE_IN) / (SNAKE_HANG - SNAKE_IN))); u = u * u * (3 - 2 * u)
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]; L = sum(seg); cut = (1 - u) * L * 0.62
    out = []; acc = 0.0
    for (a, b), d in zip(zip(path, path[1:]), seg):
        if acc + d <= cut: acc += d; continue
        if not out:
            r = max(0.0, (cut - acc) / d); out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r))
        out.append(b); acc += d
    sway = 0.004 * math.sin(t * 2.2) * u
    return [((x + (sway if k < 3 else 0)) * FW, y * FH) for k, (x, y) in enumerate(out)]

def snake_state(t):
    if t < SNAKE_IN: return None
    talk = env(SENV, t); pts = snake_pts(t)
    hx, hy = pts[0][0] / FW, pts[0][1] / FH - 0.004 * talk * abs(math.sin(t * 15))
    return dict(head=(hx, hy), pts=[(hx * FW, hy * FH)] + pts[1:], expr='warudakumi' if t < 35.2 else 'futsu',
                head_rot=4 * math.sin(t * 1.7), tongue=0.7 if math.sin(t * 4.3) > 0.85 else 0.0)
SNAKE_BARS = (0.725, 0.195, 0.80, 0.30)
VK = {v: k for k, v in VO.items()}
def glow_text_upto(im, text, k, col, y, size, t):
    f = ImageFont.truetype(FONT, int(W * size)); dd = ImageDraw.Draw(im)
    w = dd.textlength(text, font=f); sub = text[:k]; ws = dd.textlength(sub, font=f); off = (w - ws) / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); glow_text(lay, sub, col, y=y, size=size, t=t)
    im.alpha_composite(lay.transform(lay.size, Image.AFFINE, (1, 0, off, 0, 1, 0)) if off >= 0.5 else lay)
def draw_god_texts(im, t, mood):
    global W, H
    W0, H0 = W, H; W, H = FW, FH
    try:
        for t0, t1, k in GTEXTS:
            if not (t0 <= t < t1): continue
            lines, size = GT[k]
            a = min(1.0, (t - t0) / 0.12, (t1 - t) / 0.25)
            full = ''.join(l for l, _ in lines); dur = VLEN[k] * SPEED * 0.85
            n = int(np.clip((t - t0) / dur * len(full) + 1, 0, len(full)))
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            for txt, y in lines:
                kk = n - before; before += len(txt)
                if kk > 0: glow_text_upto(lay, txt, min(kk, len(txt)), C(mood), y, size, t)
            if k in SHAKE_T:                                          # ふるえる（怒り）
                s = SHAKE_T[k]
                lay = lay.transform(lay.size, Image.AFFINE, (1, 0, 6 * s * math.sin(t * 60), 0, 1, 4 * s * math.cos(t * 53)))
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    finally:
        W, H = W0, H0

def shake(im, ox, oy):
    z = 1.04; cx, cy = im.width / 2, im.height / 2
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx - cx / z + ox, 0, 1 / z, cy - cy / z + oy), Image.BICUBIC)


def snake_mouth(T):
    if not SN[0]: return None
    (mx, my), top = SN[0]
    cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH
    return T((((mx - cx) * 0.5 + cx, (my - cy) * 0.5 + cy), (top - cy) * 0.5 + cy))

def compose_out(t, args, cam):
    """楽園の外：compose11 と同じ入れかえで compose7 を描き、寄って、足もとの機械を前に描く"""
    global world_bg_para, far_trees, grass, sprouts, put_tree, TREE_WIDE_DX
    saved = world_bg_para, far_trees, grass, sprouts, put_tree, TREE_WIDE_DX
    world_bg_para = world_bg_waste; far_trees = lambda im: None; grass = waste_ground
    sprouts = lambda *a, **k: None; put_tree = put_gate; TREE_WIDE_DX = 0.0
    try:
        im = compose7(t, 'heijou', **args).convert('RGBA')
    finally:
        world_bg_para, far_trees, grass, sprouts, put_tree, TREE_WIDE_DX = saved
    ma, me = LAST
    im, T = zoom_to(im, *cam); ma, me = T(ma), T(me)
    z = cam[0]; w, h = FW / z, FH / z
    x0 = min(max(cam[1] * FW - w / 2, 0), FW - w); y0 = min(max(cam[2] * FH - h / 2, 0), FH - h)
    cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH
    put_guards(im, post=(0.5 * z, lambda x, y: (((cx + (x - cx) * 0.5) - x0) * z, ((cy + (y - cy) * 0.5) - y0) * z)))
    return im, T, ma, me

def make_frame(n):
    t = n / FPS * SPEED
    kwA, kwE, kwS = adamo_state(t), eve_state(t), snake_state(t)
    SN[0] = None
    if outside(t):
        guards_at(t)
        coat = props9(None, t, None)                                  # アダモのコート
        def extra(lay, ma, me):
            coat(lay, ma, me)
            if kwS:
                SN[0] = put_snake(lay, t=t, **kwS); gate_bars_over(lay, SNAKE_BARS)
        zz = ZOOM_OUT[0] * (1 + 0.04 * min(1.0, (t - OUT_T) / 14))
        im, T, ma, me = compose_out(t, dict(glow=0.0, adamo_kw=kwA, eve_kw=kwE, wide=0.5, extra=extra), (zz, ZOOM_OUT[1], ZOOM_OUT[2]))
        cur = 'heijou'
    else:
        cur, prev, since = moods_at(t)
        LIFE[0] = key(LIFEK, t)
        em = key(EMERGE, t)
        act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.8 if em > 0.9 else 0))
        gl = key(GLOW, t) * (1 + 0.35 * env(GENV, t))
        sl = slide_at(t); sg = slide_ground(sl) if t >= POP else None
        base = props9(None, t)
        def extra(lay, ma, me):
            if sg: sg(lay, ma, me)
            base(lay, ma, me)
            if 12.2 <= t < 14.0: drool(lay, ma[0])                     # よだれ
        args = dict(glow=gl, mech='mech_6_hoshutsu', emerge=em, active=act, adamo_kw=kwA, eve_kw=kwE, wide=0.5, extra=extra)
        im = compose7(t, cur, **args)
        if prev and since < 0.35 and prev != cur:
            im = Image.blend(compose7(t, prev, **args).convert('RGBA'), im.convert('RGBA'), since / 0.35)
        im = im.convert('RGBA'); ma, me = LAST
        im, T = zoom_to(im, *cam_at(t)); ma, me = T(ma), T(me)
    ms = snake_mouth(T)
    draw_god_texts(im, t, cur)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        m = {'A': ma, 'E': me, 'S': ms}[who]
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    for a, b, s in ((14.4, 15.2, 0.6), (POP, POP + 0.3, 0.6)):
        if a <= t < b: im = shake(im, 10 * s * math.sin(t * 90), 7 * s * math.cos(t * 77))
    if GASHA <= t < GASHA + 0.25:
        s = (GASHA + 0.25 - t) / 0.25; im = shake(im, 10 * s * math.sin(t * 90), 8 * s * math.cos(t * 77))
    if DON <= t < DON + 0.35:
        s = (DON + 0.35 - t) / 0.35; im = shake(im, 14 * s * math.sin(t * 90), 10 * s * math.cos(t * 77))
    if t < FADE_IN:
        im = Image.blend(Image.new('RGB', im.size, 'black'), im.convert('RGB'), t / FADE_IN)
    d = abs(t - OUT_T)                                                       # 場面がかわる：暗くなって、明るくなる
    if d < 0.5: im = Image.blend(Image.new('RGB', im.size, 'black'), im.convert('RGB'), d / 0.5)
    im.convert('RGB').save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))
    return n

# ---- 音（台本の秒で作って、声以外を --speed 倍に速める） ----
SR = 48000
def tone(f, dur, amp, attack=0.01, decay=None):
    tt = np.arange(int(SR * dur)) / SR
    return np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / attack) * (np.exp(-tt / decay) if decay else 1) * amp
def sweep(f0, f1, dur, amp, decay=None):
    f = np.linspace(f0, f1, int(SR * dur)); tt = np.arange(len(f)) / SR
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * amp * (np.exp(-tt / decay) if decay else 1)
def noise(dur, amp, lp=0.02, seed=1):
    r = np.random.default_rng(seed).normal(0, 1, int(SR * dur)); k = max(1, int(1 / lp))
    return np.convolve(r, np.ones(k) / k, 'same') * math.sqrt(k) * amp
def fade(x, a, b):
    e = np.ones(len(x)); na, nb = int(SR * a), int(SR * b)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] = np.linspace(1, 0, nb)
    return x * e
def make_audio(path):
    L = int(SR * END); mix = np.zeros(L); tt = np.arange(L) / SR
    def put(x, t, g=1.0):
        i = int(SR * t); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * g
    wind = noise(END, 0.04, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))
    mix += wind * np.where(tt < OUT_T, 1.0, 1.8)                                                 # 荒れ地は風が強い
    put(tone(523, 2.4, 0.05, attack=0.6) + tone(659, 2.4, 0.04, attack=0.6) + tone(784, 2.4, 0.035, attack=0.6), 6.9)   # 命の木が光る
    put(sweep(200, 520, 0.6, 0.18, decay=0.4), 14.3)                                             # 機構がにゅっと
    put(sweep(400, 900, 0.12, 0.35, decay=0.06), POP)                                            # ポン！
    put(fade(noise(2.8, 0.10, lp=0.3, seed=5), 0.3, 0.6) * np.linspace(0.4, 1.0, int(SR * 2.8)), POP + 0.2)   # スーッ
    def gasha(t, g=1.0, seed=1):
        put(fade(noise(0.12, 0.35 * g, lp=0.6, seed=seed), 0.002, 0.08), t); put(tone(180, 0.15, 0.2 * g, decay=0.05), t)
    gasha(GASHA, 1.4, 3)                                                                           # いっせいにガシャッ
    t0 = GASHA + 0.9
    for per, ph, g, sd in ((1.0, 0.0, 0.5, 11), (0.8, 0.45, 0.4, 13)):                            # ガシャン、ガシャン（ハサミと口）
        tc = math.ceil((t0 + ph) / per) * per - ph
        while tc < FREEZE:
            gasha(tc, g, sd); tc += per
    for a, d in SPIKE_PASS: put(fade(noise(0.7, 0.25, lp=0.03, seed=int(a)), 0.3, 0.3), a)       # ブォン（トゲトゲ）
    put(sweep(250, 650, 0.35, 0.18, decay=0.25), SNAKE_IN)                                        # にゅるっ
    put(sweep(120, 45, 0.6, 0.6, decay=0.25), DON); put(fade(noise(0.25, 0.25, lp=0.05, seed=77), 0, 0.2), DON)        # ドン！
    mix *= np.interp(tt, [0, END - 1.5, END], [1, 1, 0])
    if SPEED != 1.0:
        tmp, fast = path + '.bed.wav', path + '.bedfast.wav'
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={SPEED}', '-ar', str(SR), '-ac', '1', fast], check=True)
        with wave.open(fast) as w: mix = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
        os.remove(tmp); os.remove(fast)
        Lv = int(SR * END / SPEED); mix = np.pad(mix, (0, max(0, Lv - len(mix))))[:Lv].copy()
    from bgm_hard import hard_bgm, duck
    BGM_ADD = (hard_bgm(BGM_TAIL, SR) * 1.0, BGM_START); pre = mix.copy()
    for k, t0 in VO.items():
        with wave.open(os.path.join(VOICE, k + '.wav')) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
        put(v, t0 / SPEED, 0.95)
    bgm, b0 = BGM_ADD; i0 = int(SR * b0); vo = (mix - pre)[i0:i0 + len(bgm)]
    put(duck(bgm[:len(vo)], vo, SR), b0)
    mix = mix / max(np.abs(mix).max(), 1e-6) * 0.89
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(os.path.join(OUTDIR, 'frames'), exist_ok=True)
    n0, n1 = int(T_FROM * FPS), int((T_TO or END / SPEED) * FPS)
    todo = [n for n in range(n0, n1) if not os.path.exists(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))]
    with Pool(JOBS) as p:
        for k, _ in enumerate(p.imap_unordered(make_frame, todo, chunksize=4)):
            if k % 96 == 0: print('frame', k, '/', len(todo), flush=True)
    if T_TO is None and T_FROM == 0:
        make_audio(os.path.join(OUTDIR, 'audio.wav'))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(OUTDIR, 'frames', '%04d.png'),
                        '-i', os.path.join(OUTDIR, 'audio.wav'), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        os.path.join(OUTDIR, 'ep11_アクセスきんし.mp4')], check=True)
        print('done')
