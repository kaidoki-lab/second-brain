"""36話目「ひだまり」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep27_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep36_render.py（静止画シート v2、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  朝、日だまりでセッツ「……ぽかぽか」→ 日だまりが動く、ごろん（アダモとイブルが見守る）→ はみでる
  → かべをのぼる、セッツ「……まって」→ 窓の外へきえる、しょんぼり → 夕方、アダモ「……あしたも、くるよ」→ やさしい音でしめる
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep36_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 1.6, '02': 20.4, '03': 32.0}
WHO = {'01': 'Z', '02': 'Z', '03': 'A'}
TXT = {'01': '……ぽかぽか', '02': '……まって', '03': '……あしたも、くるよ'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
B2, B3, B4, B5 = 5.0, 11.0, 17.0, 24.0                 # 2〜5 の始まり（2 から見守るふたり）
ROLL1 = (8.2, 8.8); ROLL2 = (13.0, 13.6)               # ごろん
LAUGH = 9.0                                            # イブルがくすっ
CLIMB = (17.6, 21.6)                                   # 日だまりがかべをのぼる
OUT = (24.6, 26.8)                                     # 窓の外へ
SAD = 26.8; COME = (27.4, 28.8)                        # しょんぼり、アダモがくる
DIP = (29.2, 30.8); DUSK_T = 30.0                      # 暗くなって、夕方
CHIME_T = 35.2
BGM_TAIL = 3.0
BGM_START = (VO['03'] + VLEN['03'] * SPEED + 2.4) / SPEED + 0.12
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
AENV, ZENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AZ')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)
def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))

def watchers(t, eve='warai'):
    """見守るアダモとイブル（画面の左にすわる）"""
    ad = A('futsu', dx=-0.12, rot=1.2 * math.sin(t * 1.1), **SIT); ad['dy'] = ad.get('dy', 0.0) - 0.008 * env(AENV, t) * abs(math.sin(t * 18))
    return dict(adamo_kw=ad, eve_kw=E(eve, dx=-0.18, tilt=3 * math.sin(t * 1.2), **SIT))

def lying_z(t, x, rot, face):
    """ねころぶセッツ。ごろん（rot の向きがかわる）は、ちょっとはねて入れかわる"""
    br = 0.003 * math.sin(t * 2.0)
    return ZL(face, x, 0.885 + br, rot)

def scene_at(t):
    tz = env(ZENV, t); g = dict(G36)
    if t < B2:                                                              # 1 ぽかぽか（ひとり）
        g.update(sun=(0.60, 0.91, 0.66, 0.10), kids={}, eve_kw=NOE, adamo_kw=NOA, lying=[lying_z(t, 0.60, 88, 'warai')])
        return g
    if t < B3:                                                              # 2 日だまりが動く → ごろん
        u = sm(lin(t, B2 + 0.5, ROLL1[0])); sx = 0.60 + 0.10 * u
        r = lin(t, *ROLL1); rot = 88 if r < 0.5 else -88; hop = 0.03 * math.sin(math.pi * r) if 0 < r < 1 else 0
        zx = 0.60 + 0.10 * sm(r)
        l = lying_z(t, zx, rot, 'odoroki' if r > 0 else 'warai'); l = (l[0], l[1], l[2], l[3] - hop, l[4] * (1 - 0.15 * math.sin(math.pi * r)) if 0 < r < 1 else l[4], l[5], l[6])
        g.update(sun=(sx, 0.91, 0.66 - 0.06 * u, 0.10), kids={}, lying=[l], **watchers(t, 'warai' if t >= LAUGH else 'futsu'))
        return g
    if t < B4:                                                              # 3 せまくなる → はみでる
        u = sm(lin(t, B3, B3 + 3.5)); r = lin(t, *ROLL2); rot = -88 if r < 0.5 else 88; hop = 0.03 * math.sin(math.pi * r) if 0 < r < 1 else 0
        l = lying_z(t, 0.70, rot, 'warai'); l = (l[0], l[1], l[2], l[3] - hop, l[4], l[5], l[6])
        g.update(sun=(0.70 + 0.04 * u, 0.91 - 0.0 * u, 0.60 - 0.30 * u, 0.10 - 0.03 * u), kids={}, lying=[l], **watchers(t))
        return g
    if t < B5:                                                              # 4 かべをのぼる「……まって」
        u = sm(lin(t, *CLIMB)); sun = lerp((0.76, 0.91, 0.30, 0.07, 1.0), (0.86, 0.62, 0.22, 0.24, 1.4), u)
        hop = 0.012 * abs(math.sin((t - CLIMB[0]) * 6)) * (CLIMB[0] <= t < CLIMB[1] + 1.5)
        z = dict(ZIN, x=0.72, feet=ZIN['feet'] - hop, rot=1.5 * math.sin(t * 2.1), sy=1 + 0.03 * tz,
                 pose=dict(face='odoroki' if t < CLIMB[1] else 'futsu', head=-14 * u, armL=round(150 * u), armR=round(150 * u)))
        g.update(sun=sun, kids=dict(Z=z), **watchers(t, 'futsu'))
        return g
    if t < DUSK_T:                                                          # 5 窓の外へきえる → しょんぼり → アダモがくる
        u = sm(lin(t, *OUT)); sun = lerp((0.86, 0.62, 0.22, 0.24, 1.4), (0.83, 0.46, 0.05, 0.05, 0.6), u)
        if t > OUT[1]: sun = sun[:4] + (0.6 * (1 - sm(lin(t, OUT[1], OUT[1] + 0.8))),)
        sad = t >= SAD; c = sm(lin(t, *COME))
        z = dict(ZIN, x=0.74, rot=1.0 * math.sin(t * 1.5), pose=dict(face='kanashii' if sad else 'odoroki', head=10 * sm(lin(t, SAD, SAD + 0.5)) - 14 * (1 - u)))
        w = watchers(t, 'futsu')
        if t >= COME[0]: w['adamo_kw'] = A('futsu', dx=-0.12 + 0.42 * c, rot=4 * math.sin(t * 9) * (c < 1), dy=-0.008 * abs(math.sin(t * 9)) * (0 < c < 1))
        g.update(sun=sun, kids=dict(Z=z), **w)
        return g
    br = math.sin(t * 1.4)                                                  # 6 夕方、よりかかってねむる
    ad = A('futsu', dx=0.10, rot=0.8 * br, **SIT); ad['dy'] = ad.get('dy', 0.0) - 0.008 * env(AENV, t) * abs(math.sin(t * 18))
    g.update(sun=(0.83, 0.46, 0.05, 0.05, 0.5, 1.0), dusk=1.0, kids=dict(Z=dict(ZIN, x=0.62, rot=10 + 0.6 * br, sy=1 + 0.008 * br, pose=dict(face='warai', head=12))),
             adamo_kw=ad, eve_kw=E('uttori', dx=0.22, tilt=-10 + 1.5 * br, **SIT))
    return g

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    g = scene_at(t)
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        if who == 'A': g['atext'] = txt
        elif g.get('lying'): l = g['lying'][0]; g['ltext'] = (txt, l[2] - 0.20, 0.85)
        else: g['stext'] = txt
    im = compose36(**g).convert('RGB')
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
    mix += noise(END, 0.02, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.8))                 # しずかな風
    for k in range(int(DUSK_T / 2.3)):                                                          # 外の小鳥（昼）
        t0 = 0.8 + k * 2.3 + 0.4 * math.sin(k * 1.7)
        for j in range(2): put(fade(sweep(2600, 3400, 0.07, 0.012), 0.005, 0.03), t0 + j * 0.11)
    put(fade(tone(392, 3.0, 0.015, attack=0.5, decay=2.0) + tone(587, 3.0, 0.01, attack=0.5, decay=2.0), 0.5, 1.0), 0.6)   # ぽかぽか
    for r in (ROLL1, ROLL2):                                                                     # ごろん
        put(fade(tone(140, 0.25, 0.08, attack=0.003, decay=0.08) + noise(0.25, 0.03, lp=0.1, seed=int(r[0] * 10)), 0.002, 0.12), r[0] + 0.45)
        put(fade(sweep(300, 500, 0.3, 0.015), 0.05, 0.15), r[0])
    put(fade(tone(880, 0.25, 0.015, attack=0.005, decay=0.1) + tone(1175, 0.25, 0.01, attack=0.005, decay=0.08), 0.005, 0.1), LAUGH)   # くすっ
    for k in range(int((CLIMB[1] + 1.5 - CLIMB[0]) / 0.52)): put(fade(tone(300, 0.05, 0.02, attack=0.002, decay=0.02), 0.002, 0.02), CLIMB[0] + k * 0.52)   # ぴょん
    put(fade(sweep(900, 400, 1.6, 0.015), 0.2, 0.8), OUT[1] - 0.6)                              # きえる
    put(fade(sweep(500, 380, 0.6, 0.015), 0.1, 0.3), SAD)                                       # しょんぼり
    for k in range(int((COME[1] - COME[0]) / 0.35)): put(fade(tone(170, 0.06, 0.03, attack=0.003, decay=0.025), 0.002, 0.03), COME[0] + k * 0.35)   # アダモの足音
    for k, f in enumerate((330, 415, 494)): put(fade(tone(f, 2.4, 0.016, attack=0.3, decay=1.2), 0.3, 0.9), DUSK_T + 0.4 + k * 0.4)   # 夕方
    for k, f in enumerate((523, 659, 784, 1046)): put(fade(tone(f, 2.4, 0.022, attack=0.01, decay=1.1), 0.01, 1.0), CHIME_T + k * 0.25)   # ぽろろん（しめ）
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
                        os.path.join(OUTDIR, 'ep36_ひだまり.mp4')], check=True)
        print('done')
