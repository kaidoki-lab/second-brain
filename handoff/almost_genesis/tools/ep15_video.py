"""15話目「うまれる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep15_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep15_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  朝の岩かげ。むずむず → つぼみがふくらんで、ぽんっ、ぽんっ → ころん → 固まる → おなか、すいた！ → ……おはよう
  → ……うごいてる → ……はえた → 空から光、神、つくってないのである → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep15_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 1.2, '02': 10.0, '03': 13.0, '04': 15.8, '05': 18.2, '06': 21.4}
WHO = {'01': 'E', '02': 'K', '03': 'B', '04': 'A', '05': 'E', '06': 'G'}
TXT = {'01': '……むずむずする', '02': 'おなか、すいた！', '03': '……おはよう', '04': '……うごいてる', '05': '……はえた'}
WHISPERS = ()
GT = [('……神、', 0.09), ('つくってないのである', 0.15)]
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
SWELL = (3.0, 4.4)                      # つぼみがふくらむ
POP = (4.6, 5.0)                        # ぽんっ（カインコ）、ぽんっ（アベルン）
LAND = (6.3, 6.7)                       # ころん（カインコ）、ころん（アベルン）
JUMP = (9.7, 10.6)                      # カインコが跳ねる
BOW = (12.8, 14.6)                      # アベルンのおじぎ
HEAD_T = (17.8, 20.0)                   # イヴルが頭をさわる
LIGHT_T = 20.6                          # 空から光（ゴッドン）
BGM_TAIL = 3.0
BGM_START = (VO['06'] + VLEN['06'] * SPEED + 0.4) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXT_T = (VO['06'], 99)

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

def adamo_state(t):
    talk = env(AENV, t)
    if t < POP[0]:                                                       # 朝：ぐったり（14話目の続き）
        kw = A('konwaku', rot=-12 + 2 * math.sin(t * 0.9), dy=0.01)
    else:
        kw = A('odoroki', rot=2.0 * math.sin(t * 1.3) * (0.2 if t < 9.5 else 1.0))
        if VO['04'] - 0.3 <= t < VO['05']: kw.update(expr='futsu', rot=kw['rot'] + 8 * win(t, VO['04'] - 0.3, VO['05'], 0.3))
        if VO['05'] <= t < LIGHT_T: kw['expr'] = 'futsu'
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    return kw

def eve_state(t):
    talk = env(EENV, t)
    if t < POP[0]:
        sw = key([(SWELL[0], 1.0), (SWELL[1], 1.0)], t)
        wig = 0.06 * math.sin(t * 13) * (1 if t > 0.8 else 0)
        g = key([(0, 1.0), (SWELL[0], 1.0), (SWELL[1], 1.9)], t)
        kw = E('konwaku', blush=0.4, tilt=-8 + 3 * math.sin(t * 2), buds=(1.6 * g / 1.0 * 0.85 + wig, 1.4 * g / 1.0 * 0.85 - wig), **SIT_E)
        if t > SWELL[0]: kw['expr'] = 'odoroki'
    else:
        kw = E('odoroki', tilt=4 * math.sin(t * 1.25 + 0.6), buds=(0.0, 0.0), **SIT_E)
        if VO['05'] - 0.4 <= t < LIGHT_T: kw['expr'] = 'uttori'
        up = win(t, HEAD_T[0], HEAD_T[1], 0.35)
        if up > 0:
            base = kw.get('armR', (0, 0, 0)); kw['armR'] = tuple(a * (1 - up) + b * up for a, b in zip(base, PICK_ARM)); kw['front'] = up > 0.5
    kw['dy'] = kw.get('dy', 0.0) - 0.006 * talk * abs(math.sin(t * 17))
    return kw

def arc(t, t0, t1, p0, p1, h):
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - h * 4 * u * (1 - u), u
def kid_state(t, who):
    i = 0 if who == 'K' else 1
    t0 = POP[i]; tl = LAND[i]
    if t < t0: return None
    g = K_GROUND if who == 'K' else B_GROUND
    talk = env(KENV if who == 'K' else BENV, t)
    if t < tl:                                                           # つぼみから飛び出して、ころん
        x, f, u = arc(t, t0, tl, (BUD_HEAD[0] + (-0.04 if who == 'K' else 0.04), BUD_HEAD[1] + 0.02), (g['x'], g['feet']), 0.12)
        return dict(x=x, feet=f, rot=(1 if who == 'K' else -1) * 360 * u * 1.0, k=0.6 + 0.4 * u)
    s = t - tl
    sq = 1 - 0.18 * math.exp(-s / 0.12) * math.cos(s * 30)               # 着地でぷにっ
    rot = (18 if who == 'K' else -14) * key([(tl, 1.0), (tl + 0.3, 1.0), (tl + 0.8, 0.0)], t)
    kw = dict(x=g['x'], feet=g['feet'], rot=rot + 1.5 * math.sin(t * 2.1 + i), sy=sq * (1 + 0.01 * math.sin(t * 3 + i)))
    if who == 'K':
        j = win(t, JUMP[0], JUMP[1], 0.15)
        kw['feet'] -= 0.035 * abs(math.sin((t - JUMP[0]) * 7)) * j
        kw['sy'] *= 1 + 0.04 * talk
    else:
        kw['rot'] -= 22 * win(t, BOW[0], BOW[1], 0.4)
        kw['sy'] *= 1 + 0.03 * talk
    return kw

def light(im, t):
    """空から光（ゴッドン）"""
    g = key([(LIGHT_T, 0.0), (LIGHT_T + 0.6, 1.0)], t) if t >= LIGHT_T else 0.0
    if g <= 0: return im
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for k in range(6):
        w = FW * (0.35 + 0.12 * k)
        d.polygon([(FW * 0.5 - w * 0.25, 0), (FW * 0.5 + w * 0.25, 0), (FW * 0.5 + w * 0.6, FH), (FW * 0.5 - w * 0.6, FH)], fill=(255, 250, 225, int(45 * g)))
    L = L.filter(ImageFilter.GaussianBlur(FW * 0.03))
    im.alpha_composite(L); return im

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0); z = cam_at(t)
    KIDS.clear()
    for who in ('K', 'B'):
        s = kid_state(t, who)
        if s: KIDS[who] = s
    bu = (t - POP[0]) / 1.0
    BURST[0] = (BUD_HEAD[0], BUD_HEAD[1], bu) if 0 <= bu < 1 else None
    gt = GT if GTEXT_T[0] <= t else None
    im = compose15(zoom=z, t=t, eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=0.0, mood='konwaku', gtext=gt)
    im = light(im.convert('RGBA'), t)
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *z); ma, me = T(ma), T(me)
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                 # 朝の風
    for k in range(6):                                                                        # 小鳥
        t0 = 0.3 + k * 0.6 + 0.1 * (k % 2)
        put(sweep(3200, 4200, 0.07, 0.03, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.025, decay=0.04), t0 + 0.11)
    for k in range(int((SWELL[1] - 0.8) / 0.25)):                                             # むずむず（つぼみがうごく）
        put(sweep(500 + 40 * (k % 3), 620, 0.08, 0.03, decay=0.05), 0.8 + k * 0.25)
    put(fade(sweep(300, 700, SWELL[1] - SWELL[0], 0.04), 0.2, 0.1), SWELL[0])                 # ふくらむ
    for k, t0 in enumerate(POP):                                                              # ぽんっ、ぽんっ
        put(sweep(500 + 250 * k, 1400 + 250 * k, 0.14, 0.16, decay=0.07), t0); put(fade(noise(0.06, 0.1, lp=0.3, seed=30 + k), 0.003, 0.05), t0)
    for k, t0 in enumerate(LAND):                                                             # ころん
        put(sweep(260 - 30 * k, 160, 0.10, 0.14, decay=0.05), t0); put(sweep(220 - 30 * k, 150, 0.08, 0.08, decay=0.04), t0 + 0.16)
    for k in range(3): put(sweep(600, 900, 0.07, 0.05, decay=0.04), JUMP[0] + 0.05 + k * 0.45)   # ぴょん
    put(fade(sweep(200, 1200, 1.2, 0.05), 0.3, 0.5), LIGHT_T)                                 # 光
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
                        os.path.join(OUTDIR, 'ep15_うまれる.mp4')], check=True)
        print('done')
