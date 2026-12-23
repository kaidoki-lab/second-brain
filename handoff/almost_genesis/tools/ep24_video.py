"""24話目「しるし」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep24_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep24_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  まっくろのカインコ → 空が光る「……アベルンは、どこであるか？」→「……しらない」→ 地面にノイズ、Aberun : Delete がだんだん速く何度も
  →「……ログは、きえないのである」「カインコは、もう、ここにはいられないのである」→「……だれかに、けされる」
  → 光の柱、頭の上に名前の札とカギ、Kainko : Protected → 左（東）へ去る → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep24_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 4.4, '02': 9.4, '03': 17.8, '04': 21.6, '05': 28.0}
WHO = {'01': 'G', '02': 'K', '03': 'G', '04': 'G', '05': 'K'}
TXT = {'02': '……しらない', '05': '……だれかに、けされる'}
GT = {'01': [('……アベルンは、', 0.10), ('どこであるか？', 0.16)], '03': [('……ログは、', 0.10), ('きえないのである', 0.16)],
      '04': [('カインコは、もう、', 0.10), ('ここにはいられないのである', 0.16)]}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GLOW = (1.0, 4.2)
TURN = (8.6, 9.2); LOOKUP = (27.2, 27.8)
FLOOD = (11.6, 17.0)                    # Delete がだんだん速く
FT = []; _x, _d = FLOOD[0], 0.85
while _x < FLOOD[1]: FT.append(_x); _x += _d; _d = max(0.09, _d * 0.82)
SHIKO_T = 17.0
BEAM = (30.4, 31.4); TAG = (31.0, 31.6); PROT_T = 31.6; BEAM_OFF = (32.4, 33.2); GFADE = (32.6, 33.6)
LEAVE = (33.8, 36.4)
FOLLOW = (34.6, 37.0)                   # 羊がついていく（2026-12-23 まろさん「羊ついてっいてほしい」）
MEE24 = (34.0, 35.0)
LOG_OUT = 35.4
DON_T = 37.0
BGM_TAIL = 3.0
BGM_START = 37.8 / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
LOGL = [(x, 'SYSTEM', 'Aberun : Delete') for x in FT] + [(PROT_T, 'SYSTEM', 'Kainko : Protected')]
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
KENV = _env([k for k, w in WHO.items() if w == 'K'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def kain_at(t):
    kt = env(KENV, t)
    rot = -6 + 16 * sm(lin(t, *TURN)) - 6 * sm(lin(t, SHIKO_T, SHIKO_T + 1.2)) - 14 * sm(lin(t, *LOOKUP)) + 6 * sm(lin(t, BEAM[1], BEAM[1] + 0.8))
    rot += 1.5 * math.sin(t * 1.3)
    x = K24['x'] - 0.62 * lin(t, *LEAVE)
    if LEAVE[0] <= t: rot += 5 * math.sin(t * 9)
    return dict(K24, x=x, rot=rot, sy=1 + 0.02 * kt)
def sheep_at(t):
    u = lin(t, *FOLLOW); x = SH24['x'] - 1.12 * u
    hop = 0.012 * abs(math.sin(t * 11)) if 0 < u < 1 else 0.0
    return dict(SH24, x=x, flip=False, feet=SH24['feet'] - hop, rot=-5 * win(t, LEAVE[0], FOLLOW[0], 0.3))
def god_at(t):
    g = 0.4 * sm(lin(t, GLOW[0], GLOW[0] + 1.4)) + 0.6 * sm(lin(t, VO['01'] - 0.8, VO['01']))
    return g * (1 - sm(lin(t, *GFADE)))
def mood_at(t):
    if BEAM[0] <= t: return 'heijou'
    return 'shiko' if t >= SHIKO_T else 'konwaku'

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    gt = None
    for t0, t1, k in GTEXTS:
        if t0 <= t < t1: gt = GT[k]
    gn = win(t, FLOOD[0] - 0.3, FLOOD[1] + 0.3, 0.6) * (0.4 + 0.6 * lin(t, *FLOOD))
    beam = key([(BEAM[0], 0.0), (BEAM[1], 1.0), (BEAM_OFF[0], 1.0), (BEAM_OFF[1], 0.0)], t) if BEAM[0] <= t < BEAM_OFF[1] else 0.0
    tag = sm(lin(t, *TAG))
    rows = 6 if FLOOD[0] <= t < BEAM[0] else 3
    lg = LOGL if t < LOG_OUT else []
    im = compose24(kids=dict(K=kain_at(t)), sheep=sheep_at(t), ktext=tx.get('K'), god=god_at(t), mood=mood_at(t), gtext=gt, gsize=0.06,
                   gnoise=gn, tag=tag, mee=(sheep_at(t)['x'] + 0.02, 0.81) if MEE24[0] <= t < MEE24[1] else None, beam=beam, log=lg, rows=rows, type_on=True, t=t).convert('RGBA')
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
    mix += noise(END, 0.04, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                  # 昼の風
    put(fade(sweep(300, 900, 1.2, 0.025), 0.4, 0.5), VO['01'] - 1.0)                             # キーン（空が光る）
    put(fade(noise(FLOOD[1] - FLOOD[0] + 0.6, 0.05, lp=0.6, seed=31) * np.linspace(0.3, 1, int(SR * (FLOOD[1] - FLOOD[0] + 0.6))), 0.3, 0.4), FLOOD[0] - 0.3)   # ざーっ（地面のノイズ）
    for x in FT: put(fade(tone(1800, 0.03, 0.05, attack=0.001, decay=0.01), 0.001, 0.01), x)       # ぴっ、ぴっ、ぴっ…
    put(fade(sweep(400, 1600, BEAM[1] - BEAM[0] + 0.6, 0.03), 0.3, 0.5), BEAM[0])                 # しゃらーん（光がおりる）
    put(fade(tone(2400, 0.06, 0.06, attack=0.001, decay=0.015) + tone(1200, 0.06, 0.05, attack=0.001, decay=0.02), 0.001, 0.02), TAG[1])   # カチッ（カギ）
    put(fade(tone(1800, 0.03, 0.05, attack=0.001, decay=0.01), 0.001, 0.01), PROT_T)
    for k in range(int((LEAVE[1] - LEAVE[0]) / 0.5)): put(fade(noise(0.04, 0.045 * (1 - k / 8), lp=0.3, seed=70 + k), 0.002, 0.03), LEAVE[0] + k * 0.5)   # ざっ、ざっ（遠ざかる）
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
                        os.path.join(OUTDIR, 'ep24_しるし.mp4')], check=True)
        print('done')
