"""37話目「よばれる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep37_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep37_render.py（静止画シート v2、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  夜、セッツ「……ゴッドン」→ 空の上でゴッドンがびくっと光る「……いま、わたしを、よんだ？」
  → 大いそぎで下りる「よばれた！…」まぶしすぎて光を下げる → セッツ「……おやすみ」家に入る → ゴッドン「……おやすみ、なのだ」
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep37_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("\nif __name__ == '__main__' and '--test'")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 4.0, '02': 9.2, '03': 14.2, '04': 21.4, '05': 28.4}
WHO = {'01': 'Z', '02': 'G', '03': 'G', '04': 'Z', '05': 'G'}
TXT = {'01': '……ゴッドン', '02': [('……いま、わたしを、', 0.12), ('よんだ？', 0.18)],
       '03': [('よばれた！', 0.10), ('わたしが、よばれたのである！', 0.16)], '04': '……おやすみ', '05': [('……おやすみ、なのだ', 0.12)]}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
LIT = 7.0                                              # 空の上で、びくっ、ぱっと光る
DOWN = (13.4, 18.4)                                    # 大いそぎで下りる
DIM = (18.8, 19.6)                                     # まぶしすぎて、あわてて光を下げる
BOW = (20.2, 21.0)                                     # ぺこっ
WALK = (23.0, 25.6); GONE = (25.2, 26.2)               # 家に入る
CHIME_T = 32.2
BGM_TAIL = 3.0
BGM_START = (VO['05'] + VLEN['05'] * SPEED + 2.6) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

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
GENV, ZENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'GZ')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)

def god_at(t):
    """ゴッドンの位置、大きさ、光（画面の割合）。声に合わせて光がふくらむ"""
    if t < LIT: return None
    ge = env(GENV, t)
    cy = key([(LIT, -0.45), (LIT + 1.2, -0.12), (DOWN[0], -0.12), (DOWN[1], 0.14), (DIM[1], 0.20)], t)
    R = key([(LIT, 1.0), (DOWN[0], 1.0), (DOWN[1], 1.05), (DIM[1], 1.0)], t)
    jit = 0.012 * math.sin(t * 60) * max(0.0, 1 - (t - LIT) / 0.5)           # びくっ
    gl = key([(LIT, 0.0), (LIT + 0.25, 1.1), (LIT + 1.0, 0.8), (DOWN[0], 0.8), (DOWN[0] + 1.5, 1.0), (DOWN[1], 1.5), (DIM[0], 1.5), (DIM[1], 0.45), (26.6, 0.45), (28.0, 0.6)], t)
    mood = 'konwaku' if t < DOWN[0] else ('yorokobi' if t < DIM[1] else 'heijou')
    return dict(cx=0.5 + jit, cy=cy + 0.006 * math.sin(t * 2 * math.pi / 3.2), R=R, glow=gl * (1 + 0.15 * ge), mood=mood, t=t)

def kid_at(t):
    """セッツ：見上げる → よぶ → おどろく → ぺこっ → 家に入る"""
    tz = env(ZENV, t)
    if t >= GONE[1]: return None
    x = key([(WALK[0], 0.50), (WALK[1], 0.30)], t); walking = WALK[0] <= t < WALK[1]
    hop = 0.008 * abs(math.sin((t - WALK[0]) * 7)) * walking
    face = 'odoroki' if LIT <= t < BOW[0] else 'futsu'
    if t < LIT: head = -12 - 2 * math.sin(t * 0.7)
    elif t < BOW[0]: head = -14
    else: head = 14 * math.sin(math.pi * lin(t, *BOW))
    return dict(ZS, x=x, feet=ZS['feet'] - hop, rot=1.2 * math.sin(t * 1.3) + 3 * math.sin(t * 7) * walking, sy=1 + 0.03 * tz,
                pose=dict(face=face, head=round(head)))

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=1.0, MO=0.0)
    z = kid_at(t); g = dict(N37, kids=dict(Z=z) if z else {}, t=t)
    im = compose35(**g)
    if GONE[0] <= t < GONE[1]:                                            # 入り口で、すっときえる
        im0 = compose35(**dict(g, kids={})); im = Image.blend(im, im0, sm(lin(t, *GONE)))
    put_stars(im, t)
    god = god_at(t)
    if god: im = put_god37(im, **god)
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        if who == 'G': god_text(im, txt, god['mood'], size=0.06, t=t)
        elif z: kid_balloon37(im, txt)
    im = im.convert('RGB')
    if t < 0.6: im = Image.blend(Image.new('RGB', im.size, 'black'), im, t / 0.6)
    im.save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))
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
    mix += noise(END, 0.015, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.8))                # 夜の風
    for k in range(int(END / 1.1)):                                                             # 虫の声
        t0 = 0.5 + k * 1.1 + 0.2 * math.sin(k * 2.3)
        for j in range(3): put(fade(tone(4200, 0.04, 0.006, attack=0.003, decay=0.02), 0.003, 0.02), t0 + j * 0.07)
    put(fade(tone(1568, 1.2, 0.012, attack=0.01, decay=0.5), 0.01, 0.5), VO['01'] + 1.0)         # ちいさく、きらっ（よんだあと）
    put(fade(noise(0.25, 0.05, lp=0.2, seed=3) + tone(90, 0.25, 0.06, attack=0.003, decay=0.08), 0.002, 0.1), LIT)   # びくっ
    put(fade(sweep(400, 1200, 0.5, 0.02), 0.01, 0.2), LIT + 0.1); put(fade(tone(880, 1.2, 0.015, attack=0.02, decay=0.6), 0.01, 0.4), LIT + 0.1)   # ぱっ
    put(fade(sweep(300, 120, DOWN[1] - DOWN[0], 0.02) + noise(DOWN[1] - DOWN[0], 0.02, lp=0.01, seed=5), 0.6, 1.0), DOWN[0])   # ごおっと下りる
    put(fade(sweep(1400, 500, 0.35, 0.02), 0.01, 0.15), DIM[0])                                  # あわてて、しゅん
    put(fade(tone(330, 0.3, 0.02, attack=0.005, decay=0.12), 0.005, 0.15), BOW[0] + 0.2)        # ぺこっ
    for k in range(int((WALK[1] - WALK[0]) / 0.45)): put(fade(tone(220, 0.05, 0.02, attack=0.002, decay=0.02), 0.002, 0.02), WALK[0] + k * 0.45)   # 足音
    for k, f in enumerate((392, 494, 587)): put(fade(tone(f, 2.4, 0.014, attack=0.3, decay=1.2), 0.3, 0.9), 26.6 + k * 0.4)   # ひとり残る
    for k, f in enumerate((523, 659, 784, 1046)): put(fade(tone(f, 2.4, 0.022, attack=0.01, decay=1.1), 0.01, 1.0), CHIME_T + k * 0.25)   # ぽろろん（しめ）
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
                        os.path.join(OUTDIR, 'ep37_よばれる.mp4')], check=True)
        print('done')
