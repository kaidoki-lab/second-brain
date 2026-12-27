"""34話目「めざめる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep26_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep34_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  夜、人形を抱いてねむる → ヘビが下りて「……ほら、おきなよ」、光る息 → 胸の歯車が光る（心臓のように）
  → 朝、人形が目をあける（花もひらく）→ カインコおどろく、人形はとなりでわらう → なき笑い「……おはよう」→ うなずく、ログは _ だけ → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep34_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 6.4, '02': 26.0}
WHO = {'01': 'S', '02': 'K'}
TXT = {'01': '……ほら、おきなよ', '02': '……おはよう'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
DOWN = (4.0, 5.8)                       # ヘビが人形の顔の前へ下りる（寄る）
BREATH_T = (8.6, 11.6)                  # 光る息
UP = (11.4, 12.4)                       # ヘビが暗がりへもどる
GLOW_T = 12.4                           # 寄りなおして、胸の歯車が光る
DIP = (16.0, 17.4); DAY = 16.7          # 暗くなって、朝
OPEN_T = 19.2                           # 目をあける、花がひらく
WIDE = 21.4                             # 引いて、カインコおどろく、人形はとなりに
SMILE_T = 22.4                          # 人形がわらう
NOD = (29.2, 31.0)                      # うなずく
LOG_T = 30.0
DON_T = 33.4
BGM_TAIL = 3.0
BGM_START = DON_T / SPEED + 0.12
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

def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def scene_at(t):
    """compose34 に渡すもの（dolls と pose と snake は別に）"""
    br = 0.5 + 0.5 * math.sin(t * 1.6)
    if t < GLOW_T:                                                          # 夜、抱いてねむる
        z = 1.0 + 0.6 * sm(lin(t, *DOWN)) - 0.6 * sm(lin(t, *UP))
        u = lin(t, *BREATH_T) if t >= BREATH_T[0] else 0.0
        b = (0.64, 0.645, 0.565, 0.70, min(1.0, u * 2.5) * (1 - sm(lin(t, BREATH_T[1] - 0.4, BREATH_T[1]))), t) if BREATH_T[0] <= t < BREATH_T[1] else None
        kd = dict(HUGK['K'], rot=-4 + 0.8 * math.sin(t * 1.1)); hm = dict(HUGM, rot=8 + 0.5 * math.sin(t * 1.1 + 0.5))
        return dict(kids=dict(K=kd), sheep=dict(SIT33, sy=SIT33['sy'] * (1 + 0.02 * br)), night=1.0, hug=hm, breath=b, zm=(0.56, 0.68, z) if z > 1.001 else None), HUG
    if t < DAY:                                                             # 胸の歯車が光る（寄り）
        g = sm(lin(t, GLOW_T, GLOW_T + 1.5)) * (0.6 + 0.4 * abs(math.sin((t - GLOW_T) * math.pi / 0.8)))
        return dict(kids=dict(K=dict(HUGK['K'], rot=-4 + 0.8 * math.sin(t * 1.1))), sheep=SIT33, night=1.0, hug=dict(HUGM, front=True), mface=dict(glow=round(g, 2)), zm=ZM), LOOSE
    pulse = 0.35 + 0.1 * abs(math.sin((t - GLOW_T) * math.pi / 0.8))
    if t < WIDE:                                                            # 朝（寄り）、目をあける
        face = 'hana' if t >= OPEN_T else 'closed'
        kf = 'kanashii' if t < DAY + 1.0 else 'futsu'
        return dict(kids=dict(K=HUGK['K']), sheep=SIT33, hug=dict(HUGM, front=True), mface=dict(face=face, glow=round(pulse, 2)), zm=ZM), dict(LOOSE, face=kf)
    jump = math.exp(-(t - WIDE) * 5) * math.sin((t - WIDE) * 30) * 3
    kf = 'odoroki' if t < VO['02'] - 1.0 else 'naki_warai'
    pose = dict(face=kf, armL=round(20 * win(t, WIDE, VO['02'] - 1.0, 0.3)), armR=round(30 * win(t, WIDE, VO['02'] - 1.0, 0.3)), elbowR=round(40 * win(t, WIDE, VO['02'] - 1.0, 0.3)))
    mf = 'hana' if t < SMILE_T else 'warai'
    head = 8 * sm(lin(t, SMILE_T - 0.5, SMILE_T))
    if t >= NOD[0]:
        head = 8 + 6 * abs(math.sin((t - NOD[0]) * math.pi * 2 / (NOD[1] - NOD[0]))) * (t < NOD[1]); mf = 'hana' if t < NOD[1] else 'warai'
    lg = sm(lin(t, LOG_T, LOG_T + 0.3))
    return dict(kids=dict(K=dict(K34['K'], rot=jump + 1.0 * math.sin(t * 1.3))), sheep=SIT33, mother=dict(STAND, rot=0.8 * math.sin(t * 1.5)), mface=dict(face=mf, head=round(head, 1), glow=round(pulse, 2)), log=lg), pose
def dolls_at(t):
    base = D_NIGHT if t < DAY else (D_WORK if t < WIDE + 4 else D_PASS)
    out = []
    for i, d in enumerate(base):
        sp = 0.35 + 0.12 * (i % 3); ph = t * sp + i * 1.9; amp = (0.10 if d['feet'] > 0.9 else 0.06) * (0.7 if t < DAY else 1.0)
        out.append(dict(d, x=d['x'] + amp * math.sin(ph), feet=d['feet'] - 0.004 * abs(math.sin(t * 8 + i)), rot=d.get('rot', 0) * 0.3 + 5 * math.sin(t * 8 + i)))
    return out
def snake_at(t):
    if t >= UP[1]: return None
    dn = sm(lin(t, *DOWN)) * (1 - sm(lin(t, *UP))); up = sm(lin(t, *UP))
    n = len(HANG33['pts'])
    pts = [(x + 0.006 * math.sin(t * 2.2 + k * 0.7) * (1 - k / n), y + 0.13 * dn - 0.62 * up) for k, (x, y) in enumerate(HANG33['pts'])]
    return dict(HANG33, pts=pts, expr='warudakumi' if t >= BREATH_T[1] - 0.2 else 'futsu', tongue=0.0)

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; ROOF31[0] = 1.0
    SNAKE30[0] = snake_at(t); DOLLS31[:] = dolls_at(t)
    g, pose = scene_at(t); POSE32[0] = pose
    if g.get('mface', {}).get('face') == 'closed': g['mface'] = {k: v for k, v in g['mface'].items() if k != 'face'}
    im = compose34(stext=tx.get('S'), ktext=tx.get('K'), t=t, **g).convert('RGB')
    dip = win(t, DIP[0], DIP[1], 0.6)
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
    for k in range(int((END - DAY) / 0.45)): put(fade(tone(260 + 40 * (k % 3), 0.06, 0.016, attack=0.002, decay=0.025), 0.002, 0.03), DAY + 0.3 + k * 0.45)   # 人形のとことこ（朝）
    put(fade(noise(1.2, 0.03, lp=0.08, seed=11), 0.3, 0.5), DOWN[0])                            # しゅるる
    put(fade(noise(BREATH_T[1] - BREATH_T[0], 0.035, lp=0.03, seed=12) + sweep(500, 900, BREATH_T[1] - BREATH_T[0], 0.008), 0.6, 0.8), BREATH_T[0])   # ふうっ（光る息）
    for k in range(int((DIP[0] - GLOW_T) / 0.8)):                                                # どくん、どくん（胸の歯車）
        put(fade(tone(70, 0.18, 0.07, attack=0.005, decay=0.07), 0.002, 0.08), GLOW_T + k * 0.8); put(fade(tone(65, 0.15, 0.05, attack=0.005, decay=0.06), 0.002, 0.07), GLOW_T + k * 0.8 + 0.22)
        put(fade(tone(1500, 0.04, 0.01, attack=0.002, decay=0.02), 0.002, 0.02), GLOW_T + k * 0.8 + 0.4)   # かち（歯車）
    for k, f in enumerate((523, 659, 784)): put(fade(tone(f, 1.2, 0.02, attack=0.05, decay=0.6), 0.05, 0.4), DAY + 0.4 + k * 0.3)   # 朝
    put(fade(tone(1046, 0.5, 0.03, attack=0.005, decay=0.2) + tone(1568, 0.5, 0.015, attack=0.005, decay=0.15), 0.005, 0.2), OPEN_T)   # ぽっ（目と花がひらく）
    put(fade(sweep(400, 900, 0.3, 0.04), 0.01, 0.1), WIDE)                                      # びくっ
    for k in range(int((DON_T - LOG_T) / 0.5)): put(tone(900, 0.04, 0.012, attack=0.002, decay=0.02), LOG_T + k * 0.5)   # カーソル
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
                        os.path.join(OUTDIR, 'ep34_めざめる.mp4')], check=True)
        print('done')
