"""35話目「いえ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep27_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep35_render.py（静止画シート v4、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  岩かげ、大きくなったセッツ → 雨もり「……つめたい」→ 枝の家「いえ、つくる！」→ ばさっ → セッツが石をつむ
  → イブルが花、岩かげの家「……いえ！」、アダモがかけこむ → 夜、家の中「……あったかいね」→ やさしい音でしめる（ドンなし）
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep35_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 6.4, '02': 11.4, '03': 24.2, '04': 31.0}
WHO = {'01': 'A', '02': 'A', '03': 'A', '04': 'E'}
TXT = {'01': '……つめたい', '02': 'いえ、つくる！', '03': '……いえ！', '04': '……あったかいね'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
RAIN_IN = (4.4, 5.4)                                   # 雨がふりだす
DROP = (5.4, 6.1)                                      # しずくがアダモの頭へ
OUT_T = 9.6                                            # 引いた画（岩かげの外）
STICKS_T = (10.5, 10.75, 11.0)                         # 枝を立てる（とん、とん、とん）
WOBBLE = (13.6, 14.4); FALL = (14.4, 15.0)             # ぐらぐら → ばさっ
WALK = (16.0, 17.2)                                    # セッツが石をもってくる
STACK = (17.6, 18.4, 19.2, 20.0, 20.8, 21.6)           # 石をつむ（下から）
MOVE = (22.0, 23.0)                                    # セッツがよける
FLOWER_T = 22.8                                        # イブルが花をかざる
RUN = (26.4, 27.6)                                     # アダモがかけこむ
DIP = (27.6, 29.2); IN_T = 28.4                        # 暗くなって、夜の家の中
CHIME_T = 34.0                                         # やさしい音でしめる
BGM_TAIL = 3.0
BGM_START = (VO['04'] + VLEN['04'] * SPEED + 2.6) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)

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
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)

def build_at(t):
    n = sum(t >= s for s in STACK); return 0.0 if n == 0 else 0.15 + 0.85 * (n - 1) / (len(STACK) - 1)

def scene_at(t):
    talkA, talkE = env(AENV, t), env(EENV, t)
    bobA = -0.008 * talkA * abs(math.sin(t * 18)); bobE = -0.006 * talkE * abs(math.sin(t * 17))
    sw = lambda k=1.0: 1.2 * k * math.sin(t * 2.1)
    if t < OUT_T:                                                           # 岩かげ（寄り）
        rain = sm(lin(t, *RAIN_IN))
        drop = None
        if DROP[0] <= t < DROP[1] + 0.25: drop = (0.27, 0.44 + 0.22 * sm(lin(t, *DROP)), 0.02 * (1 - lin(t, DROP[1], DROP[1] + 0.25)))
        ex = 'futsu' if t < DROP[1] else 'konwaku'
        ad = A(ex, rot=1.5 * math.sin(t * 1.1) - 6 * (t < 3.0) * (t > 0.8)); ad['dy'] = ad.get('dy', 0.0) + bobA - (0.01 * math.exp(-(t - DROP[1]) * 6) if t >= DROP[1] else 0)
        z = dict(Z35, rot=sw(), sy=1 + 0.01 * math.sin(t * 3), pose=dict(head=-6 + 3 * math.sin(t * 1.3)))
        return dict(kids=dict(Z=z), rain=rain, drop=drop, zoom=ZR14, eve_kw=dict(E('futsu', tilt=3 * math.sin(t * 1.25), **SIT), dy=bobE), adamo_kw=ad,
                    atext=None, **G35)
    g = dict(scene='out', zoom=ZW, **G35)
    if t < WALK[0]:                                                         # 枝の家 → ばさっ
        fall = 0.04 * math.sin((t - WOBBLE[0]) * 25) * (WOBBLE[0] <= t < WOBBLE[1]) + sm(lin(t, *FALL))
        ex = 'oowarai' if t < FALL[0] + 0.3 else 'odoroki'
        ad = A(ex, dx=-0.06, rot=1.5 * math.sin(t * 1.1)); ad['dy'] = ad.get('dy', 0.0) + bobA - 0.012 * abs(math.sin(t * 6)) * (VO['02'] <= t < VO['02'] + 2.4)
        g.update(kids=dict(Z=dict(ZW35, rot=sw())), sticks=(0.80, 0.95, fall) if t >= STICKS_T[-1] else None,
                 eve_kw=dict(E('odoroki' if t >= FALL[0] + 0.3 else 'futsu'), dy=bobE), adamo_kw=ad)
        return g
    flowers = t >= FLOWER_T
    if t < MOVE[0]:                                                         # セッツが石をつむ
        u = sm(lin(t, *WALK)); zx = 0.22 + (0.66 - 0.22) * u
        step = abs(math.sin(t * 7)) * (WALK[0] <= t < WALK[1])
        lift = max([math.exp(-(t - s) * 5) for s in STACK if t >= s] or [0])        # つむたびに、ぐっ
        z = dict(ZW35, x=zx, rot=2 * math.sin(t * 7) * (WALK[0] <= t < WALK[1]) + sw(0.5), sy=1 - 0.03 * lift, pose=dict(armL=150, armR=150))
        sy = 0.70 - 0.01 * step + 0.02 * lift
        g.update(kids=dict(Z=z), stone=(zx, sy, 0.14), house=dict(build=build_at(t), flowers=False),
                 eve_kw=dict(E('odoroki'), dy=bobE), adamo_kw=dict(A('odoroki', dx=-0.06, rot=1.5 * math.sin(t * 1.1))))
        return g
    if t < IN_T:                                                            # できた「……いえ！」→ かけこむ
        u = sm(lin(t, *MOVE)); zx = 0.66 + (0.14 - 0.66) * u
        r = sm(lin(t, *RUN)); hop = 0.014 * abs(math.sin(t * 7)) * (VO['03'] <= t < RUN[0]) + 0.02 * abs(math.sin(t * 12)) * (RUN[0] <= t < RUN[1])
        ad = A('oowarai' if t >= FLOWER_T + 0.3 else 'odoroki', dx=0.24 - 0.20 * r, rot=1.5 * math.sin(t * 1.1) + 6 * r * math.sin(t * 12))
        ad['dy'] = ad.get('dy', 0.0) + bobA - hop
        g.update(kids=dict(Z=dict(ZW35, x=zx, rot=2 * math.sin(t * 7) * (MOVE[0] <= t < MOVE[1]) + sw(0.5))), house=dict(build=1.0, flowers=flowers),
                 eve_kw=dict(E('uttori' if flowers else 'futsu'), dy=bobE), adamo_kw=ad)
        return g
    br = math.sin(t * 1.4)                                                  # 夜、家の中
    return dict(scene='inside', zoom=ZR14, kids=dict(Z=dict(Z35, x=0.76, rot=0.8 * br, sy=1 + 0.008 * br, pose=dict(face='warai', head=-6 + 2 * br))),
                eve_kw=dict(E('uttori', tilt=3 * math.sin(t * 1.0), **SIT), dy=bobE), adamo_kw=dict(A('futsu', **SIT), dy=bobA), **G35)

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    g = scene_at(t); g.pop('atext', None)
    for t0, t1, who, txt in BTEXTS:
        if t0 <= t < t1: g['atext' if who == 'A' else 'etext'] = txt
    im = compose35(t=t, **{k: v for k, v in g.items() if k != 't'}).convert('RGB')
    dip = win(t, DIP[0], DIP[1], 0.7)
    if dip > 0: im = Image.blend(im, Image.new('RGB', im.size, 'black'), dip)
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
    mix += noise(END, 0.025, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.8))                 # 風
    rain = noise(END, 0.05, lp=0.3, seed=21) * np.interp(tt, [RAIN_IN[0], RAIN_IN[1], OUT_T - 0.1, OUT_T, IN_T, IN_T + 0.8], [0, 1, 1, 0, 0, 0.45])   # 雨（家の中はこもって小さく）
    mix += rain
    put(fade(tone(1800, 0.25, 0.05, attack=0.002, decay=0.08) + tone(2700, 0.25, 0.02, attack=0.002, decay=0.05), 0.002, 0.1), DROP[1])   # ぴちょん
    for s in STICKS_T: put(fade(tone(220, 0.12, 0.08, attack=0.002, decay=0.04) + noise(0.12, 0.03, lp=0.2, seed=int(s * 10)), 0.002, 0.06), s)   # とん（枝）
    for k in range(6): put(fade(tone(330 + 20 * (k % 2), 0.05, 0.02, attack=0.002, decay=0.02), 0.002, 0.02), WOBBLE[0] + k * 0.13)   # ぐらぐら
    put(fade(noise(0.6, 0.12, lp=0.15, seed=31), 0.005, 0.4), FALL[0] + 0.3)                    # ばさっ
    for k in range(int((WALK[1] - WALK[0]) / 0.45)): put(fade(tone(150, 0.08, 0.05, attack=0.003, decay=0.03), 0.002, 0.04), WALK[0] + k * 0.45)   # どすどす（大きくなったセッツ）
    for s in STACK: put(fade(tone(120, 0.2, 0.09, attack=0.003, decay=0.06) + noise(0.2, 0.04, lp=0.1, seed=int(s * 10)), 0.002, 0.1), s)   # ごとっ（石）
    put(fade(tone(1046, 0.6, 0.03, attack=0.005, decay=0.25) + tone(1318, 0.6, 0.02, attack=0.005, decay=0.2), 0.005, 0.3), FLOWER_T)   # ぽっ（花）
    for k in range(int((RUN[1] - RUN[0]) / 0.18)): put(fade(tone(420, 0.04, 0.025, attack=0.002, decay=0.015), 0.002, 0.02), RUN[0] + k * 0.18)   # たたた
    for k, f in enumerate((392, 494, 587)): put(fade(tone(f, 2.0, 0.018, attack=0.2, decay=1.0), 0.2, 0.8), IN_T + 0.5 + k * 0.4)   # 夜、あたたかい
    for k, f in enumerate((523, 659, 784, 1046)): put(fade(tone(f, 2.4, 0.022, attack=0.01, decay=1.1), 0.01, 1.0), CHIME_T + k * 0.25)   # ぽろろん（しめ、ドンなし）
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
                        os.path.join(OUTDIR, 'ep35_いえ.mp4')], check=True)
        print('done')
