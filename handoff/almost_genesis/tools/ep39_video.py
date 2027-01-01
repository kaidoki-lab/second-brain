"""39話目「とりこむ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep39_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep39_render.py（静止画シート v1、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  朝、つるにつつまれてねむるカインコ → 母の顔がしずみ、丘のような姿に → 目をあける「……あったかい」、つるが光る
  → つるがカインコを穴へひきこむ → 穴がとじる → 札 Kainko 🔒 だけがうかんで、ちかちか → しずむ → 夜、赤い目 → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep39_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 13.6}
WHO = {'01': 'K'}
TXT = {'01': '……あったかい'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
MORPH = (6.0, 11.5)                     # 母の顔がしずみ、丘の姿に
STEP = (9.0, 11.5)                      # カインコが穴の前へ（ねむったまま、つるにはこばれる）
WAKE = 12.6                             # 目をうっすらあける
GLOW = (12.6, 17.6)                     # つるがあたたかく光る
PULL = (18.6, 25.0); GONE = (24.0, 25.2)   # 穴へひきこむ → 見えなくなる
SEAL = (25.0, 27.0)                     # 穴がとじる
TAG = (27.2, 30.2); SINK = (30.2, 31.2) # 札がうかんで、ちかちか → しずむ
NIGHT_T = (31.6, 32.6); NEAR = (31.2, 33.4); EYE_T = (33.6, 34.2)
DON_T = 35.6
BGM_TAIL = 3.0
BGM_START = DON_T / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

FADE_IN = 0.6
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)

def kids_at(t):
    """子たち：まわりで遊ぶ（ぴょこぴょこ）→ 夜は母の足もとへよりそう"""
    u = sm(lin(t, *NEAR)); out = []
    for k, (a, b) in enumerate(zip(KIDS39, NEAR39)):
        i, x0, f0, h, r, fl = a; x1 = b[1]
        play = (1 - u) * 0.03 * math.sin(t * (0.9 + 0.2 * k) + k * 1.7)
        hop = (1 - u) * 0.010 * abs(math.sin(t * (3 + k % 3) + k)) + u * 0.003 * abs(math.sin(t * 2 + k))
        gr = 1 + 0.25 * lin(t, 0, TAG[0]) + 0.45 * sm(lin(t, TAG[0], NEAR[1]))   # 子たちも大きくなる（まろさん）
        out.append((i, x0 + (x1 - x0) * u + play, f0 + (b[2] - f0) * u - hop, h * gr, 4 * math.sin(t * (2 + k % 2) + k * 1.3) * (1 - 0.7 * u), fl))
    return out

def tag_u(t):
    """札：うかぶ → ちかちか → しずむ"""
    if t < TAG[0] or t >= SINK[1]: return 0.0, 0.0
    if t >= SINK[0]: return 1 - sm(lin(t, *SINK)), 0.03 * sm(lin(t, *SINK))
    a = sm(lin(t, TAG[0], TAG[0] + 0.5))
    fl = 0.35 + 0.65 * (math.sin(t * 17) * math.sin(t * 5.3 + 1) > -0.2)   # ちかちか
    return a * fl, 0.0

def scene_at(t):
    """compose39 に渡すものと、カインコのポーズ"""
    br = math.sin(t * 1.4)
    m = sm(lin(t, *MORPH))
    base = dict(sheep=SIT33, mother=dict(SIDE, rot=-4 + 0.8 * math.sin(t * 1.2)), nest=NEST38, mound=round(m, 3), kids38=kids_at(t), t=t)
    REDEYE[0] = ()
    if t < PULL[0]:                                                         # ねむる → 顔がしずむ → 目をあける
        s = sm(lin(t, *STEP))
        kd = dict(K33, x=0.46 + 0.04 * s, feet=0.95 + 0.02 * s, rot=-10 * (1 - s) + 0.6 * br, sy=1 + 0.006 * br)
        face = 'warai' if t < WAKE else 'futsu'
        gl = win(t, GLOW[0], GLOW[1], 0.8) * (0.8 + 0.2 * math.sin(t * 3))
        vine = dict(u=1.0, cx=0.47 + 0.04 * s, feet=0.95 + 0.02 * s, glow=gl, t=t)
        return dict(base, kids=dict(K=kd), vine=vine), dict(face=face, head=-8 + 4 * s), D_WORK
    if t < GONE[1]:                                                         # 穴へひきこむ
        p = sm(lin(t, *PULL)); k = 1 - 0.8 * p; f = 0.97 + (HOLE[1] + 0.03 - 0.97) * p
        kd = dict(K33, x=0.50, feet=f, k=k, rot=1.5 * math.sin(t * 2))
        vine = dict(u=1.0, cx=0.51, feet=f, k=k, glow=0.4 * (1 - p), t=t)
        return dict(base, kids=dict(K=kd), vine=vine, fade=sm(lin(t, *GONE))), dict(face='warai', head=-4), D_WORK
    nt = sm(lin(t, *NIGHT_T)); tu, ty = tag_u(t)
    eye = None                                                              # ヘビの目はやめた（まろさん）→ 子たちの目が赤くなる
    REDEYE[0] = tuple(sm(lin(t, EYE_T[0] + 0.15 * k, EYE_T[1] + 0.15 * k)) for k in range(6)) if t >= EYE_T[0] else ()
    return dict(base, kids={}, sealed=sm(lin(t, *SEAL)), tag=(0.50, HOLE[1] + ty, tu) if tu > 0 else None, night=round(nt, 2), eye=eye), {}, (D_WORK if nt < 0.5 else D_NIGHT)

def dolls_at(t, base):
    out = []
    for i, d in enumerate(base):
        sp = 0.35 + 0.12 * (i % 3); ph = t * sp + i * 1.9; amp = (0.10 if d['feet'] > 0.9 else 0.06)
        out.append(dict(d, x=d['x'] + amp * math.sin(ph), feet=d['feet'] - 0.004 * abs(math.sin(t * 8 + i)), rot=d.get('rot', 0) * 0.3 + 5 * math.sin(t * 8 + i)))
    return out

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; ROOF31[0] = 1.0; SNAKE30[0] = None
    g, pose, dl = scene_at(t); POSE32[0] = pose; DOLLS31[:] = dolls_at(t, dl)
    eye = g.pop('eye', None); fd = g.pop('fade', 0.0)
    im = compose39(ktext=tx.get('K'), **g)
    if fd > 0:                                                            # 穴の中へ、すっと見えなくなる
        g2 = dict(g, kids={}); g2.pop('vine', None); im = Image.blend(im, compose39(**g2), fd)
    if eye: put_eye(im, *eye)
    im = im.convert('RGB')
    if t < FADE_IN:
        im = Image.blend(Image.new('RGB', im.size, 'black'), im, t / FADE_IN)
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
    mix += noise(END, 0.025, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.7))                 # 屋根の下の、こもった風
    for k in range(int(PULL[0] / 1.3)): put(fade(tone(1175 + 200 * (k % 3), 0.15, 0.008, attack=0.005, decay=0.06), 0.005, 0.06), 0.8 + k * 1.3)   # 子たちの小さな声
    put(fade(sweep(90, 60, MORPH[1] - MORPH[0], 0.05) + noise(MORPH[1] - MORPH[0], 0.02, lp=0.01, seed=3), 1.0, 1.5), MORPH[0])   # ごごご（母がかわる）
    for k, f in enumerate((392, 494, 587, 784)): put(fade(tone(f, 3.0, 0.016, attack=0.4, decay=1.5), 0.4, 1.0), GLOW[0] + k * 0.35)   # あたたかい
    put(fade(noise(PULL[1] - PULL[0], 0.03, lp=0.006, seed=7) + sweep(140, 70, PULL[1] - PULL[0], 0.03), 1.2, 1.2), PULL[0])   # ずずず（ひきこむ）
    put(fade(sweep(500, 250, 0.4, 0.02) + noise(0.4, 0.02, lp=0.1, seed=8), 0.01, 0.2), SEAL[1] - 0.3)   # きゅっ（とじる）
    t0 = TAG[0]
    while t0 < SINK[0]: put(fade(tone(1800, 0.03, 0.01, attack=0.002, decay=0.015), 0.002, 0.015), t0); t0 += 0.23   # ちかちか
    put(fade(sweep(900, 200, 1.0, 0.015), 0.05, 0.5), SINK[0])                                   # しずむ
    put(fade(sweep(300, 120, 1.0, 0.015), 0.2, 0.5), NIGHT_T[0])                                 # 夜になる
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
                        os.path.join(OUTDIR, 'ep39_とりこむ.mp4')], check=True)
        print('done')
