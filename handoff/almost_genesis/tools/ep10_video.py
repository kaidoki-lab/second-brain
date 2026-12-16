"""10話目「なまえ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep10_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep10_render.py（静止画シート v5、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  ずっと引きの画で、カメラで寄る。ゴッドンが話すときは引き。
  アダモが指さして名前をつける（うまい、かたい、ひも）→ 蛇はしゃべるたびに別の所からニュッと出る → ゴッドン「神は？」→ まぶしい → 暗くなる
  → イヴル「じゃあ、わたしは？」→ アダモ「……やわらかい」→ イヴルが照れて「……イヴル！」、頭の花がぽんと咲く → 蛇「ぼくは、ひもなのにね」→ ドン！
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep10_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 3.6, '03': 6.8, '04': 8.0, '05': 9.9, '06': 12.0, '07': 13.6, '08': 16.4, '09': 20.4, '10': 22.2,
      '11': 26.4, '12': 30.2, '13': 32.8, '14': 35.8}
WHO = {'01': 'A', '02': 'A', '03': 'S', '04': 'A', '05': 'S', '06': 'E', '07': 'A', '08': 'G', '09': 'A', '10': 'G',
       '11': 'E', '12': 'A', '13': 'E', '14': 'S'}
TXT = {'01': 'これは、うまい', '02': 'これは、かたい', '03': 'ぼくは？', '04': 'ひも', '05': '……ひも', '06': 'なにしてるの',
       '07': 'なまえ、つけてる', '09': 'まぶしい', '11': '……じゃあ、わたしは？', '12': '……やわらかい', '13': '……イヴル！',
       '14': 'ぼくは、ひもなのにね'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {'08': ([('神は？', 0.09), ('神はなんであるか？', 0.15)], 0.075),
      '10': ([('……明るさを、', 0.09), ('下げるのである', 0.15)], 0.07)}
SHAKE_T = {}
DON = 39.0
BGM_TAIL = 3.0
BGM_START = max(VO['14'] + VLEN['14'] * SPEED, DON + 0.3) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = [(t0, t0 + max(1.2, VLEN[k] * SPEED + 0.6), k) for k, t0 in VO.items() if k in GT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
MOODLINE = [(0, 'heijou'), (16.0, 'tokui'), (22.0, 'konwaku'), (26.0, 'heijou')]
GLOW = [(0, 1.0), (15.9, 1.0), (16.9, 1.7), (22.4, 1.7), (24.2, 0.45), (25.6, 0.45), (26.4, 0.6), (99, 0.6)]   # 「神は？」で明るく → 「明るさを下げる」で暗く
# カメラ：(秒, (倍率, 中心x, 中心y))。引き＝(1, 0.5, 0.5)
WIDE = (1.0, 0.5, 0.5)
CAM = [(0, ZOOM), (5.8, ZOOM), (6.2, ZS), (11.4, ZS), (11.8, ZOOM), (15.9, ZOOM), (16.3, WIDE), (19.9, WIDE), (20.2, ZOOM),
       (21.8, ZOOM), (22.1, WIDE), (25.8, WIDE), (26.2, ZOOM), (32.0, ZOOM), (32.5, ZE), (35.0, ZE), (35.4, ZS), (99, ZS)]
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

def snake_mouth(T):
    """蛇の口とてっぺんを、引きの画・寄りに合わせて画面の座標に"""
    if not SN[0]: return None
    (mx, my), top = SN[0]
    cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH; tx = FW * TREE_WIDE_DX
    return T((((mx - cx) * 0.5 + cx + tx, (my - cy) * 0.5 + cy), (top - cy) * 0.5 + cy))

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

def make_frame(n):
    t = n / FPS * SPEED
    cur, prev, since = moods_at(t)
    gl = key(GLOW, t) * (1 + 0.35 * env(GENV, t))
    kwA, kwE, kwS = adamo_state(t), eve_state(t), snake_state(t)
    SN[0] = None
    args = dict(glow=gl, adamo_kw=kwA, eve_kw=kwE, wide=0.5, extra=props9(kwS, t))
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
    if DON <= t < DON + 0.35:
        s = (DON + 0.35 - t) / 0.35; im = shake(im, 14 * s * math.sin(t * 90), 10 * s * math.cos(t * 77))
    if t < FADE_IN:
        im = Image.blend(Image.new('RGB', im.size, 'black'), im.convert('RGB'), t / FADE_IN)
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
    mix += noise(END, 0.04, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                   # 風
    for a, b, _ in POINT: put(sweep(700, 1100, 0.07, 0.08), a + 0.15)                            # ぴっ（指さす）
    for _, a, b in SNAKE_OUT:
        put(sweep(250, 650, 0.25, 0.18, decay=0.2), a + 0.05)                                    # にゅっ（出る）
        if b < 90: put(fade(noise(0.15, 0.12, lp=0.2, seed=int(b * 10)), 0.02, 0.1), b)          # しゅっ（かくれる）
    put(tone(523, 2.0, 0.05, attack=0.6) + tone(784, 2.0, 0.04, attack=0.6), 16.2)              # ぱあっ（明るく）
    put(sweep(600, 200, 1.4, 0.12, decay=0.8), 23.0)                                              # しゅーん（暗く）
    for k, f in enumerate((1568, 2093, 2637)): put(tone(f, 0.5, 0.09, decay=0.18), 33.55 + k * 0.06)   # キラッ（花が咲く）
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
                        os.path.join(OUTDIR, 'ep10_なまえ.mp4')], check=True)
        print('done')
