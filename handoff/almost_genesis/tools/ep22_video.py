"""22話目「ささやき」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep22_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep22_render.py（静止画シート v1）を使う。台本の秒で書き、動画は --speed の速さで進む。
  夜の畑。上からヘビ「カブは、しらないってさ」→ まわりこんで「羊は、つくったんだって」→「アベルンは、いいよねえ」→ 上へ消える
  → カブをぎゅっ → 夜空がうすく光る「……カインコ、なにか、こまっているのであるか？」→「……しらない」→ 光が消える → 泥人形の首がころっ → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep22_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 4.6, '02': 9.4, '03': 14.0, '04': 22.2, '05': 28.6}
WHO = {'01': 'S', '02': 'S', '03': 'S', '04': 'G', '05': 'K'}
TXT = {'01': 'カブは、しらないってさ', '02': '羊は、つくったんだって', '03': 'アベルンは、いいよねえ', '05': '……しらない'}
GT = {'04': ([('……カインコ、なにか、', 0.09), ('こまっているのであるか？', 0.15)], 0.06)}
WHISPERS = ('01', '02', '03')
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
DOWN = (3.2, 4.4); MOVE1 = (8.4, 9.2); MOVE2 = (13.2, 13.8); UP = (18.0, 19.0)   # ヘビ
GRIP = (19.2, 19.8)                    # カブをぎゅっ
GLOW = (20.8, 21.8); GLOW_OFF = (30.0, 31.0)
TURN = (28.2, 28.8)                    # 空に背をむける
THROW = (31.3, 32.0)                   # カブをなげる（人形の首にあたる）
FALL = (32.0, 32.6)                    # 泥人形の首がころっ
DON_T = 34.4
BGM_TAIL = 3.0
BGM_START = 35.2 / SPEED + 0.12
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
KENV = _env([k for k, w in WHO.items() if w == 'K'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def hang_at(t):
    if t < DOWN[0] or t >= UP[1]: return None
    x = key([(MOVE1[0], HG['x']), (MOVE1[1], 0.10), (MOVE2[0], 0.10), (MOVE2[1], HG['x'])], t)
    y = key([(DOWN[0], -0.35), (DOWN[1], HG['y']), (UP[0], HG['y']), (UP[1], -0.35)], t) + 0.006 * math.sin(t * 2.2)
    expr = 'warudakumi'
    if MOVE1[0] <= t < MOVE2[0]: expr = 'futsu'
    if VO['03'] <= t: expr = 'oowarai'
    return dict(x=x, y=y, expr=expr, head_rot=(10 if MOVE1[0] <= t < MOVE2[0] else 0) + 3 * math.sin(t * 1.6))
def dark_at(t):                       # ヘビの話を聞くたびに、少しずつ黒く（せりふのあいだに0.25ずつ）
    d = 0.0
    for k in ('01', '02', '03'):
        u = lin(t, VO[k] + 0.3, VO[k] + VLEN[k] * SPEED + 0.6); d += u * u * (3 - 2 * u)
    return d / 3
def kid_at(t):
    talk = env(KENV, t)
    g = lin(t, *GRIP); tr = lin(t, *TURN)
    rot = -4 - 6 * g + 18 * (tr * tr * (3 - 2 * tr)) * (1 - 0.5 * lin(t, FALL[0] - 0.6, FALL[0])) + 1.0 * math.sin(t * 1.4)
    rot += -10 * win(t, THROW[0] - 0.4, THROW[0], 0.3) + 14 * win(t, THROW[0], 99, 0.2)            # ふりかぶって、なげる
    return dict(K22, rot=rot, sy=1 - 0.03 * g + 0.02 * talk)
def turnip_at(t):
    if t >= THROW[0]:
        nx, ny, nh = doll_neck(); hx, hy = nx / FW, (ny + nh * 0.35) / FH
        if t < THROW[1]:                                                      # 弧をえがいて首へ
            u = lin(t, *THROW); x0, y0, _ = TN22G
            return (x0 + (hx - x0) * u, y0 + (hy - y0) * u - 0.12 * 4 * u * (1 - u), 26 + 540 * u)
        u = lin(t, THROW[1], THROW[1] + 0.7)                                  # はねかえって地面へ
        return (hx + (0.66 - hx) * u, hy + (0.955 - hy) * u - 0.05 * 4 * u * (1 - u) * (1 - u), 566 + 300 * u if u < 1 else 140)
    g = lin(t, *GRIP); g = g * g * (3 - 2 * g)
    return tuple(a + (b - a) * g for a, b in zip(TN22, TN22G))
def head_at(t):
    if t < FALL[0]: return dict(mode='on', rot=0.0)
    nx, ny, _ = doll_neck(); u = lin(t, *FALL); uu = u * u * (3 - 2 * u)
    return dict(mode='off', x=nx / FW + (0.80 - nx / FW) * uu, y=ny / FH + (0.96 - ny / FH) * uu - 0.03 * 4 * u * (1 - u), rot=-100 * uu)

def make_frame(n):
    t = n / FPS * SPEED
    DOLL16.update(DOLL22); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
    hd = head_at(t); set16(hd, 0.0, False); NECK17[0] = 1.0 if hd['mode'] == 'on' else 0.0
    KIDS.clear(); KIDS.update(K=kid_at(t)); BURST[0] = None; SHEEP17.clear(); TURNIP18[0] = turnip_at(t)
    FIELD[0] = 1.0; SPROUTS[:] = [(x, 1.0) for x in (0.30, 0.56, 0.64)]; DIRT[:] = []; MEE[0] = None; DOLL_ON[0] = True; EATEN17[0] = None
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    gt = None
    for t0, t1, k in GTEXTS:
        if t0 <= t < t1: gt = GT[k][0]
    god = key([(GLOW[0], 0.0), (GLOW[1], 1.0), (GLOW_OFF[0], 1.0), (GLOW_OFF[1], 0.0)], t) if GLOW[0] <= t < GLOW_OFF[1] else 0.0
    im = compose22(hang=hang_at(t), stext=tx.get('S'), ktext=tx.get('K'), god=god, gtext=gt, t=t, dark=dark_at(t)).convert('RGBA')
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
    mix += noise(END, 0.035, lp=0.003, seed=9) * (0.6 + 0.4 * np.sin(tt * 0.7))                # 夜の風
    for k in range(int(END / 1.7)): put(fade(tone(4200 + 300 * (k % 2), 0.05, 0.006, attack=0.005, decay=0.02), 0.002, 0.02), 0.5 + k * 1.7)   # 虫（ちっ）
    put(fade(sweep(500, 300, DOWN[1] - DOWN[0], 0.02), 0.1, 0.2), DOWN[0])                        # にゅるっ（おりてくる）
    put(fade(sweep(300, 500, UP[1] - UP[0], 0.02), 0.1, 0.2), UP[0])                              # にゅるっ（のぼる）
    put(fade(noise(0.12, 0.04, lp=0.25, seed=33), 0.005, 0.08), GRIP[0])                          # ぎゅっ
    put(fade(sweep(300, 1200, 1.0, 0.03), 0.3, 0.4), GLOW[0])                                     # キーン（小さく）
    put(fade(sweep(1200, 300, GLOW_OFF[1] - GLOW_OFF[0], 0.03), 0.1, 0.4), GLOW_OFF[0])
    put(fade(noise(0.5, 0.03, lp=0.15, seed=44), 0.2, 0.1), THROW[0])                             # ひゅっ（なげる）
    put(fade(tone(140, 0.12, 0.12, attack=0.002, decay=0.04) + noise(0.12, 0.06, lp=0.3, seed=45), 0.002, 0.06), THROW[1])   # ごつっ（あたる）
    out = np.zeros(int(SR * 0.45)); rng = np.random.default_rng(11)                                # ころ、ころっ（泥人形の首）
    for t0, g in ((0.0, 1.0), (0.13, 0.55), (0.24, 0.3)):
        f = 420 + 60 * rng.random()
        x = tone(f, 0.12, 0.10 * g, attack=0.004, decay=0.035); y = tone(f * 1.52, 0.08, 0.04 * g, attack=0.003, decay=0.02); x[:len(y)] += y
        x = np.convolve(x, np.ones(12) / 12, 'same'); i = int(SR * t0); out[i:i + len(x)] += x
    put(out, FALL[1] - 0.1, 1.3)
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
                        os.path.join(OUTDIR, 'ep22_ささやき.mp4')], check=True)
        print('done')
