"""23話目「はたけへ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep23_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep23_render.py（静止画シート v3、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  昼の畑。羊をつれたアベルン「……カインコ？」（足もとから黒がのぼる）→「……はたけ、いこう」（胸まで）
  →「カブ、またつくろうよ」（黒がすっと引く）→「ぼくも、てつだう」（また黒がのぼる）→ メェ → まっくろ
  → ノイズ → 影絵 → ゆっくりアップ → ログ → ノイズ → アベルンがいない → not found → カインコひとり → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep23_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 4.4, '02': 8.2, '03': 12.8, '04': 15.6}
WHO = {'01': 'B', '02': 'K', '03': 'B', '04': 'B'}
TXT = {'01': '……カインコ？', '02': '……はたけ、いこう', '03': 'カブ、またつくろうよ', '04': 'ぼくも、てつだう'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
ENTER = (0.8, 3.8)                     # アベルンと羊がくる
WALK0 = (10.2, 12.2)                   # 二人が畑のまんなかへ
MEE_T = (19.2, 20.6)
GL1 = (22.0, 22.8); WALK = (23.0, 24.8); ZOOM = (24.8, 27.0); HIT = 26.0; FALL = (26.2, 27.6); GL2 = (28.2, 28.9); GHOST = (28.9, 29.9)
LOGL = [(HIT - 0.1, 'Kainko', '> Aberun'), (FALL[1] - 0.1, 'SYSTEM', 'Aberun : Delete'), (GHOST[1] + 0.3, 'SYSTEM', 'Aberun : not found')]
LOG_OUT = GHOST[1] + 3.2
STEP_BACK = (31.2, 32.4)               # カインコが少しさがる
DON_T = 33.6
BGM_TAIL = 3.0
BGM_START = 34.4 / SPEED + 0.12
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
KENV, BENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'KB')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def dark_at(t):
    """葛藤：黒がゆれる。(うすい黒, 足もとからのぼる黒の高さ)"""
    base = 0.40 - 0.28 * sm(lin(t, VO['03'] + 0.2, VO['03'] + 1.4))
    rise = key([(VO['01'] + 0.2, 0.0), (VO['01'] + 2.6, 0.35), (VO['02'] - 0.2, 0.38), (VO['02'] + 1.4, 0.75),
                (VO['03'] + 0.2, 0.75), (VO['03'] + 1.4, 0.0), (VO['04'] + 0.8, 0.0), (VO['04'] + 3.4, 0.55),
                (MEE_T[0] + 0.2, 0.40), (MEE_T[1], 0.62), (GL1[0] - 0.4, 1.0)], t) if t >= VO['01'] + 0.2 else 0.0
    if t >= GL1[0] - 0.4: return 1.0
    rise = min(1.0, max(0.0, rise + 0.025 * math.sin(t * 3.1) * (rise > 0.02)))
    return (base, rise)
def kain_x(t):
    if t < GL1[1]: return key([(WALK0[0], K23['x']), (WALK0[1], K23c['x'])], t)
    if t < GL2[1]: return key([(WALK[0], 0.33), (WALK[1], 0.44), (HIT - 0.5, 0.45), (HIT, 0.50), (HIT + 1.0, 0.47)], t)
    return 0.47 - 0.13 * sm(lin(t, *STEP_BACK))
def kids_at(t, shadow):
    kt = env(KENV, t); bt = env(BENV, t)
    kr = 2 * math.sin(t * 2)
    if VO['02'] - 0.2 <= t < VO['03']: kr += 6 * win(t, VO['02'] - 0.2, VO['03'], 0.3)
    if shadow:
        if WALK[0] <= t < WALK[1]: kr += 5 * math.sin(t * 9)
        kr -= 18 * (key([(HIT - 0.8, 0.0), (HIT, 1.0), (HIT + 1.2, 0.3)], t) if t >= HIT - 0.8 else 0.0)
    elif t >= GL2[1]: kr = -6 + 1.5 * math.sin(t * 1.3)
    K = dict(K23, x=kain_x(t), rot=kr, sy=1 + 0.02 * kt)
    if t >= GL2[0] and not shadow: return dict(K=K)
    bx = key([(ENTER[0], 1.02), (ENTER[1], B23['x']), (WALK0[0], B23['x']), (WALK0[1], B23c['x'])], t)
    br = 1.5 * math.sin(t * 2.3) + 8 * win(t, VO['01'] - 0.2, VO['02'], 0.3)
    if ENTER[0] <= t < ENTER[1] or WALK0[0] <= t < WALK0[1]: br += 4 * math.sin(t * 9)
    B = dict(B23, x=bx, rot=br, sy=1 + 0.02 * bt)
    if shadow:
        B = dict(B23c, x=0.56)
        if t >= FALL[0]: B.update(rot=-88 * sm(lin(t, *FALL)), feet=0.965 + 0.03 * lin(t, *FALL))
        else: B['rot'] = 1.5 * math.sin(t * 2.3)
    return dict(K=K, B=B)
def sheep_at(t):
    x = key([(ENTER[0] + 0.4, 1.14), (ENTER[1] + 0.6, SH23['x']), (GHOST[1] + 0.4, SH23['x']), (GHOST[1] + 2.4, 0.80)], t)
    return dict(SH23, x=x, rot=-4 * win(t, GHOST[1] + 2.4, 99, 0.6))
def ghost(im, t):
    if not (GHOST[0] <= t < GHOST[1]): return
    g = 1 - lin(t, *GHOST); L = Image.new('RGBA', im.size); put_kid(L, 'B', **dict(B23c, x=0.56, rot=-88, feet=0.995))
    arr = np.array(L); rng = np.random.default_rng(int(t * 24))
    for y in range(0, arr.shape[0], 6):
        if rng.random() < 0.5: arr[y:y + 6] = np.roll(arr[y:y + 6], int(rng.integers(-40, 40)), axis=1)
        else: arr[y:y + 6, :, 3] = 0
    arr[..., 3] = (arr[..., 3] * g * 0.8).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))

def make_frame(n):
    t = n / FPS * SPEED
    shadow = (GL1[0] + GL1[1]) / 2 <= t < (GL2[0] + GL2[1]) / 2
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    z = key([(ZOOM[0], 1.0), (ZOOM[1], 1.5), (GL2[0], 1.5), (GL2[1], 1.0)], t) if (shadow and ZOOM[0] <= t) else 1.0
    lg = [l for l in LOGL if t < LOG_OUT]
    im = compose23(kids=kids_at(t, shadow), sheep=None if shadow else sheep_at(t), mee=(0.90, 0.81) if MEE_T[0] <= t < MEE_T[1] else None,
                   ktext=tx.get('K'), btext=tx.get('B'), shadow=shadow, zoom=z, zc=(0.50, 0.80), log=lg, t=t, dark=dark_at(t), type_on=True).convert('RGBA')
    if not shadow: ghost(im, t)
    for g0, g1 in (GL1, GL2):                                               # ノイズ
        if g0 <= t < g1: im = glitch(im, math.sin(math.pi * lin(t, g0, g1)), int(t * 24))
    im = im.convert('RGBA')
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
    sh = np.array([(GL1[0] + GL1[1]) / 2 <= x < (GL2[0] + GL2[1]) / 2 for x in tt[::SR // 100]], float); sh = np.repeat(sh, SR // 100)[:len(tt)]; sh = np.pad(sh, (0, len(tt) - len(sh)))
    mix += noise(END, 0.04, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * (1 - sh)      # 昼の風（影絵のあいだは消える）
    for k in range(int((ENTER[1] - ENTER[0]) / 0.45)): put(fade(noise(0.04, 0.04, lp=0.3, seed=20 + k), 0.002, 0.03), ENTER[0] + k * 0.45)   # とこ、とこ
    for k in range(int((WALK0[1] - WALK0[0]) / 0.45)): put(fade(noise(0.04, 0.04, lp=0.3, seed=40 + k), 0.002, 0.03), WALK0[0] + k * 0.45)
    for a, b in ((VO['01'] + 0.2, VO['01'] + 2.6), (VO['02'] - 0.2, VO['02'] + 1.4), (VO['04'] + 0.8, VO['04'] + 3.4), (MEE_T[1] - 0.4, GL1[0])):
        put(fade(tone(62, b - a, 0.045, attack=0.4) * (1 + 0.3 * np.sin(np.arange(int(SR * (b - a))) / SR * 2 * np.pi * 3)), 0.3, 0.3), a)   # ずずず（黒がのぼる）
    put(fade(sweep(700, 1100, 1.2, 0.02), 0.2, 0.6), VO['03'] + 0.2)                                # ふわっ（黒が引く）
    for g0, g1 in (GL1, GL2):                                                                   # ザザッ（ノイズ）
        d = g1 - g0; x = noise(d, 0.10, lp=0.9, seed=int(g0 * 10)) * (np.random.default_rng(3).random(int(SR * d)) > 0.3)
        put(fade(x + tone(1000, d, 0.03) * np.sign(np.sin(np.arange(int(SR * d)) / SR * 2 * np.pi * 37)), 0.01, 0.05), g0)
    for k in range(int((WALK[1] - WALK[0]) / 0.4)): put(fade(noise(0.04, 0.05, lp=0.3, seed=60 + k), 0.002, 0.03), WALK[0] + k * 0.4)   # ざっ、ざっ
    put(fade(tone(55, ZOOM[1] - ZOOM[0], 0.05, attack=0.8), 0.5, 0.6), ZOOM[0])               # ゆっくり（ひくいうなり）
    put(tone(70, 0.6, 0.12, attack=0.01, decay=0.25), HIT)                                      # どっ
    for t0, *_ in LOGL: put(fade(tone(1800, 0.03, 0.05, attack=0.001, decay=0.01), 0.001, 0.01), t0)   # ぴっ（ログ）
    put(fade(tone(98, 3.0, 0.05, attack=0.5, decay=2.0), 0.3, 1.0), GHOST[0])                   # ひくく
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
                        os.path.join(OUTDIR, 'ep23_はたけへ.mp4')], check=True)
        print('done')
