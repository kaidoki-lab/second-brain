"""18話目「おくりもの」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep18_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep18_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  昼の岩かげの前。アダモ「くしゅん」→ カインコがカブ「はい！ぼくのはたけの！」→ イヴル、びくっ（顔をかくす）「たべていいやつ？」
  →「うん！」→ だっこ → アベルンが羊と「……これ」→ 羊がアダモのむねへ「……あったかい」→ よりそう「ふたりとも、ありがとう」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep18_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 1.6, '02': 5.0, '03': 9.0, '04': 14.8, '05': 19.4, '06': 23.0, '07': 27.0}
WHO = {'01': 'A', '02': 'K', '03': 'E', '04': 'K', '05': 'B', '06': 'A', '07': 'E'}
TXT = {'01': '……くしゅん', '02': 'はい！ぼくのはたけの！', '03': '……こ、これは……たべていいやつ？', '04': 'うん！', '05': '……これ', '06': '……あったかい', '07': '……ふたりとも、ありがとう'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
SHIVER = (0.4, 1.6)                    # ぶるっ
K_IN = (3.0, 4.6)                      # カインコが走ってくる
COVER_T = 7.4; PEEK_T = 8.4            # イヴル、びくっ（顔をかくす）→ 片目でそーっと
TAKE = (15.6, 16.4)                    # カブがイヴルのうでへ
K_ASIDE = (17.0, 18.0)                 # カインコが少し左へ
B_IN = (17.4, 19.0)                    # アベルンと羊が来る
JUMP = (20.6, 21.4)                    # 羊がアダモのむねへ、ぴょん
HUDDLE = (25.0, 26.0)                  # 兄弟が親によりそう
BGM_TAIL = 3.0
BGM_START = (VO['07'] + VLEN['07'] * SPEED + 1.2) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]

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
AENV, EENV, KENV, BENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AEKB')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def lerp3(a, b, w): return tuple(x * (1 - w) + y * w for x, y in zip(a, b))

def kid_x(t, who):
    if who == 'K': return key([(K_IN[0], 1.30), (K_IN[1], 0.50), (K_ASIDE[0], 0.50), (K_ASIDE[1], 0.40), (HUDDLE[0], 0.40), (HUDDLE[1], 0.42)], t)
    return key([(B_IN[0], 1.35), (B_IN[1], 0.72), (HUDDLE[0], 0.72), (HUDDLE[1], 0.64)], t)
def kid_state(t, who):
    talk = env(KENV if who == 'K' else BENV, t); i = 0 if who == 'K' else 1
    x = kid_x(t, who)
    kw = dict(x=x, feet=0.965, rot=1.5 * math.sin(t * 2.1 + i), sy=1 + 0.01 * math.sin(t * 3 + i) + 0.04 * talk)
    walk = (K_IN if who == 'K' else B_IN)
    if walk[0] <= t < walk[1] or (who == 'K' and K_ASIDE[0] <= t < K_ASIDE[1]) or HUDDLE[0] <= t < HUDDLE[1]:
        kw['feet'] -= 0.012 * abs(math.sin(t * (13 if who == 'K' else 9))); kw['rot'] += 4 * math.sin(t * (13 if who == 'K' else 9))
    if who == 'K':
        kw['rot'] -= 6 * win(t, VO['02'] - 0.3, TAKE[1], 0.3)                       # さしだす
        kw['feet'] -= 0.025 * abs(math.sin((t - VO['04']) * 8)) * win(t, VO['04'], VO['04'] + 0.8, 0.1)   # うん！ぴょん
        kw['rot'] += 6 * win(t, HUDDLE[0], 99, 0.4)
    else:
        kw['rot'] -= 6 * win(t, VO['05'] - 0.3, JUMP[0] + 0.4, 0.3)
        kw['rot'] -= 6 * win(t, HUDDLE[0], 99, 0.4)
    return kw

EH0 = (0.10, -0.225)                    # カインコが持つカブ（カインコの x からのずれ、y）
def turnip_at(t):
    if t < K_IN[0]: return None
    kx = kid_x(t, 'K'); hx, hy = kx + EH0[0], 0.965 + EH0[1]
    hy -= 0.02 * win(t, VO['02'] - 0.2, TAKE[0], 0.2)                              # はい！（もちあげる）
    if K_IN[0] <= t < K_IN[1]: hy -= 0.01 * abs(math.sin(t * 13))
    if t < TAKE[0]: return (hx, hy, 8)
    u = lin(t, TAKE[0], TAKE[1])
    return (hx + (EH[0] - hx) * u, hy + (EH[1] - hy) * u - 0.03 * 4 * u * (1 - u), 8 * (1 - u) + 2 * math.sin(t * 1.5) * u)

SHEEP_G = dict(x=0.86, feet=0.975)
def sheep_at(t):
    if t < B_IN[0]: return {}
    if t < JUMP[0]:
        x = key([(B_IN[0], 1.50), (B_IN[1] + 0.2, SHEEP_G['x'])], t); feet = SHEEP_G['feet']; rot = 0.0
        if B_IN[0] <= t < B_IN[1] + 0.3: feet -= 0.008 * abs(math.sin(t * 12)); rot = 4 * math.sin(t * 12)
        return dict(x=x, feet=feet, flip=False, rot=rot)
    u = lin(t, JUMP[0], JUMP[1]); uu = u * u * (3 - 2 * u)
    x = SHEEP_G['x'] + (HELD['x'] - SHEEP_G['x']) * uu; feet = SHEEP_G['feet'] + (HELD['feet'] - SHEEP_G['feet']) * uu - 0.12 * 4 * u * (1 - u)
    k = 1 + (HELD['k'] - 1) * uu; rot = -20 * math.sin(math.pi * u)
    d = dict(held=u > 0.5, x=x, feet=feet, flip=u > 0.5, rot=rot if u < 1 else HELD['rot'], k=k)
    if u >= 1: d['sy'] = 1 + 0.02 * math.sin(t * 2.4)                             # すやすや
    return d

def adamo_state(t):
    talk = env(AENV, t)
    kw = A('futsu', rot=2.0 * math.sin(t * 1.3))
    sh = win(t, SHIVER[0], SHIVER[1], 0.15); kw['rot'] += 3 * math.sin(t * 40) * sh; kw['expr'] = 'konwaku' if sh > 0.3 else kw['expr']
    sn = win(t, VO['01'], VO['01'] + 0.6, 0.08); kw['rot'] -= 8 * sn; kw['dy'] = kw.get('dy', 0.0) + 0.01 * sn
    if VO['01'] - 0.1 <= t < VO['01'] + 1.2: kw['expr'] = 'konwaku'
    if COVER_T <= t < TAKE[1]: kw['expr'] = 'odoroki'
    if VO['05'] - 0.2 <= t < JUMP[1] + 0.8: kw['expr'] = 'odoroki'
    if t >= JUMP[1] + 0.8: kw['expr'] = 'naki'
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    return kw

def eve_state(t):
    kw = E('futsu', tilt=4 * math.sin(t * 1.25 + 0.6), **SIT_E)
    c = win(t, COVER_T, 99, 0.15); p = lin(t, PEEK_T, PEEK_T + 0.5); h = lin(t, TAKE[0] - 0.2, TAKE[0] + 0.4)
    arm0 = kw.get('armR', (-6, 4, 0)); arm = lerp3(lerp3(arm0, EVE_COVER, c), EVE_PEEK, p) if c > 0 else arm0
    if h > 0: arm = lerp3(arm, EVE_HUG, h)
    if c > 0: kw.update(armR=arm, armL=arm, front=c > 0.3)
    if COVER_T <= t < TAKE[0]: kw['expr'] = 'odoroki'
    if t >= TAKE[0]: kw['expr'] = 'warai'
    if JUMP[1] <= t < VO['07'] - 0.4: kw['expr'] = 'futsu'
    if t >= VO['07'] - 0.4: kw['tilt'] = -6 + 2 * math.sin(t * 1.2)
    return kw

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=dict(doll=None), NI=0.0, MO=0.0)
    DOLL16.update(DOLL18); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
    KIDS.clear()
    for w in 'KB':
        s = kid_state(t, w)
        if s['x'] < 1.25: KIDS[w] = s
    BURST[0] = None; TURNIP18[0] = turnip_at(t); SHEEP18.clear(); SHEEP18.update(sheep_at(t))
    im = compose18(zoom=Z18, t=t, eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=0.0, mood='heijou').convert('RGBA')
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *Z18); ma, me = T(ma), T(me)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        if who in ('K', 'B'):
            if who not in KID_LAST: continue
            m, top = KID_LAST[who]; balloon(lay, txt, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=bs(txt))
        else:
            m = {'A': ma, 'E': me}[who]
            if not m: continue
            balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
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
    put(fade(noise(SHIVER[1] - SHIVER[0], 0.03, lp=0.05, seed=11), 0.1, 0.2), SHIVER[0])       # ぶるぶる（ひゅう）
    for k in range(int((K_IN[1] - K_IN[0]) / 0.22)):                                          # たたた（カインコ）
        put(fade(noise(0.03, 0.05, lp=0.3, seed=20 + k), 0.002, 0.02), K_IN[0] + k * 0.22)
    put(sweep(600, 1000, 0.10, 0.06, decay=0.05), VO['02'] - 0.1)                              # はい！（さしだす）
    put(fade(noise(0.15, 0.06, lp=0.1, seed=31), 0.01, 0.1), COVER_T)                         # さっ（顔をかくす）
    put(fade(noise(0.08, 0.05, lp=0.2, seed=32), 0.005, 0.06), TAKE[1])                        # だっこ
    for k in range(int((B_IN[1] - B_IN[0]) / 0.3)):                                           # とことこ（羊）
        put(fade(noise(0.03, 0.04, lp=0.3, seed=50 + k), 0.002, 0.02), B_IN[0] + k * 0.3)
    put(sweep(500, 900, 0.12, 0.06, decay=0.06), JUMP[0])                                     # ぴょん
    put(fade(noise(0.18, 0.07, lp=0.05, seed=61), 0.01, 0.15), JUMP[1])                        # もふっ
    for k, f in enumerate((660, 880, 1100)): put(tone(f, 0.5, 0.03, attack=0.02, decay=0.3), VO['07'] + VLEN['07'] * SPEED + 0.2 + k * 0.18)   # ぽろん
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
                        os.path.join(OUTDIR, 'ep18_おくりもの.mp4')], check=True)
        print('done')
