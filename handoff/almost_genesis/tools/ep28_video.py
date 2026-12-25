"""28話目「おぼえた」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep27_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep28_render.py（静止画シート v1、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  朝の岩かげ。羊が横切る「……おぼえた」→ アダモが岩のでっぱりへぴょん、しりもち「……いまの、なし」→「……おぼえた」
  →「わすれて！ わすれて！」→「……わすれる、って、なに？」→ がっくり、イブルくすっ →「……おぼえた」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep28_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 4.2, '07': 6.2, '02': 11.8, '03': 15.0, '04': 17.2, '05': 20.6, '06': 28.2}
WHO = {'01': 'Z', '07': 'A', '02': 'A', '03': 'Z', '04': 'A', '05': 'Z', '06': 'Z'}
TXT = {'01': '……おぼえた', '07': 'じゃあ、これも、おぼえて！', '02': '……いまの、なし', '03': '……おぼえた', '04': 'わすれて！ わすれて！', '05': '……わすれる、って、なに？', '06': '……おぼえた'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
SHEEP_T = (0.4, 9.0)                                   # 羊がとことこ横切る
CRYS = [(3.6, 4.0, 5.4, 5.9), (14.4, 14.8, 16.0, 16.5), (27.6, 28.0, 30.6, 31.2)]   # 結晶が光る（3回）
JUMP = (9.6, 10.3); SIT_T = 10.5; BOAST = (6.0, 9.0)   # アダモ、むねをはって「じゃあ、これも」→                        # ぴょん → つるっ → どてっ（しりもち）
UP_T = (15.8, 16.5); WAVE = (16.5, 19.4)               # 立ちあがる、手をぶんぶん
KASHIGE = 20.2                                         # セッツ、首をかしげる
GAKKURI = 23.8; KUSU = 25.0                            # アダモがっくり、イブルくすっ
LOOK_E = 27.0                                          # セッツがイブルを見る
BGM_TAIL = 3.0
BGM_START = (VO['06'] + VLEN['06'] * SPEED + 1.4) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]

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
AENV, EENV, ZENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AEZ')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    talk = env(AENV, t)
    if t < BOAST[0]: kw = A('futsu', rot=1.5 * math.sin(t * 1.1))
    elif t < JUMP[0] - 0.5: kw = A('oowarai', sy=1 + 0.04 * win(t, BOAST[0], JUMP[0] - 0.5, 0.3), rot=6 * win(t, BOAST[0], JUMP[0] - 0.5, 0.3))   # むねをはる
    elif t < JUMP[0]: kw = A('oowarai', sy=1 - 0.08 * win(t, JUMP[0] - 0.5, JUMP[0], 0.2), rot=-4)                 # かまえる
    elif t < SIT_T:                                                                       # ぴょん → つるっ
        u = (t - JUMP[0]) / (SIT_T - JUMP[0]); kw = A('oowarai' if u < 0.6 else 'odoroki', dy=-0.12 * 4 * u * (1 - u) * 1.3, rot=-8 + 14 * u, legR=(40, 0, 0), legL=(-30, 0, 0))
    elif t < UP_T[0]:                                                                     # どてっ（しりもち）
        s = t - SIT_T; sq = 0.78 - 0.06 * math.exp(-s / 0.1) * math.cos(s * 25)
        kw = A('odoroki' if t < VO['02'] - 0.3 or t > VO['03'] else 'konwaku', sy=sq, legR=(70, 0, 0), legL=(-70, 0, 0))
    elif t < WAVE[0]:
        u = key([(UP_T[0], 0.0), (UP_T[1], 1.0)], t); kw = A('odoroki', sy=0.78 + 0.22 * u, legR=(70 * (1 - u), 0, 0), legL=(-70 * (1 - u), 0, 0), dx=0.04 * u)
    elif t < WAVE[1]:
        kw = A('odoroki', dx=0.04, arm_out=(-130 + 25 * math.sin((t - WAVE[0]) * 14), -20, 0), rot=3 * math.sin((t - WAVE[0]) * 14))
    elif t < GAKKURI: kw = A('odoroki', dx=0.04)
    else:
        u = key([(GAKKURI, 0.0), (GAKKURI + 0.5, 1.0)], t); kw = A('konwaku', dx=0.04 - 0.02 * u, sy=1 - 0.1 * u, rot=-6 * u)
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    return kw

def eve_state(t):
    if t < SIT_T: kw = E('futsu', tilt=3 * math.sin(t * 1.25), **SIT_E)
    elif t < SIT_T + 1.4: kw = E('odoroki', **SIT_E)
    elif t < KUSU: kw = E('futsu', tilt=3 * math.sin(t * 1.25), **SIT_E)
    elif t < LOOK_E + 0.6: kw = E('kusuguttai', tilt=-10 + 2 * math.sin(t * 9) * (t < KUSU + 1.2), **SIT_E)
    else: kw = E('warai', tilt=-10, **SIT_E)
    return kw

def sheep_state(t):
    if not (SHEEP_T[0] <= t < SHEEP_T[1]): return None
    u = (t - SHEEP_T[0]) / (SHEEP_T[1] - SHEEP_T[0])
    return dict(x=0.08 + 0.95 * u, feet=0.99 - 0.006 * abs(math.sin(t * 9)), flip=True, rot=2 * math.sin(t * 9))

def settsu_state(t):
    talk = env(ZENV, t); pose = dict(face='futsu'); rot = 0.0
    sh = sheep_state(t)
    if t < BOAST[0] and sh: pose['head'] = max(-12, min(12, (sh['x'] - Z28['x']) * -40))     # 羊を目で追う
    elif BOAST[0] <= t < UP_T[0]: pose['head'] = 8                                             # アダモを見る
    elif WAVE[0] <= t < KASHIGE: pose['head'] = 6
    elif KASHIGE <= t < GAKKURI + 0.5:                                                     # 首をかしげる
        u = key([(KASHIGE, 0.0), (KASHIGE + 0.4, 1.0)], t); pose['head'] = -16 * u; rot = -12 * u
    elif t >= LOOK_E:                                                                      # イブルを見る
        u = key([(LOOK_E, 0.0), (LOOK_E + 0.4, 1.0)], t); pose['head'] = -12 * u
        if t >= VO['06'] + 0.4: pose['face'] = 'warai'
    if JUMP[1] + 0.2 <= t < JUMP[1] + 0.6: pose['face'] = 'odoroki'
    return dict(Z28, rot=rot + 1.2 * math.sin(t * 2.1), sy=1 + 0.01 * math.sin(t * 3) + 0.03 * talk, pose=pose)

def dust(im, t):
    """どてっ：土けむり（アダモの足もと）"""
    s = t - SIT_T
    if not (0 <= s < 1.0): return im
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for i in range(9):
        a = math.pi * (0.1 + 0.8 * i / 8); r = FW * (0.04 + 0.12 * s)
        x = FW * 0.30 + r * math.cos(a) * 1.6 * (1 if i % 2 else -1); y = FH * 0.83 - r * math.sin(a) * 0.4
        R = FW * (0.04 + 0.04 * s); d.ellipse((x - R, y - R, x + R, y + R), fill=(240, 222, 192, int(210 * (1 - s))))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.006))); return im

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    crys = 0.0
    for c in CRYS:
        if c[0] <= t < c[3]: crys = key([(c[0], 0.0), (c[1], 1.0), (c[2], 1.0), (c[3], 0.0)], t) * (1 + 0.1 * math.sin(t * 9))
    im = compose28(sheep=sheep_state(t), kids={'Z': settsu_state(t)}, crystal=crys, t=t, zoom=ZR14, eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=0.0, mood='heijou').convert('RGBA')
    im = dust(im, t)
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *ZR14); ma, me = T(ma), T(me)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        if who == 'Z':
            if 'Z' not in KID_LAST: continue
            m, top = KID_LAST['Z']; balloon(lay, txt, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=bs(txt))
        else:
            m = {'A': ma, 'E': me}[who]
            if not m: continue
            balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
        arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    if t < 0.6: im = Image.blend(Image.new('RGB', im.size, 'black'), im.convert('RGB'), t / 0.6)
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))             # 朝の風
    for k in range(6):                                                                        # 小鳥
        t0 = 0.3 + k * 0.6 + 0.1 * (k % 2)
        put(sweep(3200, 4200, 0.07, 0.03, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.025, decay=0.04), t0 + 0.11)
    for k in range(int((SHEEP_T[1] - SHEEP_T[0]) / 0.35)): put(sweep(500, 380, 0.05, 0.035, decay=0.03), SHEEP_T[0] + k * 0.35)   # 羊のとことこ
    for c0, c1, c2, c3 in CRYS:                                                               # 結晶：キラン
        put(fade(sweep(1800, 2600, 0.6, 0.03), 0.15, 0.3), c0); put(tone(2600, 0.6, 0.03, decay=0.25), c1)
    put(sweep(400, 900, 0.18, 0.08, decay=0.1), JUMP[0])                                     # ぴょん
    put(fade(noise(0.06, 0.06, lp=0.4, seed=50), 0.003, 0.04), JUMP[1] - 0.1)                # つるっ
    put(sweep(150, 70, 0.25, 0.3, decay=0.08), JUMP[1] + 0.2); put(fade(noise(0.4, 0.07, lp=0.05, seed=51), 0.005, 0.3), JUMP[1] + 0.2)   # どてっ
    for k in range(6): put(fade(noise(0.08, 0.04, lp=0.3, seed=60 + k), 0.01, 0.05), WAVE[0] + 0.3 + k * 0.45)                         # ぶんぶん
    put(sweep(300, 150, 0.5, 0.06, decay=0.25), GAKKURI)                                     # がっくり
    put(tone(880, 0.25, 0.03, decay=0.1), KUSU); put(tone(1100, 0.25, 0.025, decay=0.1), KUSU + 0.18)                                 # くすっ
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
                        os.path.join(OUTDIR, 'ep28_おぼえた.mp4')], check=True)
        print('done')
