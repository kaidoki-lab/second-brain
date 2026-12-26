"""30話目「じゅうにん」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep26_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep30_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  ヘビが石のすきまから「りっぱな、まちだねえ」「……でも、だれもいない」→ 黒がじわっ →「つくれば、いいじゃない。ゴッドンみたいに」
  → 泥人形をこねる（黒がのぼる）→ ヘビの息、目がぱちっ → 立ち上がって歩く、ログは _ だけ →「……ぼくの、まち」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep30_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 5.8, '02': 9.2, '03': 14.6, '04': 32.6}
WHO = {'01': 'S', '02': 'S', '03': 'S', '04': 'K'}
TXT = {'01': 'りっぱな、まちだねえ', '02': '……でも、だれもいない', '03': 'つくれば、いいじゃない。ゴッドンみたいに', '04': '……ぼくの、まち'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
PEEK_T = (4.4, 5.4)                     # ヘビが石のすきまから出る
DARK1 = (10.4, 13.0)
FLICK = (12.6, 20.3)              # 舌をちろちろっと出す（声のないとき）                    # 黒がじわっ
EAR_T = (13.0, 14.2)                    # 耳もとへ
KNEAD = (20.6, 26.0)                    # こねる（早回し）
AWAY = (21.0, 22.0)                     # ヘビ、少しはなれて見ている
BLOW_T = (25.8, 26.6); BREATH_T = (26.8, 28.0); EYES_T = 28.2
HIDE_T = (29.0, 29.8)                   # ヘビ、石のうしろへ
STAND = (29.4, 30.8); TODDLE = (30.8, 32.0)
LOG_T = 32.1
DON_T = 35.6
BGM_TAIL = 3.0
BGM_START = (VO['04'] + VLEN['04'] * SPEED + 1.8) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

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
KENV = _env(['04']); SENV = _env(['01', '02', '03'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def lerp_pts(a, b, u):
    n = max(len(a), len(b)); a = a + [a[-1]] * (n - len(a)); b = b + [b[-1]] * (n - len(b))
    return [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for p, q in zip(a, b)]
WATCH = dict(pts=SN(0.86, 0.80, [(0.865, 0.83), (0.88, 0.86), (0.90, 0.89), (0.93, 0.92)]), expr='warudakumi')   # 少しはなれて見ている
def snake_at(t):
    """(ヘビ, 石の手前か)"""
    sw = lambda p: [(x + 0.004 * math.sin(t * 2.2 + i), y) for i, (x, y) in enumerate(p)]
    # 舌：声に合わせて出し入れしない（2026-12-26 まろさん「ヘビのしたのでかたおかしい」）。しゃべっていないときに、ちろちろっと2回だけ
    st = sum(math.sin(math.pi * min(1.0, max(0.0, (t - f0) / 0.18))) for f0 in FLICK for f0 in (f0, f0 + 0.3))
    if t < PEEK_T[0]: return None, False
    if t < EAR_T[0]:
        u = sm(lin(t, *PEEK_T)); pts = [(x, y + 0.10 * (1 - u)) for x, y in PEEK['pts']]
        return dict(pts=sw(pts), expr='warudakumi' if t > DARK1[0] else 'futsu', tongue=st), False
    if t < AWAY[0]:
        u = sm(lin(t, *EAR_T)); return dict(EAR, pts=sw(lerp_pts(PEEK['pts'], EAR['pts'], u)), tongue=st), u > 0.3
    if t < BLOW_T[0]:
        u = sm(lin(t, *AWAY)); return dict(WATCH, pts=sw(lerp_pts(EAR['pts'], WATCH['pts'], u))), True
    if t < HIDE_T[0]:
        u = sm(lin(t, *BLOW_T)); return dict(BLOW, pts=sw(lerp_pts(WATCH['pts'], BLOW['pts'], u))), True
    if t < HIDE_T[1]:
        u = sm(lin(t, *HIDE_T)); return dict(WATCH, pts=[(x + 0.05 * u, y + 0.12 * u) for x, y in lerp_pts(BLOW['pts'], WATCH['pts'], u)]), False
    return None, False

def dark_at(t):
    return 0.4 * sm(lin(t, *DARK1)) + 0.35 * sm(lin(t, *KNEAD))
def kain_at(t):
    kt = env(KENV, t); rot = 1.5 * math.sin(t * 1.3); x = K30['x']
    rot += 6 * sm(lin(t, *DARK1))
    if t >= KNEAD[0] - 0.6:
        u = sm(lin(t, KNEAD[0] - 0.6, KNEAD[0])); x = K30['x'] + (0.36 - K30['x']) * u
        if t < KNEAD[1]: rot = rot * (1 - u) + (16 + 5 * math.sin((t - KNEAD[0]) * 2 * math.pi * 2)) * u
        else: rot = 6 + (16 - 6) * (1 - sm(lin(t, KNEAD[1], KNEAD[1] + 0.6)))
    if t >= VO['04'] - 0.4: rot = rot + (-4 - rot) * sm(lin(t, VO['04'] - 0.4, VO['04']))
    return dict(x=x, feet=K30['feet'] - 0.006 * kt * abs(math.sin(t * 16)), rot=rot, sy=1 + 0.02 * kt)
def doll_at(t):
    if t < KNEAD[0]: return None
    if t < STAND[0]:
        return dict(D_LIE, made=0.15 + 0.85 * sm(lin(t, KNEAD[0], KNEAD[1] - 0.4)), eyes=sm(lin(t, EYES_T, EYES_T + 0.15)))
    e = 1.0 - 0.3 * sm(lin(t, VO['04'], DON_T))
    if t < TODDLE[0]:
        u = sm(lin(t, *STAND)); return dict(x=D_LIE['x'] + 0.02 * u, feet=D_LIE['feet'] + (D_UP['feet'] - D_LIE['feet']) * u, h=D_UP['h'], rot=-90 * (1 - u), eyes=e)
    u = lin(t, *TODDLE); x = D_LIE['x'] + 0.02 + (D_UP['x'] - D_LIE['x'] - 0.02) * sm(u)
    return dict(D_UP, x=x, feet=D_UP['feet'] - 0.008 * abs(math.sin(t * 10)) * (u < 1), rot=5 * math.sin(t * 10) * (u < 1), eyes=e)
def sheep_at(t):
    look = sm(lin(t, TODDLE[0], TODDLE[1]))
    return dict(SH30, x=SH30['x'] + 0.04 * look, rot=1.5 * math.sin(t * 0.9) * (1 - look))

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0
    sn, front = snake_at(t); SNAKE30[0] = sn; DOLL30[0] = doll_at(t)
    BREATH[0] = (0.71, 0.86, 0.62, 0.955, lin(t, *BREATH_T)) if BREATH_T[0] <= t < BREATH_T[1] + 0.4 else None
    ev = 0.6 + 0.35 * sm(lin(t, 0, DON_T))
    lg = sm(lin(t, LOG_T, LOG_T + 0.3)); cur = int(t * 2) % 2 == 0
    im = compose30(kids=dict(K=kain_at(t)), sheep=sheep_at(t), ktext=tx.get('K'), stext=tx.get('S'), evening=ev, dark=dark_at(t), t=t,
                   snake_front=front, log=lg, cursor=cur).convert('RGBA')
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
    put(fade(noise(0.9, 0.03, lp=0.08, seed=11), 0.3, 0.4), PEEK_T[0])                            # しゅるる（ヘビが出る）
    put(fade(noise(1.0, 0.025, lp=0.08, seed=12), 0.3, 0.4), EAR_T[0])
    put(fade(sweep(140, 90, 2.4, 0.03), 0.5, 1.0), DARK1[0])                                     # ぞわ（黒がじわっ）
    for k in range(int((KNEAD[1] - KNEAD[0]) / 0.5)):                                             # ぺた、ぺた（こねる）
        put(fade(noise(0.07, 0.05, lp=0.25, seed=30 + k) + tone(150, 0.07, 0.03, attack=0.002, decay=0.03), 0.002, 0.04), KNEAD[0] + 0.2 + k * 0.5)
    put(fade(noise(1.2, 0.03, lp=0.05, seed=50), 0.4, 0.6), BREATH_T[0])                          # ふうっ
    put(tone(1800, 0.25, 0.06, decay=0.06), EYES_T); put(fade(sweep(120, 80, 1.2, 0.035), 0.05, 0.6), EYES_T)   # ぱちっ、ぞわ
    put(fade(noise(0.6, 0.03, lp=0.1, seed=60), 0.1, 0.3), STAND[0])                              # むくっ
    for k in range(4): put(fade(noise(0.05, 0.035, lp=0.3, seed=70 + k), 0.002, 0.03), TODDLE[0] + 0.15 + k * 0.3)   # ぺた（歩く）
    for k in range(int((DON_T - LOG_T) / 0.5)): put(tone(900, 0.04, 0.012, attack=0.002, decay=0.02), LOG_T + k * 0.5)   # カーソル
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
                        os.path.join(OUTDIR, 'ep30_じゅうにん.mp4')], check=True)
        print('done')
