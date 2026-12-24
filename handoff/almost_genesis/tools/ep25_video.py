"""25話目「さがしもの」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep25_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep25_render.py（静止画シート v1）を使う。台本の秒で書き、動画は --speed の速さで進む。
  畑。アダモが「アベルーン！ カインコー！」「どこー！」と走り回る → 泥人形の首をひろって「……ちがう」→ ぽいっ
  → 畑をほる「ここかー！」→ 穴の中へ → イブルだけがログを見る →「……アダモ」→ 顔だけ「いたー？」
  → 出てくる →「……ううん」→ イブルがひざをついてアダモをそっと抱きしめる「……イブル？」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep25_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 1.0, '02': 5.0, '03': 9.4, '04': 13.6, '05': 19.8, '06': 22.4, '07': 25.6, '08': 29.8}
WHO = {'01': 'A', '02': 'A', '03': 'A', '04': 'A', '05': 'E', '06': 'A', '07': 'E', '08': 'A'}
TXT = {'01': 'アベルーン！ カインコー！', '02': 'どこー！', '03': '……ちがう', '04': 'ここかー！', '05': '……アダモ', '06': 'いたー？', '07': '……ううん', '08': '……イブル？'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
RUNK = [(0.4, -0.08), (2.2, 0.46), (4.0, -0.30), (5.8, 0.40), (7.4, -0.20), (8.6, 0.46)]   # 走り回る（アダモの dx）
PICK = 8.8; TOSS = (11.0, 11.6); BACK = (11.8, 12.8)                     # 首をひろう、ぽいっ、もどる
DIG25 = DIG
DIG = (13.0, 16.4)                                                       # ほる（だんだんしずむ）
LOGT = (17.0, 17.8)
UP1 = (21.6, 22.0)                                                       # 顔だけ出す
CLIMB = (24.0, 25.0)                                                       # 出てくる
GO = (26.8, 28.2); HUG = 28.2                                            # イブルがよって、ひざをつく
LOG_OUT = HUG
DON_T = 32.6
BGM_TAIL = 3.0
BGM_START = 33.4 / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
HEAD_GROUND = (0.80, 0.96, -100)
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
AENV, EENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AE')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def adamo_at(t):
    talk = env(AENV, t); dy = 0.0; rot = 2 * math.sin(t * 1.5); expr = 'futsu'; arms = {}
    if t < BACK[1]:
        dx = key(RUNK, t) if t < PICK else RUNK[-1][1]
        if t < PICK:
            v = (key(RUNK, t + 0.05) - key(RUNK, t - 0.05)) / 0.1
            rot = -max(-14, min(14, v * 18)) + 3 * math.sin(t * 14); dy = -0.012 * abs(math.sin(t * 14)); expr = 'oowarai'; arms = SHOUT
        else:
            expr = 'konwaku'; arms = HOLD
            if t >= TOSS[0]: expr = 'futsu'; arms = {}
        if t >= BACK[0]: dx = RUNK[-1][1] + (-0.08 - RUNK[-1][1]) * sm(lin(t, *BACK)); rot = 10 + 3 * math.sin(t * 14); dy = -0.012 * abs(math.sin(t * 14)); expr = 'oowarai'
    else:
        dx = -0.08
        if t < CLIMB[0]:
            dy = key([(DIG[0], 0.0), (DIG[1], 0.20), (UP1[0], 0.20), (UP1[1], 0.07), (CLIMB[0], 0.07)], t)
            dy += 0.008 * math.sin(t * 20) * (DIG[0] <= t < DIG[1])
            expr = 'oowarai' if (DIG[0] <= t < DIG[1] or t >= UP1[0]) else 'futsu'; arms = DIG25
        else:
            dy = 0.07 * (1 - sm(lin(t, *CLIMB))); expr = 'futsu'
            if t >= HUG: expr = 'odoroki'
    return A(expr, dx=dx, dy=dy - 0.006 * talk * abs(math.sin(t * 18)), rot=rot, **arms)
def eve_at(t):
    tilt = 0.0; dx = 0.0; arms = {}; extra = {}
    expr = 'odoroki' if t < LOGT[0] - 0.6 and (t < PICK or DIG[0] <= t) else 'futsu'
    if t >= LOGT[1] + 0.8: expr = 'kanashii'                                     # ログを見て、さっする（かなしい顔 E-06）
    tilt = 8 * sm(lin(t, LOGT[0], LOGT[1] + 1.5))
    if VO['07'] <= t < VO['07'] + 1.2: tilt += 6 * math.sin((t - VO['07']) * 12)      # 首をふる
    if t >= GO[0]: dx = -0.22 * sm(lin(t, *GO))
    if t >= HUG: extra = SIT_E; tilt = 22 * sm(lin(t, HUG, HUG + 0.8))   # うしろでひざをつき、頭をよせる（案A）
    return E(expr, tilt=tilt, dx=dx, **arms, **extra)
def head_at(t):
    if t < PICK: return None
    if t < TOSS[0]: return (0.84, 0.80, 0)
    if t < TOSS[1]:
        u = lin(t, *TOSS); return (0.84 + 0.06 * u, 0.80 - 0.10 * 4 * u * (1 - u) + 0.16 * u, -100 * u)
    return None
def hole_at(t):
    if t < DIG[0]: return None
    d = min(0.6, 0.6 * lin(t, DIG[0], DIG[0] + 1.6))
    return (0.27, 0.90, d if t < CLIMB[1] else -d)
def fly_at(t):
    if not (DIG[0] <= t < DIG[1] + 0.6): return []
    out = []
    for k in range(10):
        t0 = DIG[0] + k * 0.34
        if t0 <= t < t0 + 0.7:
            u = (t - t0) / 0.7; side = -1 if k % 2 else 1
            out.append((0.27 + side * (0.05 + 0.12 * u), 0.88 - 0.25 * 4 * u * (1 - u) + 0.05 * u, 0.010 + 0.004 * (k % 3)))
    return out
def dust_at(t):
    if t >= PICK and not (BACK[0] <= t < BACK[1]): return []
    out = []
    for k in range(4):
        tt = t - 0.12 * (k + 1); dx = key(RUNK, tt) if t < PICK else RUNK[-1][1] + (-0.08 - RUNK[-1][1]) * sm(lin(tt, *BACK))
        out.append((0.35 + dx, 0.955, 0.012 + 0.007 * k))
    return out

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    HOLE[0] = hole_at(t); FLY[:] = fly_at(t); DUST[:] = dust_at(t)
    hh = head_at(t); HELDHEAD[0] = hh
    if hh is None and t >= TOSS[1]: pass                                  # 首は地面にもどる（setup23 のまま）
    lg = [(LOGT[0], 'SYSTEM', 'Aberun : Delete'), (LOGT[1], 'SYSTEM', 'Kainko : Protected')] if t < LOG_OUT else []
    im = compose25(eve_kw=eve_at(t), adamo_kw=adamo_at(t), atext=tx.get('A'), etext=tx.get('E'), log=lg, t=t, type_on=True).convert('RGBA')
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
    mix += noise(END, 0.035, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                 # 昼の風
    for k in range(int(PICK / 0.22)): put(fade(noise(0.03, 0.05, lp=0.3, seed=20 + k), 0.002, 0.02), 0.4 + k * 0.22)   # たたたた（走る）
    for k in range(int((BACK[1] - BACK[0]) / 0.22)): put(fade(noise(0.03, 0.05, lp=0.3, seed=90 + k), 0.002, 0.02), BACK[0] + k * 0.22)
    put(fade(tone(520, 0.08, 0.05, attack=0.003, decay=0.03), 0.002, 0.04), PICK)                  # ぽこ（ひろう）
    put(fade(sweep(900, 400, 0.4, 0.03), 0.02, 0.1), TOSS[0]); put(fade(tone(300, 0.1, 0.06, attack=0.003, decay=0.04), 0.002, 0.05), TOSS[1])   # ぽいっ、ころ
    for k in range(10): put(fade(noise(0.09, 0.06, lp=0.15, seed=40 + k), 0.003, 0.06), DIG[0] + k * 0.34)   # ざくっ（ほる）
    for x in LOGT: put(fade(tone(1800, 0.03, 0.05, attack=0.001, decay=0.01), 0.001, 0.01), x)      # ぴっ（ログ）
    put(fade(sweep(500, 700, 0.3, 0.03), 0.02, 0.1), UP1[0])                                          # ぽこっ（顔を出す）
    put(fade(tone(440, 1.6, 0.025, attack=0.4) + tone(660, 1.6, 0.015, attack=0.6), 0.4, 0.8), HUG)   # ふわ（抱きしめる）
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
                        os.path.join(OUTDIR, 'ep25_さがしもの.mp4')], check=True)
        print('done')
