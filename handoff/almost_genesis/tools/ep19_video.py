"""19話目「ささげもの」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep19_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep19_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  昼の岩かげの前。「かみさまー！みてー！」→ 空の光 → 羊が浮く「わたしがつくったのである！」→ きらきら「……よかったね」
  → カブが浮く「……これは……」→ もどる「……しらないのである」→ 光が消える → 間 → カインコ、顔を伏せる → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep19_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 7.0, '03': 13.0, '04': 17.4, '05': 21.6}
WHO = {'01': 'K', '02': 'G', '03': 'B', '04': 'G', '05': 'G'}
TXT = {'01': 'かみさまー！みてー！', '03': '……よかったね'}
GT = {'02': ([('おお……これは、', 0.09), ('わたしがつくったのである！', 0.15)], 0.055, 'yorokobi'),
      '04': ([('……これは……', 0.12)], None, 'konwaku'), '05': ([('……しらないのである', 0.12)], None, 'konwaku')}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
LIGHT_T = 3.4                          # 空が光る
TO_SHEEP = (5.6, 6.6); FLOAT = (6.6, 7.6); SPIN = (8.0, 8.8); DOWN = (11.6, 12.6); SPARK_T = (11.4, 14.2)
TO_TURNIP = (15.0, 16.0); LIFT = (16.0, 17.0); BACK = (20.0, 21.0)
FADE_L = (23.8, 25.2)                  # 光が消える
GLANCE = 26.5                          # アベルンがちらっと
BOW = (29.0, 31.5)                     # カインコ、顔を伏せる
BGM_TAIL = 3.0
BGM_START = 33.2 / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = [(VO[k], VO[k] + VLEN[k] * SPEED + 0.9, k) for k in GT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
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
KENV, BENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'KB')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))

SX, SF = SH['x'], SH['feet']
def sheep_at(t):
    feet = key([(FLOAT[0], SF), (FLOAT[1], 0.74), (DOWN[0], 0.74), (DOWN[1], SF)], t)
    if FLOAT[1] <= t < DOWN[0]: feet += 0.008 * math.sin(t * 3)
    rot = 0.0; flip = False
    if FLOAT[0] <= t < DOWN[1]: rot = -10 * win(t, FLOAT[0], DOWN[1], 0.4)
    if SPIN[0] <= t < SPIN[1]:                                              # くるっ（左右に1回ひっくりかえる）
        u = lin(t, SPIN[0], SPIN[1]); flip = 0.25 < u < 0.75
    return dict(SH, feet=feet, rot=rot, flip=flip)
def turnip_at(t):
    y = key([(LIFT[0], TN[1]), (LIFT[1], TN_UP[1]), (BACK[0], TN_UP[1]), (BACK[1], TN[1]), (BOW[0], TN[1]), (BOW[1], 0.75)], t)
    x = key([(BOW[0], TN[0]), (BOW[1], 0.42)], t)
    r = key([(LIFT[0], TN[2]), (LIFT[1], 0.0), (BACK[1], 0.0), (BACK[1] + 0.4, TN[2]), (BOW[0], TN[2]), (BOW[1], 20)], t)
    if LIFT[1] <= t < BACK[0]: r += 6 * math.sin((t - LIFT[1]) * 5)                 # ゆらゆら（こまっている）
    return (x, y, r)
def beam_at(t):
    if t < LIGHT_T + 0.2: return None
    g = key([(LIGHT_T + 0.2, 0.0), (LIGHT_T + 1.2, 0.7), (TO_SHEEP[1], 1.0), (DOWN[1], 1.0), (DOWN[1] + 1.0, 0.5), (TO_TURNIP[0], 0.5), (TO_TURNIP[1], 1.0), (BACK[1], 0.6), (FADE_L[0], 0.6), (FADE_L[1], 0.0)], t)
    sh = sheep_at(t); tn = turnip_at(t)
    x = key([(TO_SHEEP[0], 0.5), (TO_SHEEP[1], SX), (TO_TURNIP[0], SX), (TO_TURNIP[1], tn[0])], t)
    y0 = key([(TO_SHEEP[0], 0.80), (TO_SHEEP[1], 0.88), (TO_TURNIP[0], 0.88), (TO_TURNIP[1], 0.72)], t)
    if FLOAT[0] <= t < DOWN[1]: y0 = sh['feet'] - 0.05
    if LIFT[0] <= t < BACK[1]: y0 = tn[1]
    return (x, y0, g)
def glow_at(t):
    return key([(LIGHT_T, 0.0), (LIGHT_T + 1.0, 0.6), (FLOAT[0], 0.6), (FLOAT[1], 1.0), (DOWN[1], 1.0), (DOWN[1] + 1.0, 0.6), (TO_TURNIP[0], 0.6), (TO_TURNIP[1], 1.0), (BACK[1], 0.6), (FADE_L[0], 0.6), (FADE_L[1], 0.0)], t)
def mood_at(t): return 'yorokobi' if t < TO_TURNIP[0] else 'konwaku'

def kid_state(t, who):
    talk = env(KENV if who == 'K' else BENV, t); i = 0 if who == 'K' else 1
    kw = dict(K19 if who == 'K' else B19); kw.update(rot=1.5 * math.sin(t * 2.1 + i) * (1 - lin(t, FADE_L[1], FADE_L[1] + 1)), sy=1 + 0.01 * math.sin(t * 3 + i) + 0.04 * talk)
    if who == 'K':
        kw['rot'] -= 6 * win(t, 0.0, FADE_L[0], 0.4)                                   # 見上げる
        kw['sy'] *= 1 + 0.04 * win(t, VO['01'], VO['01'] + 1.3, 0.1)
        kw['feet'] -= 0.02 * abs(math.sin((t - VO['01']) * 8)) * win(t, VO['01'], VO['01'] + 1.0, 0.1)
        kw['sy'] *= 1 + 0.03 * win(t, LIFT[0], BACK[0], 0.3)                             # せのび（どきどき）
        b = lin(t, BOW[0], BOW[1]); kw['rot'] -= 10 * (b * b * (3 - 2 * b)); kw['sy'] *= 1 - 0.04 * b   # 顔を伏せる
    else:
        kw['rot'] += 4 * win(t, 0.0, TO_SHEEP[0], 0.4)
        kw['rot'] += 6 * win(t, FLOAT[0], DOWN[1], 0.3)                                  # 羊を見上げる
        kw['rot'] -= 6 * win(t, VO['03'] - 0.2, VO['03'] + 1.4, 0.2)
        kw['rot'] -= 8 * win(t, GLANCE, 99, 0.3)                                         # ちらっと兄を見る
    return kw

def adamo_state(t):
    kw = A('futsu', rot=2.0 * math.sin(t * 1.3))
    if LIGHT_T <= t < DOWN[1]: kw['expr'] = 'odoroki'
    if TO_TURNIP[1] <= t: kw['expr'] = 'konwaku'
    return kw
def eve_state(t):
    kw = E('futsu', tilt=4 * math.sin(t * 1.25 + 0.6), **SIT_E)
    if LIGHT_T <= t < FLOAT[1] + 2: kw['expr'] = 'odoroki'
    if DOWN[0] <= t < TO_TURNIP[0]: kw['expr'] = 'warai'
    if BACK[0] <= t < FADE_L[1]: kw['expr'] = 'odoroki'
    return kw

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=dict(doll=None), NI=0.25 * lin(t, BOW[0], BOW[1]), MO=0.0)
    DOLL16.update(DOLL18); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
    KIDS.clear(); KIDS.update(K=kid_state(t, 'K'), B=kid_state(t, 'B')); BURST[0] = None
    TURNIP18[0] = turnip_at(t); SHEEP18.clear(); SHEEP18.update(sheep_at(t)); BEAM19[0] = beam_at(t)
    SPARK19[0] = (SX, sheep_at(t)['feet'] - 0.06, lin(t, *SPARK_T)) if SPARK_T[0] <= t < SPARK_T[1] else None
    gkw = {}
    for t0, t1, k in GTEXTS:
        if t0 <= t < t1:
            lines, gs, _ = GT[k]; gkw['gtext'] = lines
            if gs: gkw['gsize'] = gs
    im = compose19(zoom=Z18, t=t, eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=glow_at(t), mood=mood_at(t), **gkw).convert('RGBA')
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        m, top = KID_LAST[who]; balloon(lay, txt, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=bs(txt))
        arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                 # 昼の風
    for k in range(3):                                                                        # 小鳥（光の前だけ）
        t0 = 0.3 + k * 0.8
        put(sweep(3200, 4200, 0.07, 0.025, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.02, decay=0.04), t0 + 0.11)
    put(fade(sweep(300, 1500, 1.2, 0.05), 0.3, 0.5), LIGHT_T)                                  # キーン（光）
    put(fade(tone(1500, FADE_L[0] - LIGHT_T - 1.0, 0.008), 0.5, 1.0), LIGHT_T + 1.0)           # 光のあいだの、うすい音
    for k, f in enumerate((520, 660, 780, 1040)): put(tone(f, 0.6, 0.03, attack=0.02, decay=0.3), FLOAT[0] + k * 0.22)   # ふわっ（羊）
    for k in range(8): put(tone(2000 + 300 * (k % 4), 0.25, 0.018, attack=0.005, decay=0.08), SPARK_T[0] + k * 0.3)       # きらきら
    put(fade(sweep(260, 320, LIFT[1] - LIFT[0], 0.04), 0.1, 0.2), LIFT[0])                      # カブが浮く（ひくい音）
    put(fade(noise(0.08, 0.05, lp=0.2, seed=40), 0.005, 0.06), BACK[1])                         # ぽす（手にもどる）
    put(fade(sweep(1500, 300, FADE_L[1] - FADE_L[0], 0.04), 0.1, 0.5), FADE_L[0])              # 光が消える
    put(tone(110, 1.6, 0.06, attack=0.2, decay=0.9), BOW[1] - 0.6)                              # どん（ひくく、しずかに）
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
        if k in WHISPERS:                                                   # 耳うち：こもらせて、小さく
            kk = 24; v = np.convolve(v, np.ones(kk) / kk, 'same') * 0.45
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
                        os.path.join(OUTDIR, 'ep19_ささげもの.mp4')], check=True)
        print('done')
