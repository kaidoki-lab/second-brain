"""32話目「さびしさ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep26_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep32_render.py（静止画シート v4、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  屋根の下のまち、泥人形と羊が歩きまわる → 大人のカインコ「……おはよう」、人形は通りすぎる → 夜「……ねえ」
  → 泥で小さな顔、古いログの再生（18話）→ くずれる → ヘビがぶらさがる「さびしいの？」→「じゃあ、つくれば？ ……きみの、すきなかたちで」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep32_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 6.2, '02': 12.6, '03': 27.0, '04': 29.8}
WHO = {'01': 'K', '02': 'K', '03': 'S', '04': 'S'}
TXT = {'01': '……おはよう', '02': '……ねえ', '03': 'さびしいの？', '04': 'じゃあ、つくれば？　……きみの、すきなかたちで'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
WALK_IN = (0.4, 4.4)                    # カインコが奥から歩いてくる
WAVE = (5.6, 9.0)                       # 手をふる
NIGHT_T = (10.0, 11.4); CUT = 10.7      # 暗くなって、夜（この間にいる場所がかわる）
HOLD_T = (14.4, 15.6)                   # 両手を体の前に
FACE_T = (15.6, 17.6)                   # 泥の顔をつくる
MEM_T = (17.8, 21.2)                    # 古いログの再生
CRUMBLE = (21.6, 23.6)                  # くずれる
SNAKE_T = (25.0, 26.6)                  # 天井からぶらさがる
DON_T = VO['04'] + VLEN['04'] * SPEED + 0.6
BGM_TAIL = 3.0
BGM_START = DON_T / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]
SPLIT04 = VO['04'] + 2.7                                                # 04 は長いので、フキダシを2つに分ける
BTEXTS = [b for b in BTEXTS if b[3] != TXT['04']] + [(VO['04'], SPLIT04, 'S', 'じゃあ、つくれば？'), (SPLIT04, VO['04'] + VLEN['04'] * SPEED + 0.6, 'S', '……きみの、すきなかたちで')]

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

def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def kain_at(t):
    """(KIDS の dict, doll2 のポーズ)"""
    if t < CUT:
        u = sm(lin(t, *WALK_IN)); x = 0.16 + (0.34 - 0.16) * u
        walking = WALK_IN[0] < t < WALK_IN[1]
        rot = 3 * math.sin(t * 7) * walking + 1.0 * math.sin(t * 1.3)
        w = win(t, WAVE[0], WAVE[1], 0.5)
        pose = dict(face='warai' if WAVE[0] + 0.4 < t < WAVE[1] - 0.6 else 'futsu', armR=round(70 * w), elbowR=round((45 + 30 * math.sin(t * 7)) * w), armL=round(4 * math.sin(t * 7) * walking))
        if walking: pose['armR'] = round(-4 * math.sin(t * 7))
        return dict(K32, x=x, rot=rot, feet=0.95 - 0.004 * abs(math.sin(t * 7)) * walking), pose
    rot = 1.0 * math.sin(t * 1.1)
    h = sm(lin(t, *HOLD_T)) * (1 - sm(lin(t, CRUMBLE[1] + 0.2, CRUMBLE[1] + 1.2)))
    face = 'kanashii'
    if t < HOLD_T[0]: face = 'kanashii'
    elif t < CRUMBLE[0]: face = 'futsu'
    if MEM_T[0] + 0.6 < t < MEM_T[1]: face = 'warai'
    if t >= SNAKE_T[1] - 0.2: face = 'odoroki'
    if t >= VO['04'] - 0.2: face = 'kanashii'
    pose = dict(face=face, armL=round(10 * h + 5 * (1 - h)), elbowL=round(95 * h + 30 * (1 - h)), armR=round(10 * h + 5 * (1 - h)), elbowR=round(95 * h + 30 * (1 - h)))
    return dict(K32, x=0.42, rot=rot), pose
def face_at(t):
    if not (FACE_T[0] <= t < CRUMBLE[1] + 0.4): return None
    u = sm(lin(t, *FACE_T)); c = lin(t, *CRUMBLE) if t >= CRUMBLE[0] else 0.0
    return (0.425, 0.705 + 0.004 * math.sin(t * 9) * (t < FACE_T[1]), 0.11 * (0.5 + 0.5 * u), u, c)
def mem_at(t): return 0.55 * win(t, MEM_T[0], MEM_T[1], 0.6)
def dolls_at(t):
    base = D_WORK if t < CUT else D_NIGHT
    out = []
    for i, d in enumerate(base):
        sp = 0.35 + 0.12 * (i % 3); ph = t * sp + i * 1.9; amp = 0.10 if d['feet'] > 0.9 else 0.06
        if t >= CUT: amp *= 0.7
        x = d['x'] + amp * math.sin(ph); step = math.cos(ph)
        out.append(dict(d, x=x, feet=d['feet'] - 0.004 * abs(math.sin(t * 8 + i)), rot=d.get('rot', 0) * 0.3 + 5 * math.sin(t * 8 + i)))
    return out
def sheep_at(t):
    if t < CUT:                                                     # 昼はぶらぶら歩く
        x = key([(0, 0.66), (2.5, 0.76), (4.0, 0.80), (6.5, 0.86), (8.5, 0.84), (CUT, 0.80)], t)
        feet = key([(0, 0.80), (2.5, 0.82), (4.0, 0.84), (6.5, 0.86), (CUT, 0.87)], t)
        k = 0.75 + (feet - 0.80) * 1.6
        flip = (t < 6.5)
        return dict(x=x, feet=feet - 0.004 * abs(math.sin(t * 6)), flip=flip, k=k, rot=3 * math.sin(t * 6))
    return dict(SIT_SH, sy=SIT_SH['sy'] * (1 + 0.02 * math.sin(t * 1.6)))     # ねいき
def snake_at(t):
    if t < SNAKE_T[0]: return None
    u = sm(lin(t, *SNAKE_T)); base = HANG2 if t >= VO['04'] - 0.3 else HANG
    n = len(base['pts'])
    pts = [(x + 0.006 * math.sin(t * 2.2 + k * 0.7) * (1 - k / n), y - 0.62 * (1 - u)) for k, (x, y) in enumerate(base['pts'])]
    return dict(base, pts=pts, tongue=0.0 if base is HANG else 0.6 * max(0.0, math.sin((t - VO['04']) * 2.5)) * (t > DON_T - 1.2))

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; ROOF31[0] = 1.0
    SNAKE30[0] = snake_at(t); DOLLS31[:] = dolls_at(t)
    kd, pose = kain_at(t); POSE32[0] = pose
    im = compose32(kids=dict(K=kd), sheep=sheep_at(t), ktext=tx.get('K'), stext=tx.get('S'), night=1.0 if t >= CUT else 0.0,
                   face=face_at(t), mem=mem_at(t), t=t).convert('RGB')
    dip = win(t, NIGHT_T[0], NIGHT_T[1], 0.6)                              # 暗くなって、場面がかわる
    if dip > 0: im = Image.blend(im, Image.new('RGB', im.size, 'black'), dip)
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
    for k in range(int(NIGHT_T[0] / 0.45)): put(fade(tone(260 + 40 * (k % 3), 0.06, 0.018, attack=0.002, decay=0.025), 0.002, 0.03), 0.3 + k * 0.45)   # 人形のとことこ（昼）
    for k in range(int((END - NIGHT_T[1]) / 0.7)): put(fade(tone(220 + 30 * (k % 2), 0.06, 0.010, attack=0.002, decay=0.025), 0.002, 0.03), NIGHT_T[1] + k * 0.7)   # 夜も止まらない
    put(fade(tone(150, 1.6, 0.03, attack=0.4) + tone(225, 1.6, 0.015, attack=0.6), 0.4, 0.8), NIGHT_T[0])          # 夜になる
    for k in range(6): put(fade(noise(0.25, 0.03, lp=0.05, seed=30 + k), 0.05, 0.15), FACE_T[0] + k * 0.35)        # ねちゃ（泥をこねる）
    for k, f in enumerate((784, 659, 587, 523, 587, 659)): put(fade(tone(f, 0.9, 0.025, attack=0.01, decay=0.5), 0.01, 0.3), MEM_T[0] + 0.2 + k * 0.45)   # 再生（オルゴールのような音）
    for k in range(5): put(fade(noise(0.12, 0.04, lp=0.12, seed=50 + k) + tone(160 - 10 * k, 0.12, 0.03, decay=0.05), 0.002, 0.06), CRUMBLE[0] + 0.1 + k * 0.22)   # ぽろぽろ
    put(fade(noise(1.2, 0.03, lp=0.08, seed=11), 0.3, 0.5), SNAKE_T[0])                         # しゅるる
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
                        os.path.join(OUTDIR, 'ep32_さびしさ.mp4')], check=True)
        print('done')
