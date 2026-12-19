"""16話目「おもちゃ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep16_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep16_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  昼の岩かげ。これ、なに？ → ぼくが、つくった → ぽーん → いたそう → おかえり → ころっ → もういっかい！ → ころっ
  → イヴルのつるでぐるぐる → おおー → でも、うごかないね → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep16_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 1.0, '02': 4.0, '03': 9.4, '04': 13.4, '05': 17.4, '06': 23.0, '07': 23.05, '08': 26.0}
WHO = {'01': 'K', '02': 'A', '03': 'B', '04': 'B', '05': 'K', '06': 'K', '07': 'B', '08': 'B'}
TXT = {'01': 'これ、なに？', '02': '……ぼくが、つくった。うごかない', '03': '……いたそう', '04': '……おかえり', '05': 'もういっかい！', '06': 'おおー', '08': '……でも、うごかないね'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GROUND_H = (0.565, 0.955, -100)        # 頭が地面にころがっている（x, y, 回転）
PICK1 = (7.4, 8.0)                     # カインコが頭をひろう
TOSS = [(8.2, 9.0), (9.2, 10.0)]       # ぽーん、ぽーん
DROP1 = (10.2, 10.8)                   # 頭がアベルンの足もとへ
B_WALK = (11.0, 11.8)                  # アベルンが人形の横へ
PUT1 = (12.0, 12.8)                    # アベルンが頭をのせる
FALL1 = 15.8                           # ころっ
K_WALK = (16.4, 17.2)                  # カインコが人形の横へ
PUT2 = (18.2, 18.8); FALL2 = 19.4      # のせる → すぐころっ
VINE_T = (20.6, 21.4, 22.4)            # つるがのびて頭をもちあげる → 首にのせる → ぐるぐる巻き
JUMP16 = (22.8, 24.4)                  # おおー
BGM_TAIL = 3.0
BGM_START = (VO['08'] + VLEN['08'] * SPEED + 0.6) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
def cam_at(t): return ZR14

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

def kid_x(t, who):
    if who == 'K': return key([(K_WALK[0], 0.30), (K_WALK[1], 0.40), (VINE_T[0], 0.40), (VINE_T[0] + 0.6, 0.30)], t)
    return key([(B_WALK[0], 0.72), (B_WALK[1], 0.62), (16.0, 0.62), (16.8, 0.72)], t)
def hand(who, t):
    """兄弟の手のあたり（頭を持つところ）"""
    return (kid_x(t, who) + (0.07 if who == 'K' else -0.07), 0.885)

def head_at(t):
    """泥人形の頭：dict(mode, x, y, rot)"""
    gx, gy, gr = GROUND_H
    nx, ny, _ = doll_neck(); nx, ny = nx / FW, ny / FH
    def mv(t0, t1, p0, p1, h=0.0, r0=0.0, r1=0.0):
        u = lin(t, t0, t1); uu = u * u * (3 - 2 * u)
        return dict(mode='off', x=p0[0] + (p1[0] - p0[0]) * uu, y=p0[1] + (p1[1] - p0[1]) * uu - h * 4 * u * (1 - u), rot=r0 + (r1 - r0) * uu)
    if t < PICK1[0]: return dict(mode='off', x=gx, y=gy, rot=gr)
    if t < PICK1[1]: return mv(PICK1[0], PICK1[1], (gx, gy), hand('K', t), 0.04, gr, 0)
    for a, b in TOSS:
        if t < a: return dict(mode='off', x=hand('K', t)[0], y=hand('K', t)[1], rot=0)
        if t < b:
            u = lin(t, a, b); hx, hy = hand('K', t)
            return dict(mode='off', x=hx, y=hy - 0.20 * 4 * u * (1 - u), rot=360 * u)
    if t < DROP1[0]: return dict(mode='off', x=hand('K', t)[0], y=hand('K', t)[1], rot=0)
    bx = 0.66
    if t < DROP1[1]: return mv(DROP1[0], DROP1[1], hand('K', t), (bx, gy), 0.06, 0, -100)
    if t < PUT1[0]: return dict(mode='off', x=bx, y=gy, rot=-100)
    if t < PUT1[1]: return mv(PUT1[0], PUT1[1], (bx, gy), (nx, ny), 0.05, -100, 0)
    if t < FALL1: return dict(mode='on', rot=3 * math.sin(t * 2) * lin(t, FALL1 - 1.2, FALL1))
    if t < FALL1 + 0.5: return mv(FALL1, FALL1 + 0.5, (nx, ny), (gx, gy), 0.02, 0, gr)
    if t < PUT2[0]: return dict(mode='off', x=gx, y=gy, rot=gr)
    if t < PUT2[1]: return mv(PUT2[0], PUT2[1], (gx, gy), (nx, ny), 0.05, gr, 14)
    if t < FALL2: return dict(mode='on', rot=14)
    if t < FALL2 + 0.4: return mv(FALL2, FALL2 + 0.4, (nx, ny), (gx, gy), 0.01, 14, gr)
    if t < VINE_T[0]: return dict(mode='off', x=gx, y=gy, rot=gr)
    if t < VINE_T[1]: return mv(VINE_T[0], VINE_T[1], (gx, gy), (nx, ny), 0.07, gr, 0)
    return dict(mode='on', rot=0.0)

def adamo_state(t):
    talk = env(AENV, t)
    kw = A('futsu', rot=2.0 * math.sin(t * 1.3))
    if VO['02'] - 0.3 <= t < VO['02'] + 3.6: kw.update(expr='konwaku', rot=kw['rot'] - 6)
    if TOSS[0][0] <= t < DROP1[1]: kw['expr'] = 'odoroki'
    if FALL1 <= t < 17.0 or FALL2 <= t < 20.4: kw['expr'] = 'konwaku'
    if VINE_T[1] <= t < 26.0: kw['expr'] = 'odoroki'
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    return kw

def eve_state(t):
    kw = E('futsu', tilt=5 * math.sin(t * 1.25 + 0.6), **SIT_E)
    if TOSS[0][0] <= t < DROP1[1]: kw['expr'] = 'odoroki'
    if FALL1 <= t < VINE_T[0]: kw['expr'] = 'akire'
    up = win(t, VINE_T[0] - 0.3, VINE_T[2] + 0.4, 0.3)
    if up > 0: kw['armR'] = tuple(-v * up for v in (60, 20, 0)) if False else (-60 * up, -20 * up, 0); kw['expr'] = 'warai'
    return kw

def kid_state(t, who):
    talk = env(KENV if who == 'K' else BENV, t); i = 0 if who == 'K' else 1
    kw = dict(x=kid_x(t, who), feet=0.965, rot=1.5 * math.sin(t * 2.1 + i), sy=1 + 0.01 * math.sin(t * 3 + i) + 0.04 * talk)
    j = win(t, JUMP16[0], JUMP16[1], 0.15)
    kw['feet'] -= 0.03 * abs(math.sin((t - JUMP16[0]) * 7 + i)) * j
    if who == 'K':
        if t < 3.4: kw['rot'] -= 10 * win(t, 0.6, 3.4, 0.3)                       # のぞきこむ
        if PICK1[0] <= t < PICK1[1]: kw['rot'] -= 12 * win(t, PICK1[0], PICK1[1], 0.2)
        for a, b in TOSS:
            kw['sy'] *= 1 + 0.06 * win(t, a - 0.1, a + 0.15, 0.08)                # なげるとき、のびる
        kw['feet'] -= 0.02 * abs(math.sin((t - VO['05']) * 8)) * win(t, VO['05'], VO['05'] + 0.8, 0.1)
    else:
        if VO['03'] <= t < VO['03'] + 1.4: kw['rot'] += 8
        kw['rot'] -= 12 * win(t, PUT1[0] - 0.2, PUT1[1] + 0.2, 0.2)
        kw['rot'] -= 6 * win(t, VO['08'], 99, 0.4)
    return kw

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=dict(doll=None), NI=0.0, MO=0.0); z = cam_at(t)
    KIDS.clear(); KIDS.update(K=kid_state(t, 'K'), B=kid_state(t, 'B')); BURST[0] = None
    wrap = lin(t, VINE_T[1], VINE_T[2]) if t >= VINE_T[1] else 0.0
    set16(head_at(t), wrap, t < VINE_T[2] + 0.6)
    if VINE_T[0] <= t < VINE_T[1]:                               # つるが頭をもちあげているあいだも、つるを見せる
        WRAP16[0] = 0.001
    im = compose16(zoom=z, t=t, eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=0.0, mood='heijou').convert('RGBA')
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *z); ma, me = T(ma), T(me)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        if who in ('K', 'B'):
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
    for k in range(4):                                                                        # 小鳥
        t0 = 0.4 + k * 0.7
        put(sweep(3200, 4200, 0.07, 0.025, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.02, decay=0.04), t0 + 0.11)
    for a, b in TOSS:                                                                         # ぽーん（上がって、手にもどる）
        put(sweep(400, 900, 0.12, 0.08, decay=0.07), a); put(fade(noise(0.05, 0.08, lp=0.3, seed=int(a * 10)), 0.003, 0.04), b - 0.02)
    for t0 in (DROP1[1], FALL1 + 0.45, FALL2 + 0.35):                                        # ころっ
        put(sweep(300, 160, 0.12, 0.14, decay=0.06), t0); put(fade(noise(0.08, 0.12, lp=0.2, seed=int(t0 * 10)), 0.005, 0.06), t0)
    for t0 in (PUT1[1], PUT2[1], VINE_T[1]):                                                  # のせる（ぺたっ）
        put(fade(noise(0.06, 0.08, lp=0.12, seed=int(t0 * 7)), 0.003, 0.05), t0)
    put(fade(sweep(500, 1200, VINE_T[1] - VINE_T[0], 0.04), 0.05, 0.1), VINE_T[0])            # しゅるる（つるがのびる）
    for k in range(6): put(fade(noise(0.10, 0.05, lp=0.2, seed=90 + k), 0.02, 0.05), VINE_T[1] + k * 0.17)   # ぐるぐる
    for k in range(3): put(sweep(600, 900, 0.07, 0.05, decay=0.04), JUMP16[0] + 0.05 + k * 0.45)          # ぴょん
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
                        os.path.join(OUTDIR, 'ep16_おもちゃ.mp4')], check=True)
        print('done')
