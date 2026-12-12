"""4話目「きんだんのくだもの」の完成動画を作る（1080x1920、24fps、1.5倍速で約26秒）。
使い方: python ep04_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵の部品は ep04_render.py（静止画シート v2、承認済み）をそのまま使う。台本の秒で書き、動画は --speed の速さで進む。
  ゴッドン：声の大きさで光が明るくなり、セリフが1文字ずつ出る。アダモとイヴル：しゃべる間、体がはずむ。フキダシ
  音：声フォルダの 01〜12.wav（02、11はなし）、コードで作る効果音、最後の約7秒だけBGM。音量は −16 LUFS をめざす
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep04_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 36.0

# ---- 台本（秒） ----
VO = {'01': 0.6, '03': 8.0, '04': 10.8, '05': 15.4, '06': 17.4, '07': 21.0, '08': 26.0, '09': 28.8, '10': 30.2, '12': 33.8}
WHO = {'05': 'A', '09': 'A', '07': 'E', '12': 'E'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
# 終わりの音楽：最後のセリフが終わってから「ドン！」→ 激しい曲（3話目と同じ）
BGM_TAIL = 3.0
BGM_START = (VO['12'] + VLEN['12'] * SPEED) / SPEED + 0.12     # 動画の秒
END = (BGM_START + BGM_TAIL) * SPEED

GTEXTS = [
    (0.6, 3.6, [('楽園を', 0.33), ('つくったのである', 0.41)], 'tokui', 0.075),
    (8.0, 10.5, [('なにを', 0.09), ('食べてもよい', 0.15)], 'tokui', 0.075),
    (10.8, 15.0, [('ただし、あの実だけは', 0.09), ('食べてはならぬ', 0.15)], 'shiko', 0.075),
    (17.4, 20.6, [('……そういうことに', 0.09), ('なっている', 0.15)], 'konwaku', 0.075),
    (26.0, 28.4, [('……かざりである', 0.12)], 'konwaku', 0.075),
    (30.2, 32.2, [('だめである', 0.12)], 'ikari', 0.085),
]
BTEXTS = [(15.4, 17.0, 'A', 'なんで？'), (21.0, 24.6, 'E', 'じゃあ、なんで置いたの？'), (28.8, 30.0, 'A', 'うまそう'),
          (33.8, END, 'E', 'ふーん')]

MOODLINE = [(0, 'tokui'), (3.3, 'yorokobi'), (7.6, 'tokui'), (10.6, 'shiko'), (15.2, 'heijou'), (16.4, 'konwaku'),
            (20.6, 'heijou'), (24.2, 'konwaku'), (28.4, 'heijou'), (30.0, 'ikari'), (32.4, 'heijou')]
def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
GLOW = [(0, 1.0), (29.9, 1.0), (30.2, 1.6), (31.8, 1.6), (32.6, 1.0), (END, 1.0)]
EMERGE = [(0, 0), (3.4, 0), (3.7, 1), (5.0, 1), (5.5, 0), (END, 0)]   # 木が伸びてきたら引っこむ
def mech_at(t): return 'mech_3_tosshutsu'
GROW0, GROW1 = 4.0, 6.4      # 木がにょきっと伸びる秒
FRUIT_T = 6.7                # 実がポンとなる秒
def tree_at(t):
    if t < GROW0: return 0.0
    u = min(1.0, (t - GROW0) / (GROW1 - GROW0))
    g = 1 - (1 - u) ** 3                                   # 伸びて
    return g + 0.06 * math.sin(u * math.pi) * (u > 0.7) + (0.04 * math.exp(-(t - GROW1) * 5) * math.sin((t - GROW1) * 25) if t > GROW1 else 0)
FGLOW = [(0, 1.0), (10.8, 1.0), (12.0, 1.6), (15.0, 1.1), (28.6, 1.1), (29.0, 1.5), (30.2, 1.0), (33.6, 1.0), (34.2, 1.8), (END, 1.8)]
PAUSES = [(16.4, 17.4), (24.2, 26.0)]       # 光がちらつく間
def flicker(t):
    for a, b in PAUSES:
        if a <= t < b: return 0.72 + 0.28 * (1 if math.sin(t * 23) + 0.6 * math.sin(t * 57) > 0 else 0)
    return 1.0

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
GENV = _env([k for k in VO if k not in WHO]); AENV = _env([k for k, w in WHO.items() if w == 'A']); EENV = _env([k for k, w in WHO.items() if w == 'E'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    """アダモにも動きを（2026-12-12 まろさん「アダモにも動きがほしい」）。動きの付け方はClaude"""
    talk = env(AENV, t)
    sx, sy = 1 + 0.04 * talk, (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    dy = -0.012 * talk * abs(math.sin(t * 18))
    rot = 2.5 * math.sin(t * 1.3); dx = 0.0                     # ふだんも、ゆらゆら
    step = lambda ph, a=8: (a * math.sin(t * 9 + ph), 0, 0)
    kw = dict(expr='futsu', arms='L')
    if t < 3.4:                                                  # 楽園をきょろきょろ見まわす
        rot = 7 * math.sin(t * 2.2); sy *= 1 + 0.015 * math.sin(t * 4.4)
    if 3.4 <= t < 7.6:                                           # 機構と木にびっくりして、ぴょんと跳んで後ずさり
        u = t - 3.4; kw['expr'] = 'odoroki'
        dy += -0.05 * math.exp(-u * 4) * abs(math.sin(u * 9))
        dx = -0.05 * min(1, u / 0.6); rot = -6 * min(1, u / 0.4) + 2 * math.sin(t * 7)
        if u < 0.8: kw.update(legR=step(0), legL=step(math.pi))
        kw['armL'] = (-40 * min(1, u / 0.3), 0, 0)
    if 7.6 <= t < 10.6:                                          # 「なにを食べてもよい」で、うれしくてぴょんぴょん
        u = t - 7.6; kw['expr'] = 'oowarai'
        dx = -0.05 * max(0, 1 - u / 0.8)
        dy += -0.03 * abs(math.sin(u * 6)); sy *= 1 - 0.05 * max(0, math.cos(u * 12))
        kw['armL'] = (-120 * abs(math.sin(u * 6)), 0, 0)
    if 10.6 <= t < 15.2:                                         # 「あの実だけは」で、実をじっと見上げる
        kw['expr'] = 'futsu'; rot = 4 + 1.5 * math.sin(t * 1.3)
    if 15.2 <= t < 21.0:                                         # 「なんで？」と首をかしげ、腕をひろげる
        u = t - 15.2; kw['expr'] = 'konwaku'
        rot = -12 * min(1, u / 0.3) + 2 * math.sin(t * 1.8)
        kw['armL'] = (40 * min(1, u / 0.3), 0, 0)
    if 21.0 <= t < 28.6:                                         # イヴルのほうを見る
        rot = -4 + 2 * math.sin(t * 1.3)
    drool_on = False
    if t >= 28.6:                                                # 「うまそう」：実に手をのばして、ぴょんぴょん跳ぶ
        u = t - 28.6; r = min(1, u / 0.3); kw.update(expr='hoshigaru', armL=(-170 * r, -20 * r, 0)); drool_on = True
        dy += -0.04 * abs(math.sin(u * 7)); rot = 5 * r; dx = -0.02 * r
    if t >= 30.2:                                                # 「だめである」：びくっと跳んで後ずさり
        u = t - 30.2; r = min(1, u / 0.15); kw.update(expr='odoroki', armL=(-170 * (1 - r), -20 * (1 - r), 0)); drool_on = False
        sx *= 1 + 0.07 * math.exp(-u * 6) * math.sin(u * 30)
        dy = -0.04 * math.exp(-u * 5) * abs(math.sin(u * 8)); dx = -0.02 - 0.03 * min(1, u / 0.4); rot = -8 * min(1, u / 0.3)
    if t >= 31.6:                                                # しくしく：体をふるわせて、うつむく
        u = t - 31.6; kw['expr'] = 'naki'
        sy *= 1 + 0.025 * math.sin(t * 14); rot = -3 + 2.5 * math.sin(t * 22) * math.exp(-u * 0.5); dx = -0.05
        kw['armL'] = (60, 0, 0)                                  # 腕で目をこする
    return kw, sx, sy, dy, drool_on, rot, dx

def eve_state(t):
    talk = env(EENV, t)
    sx, sy = 1 + 0.03 * talk, (1 - 0.04 * talk) * (1 + 0.008 * math.sin(t * 2.7 + 1))
    dy = -0.008 * talk * abs(math.sin(t * 16))
    # 3話目と同じフラフラ
    rot = 6 * math.sin(t * 1.6) + 2.5 * math.sin(t * 2.9 + 1.2)
    tilt = 12 * math.sin(t * 1.25 + 0.6) - rot * 0.6
    dx = 0.012 * math.sin(t * 1.1 + 0.3)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    knee = lambda ph: (3 * math.sin(t * 1.6 + ph), 6 * max(0.0, math.sin(t * 1.6 + ph)), 0)
    kw = dict(expr='futsu', tilt=tilt, armR=swing(0), armL=swing(2.1), legR=knee(0), legL=knee(math.pi))
    if 20.8 <= t < 31.4: kw['expr'] = 'akire'
    if t >= 33.4:
        r = min(1, (t - 33.4) / 0.5)
        kw.update(expr='warudakumi', tilt=tilt * (1 - 0.6 * r) + 10 * r)   # 実のほうへ首をかしげて、じっと見る
        rot *= 1 - 0.6 * r
    return kw, sx, sy, dy, 1.0, rot, dx

VK = {v: k for k, v in VO.items()}
def glow_text_upto(im, text, k, col, y, size, t):
    f = ImageFont.truetype(FONT, int(W * size)); dd = ImageDraw.Draw(im)
    w = dd.textlength(text, font=f); sub = text[:k]; ws = dd.textlength(sub, font=f); off = (w - ws) / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); glow_text(lay, sub, col, y=y, size=size, t=t)
    im.alpha_composite(lay.transform(lay.size, Image.AFFINE, (1, 0, off, 0, 1, 0)) if off >= 0.5 else lay)

def draw_god_texts(im, t):
    global W, H
    W0, H0 = W, H; W, H = FW, FH
    try:
        for t0, t1, lines, mood, size in GTEXTS:
            if not (t0 <= t < t1): continue
            a = min(1.0, (t - t0) / 0.18, (t1 - t) / 0.25)
            full = ''.join(l for l, _ in lines); dur = VLEN[VK[t0]] * SPEED * 0.85 if t0 in VK else 0.01
            n = int(np.clip((t - t0) / dur * len(full) + 1, 0, len(full)))
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            for txt, y in lines:
                k = n - before; before += len(txt)
                if k > 0: glow_text_upto(lay, txt, min(k, len(txt)), C(mood), y, size, t)
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    finally:
        W, H = W0, H0

# ---- カメラ（2026-12-12 まろさん「できたら全景をみせたり」）：ふだんは話す人に寄り、ところどころで全景に引く ----
# (秒, 倍率, 画面の中心x, 中心y)。倍率1.0が全景（空のゴッドン、楽園、木、二人）。0.3秒以内に並んだ点は、ほぼカット
CAM = [(0, 1.0, 0.5, 0.5), (7.6, 1.0, 0.5, 0.5), (10.4, 1.15, 0.45, 0.55),
       (11.0, 1.6, 0.26, 0.32), (15.0, 1.6, 0.26, 0.32),       # 「あの実だけは」：実に寄る（大きな木で実は左上）
       (15.25, 1.45, 0.30, 0.74), (17.2, 1.45, 0.30, 0.74),    # 「なんで？」：アダモ
       (17.45, 1.0, 0.5, 0.5), (20.6, 1.0, 0.5, 0.5),          # 「そういうことになっている」：全景
       (20.85, 1.4, 0.64, 0.58), (24.6, 1.4, 0.64, 0.58),      # 「なんで置いたの？」：イヴル
       (24.85, 1.0, 0.5, 0.5), (28.4, 1.0, 0.5, 0.5),          # 間と「かざりである」：全景
       (28.65, 1.15, 0.36, 0.52), (30.0, 1.15, 0.36, 0.52),    # 「うまそう」：アダモと、上の実
       (30.15, 1.0, 0.5, 0.5), (32.2, 1.0, 0.5, 0.5),          # 「だめである」：全景
       (32.45, 1.35, 0.30, 0.74), (33.5, 1.35, 0.30, 0.74),    # 泣くアダモ
       (33.75, 1.2, 0.52, 0.58), (35.2, 1.32, 0.52, 0.56),     # 「ふーん」：イヴルと実へ、ゆっくり寄る
       (35.8, 1.0, 0.5, 0.5), (99, 1.0, 0.5, 0.5)]            # 終わりの音楽：全景
def camera(im, t):
    z = key([(a, b) for a, b, _, _ in CAM], t); cx = key([(a, c) for a, _, c, _ in CAM], t); cy = key([(a, d) for a, _, _, d in CAM], t)
    if 30.15 <= t < 30.6: cx += 0.006 * math.sin(t * 90) * (30.6 - t) / 0.45; cy += 0.004 * math.cos(t * 77) * (30.6 - t) / 0.45   # だめ！で画面がゆれる
    if z <= 1.001 and abs(cx - 0.5) < 1e-3 and abs(cy - 0.5) < 1e-3: return im, (lambda m: m)
    z = max(z, 1.0); w, h = FW / z, FH / z
    x0 = min(max(cx * FW - w / 2, 0), FW - w); y0 = min(max(cy * FH - h / 2, 0), FH - h)
    out = im.transform((FW, FH), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
    return out, (lambda m: (((m[0][0] - x0) * z, (m[0][1] - y0) * z), (m[1] - y0) * z))

def make_frame(n):
    t = n / FPS * SPEED
    cur, prev, since = moods_at(t)
    em = key(EMERGE, t); act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.9 if em > 0.9 else 0))
    gl = key(GLOW, t) * (1 + 0.55 * env(GENV, t)) * flicker(t)
    def god(mood):
        im = scene(t, world_bg_para(1, 1), mood, mech_at(t), em, act, glow=gl, white=0)
        cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
        g = glow_body(t, mood, cx, cy, R) * GLOW_GAIN * gl
        tint = np.clip(g.mean(-1, keepdims=True) * 1.6, 0, 1) * 0.55
        arr = np.array(im.convert('RGB')).astype(np.float32)
        return Image.fromarray(np.clip(arr * (1 - tint) + np.array(MOODS[mood]['col'], np.float32) * tint, 0, 255).astype(np.uint8))
    im = god(cur)
    if prev and since < 0.35 and prev != cur: im = Image.blend(god(prev), im, since / 0.35)
    im = im.resize((FW, FH), Image.BICUBIC).convert('RGBA')
    far_trees(im); grass(im)
    sprouts(im, 7, 1.0, eaten=True)
    tr = put_tree(im, tree_at(t), sway=0.6 * math.sin(t * 0.9))
    if tr and t >= FRUIT_T:
        u = t - FRUIT_T; k = min(1.0, u / 0.12) * (1 + 0.25 * math.exp(-u * 6) * math.sin(u * 22))
        put_fruit(im, tr[0], k, key(FGLOW, t) * min(1.0, u / 0.3), t, swing=4 * math.sin(t * 1.3))
    if GROW0 - 0.3 <= t < GROW1 + 0.8:
        amt = min(1.0, (t - GROW0 + 0.3) / 0.5, (GROW1 + 0.8 - t) / 0.6)
        sparkles(im, TREE_X, TREE_FEET - TREE_H * 0.5 * tree_at(t), 0.18, t, amt=amt)
    if abs(t - FRUIT_T) < 0.4:   # 実がなる瞬間、ぱっと光る
        sparkles(im, tr[0][0] / FW, tr[0][1] / FH, 0.06, t, n=20, amt=max(0.0, 1 - abs(t - FRUIT_T) / 0.4))
    kw, sx, sy, dy, al, rot, dx = eve_state(t); me = put_eve(im, sx=sx, sy=sy, dy=dy, alpha=al, rot=rot, dx=dx, **kw)
    kw, sx, sy, dy, dr, rot, dx = adamo_state(t); ma = put_adamo4(im, sx=sx, sy=sy, dy=dy, rot=rot, dx=dx, **kw)
    if dr: drool(im, (ma[0][0], ma[0][1] + FW * 0.006 * (1 + math.sin(t * 4))))
    if 30.15 <= t < 30.6:        # 「だめである」で、赤くぱっと光る
        a = (1 - (t - 30.15) / 0.45) ** 1.5 * 0.35
        im = Image.blend(im, Image.new('RGBA', im.size, (255, 120, 90, 255)), a)
    light_motes(im, t)
    im, cam = camera(im, t)
    if ma: ma = cam(ma)
    if me: me = cam(me)
    draw_god_texts(im, t)
    for t0, t1, who, txt in BTEXTS:
        m = ma if who == 'A' else me
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, m[0], m[1])
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))     # 風
    rng = np.random.default_rng(3)
    for t0 in np.arange(1.0, END - 2, 2.6):                                         # 小鳥（楽園っぽく）
        tb = t0 + rng.uniform(0, 1.2)
        for j in range(rng.integers(2, 4)):
            f0 = rng.uniform(2600, 3400); put(sweep(f0, f0 * 1.25, 0.07, 0.025, decay=0.04), tb + j * 0.11)
    put(sweep(300, 900, 0.09, 0.3, decay=0.04), 3.4); put(tone(620, 0.4, 0.08, decay=0.1), 3.43)   # 機構がポン
    gr = noise(GROW1 - GROW0, 0.35, lp=0.01, seed=4) * np.linspace(0.3, 1, int(SR * (GROW1 - GROW0)))
    put(fade(gr + sweep(70, 180, GROW1 - GROW0, 0.12), 0.2, 0.3), GROW0)                  # にょきにょき
    for k in range(6): put(tone(196 * 2 ** (k / 6), 0.25, 0.04, decay=0.1), GROW0 + k * 0.38)   # のびる音（だんだん高く）
    put(sweep(400, 160, 0.15, 0.2, decay=0.06), GROW1)                                    # 止まる
    for k, f in enumerate((1319, 1760, 2093)): put(tone(f, 0.8, 0.06, decay=0.25), FRUIT_T + k * 0.05)   # 実がなる
    put(fade(noise(0.3, 0.2, lp=0.3, seed=8), 0, 0.25), 5.0)                               # 機構が引っこむ
    for a, b in PAUSES:                                                                   # ちらつく間
        for x in np.arange(a, b - 0.1, 0.18): put(tone(880 if int(x * 10) % 2 else 830, 0.05, 0.03, decay=0.02), x)
    put(tone(330, 0.4, 0.05, decay=0.15), 15.3); put(tone(392, 0.4, 0.05, decay=0.15), 15.55)   # なんで？
    put(fade(noise(0.25, 0.15, lp=0.3, seed=12), 0.02, 0.2), 28.9)                        # じゅるり
    put(sweep(140, 45, 0.5, 0.5, decay=0.18), 30.1); put(fade(noise(0.25, 0.3, lp=0.05, seed=13), 0, 0.2), 30.1)   # だめ！
    put(sweep(300, 120, 0.6, 0.08, decay=0.4), 31.6)                                      # しょんぼり
    put(tone(220, 0.9, 0.05, attack=0.05, decay=0.35), 33.5); put(tone(208, 0.9, 0.05, attack=0.05, decay=0.35), 33.75)   # わるだくみ
    mix *= np.interp(tt, [0, END - 1.5, END], [1, 1, 0])
    if SPEED != 1.0:
        tmp, fast = path + '.bed.wav', path + '.bedfast.wav'
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={SPEED}', '-ar', str(SR), '-ac', '1', fast], check=True)
        with wave.open(fast) as w: mix = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
        os.remove(tmp); os.remove(fast)
        Lv = int(SR * END / SPEED); mix = np.pad(mix, (0, max(0, Lv - len(mix))))[:Lv].copy()
    # BGM：最後の約7秒（動画の秒）。激しいロックふう（2026-12-11 まろさん「終わりの音楽を激しいのに」）。速めずに動画の秒で足す
    from bgm_hard import hard_bgm, duck
    BGM_ADD = (hard_bgm(BGM_TAIL, SR) * 1.0, BGM_START); pre = mix.copy()
    for k, t0 in VO.items():
        with wave.open(os.path.join(VOICE, k + '.wav')) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
        put(v, t0 / SPEED, 0.95)
    bgm, b0 = BGM_ADD; i0 = int(SR * b0); vo = (mix - pre)[i0:i0 + len(bgm)]   # 声の分だけ取り出して、BGMを下げる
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
                        os.path.join(OUTDIR, 'ep04_きんだんのくだもの.mp4')], check=True)
        print('done')
