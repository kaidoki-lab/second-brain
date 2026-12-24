"""26話目「ぼくのまち」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep26_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep26_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  夕方の荒れ地をカインコ（札つき）と羊が歩いてくる → 石をひろう → 石をつむ（空が暗くなる）→「……ここ、ぼくのまち」
  → 羊が囲いに入る「メェ」→ 夜、よりそって座る（黒がひいて元の色にもどる）→ 暗がりに赤い目 → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep26_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 18.6}
WHO = {'01': 'K'}
TXT = {'01': '……ここ、ぼくのまち'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
WALK = (0.3, 5.0)                       # 右から歩いてくる
PICK = (5.6, 6.6)                       # 石をひろう
STACK = (7.6, 16.4)                     # 石をつむ（早回し）
INTO = (16.6, 17.8)                     # 囲いの中へ
SHEEP_IN = (20.6, 23.4); MEE26 = (23.4, 24.6)
NIGHT_T = (24.0, 27.0); SIT = (25.4, 26.6); UNDARK = (27.0, 30.0)
EYES = (31.0, 32.0, 33.0, 34.0, 34.8)   # ひらく → まばたき → とじる（2026-12-24 まろさん「ヘビのめのだしかたがへたくそ」）
DON_T = 35.2
BGM_TAIL = 3.0
BGM_START = 36.0 / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.8), WHO[k], TXT[k]) for k, t0 in VO.items()]
NPICK = 10                              # かがんで石をおく回数（1回で3こずつ）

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
KENV = _env(['01'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def stack_u(t):
    """つむ：k 回目の動き（0〜1）。前半で手をのばし、後半で石がおりる"""
    if not (STACK[0] <= t < STACK[1]): return None, 0.0
    d = (STACK[1] - STACK[0]) / NPICK; k = int((t - STACK[0]) / d); return k, (t - STACK[0] - k * d) / d
def kain_at(t):
    kt = env(KENV, t); rot = 1.5 * math.sin(t * 1.3); feet = K26['feet']; sy = 1 + 0.02 * kt
    if t < WALK[1]:
        u = lin(t, *WALK); x = 0.95 + (K26['x'] - 0.95) * sm(u); rot = -4 + 4 * math.sin(t * 9) * (u < 1); feet -= 0.008 * abs(math.sin(t * 9)) * (u < 1)
    elif t < STACK[0]:
        x = K26['x']; rot += 14 * win(t, PICK[0], STACK[0] + 0.2, 0.4)
    elif t < STACK[1]:
        k, u = stack_u(t); side = -1 if k % 2 == 0 else 1
        x = K26['x'] + side * 0.10; rot += side * -12 * math.sin(math.pi * u) + 4
    elif t < SIT[0]:
        x = K26['x'] + (-0.06) * sm(lin(t, *INTO)) + 0.02 * (t < INTO[0])
        if INTO[0] <= t < INTO[1]: rot += 4 * math.sin(t * 9)
    else:
        u = sm(lin(t, *SIT)); x = (K26['x'] - 0.06) + (SIT_K['x'] - K26['x'] + 0.06) * u
        feet = K26['feet'] + (SIT_K['feet'] - K26['feet']) * u; sy = 1 + (SIT_K['sy'] - 1) * u; rot = rot * (1 - u) + SIT_K['rot'] * u
    return dict(x=x, feet=feet, rot=rot, sy=sy)
def held_at(t):
    if PICK[0] + 0.5 <= t < STACK[0]: return (K26['x'] + 0.03, 0.89 - 0.05 * lin(t, PICK[0] + 0.5, STACK[0]))
    k, u = stack_u(t)
    if k is not None and u < 0.55:
        side = -1 if k % 2 == 0 else 1; return (K26['x'] + side * 0.19, 0.84 + 0.08 * (u / 0.55))
    return None
def stones_at(t):
    if t < STACK[0]: return 0.0
    k, u = stack_u(t)
    if k is None: return float(NST)
    return min(NST, k * 3 + 3 * sm(lin(u, 0.45, 1.0)))
# 羊は石をつむあいだ、囲いの向こうで待つ（2026-12-24 まろさん「羊が重なって岩の中にうもれてしまう」）
BACK_S = (0.78, 0.835)
SPATH = [(SHEEP_IN[0], 0.78, 0.835), (21.3, 1.04, 0.86), (21.8, 1.04, 1.0), (22.5, 0.58, 1.0), (23.0, 0.56, 0.95), (SHEEP_IN[1], 0.63, 0.925)]   # 右の外をまわって、入り口から入る
def sheep_at(t):
    hop = lambda moving: 0.01 * abs(math.sin(t * 11)) * moving
    if t < WALK[1] + 0.8:
        u = lin(t, WALK[0] + 0.6, WALK[1] + 0.8); x = 1.18 + (0.86 - 1.18) * sm(u)
        return dict(SH26, x=x, feet=SH26['feet'] - hop(0 < u < 1))
    if t < STACK[0] - 0.2:                                                # 囲いの向こうへよける
        u = lin(t, PICK[0], STACK[0] - 0.2); x = 0.86 + (BACK_S[0] - 0.86) * sm(u); f = SH26['feet'] + (BACK_S[1] - SH26['feet']) * sm(u)
        return dict(SH26, x=x, feet=f - hop(0 < u < 1), far=u > 0.5, k=1 - 0.08 * sm(u))
    if t < SHEEP_IN[0]: return dict(SH26, x=BACK_S[0] + 0.01 * math.sin(t * 0.8), feet=BACK_S[1], far=True, k=0.92)
    if t < SIT[0]:
        tt = min(t, SHEEP_IN[1]); x = key([(a, b) for a, b, c in SPATH], tt); f = key([(a, c) for a, b, c in SPATH], tt)
        moving = SHEEP_IN[0] < t < SHEEP_IN[1]; right = tt < SPATH[1][0]
        far = tt < SPATH[1][0] - 0.2; front = (not far) and f > 0.95
        return dict(x=x, feet=f - hop(moving), flip=right, far=far, front=front, k=0.92 + 0.08 * lin(tt, SPATH[0][0], SPATH[1][0]))
    u = sm(lin(t, *SIT))
    return dict(x=0.63 + (SIT_S['x'] - 0.63) * u, feet=0.925 + (SIT_S['feet'] - 0.925) * u, flip=False, sy=1 + (SIT_S['sy'] - 1) * u, front=u > 0.5)

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = stones_at(t); HELD26[0] = held_at(t)
    ev = 0.4 + 0.6 * sm(lin(t, 2.0, STACK[1]))
    ni = 0.2 * sm(lin(t, STACK[1], 19.0)) + 0.8 * sm(lin(t, *NIGHT_T))
    dk = 1.0 - sm(lin(t, *UNDARK))
    e0, e1, eb, e2, e3 = EYES
    ey = sm(lin(t, e0, e1)) * (1 - sm(lin(t, e2, e3)))
    if eb <= t < eb + 0.3: ey *= abs(t - eb - 0.15) / 0.15                # まばたき
    sh = sheep_at(t)
    im = compose26(kids=dict(K=kain_at(t)), sheep=sh, mee=(sh['x'] + 0.05, 0.79) if MEE26[0] <= t < MEE26[1] else None,
                   ktext=tx.get('K'), evening=ev, night=ni, dark=dk, eyes=ey, t=t).convert('RGBA')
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
    mix += noise(END, 0.045, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.7))                 # 荒れ地の風
    for k in range(int((WALK[1] - WALK[0]) / 0.45)): put(fade(noise(0.04, 0.04, lp=0.3, seed=20 + k), 0.002, 0.03), WALK[0] + k * 0.45)   # ざっ、ざっ（歩く）
    put(fade(noise(0.06, 0.05, lp=0.2, seed=5), 0.002, 0.04), PICK[0] + 0.5)                     # ごろ（石をひろう）
    d = (STACK[1] - STACK[0]) / NPICK
    for k in range(NPICK):                                                                         # ごとっ（石をおく）
        put(fade(tone(180 + 25 * (k % 3), 0.12, 0.07, attack=0.002, decay=0.04) + noise(0.12, 0.03, lp=0.15, seed=40 + k), 0.002, 0.06), STACK[0] + k * d + d * 0.8)
    bl = tone(520, 0.7, 0.04, attack=0.03) * (1 + 0.5 * np.sin(2 * np.pi * 9 * np.arange(int(SR * 0.7)) / SR))   # メェ（ふるえる声）
    put(fade(bl, 0.05, 0.3), MEE26[0])
    put(fade(tone(330, 3.0, 0.02, attack=0.8) + tone(495, 3.0, 0.012, attack=1.0), 0.8, 1.2), UNDARK[0])   # ふわ（黒がひく）
    put(fade(sweep(140, 90, 1.8, 0.035), 0.3, 0.8), EYES[0])                                           # ぞわ（赤い目）
    put(tone(110, 1.6, 0.06, attack=0.2, decay=0.9), DON_T)                                     # どん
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
            kk = 16; v = np.convolve(v, np.ones(kk) / kk, 'same') * 0.75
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
                        os.path.join(OUTDIR, 'ep26_ぼくのまち.mp4')], check=True)
        print('done')
