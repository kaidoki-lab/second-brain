"""6話目「つんつん」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep06_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵の部品は ep06_render.py を使う。台本の秒で書き、動画は --speed の速さで進む。ゴッドンは出ない（光も殻も消す）。
  カメラはふたりに寄ったまま（木の上の蛇は画面の外）。最後にカメラが上へ動いて、蛇が見つかる。暗転 → ドン！→ 終わりの音楽
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep06_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 40.0

# ---- 台本（秒） ----
VO = {'01': 4.6, '02': 6.0, '03': 9.95, '04': 11.0, '05': 12.8, '06': 15.3, '07': 17.6, '08': 22.0}
WHO = {'01': 'A', '04': 'A', '07': 'A', '02': 'E', '03': 'E', '05': 'E', '06': 'E', '08': 'S'}
TXT = {'01': 'なに？', '02': 'べつに。', '03': 'ひゃっ！', '04': 'おもしろい。', '05': 'やめろ。', '08': '知恵をあたえたんだけどなぁ……。'}   # 笑い声（06、07）はフキダシなし
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
NOISE6 = (0.0, 1.3)                       # 5話目の終わりのノイズが晴れる
DARK = (25.2, 26.2)                       # 暗転
BGM_TAIL = 3.0
BGM_START = max(VO['08'] + VLEN['08'] * SPEED, DARK[1]) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]

# つつく（台本の秒、だれが）。E＝イヴルがアダモを、A＝アダモがイヴルを
POKES = [(3.3, 'E'), (8.1, 'E'), (9.9, 'A'), (14.3, 'E')]
ROLL0 = 18.6                              # 転がりはじめ
for k in range(14):                       # SCENE 03：つん、つん、つん（交互に）
    t0 = 15.1 + k * 0.42
    if t0 < ROLL0 - 0.2 or t0 > ROLL0 + 0.6: POKES.append((t0 if t0 < ROLL0 else t0 + 0.4, 'E' if k % 2 == 0 else 'A'))
POKES.sort()
MORPH = [(16.40, 0.0), (16.55, 0.35), (16.70, 1.0), (17.00, 1.0), (17.15, 0.0)]   # アダモの変身（約0.5秒、動画の秒）

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
def poke_amt(t, who):
    """つつく腕ののび 0〜1（つつく0.25秒前からのばし、0.3秒でもどす）"""
    a = 0.0
    for t0, w in POKES:
        if w == who and t0 - 0.3 <= t < t0 + 0.35:
            a = max(a, min(1, (t - t0 + 0.3) / 0.22) if t < t0 else max(0, 1 - (t - t0) / 0.35))
    return a
def poked(t, who):
    """つつかれた直後の、びくっとする量"""
    a = 0.0
    for t0, w in POKES:
        if w != who and 0 <= t - t0 < 0.4: a = max(a, math.exp(-(t - t0) * 9))
    return a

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
AENV = _env([k for k, w in WHO.items() if w == 'A']); EENV = _env([k for k, w in WHO.items() if w == 'E'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    talk = env(AENV, t)
    sx, sy = 1 + 0.04 * talk, (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    dy = -0.012 * talk * abs(math.sin(t * 18)); rot = 2.0 * math.sin(t * 1.3); dx = 0.0
    p = poke_amt(t, 'A'); j = poked(t, 'A')                          # j：イヴルにつつかれて、びくっ
    kw = dict(expr='futsu', arms='L', handL='hand_point', armL=(-75 * p, -20 * p, 0))
    sx *= 1 + 0.10 * j * math.sin((t * 40)); sy *= 1 - 0.08 * j; rot += -6 * j
    if t < 3.3: kw['expr'] = 'futsu'
    if 3.3 <= t < 4.5: kw['expr'] = 'odoroki'
    if 7.9 <= t < 9.4: kw['expr'] = 'konwaku'
    if 9.6 <= t < 12.6: kw['expr'] = 'oowarai' if t >= 10.6 else 'futsu'
    if 14.2 <= t < 15.0: kw['expr'] = 'odoroki'
    if t >= 15.0: kw['expr'] = 'oowarai'
    kw['morph'] = key(MORPH, t)
    return kw, sx, sy, dy, rot, dx

def eve_state(t):
    talk = env(EENV, t)
    sx, sy = 1 + 0.03 * talk, (1 - 0.04 * talk) * (1 + 0.008 * math.sin(t * 2.7 + 1))
    dy = -0.008 * talk * abs(math.sin(t * 16))
    rot = 4 * math.sin(t * 1.6) + 2 * math.sin(t * 2.9 + 1.2)        # いつものフラフラ（少し弱め）
    tilt = 10 * math.sin(t * 1.25 + 0.6) - rot * 0.6; dx = 0.0
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    knee = lambda ph: (3 * math.sin(t * 1.6 + ph), 6 * max(0.0, math.sin(t * 1.6 + ph)), 0)
    p = poke_amt(t, 'E'); j = poked(t, 'E')
    sw = swing(0); arm = (sw[0] + (-65 - sw[0]) * p, sw[1] + (-15 - sw[1]) * p, sw[2] * (1 - p))
    kw = dict(expr='futsu', tilt=tilt, hand='hand_point', armR=arm, armL=swing(2.1), legR=knee(0), legL=knee(math.pi))
    dy += -0.03 * j; rot += 8 * j
    if 2.8 <= t < 5.6: kw['expr'] = 'warudakumi' if t < 4.4 else 'futsu'
    if 5.6 <= t < 7.4: kw['expr'] = 'akire'; kw['tilt'] = tilt - 12      # 「べつに。」そっぽ
    if 7.4 <= t < 9.7: kw['expr'] = 'warudakumi'
    if 9.7 <= t < 12.5: kw['expr'] = 'kusuguttai' if t < 11.0 else 'akire'
    if 12.5 <= t < 13.9: kw['expr'] = 'ikari'
    if 13.9 <= t < 15.0: kw['expr'] = 'warudakumi'
    if t >= 15.0: kw['expr'] = 'kusuguttai' if j > 0.2 else 'warai'
    return kw, sx, sy, dy, rot, dx

# 寝ころがる位置（ep06_render の「10b 転がる」と同じ）。立ち姿 → 寝ころがるは0.5秒で、ころんと倒れる
LIE_A, LIE_E = (0.30, 0.88, 78), (0.58, 0.79, -82)
STAND_A, STAND_E = (ADAMO_X + ADX, 0.80, 0), (EVE_X + EDX, 0.70, 0)
def lie_at(t, stand, lie, ph):
    u = min(1.0, max(0.0, (t - ROLL0) / 0.5)); u = u * u
    x = stand[0] + (lie[0] - stand[0]) * u + 0.015 * math.sin(t * 5 + ph) * (u >= 1)      # ころころ
    y = stand[1] + (lie[1] - stand[1]) * u - 0.05 * math.sin(math.pi * u)
    a = stand[2] + (lie[2] - stand[2]) * u + 9 * math.sin(t * 6 + ph) * (u >= 1)
    return (x, y, a)

FRUIT_DROP = 2.6
CAM = [(0, 1.35, 0.50, 0.68), (19.6, 1.35, 0.50, 0.68),                                   # ふたりに寄ったまま（蛇は画面の外）
       (20.4, 1.0, 0.5, 0.5), (21.2, 1.55, 0.72, 0.33), (24.0, 1.55, 0.72, 0.33),           # 上へ → 木の上の蛇
       (24.6, 1.35, 0.50, 0.70), (99, 1.35, 0.50, 0.70)]                                     # まだつつき合うふたりへもどる
def camera(im, t):
    z = key([(a, b) for a, b, _, _ in CAM], t); cx = key([(a, c) for a, _, c, _ in CAM], t); cy = key([(a, d) for a, _, _, d in CAM], t)
    z = max(z, 1.0); w, h = FW / z, FH / z
    x0 = min(max(cx * FW - w / 2, 0), FW - w); y0 = min(max(cy * FH - h / 2, 0), FH - h)
    out = im.transform((FW, FH), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
    return out, (lambda m: (((m[0][0] - x0) * z, (m[0][1] - y0) * z), (m[1] - y0) * z) if m else None)

def make_frame(n):
    t = n / FPS * SPEED
    im = scene(t, world_bg_para(1, 1), 'heijou', 'mech_1_shuno', 0, 0, glow=0.0, white=0)   # ゴッドンの光と殻はなし
    im = im.resize((FW, FH), Image.BICUBIC).convert('RGBA')
    far_trees(im); grass(im); sprouts(im, 7, 1.0, eaten=True)
    tr = put_tree(im, 1.0, sway=0.4 * math.sin(t * 0.9))
    ms = None
    if t >= 19.6: ms = put_snake(im, t=t, head=(SNAKE_TOP['head'][0], SNAKE_TOP['head'][1] + 0.006 * math.sin(t * 1.3)), expr='akire',
                   head_rot=4 * math.sin(t * 0.8), sway=0.4)   # 蛇はカメラが上へ動くときから（それまでは画面の外にいることにする）
    kwE, sx, sy, dy, rot, dx = eve_state(t); kwA, sxa, sya, dya, rota, dxa = adamo_state(t)
    if t < ROLL0:
        me = put_eve(im, sx=sx, sy=sy, dy=dy, rot=rot, dx=dx + EDX, **kwE)
        ma = put_adamo4(im, sx=sxa, sy=sya, dy=dya, rot=rota, dx=dxa + ADX, **kwA)
    else:
        me = put_eve(im, lie=lie_at(t, STAND_E, LIE_E, 0.0), **kwE)
        ma = put_adamo4(im, lie=lie_at(t, STAND_A, LIE_A, 1.7), **kwA)
    # かじった実：はじめはイヴルの口もと。ぽとっと落ちて、足もとにころがる
    fh = FW * FRUIT_W * 0.9 * FRUIT.height / FRUIT.width
    if t < FRUIT_DROP:
        put_fruit(im, (me[0][0] + FW * 0.015, me[0][1] - fh * 0.5 - FH * 0.028), 0.74, 0.9, t, swing=3 * math.sin(t * 2))
    else:
        u = min(1.0, (t - FRUIT_DROP) / 0.35); x0 = (EVE_X + EDX) * FW + FW * 0.015
        y = (0.45 + (0.90 - 0.45) * u * u) * FH - fh * 0.5
        if u >= 1: y -= FH * 0.015 * abs(math.sin((t - FRUIT_DROP - 0.35) * 14)) * math.exp(-(t - FRUIT_DROP - 0.35) * 6)
        put_fruit(im, (x0 + FW * 0.10 * u, y), 0.74, 0.5, t, swing=60 * u)
    light_motes(im, t, amt=0.6)
    im, cam = camera(im, t)
    ma, me, ms = cam(ma), cam(me), cam(ms)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    for t0, t1, who, txt in BTEXTS:
        m = {'A': ma, 'E': me, 'S': ms}[who]
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1]), max(m[1], FH * 0.22), size=bs(txt))
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    if NOISE6[0] <= t < NOISE6[1]:                               # 5話目の終わりのノイズが晴れる
        im = glitch(im, (1 - (t - NOISE6[0]) / (NOISE6[1] - NOISE6[0])) ** 1.5, seed=int(t * 1000))
    if t >= DARK[0]:                                             # 暗転
        a = min(1.0, (t - DARK[0]) / (DARK[1] - DARK[0]))
        im = Image.blend(im.convert('RGB'), Image.new('RGB', im.size, 'black'), a)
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * np.interp(tt, [0, DARK[0], DARK[1]], [1, 1, 0.2])   # 風
    rng = np.random.default_rng(6)
    for t0 in np.arange(2.0, DARK[0] - 1, 2.8):                                     # 小鳥
        tb = t0 + rng.uniform(0, 1.2)
        for j in range(rng.integers(2, 4)):
            f0 = rng.uniform(2600, 3400); put(sweep(f0, f0 * 1.25, 0.07, 0.025, decay=0.04), tb + j * 0.11)
    nz = noise(NOISE6[1], 0.35, lp=0.9, seed=34); put(fade(nz * np.linspace(1, 0, len(nz)) ** 1.5, 0, 0.1), 0)   # ノイズが晴れる
    for k, (t0, w) in enumerate(POKES):                                             # つん
        f = 900 if w == 'E' else 700
        put(sweep(f * 1.4, f, 0.07, 0.16, decay=0.03), t0); put(fade(noise(0.03, 0.08, lp=0.5, seed=60 + k), 0, 0.02), t0)
    put(fade(noise(0.25, 0.08, lp=0.1, seed=71), 0.02, 0.1), FRUIT_DROP + 0.35)    # 実がぽとっ
    put(sweep(300, 700, 0.15, 0.20, decay=0.12), MORPH[0][0])                     # ぷくっ
    put(sweep(400, 1300, 0.30, 0.16), MORPH[1][0])                                # にゅーっ
    bo = sweep(500, 180, 0.35, 0.22, decay=0.18) * (1 + 0.5 * np.sin(np.arange(int(SR * 0.35)) / SR * 2 * np.pi * 18)); put(bo, MORPH[3][0])   # ぽよん
    put(fade(noise(0.5, 0.2, lp=0.05, seed=72), 0.05, 0.3), ROLL0 + 0.3)          # どさっ（転がる）
    put(sweep(700, 350, 0.5, 0.06, decay=0.3), 20.4)                              # カメラが上へ
    mix *= np.interp(tt, [0, END - 1.5, END], [1, 1, 0])
    if SPEED != 1.0:
        tmp, fast = path + '.bed.wav', path + '.bedfast.wav'
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={SPEED}', '-ar', str(SR), '-ac', '1', fast], check=True)
        with wave.open(fast) as w: mix = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
        os.remove(tmp); os.remove(fast)
        Lv = int(SR * END / SPEED); mix = np.pad(mix, (0, max(0, Lv - len(mix))))[:Lv].copy()
    # BGM：最後の約7秒（動画の秒）。激しいロックふう（2026-12-11 まろさん「終わりの音楽を激しいのに」）。速めずに動画の秒で足す
    from bgm_hard import hard_bgm, duck
    BGM_ADD = (hard_bgm(BGM_TAIL, SR) * 1.0, BGM_START); pre = mix.copy()
    for k, t0 in VO.items():
        with wave.open(os.path.join(VOICE, k + '.wav')) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
        put(v, t0 / SPEED, 0.95)
    bgm, b0 = BGM_ADD; i0 = int(SR * b0); vo = (mix - pre)[i0:i0 + len(bgm)]   # 声の分だけ取り出して、BGMを下げる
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
                        os.path.join(OUTDIR, 'ep06_つんつん.mp4')], check=True)
        print('done')
