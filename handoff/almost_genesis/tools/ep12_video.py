"""12話目「きょうみ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep12_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep12_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  向こうからトボトボ（でも楽しそう、♪）→ 岩かげ → アダモがイヴルに近づく → においをかぐ → つるをつつく → コートの中は？ → だめ！
  → なんで？ → なんでも → アダモがコートをばさっとぬぐ → 見せなくていい！ → ドン！
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep12_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 5.6, '02': 7.2, '03': 10.6, '04': 13.0, '05': 16.6, '06': 18.8, '07': 20.8, '08': 22.6, '09': 25.6, '10': 27.6}
WHO = {'01': 'E', '02': 'A', '03': 'A', '04': 'E', '05': 'A', '06': 'E', '07': 'A', '08': 'E', '09': 'A', '10': 'E'}
TXT = {'01': '……なに？', '02': 'イヴルは、どうなってるの？', '03': '……いいにおい', '04': 'く、くすぐったい', '05': 'この中は？',
       '06': 'だめ！', '07': 'なんで？', '08': '……なんでも', '09': 'ぼくは、いいよ', '10': '見せなくていい！'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {}
SHAKE_T = {}
ROCK_T = 4.8          # 歩いてくる画 → 岩かげ
SLAP = 18.8           # ぱしっ
COAT_T = 25.0         # コートをばさっとぬぐ
DON = 30.0
COVER_T = 27.3        # イヴルが腕で顔をかくす
EVE_COVER = (-120, -110, -20)
BGM_TAIL = 3.0
BGM_START = max(VO['10'] + VLEN['10'] * SPEED, DON + 0.3) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = []

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
MOODLINE = [(0, 'heijou')]
CAM = [(0, ZW), (ROCK_T - 0.01, ZW), (ROCK_T, ZR), (10.0, ZR), (10.3, ZH), (12.0, ZH), (12.3, ZR), (22.0, ZR), (22.3, ZH), (24.4, ZH), (24.7, ZR), (99, ZR)]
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


# ---- 立ち位置 ----
BA, BE = BASE_A, BASE_E
def win(t, a, b, r=0.3):
    """a〜b の間 1（はしは r 秒でなめらかに）"""
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
WALK_END = 4.6
def walk_pos(t):
    """向こうからトボトボ：足もとの高さ（奥→手前）と横の位置"""
    u = min(1.0, t / WALK_END); return 0.715 + (0.87 - 0.715) * u, u
def stand_kw(base): return depth(0.93, base, base)

def adamo_state(t):
    talk = env(AENV, t)
    if t < ROCK_T:
        feet, u = walk_pos(t); kw = depth(feet, 0.50 - 0.08 * u, BA)
        s = math.sin(t * 6.5); kw['legR'] = (18 * s, 0, 0); kw['legL'] = (-18 * s, 0, 0)
        kw['dy'] -= 0.004 * abs(s); kw['rot'] = -4 + 3 * math.sin(t * 3.25)
        kw.update(expr='oowarai', coat=True, **A1); return kw
    kw = stand_kw(BA)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] = 2.0 * math.sin(t * 1.3)
    kw.update(expr='futsu', coat=t < COAT_T, **A1)
    dx = 0.0
    w = win(t, 5.0, 9.8); dx += 0.06 * w; kw['rot'] += 10 * w                           # じーっと近づく
    if 7.0 <= t < 9.8: kw['expr'] = 'konwaku'; kw['rot'] -= 18 * w
    w = win(t, 10.2, 12.1, 0.25); dx += 0.10 * w                                        # ぴょんと背のびして、くんくん
    if w > 0: kw['dy'] -= 0.22 * w + 0.01 * abs(math.sin(t * 12)) * w; kw['rot'] += 14 * w
    w = win(t, 12.4, 15.6, 0.2); dx += 0.03 * w                                         # つんつん
    if w > 0.5: kw['arm_out'] = (P_EVE[0] + 8 * math.sin(t * 16), P_EVE[1], 0)
    w = win(t, 16.2, SLAP, 0.25); dx += 0.05 * w                                        # この中は？
    if w > 0.5: kw['arm_out'] = (-160 + 4 * math.sin(t * 5), -40, 0)
    w = win(t, SLAP, 20.4, 0.12)                                                         # ぱしっ → のけぞる
    if w > 0: kw['expr'] = 'odoroki'; dx -= 0.02 * w; kw['rot'] -= 10 * w
    if 20.4 <= t < 22.4: kw['expr'] = 'konwaku'
    if COAT_T <= t < 28.2: kw['expr'] = 'oowarai'
    kw['dx'] = kw.get('dx', 0.0) + dx
    return kw

def eve_state(t):
    talk = env(EENV, t)
    if t < ROCK_T:
        feet, u = walk_pos(t); kw = depth(feet - 0.004, 0.565 - 0.035 * u, BE)
        s = math.sin(t * 6.5 + 1.6); kw['legR'] = (-14 * s, 0, 0); kw['legL'] = (16 * s, 0, 0)
        kw['dy'] -= 0.004 * abs(s); kw['rot'] = -5 + 3 * math.sin(t * 3.25 + 1)
        kw.update(expr='warai', coat=COAT_E, bloom=1.0); return kw
    kw = stand_kw(BE)
    kw['sy'] *= (1 + 0.008 * math.sin(t * 2.7 + 1)) * (1 - 0.04 * talk); kw['sx'] *= 1 + 0.03 * talk
    kw['dy'] += -0.008 * talk * abs(math.sin(t * 17))
    kw['rot'] = 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    kw.update(expr='futsu', tilt=8 * math.sin(t * 1.25 + 0.6), armR=swing(0), armL=swing(2.1), coat=COAT_E, bloom=1.0)
    if 7.0 <= t < 10.0: kw['expr'] = 'akire'
    if 12.8 <= t < 16.0: kw['expr'] = 'kusuguttai'; kw['rot'] += 5 * math.sin(t * 14)   # くすぐったくて、くねくね
    if 16.4 <= t < SLAP: kw['expr'] = 'odoroki'
    if SLAP <= t < 22.2: kw['expr'] = 'ikari'
    kw['blush'] = win(t, SLAP - 0.1, 99, 0.2) * (1 - 0.4 * win(t, 23.0, 25.0, 0.5))
    w = win(t, 22.2, 25.2, 0.4); kw['tilt'] = kw['tilt'] * (1 - w) + (-14 + 2 * math.sin(t * 1.3)) * w   # そっぽ
    if 22.2 <= t < 25.2: kw['expr'] = 'akire'
    if t >= 25.2: kw['expr'] = 'odoroki'
    # 見せなくていい！：自分の2本の腕を上げて顔をかくす（2026-12-16 まろさん「もともとある2本の手」）
    w = win(t, COVER_T, 99, 0.25)
    if w > 0:
        lerp = lambda a, b: tuple(x * (1 - w) + y * w for x, y in zip(a, b))
        kw['armR'] = lerp(kw['armR'], EVE_COVER); kw['armL'] = lerp(kw['armL'], EVE_COVER); kw['front'] = w > 0.3
    return kw


def shake(im, ox, oy):
    z = 1.04; cx, cy = im.width / 2, im.height / 2
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx - cx / z + ox, 0, 1 / z, cy - cy / z + oy), Image.BICUBIC)

def make_frame(n):
    t = n / FPS * SPEED
    kwA, kwE = adamo_state(t), eve_state(t)
    ROCK_ON[0] = t >= ROCK_T; NOTES[0] = 1.0 if t < ROCK_T else 0.0
    COAT_OPEN[0] = min(1.0, max(0.0, (t - COAT_T) / 0.35)) if t >= COAT_T else 0.0
    im = compose12(zoom=cam_at(t), t=t, glow=0.0, mood='heijou', eve_kw=kwE, adamo_kw=kwA)
    im = im.convert('RGBA')
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *cam_at(t)); ma, me = T(ma), T(me)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        m = {'A': ma, 'E': me}[who]
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    if SLAP <= t < SLAP + 0.25:
        s = (SLAP + 0.25 - t) / 0.25; im = shake(im, 10 * s * math.sin(t * 90), 7 * s * math.cos(t * 77))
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * np.where(tt < ROCK_T, 1.4, 0.8)   # 風（岩かげは弱く）
    for k in range(int(ROCK_T / (math.pi / 6.5))):                                                # トボトボ（足音）
        put(fade(noise(0.06, 0.06, lp=0.3, seed=k), 0.005, 0.04), 0.3 + k * math.pi / 6.5)
    for k, f in enumerate((784, 880, 988, 880, 784, 659)):                                       # ♪（ハミング風）
        put(tone(f, 0.35, 0.035, attack=0.03, decay=0.25), 0.5 + k * 0.6)
    for k in range(3): put(fade(noise(0.09, 0.05, lp=0.1, seed=30 + k), 0.01, 0.06), 10.7 + k * 0.22)   # くんくん
    for k in range(5): put(sweep(900, 1300, 0.05, 0.08), 12.6 + k * 0.32)                      # つん
    put(fade(noise(0.08, 0.5, lp=0.8, seed=41), 0.001, 0.06), SLAP)                               # ぱしっ
    put(fade(noise(0.35, 0.22, lp=0.08, seed=42), 0.02, 0.25), COAT_T + 0.2)                      # ばさっ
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
                        os.path.join(OUTDIR, 'ep12_きょうみ.mp4')], check=True)
        print('done')
