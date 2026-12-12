"""5話目「そそのかし」の完成動画を作る（1080x1920、24fps、1.5倍速で約26秒）。
使い方: python ep05_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵の部品は ep05_render.py（静止画シート v5、承認済み）をそのまま使う。台本の秒で書き、動画は --speed の速さで進む。
  ゴッドンは出ない（光も外殻も消す）。蛇は枝からおりてきて、しゃべる間は体がゆれる。舌は口が開いた表情のときだけ、ちょろちょろ出す
  最後：イヴルが実をかじると、1話目と同じノイズが走り、「ドン！」から終わりの音楽
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep05_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 36.0

# ---- 台本（秒） ----
VO = {'01': 2.2, '02': 3.6, '03': 5.0, '04': 8.3, '05': 12.0, '06': 14.0, '07': 15.8, '08': 19.0, '09': 24.0, '10': 27.4, '12': 31.8}
WHO = {'01': 'S', '03': 'S', '04': 'S', '06': 'S', '08': 'S', '09': 'S', '02': 'E', '05': 'E', '07': 'E', '12': 'E', '10': 'A'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
BITE = 33.5                  # かぷっ
NOISE5 = (33.55, 34.6)       # ノイズ（台本の秒）
BGM_TAIL = 3.0
BGM_START = max((VO['12'] + VLEN['12'] * SPEED), NOISE5[1]) / SPEED + 0.12     # 動画の秒
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = []
for k, t0 in VO.items():
    txt = {'01': 'やあ', '02': '……だれ？', '03': 'ただの、とおりすがりさ', '04': 'その実、食べないのかい？', '05': '食べるなって',
           '06': 'どうして？', '07': '……そういうことになってるって', '08': 'ははっ。あいつ、なんにも知らないのさ', '09': '食べれば、わかるよ',
           '10': 'うまそう', '12': '……いただきます'}[k]
    BTEXTS.append((t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6) if k != '12' else BITE, WHO[k], txt))

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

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
AENV = _env([k for k, w in WHO.items() if w == 'A']); EENV = _env([k for k, w in WHO.items() if w == 'E']); SENV = _env([k for k, w in WHO.items() if w == 'S'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    talk = env(AENV, t)
    sx, sy = 1 + 0.04 * talk, (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    dy = -0.012 * talk * abs(math.sin(t * 18))
    rot = 2.5 * math.sin(t * 1.3); dx = 0.0
    kw = dict(expr='futsu', arms='L'); dr = False
    if 0.8 <= t < 3.6:                                           # 蛇がおりてきて、びっくり
        u = t - 0.8; kw['expr'] = 'odoroki'; dy += -0.03 * math.exp(-u * 4) * abs(math.sin(u * 9)); rot = -5 * min(1, u / 0.3)
    if 3.6 <= t < 27.2: rot = -4 + 3 * math.sin(t * 1.1)          # 蛇とイヴルを見ている
    if 19.0 <= t < 23.2: kw['expr'] = 'konwaku'                  # 蛇が神さまを笑う
    if 27.2 <= t < 29.8:                                         # 「うまそう」：実に手をのばしてぴょんぴょん
        u = t - 27.2; r = min(1, u / 0.3); kw.update(expr='hoshigaru', armL=(-170 * r, -20 * r, 0)); dr = True
        dy += -0.035 * abs(math.sin(u * 7)); rot = 5 * r
    if t >= 29.8:                                                # 実が落ちて、イヴルの手に。かじって、ぎょっとする
        u = t - 29.8; r = min(1, u / 0.2); kw.update(expr='odoroki', armL=(-170 * (1 - r), -20 * (1 - r), 0))
        rot = -4; sx *= 1 + 0.05 * math.exp(-u * 6) * math.sin(u * 30)
    return kw, sx, sy, dy, rot, dx, dr

def eve_state(t):
    talk = env(EENV, t)
    sx, sy = 1 + 0.03 * talk, (1 - 0.04 * talk) * (1 + 0.008 * math.sin(t * 2.7 + 1))
    dy = -0.008 * talk * abs(math.sin(t * 16))
    rot = 6 * math.sin(t * 1.6) + 2.5 * math.sin(t * 2.9 + 1.2)        # 3話目と同じフラフラ
    tilt = 12 * math.sin(t * 1.25 + 0.6) - rot * 0.6
    dx = 0.012 * math.sin(t * 1.1 + 0.3)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    knee = lambda ph: (3 * math.sin(t * 1.6 + ph), 6 * max(0.0, math.sin(t * 1.6 + ph)), 0)
    kw = dict(expr='futsu', tilt=tilt, armR=swing(0), armL=swing(2.1), legR=knee(0), legL=knee(math.pi))
    if 3.3 <= t < 11.8 or 15.6 <= t < 23.6: kw['expr'] = 'akire'
    if 23.6 <= t < 29.8: kw['expr'] = 'warudakumi'
    if 29.8 <= t < 31.2: kw['expr'] = 'odoroki'
    if t >= 31.2:
        kw['expr'] = 'warudakumi'; r = min(1, (t - 31.2) / 0.5); rot *= 1 - 0.7 * r; kw['tilt'] = tilt * (1 - 0.7 * r) - 6 * r
    return kw, sx, sy, dy, 1.0, rot, dx

# 蛇の首の位置（画面の割合）。枝からおりてくる → ふだんの位置 → 実のほうへ → もどる → イヴルに近づく → 実をつつく
S0 = (0.46, 0.47)   # 蛇を小さくしたので、イヴルの顔にかからないよう少し左上に
HEAD = [(0, (0.60, 0.20)), (0.4, (0.60, 0.20)), (2.0, S0), (8.0, S0), (9.0, (0.34, 0.45)), (11.4, (0.34, 0.45)),
        (12.4, S0), (23.6, S0), (24.4, (0.53, 0.43)), (27.0, (0.53, 0.43)), (28.0, S0), (28.8, S0), (29.6, (0.27, 0.37)),
        (29.95, (0.29, 0.38)), (30.8, S0), (99, S0)]
def snake_state(t):
    hx = key([(a, b[0]) for a, b in HEAD], t); hy = key([(a, b[1]) for a, b in HEAD], t)
    talk = env(SENV, t)
    hy += 0.006 * math.sin(t * 1.7) - 0.01 * talk * abs(math.sin(t * 15))
    expr = 'futsu'; rot = 4 * math.sin(t * 1.2); sway = 0.6
    if 8.0 <= t < 11.6 or 23.6 <= t < 27.2 or t >= 28.6: expr = 'warudakumi'
    if 14.0 <= t < 15.6: rot = 14 * min(1, (t - 14.0) / 0.25)     # 首をかしげる
    if 18.8 <= t < 23.4: expr = 'oowarai'; sway = 1.8; rot = 7 * math.sin(t * 9); hy += 0.01 * abs(math.sin(t * 11))   # 笑いころげる
    if 3.3 <= t < 5.0: expr = 'futsu'
    if 29.6 <= t < 29.9: rot = -12                                 # こつん
    tg = 0.0
    if expr in ('warudakumi', 'oowarai'):
        ph = (t * 1.6) % 1.0; tg = max(0.0, math.sin(ph * math.pi * 2)) * 0.95 if ph < 0.5 else 0.0   # ちょろちょろ
    return dict(head=(hx, hy), expr=expr, head_rot=rot, tongue=tg, sway=sway)

FR0 = None
def fruit_state(t, tree_fruit):
    """実：29.85 までは木に。つつかれて弧をえがいて落ち、イヴルの口もとへ。かじると少し小さくなる"""
    if t < 29.85: return ('tree', None, 1.0)
    return ('air', None, 1.0)

# ---- カメラ ----
CAM = [(0, 1.0, 0.5, 0.5), (1.6, 1.0, 0.5, 0.5), (2.0, 1.35, 0.52, 0.48), (4.6, 1.35, 0.52, 0.48),   # 「やあ」「だれ？」：蛇とイヴル
       (4.9, 1.0, 0.5, 0.5), (7.9, 1.0, 0.5, 0.5), (8.4, 1.3, 0.40, 0.42), (11.6, 1.3, 0.40, 0.42),     # 「その実」：蛇と実
       (12.0, 1.0, 0.5, 0.5), (15.6, 1.0, 0.5, 0.5), (15.9, 1.4, 0.62, 0.52), (18.6, 1.4, 0.62, 0.52),   # 「そういうことに」：イヴル
       (19.0, 1.25, 0.50, 0.50), (23.3, 1.25, 0.50, 0.50),                                               # 笑う蛇
       (23.8, 1.4, 0.58, 0.50), (27.0, 1.4, 0.58, 0.50),                                                 # 「食べれば」：蛇とイヴル
       (27.3, 1.0, 0.5, 0.5), (31.4, 1.0, 0.5, 0.5),                                                     # うまそう、つつく、落ちる：全景
       (31.8, 1.45, 0.64, 0.50), (34.6, 1.6, 0.66, 0.48), (35.2, 1.0, 0.5, 0.5), (99, 1.0, 0.5, 0.5)]    # 「いただきます」→ かじる：イヴルに寄る
def camera(im, t):
    z = key([(a, b) for a, b, _, _ in CAM], t); cx = key([(a, c) for a, _, c, _ in CAM], t); cy = key([(a, d) for a, _, _, d in CAM], t)
    if z <= 1.001 and abs(cx - 0.5) < 1e-3 and abs(cy - 0.5) < 1e-3: return im, (lambda m: m)
    z = max(z, 1.0); w, h = FW / z, FH / z
    x0 = min(max(cx * FW - w / 2, 0), FW - w); y0 = min(max(cy * FH - h / 2, 0), FH - h)
    out = im.transform((FW, FH), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
    return out, (lambda m: (((m[0][0] - x0) * z, (m[0][1] - y0) * z), (m[1] - y0) * z))

def make_frame(n):
    t = n / FPS * SPEED
    im = scene(t, world_bg_para(1, 1), 'heijou', 'mech_1_shuno', 0, 0, glow=0.0, white=0)   # ゴッドンの光と殻はなし
    im = im.resize((FW, FH), Image.BICUBIC).convert('RGBA')
    far_trees(im); grass(im); sprouts(im, 7, 1.0, eaten=True)
    tr = put_tree(im, 1.0, sway=0.4 * math.sin(t * 0.9))
    fpos = tr[0]
    if t < 29.85:
        put_fruit(im, fpos, 1.0, 1.0 + 0.5 * (8.3 <= t < 11.6), t, swing=4 * math.sin(t * 1.3) + (20 * math.exp(-(t - 29.6) * 8) * math.sin((t - 29.6) * 40) if t > 29.6 else 0))
    kw, sx, sy, dy, al, rot, dx = eve_state(t); me = put_eve(im, sx=sx, sy=sy, dy=dy, alpha=al, rot=rot, dx=dx, **kw)
    kw, sx, sy, dy, rot, dx, dr = adamo_state(t); ma = put_adamo4(im, sx=sx, sy=sy, dy=dy, rot=rot, dx=dx, **kw)
    if dr: drool(im, (ma[0][0], ma[0][1] + FW * 0.006 * (1 + math.sin(t * 4))))
    ms = put_snake(im, t=t, **snake_state(t))
    if t >= 29.85:                                               # つつかれた実が弧をえがいて、イヴルの口もとへ
        fh = FW * FRUIT_W * 0.9 * FRUIT.height / FRUIT.width          # 実は上（へた）が基準なので、実のまんなかが口に来るよう上へずらす
        tgt = (me[0][0] + FW * 0.015, me[0][1] - fh * 0.5 - FH * 0.028)
        u = min(1.0, (t - 29.85) / 1.1)
        x = fpos[0] + (tgt[0] - fpos[0]) * u; y = fpos[1] + (tgt[1] - fpos[1]) * u - FH * 0.12 * math.sin(math.pi * u)
        if u >= 1: y += FH * 0.01 * math.exp(-(t - 30.95) * 6) * math.sin((t - 30.95) * 25)   # ぽすっ
        if t >= BITE - 0.15: x, y = x - FW * 0.01 * min(1, (t - BITE + 0.15) / 0.15), y + FW * 0.005   # 口へ
        k = 0.9 * (0.82 if t >= BITE else 1.0)                                                       # かじった
        put_fruit(im, (x, y), k, 1.2, t, swing=35 * math.sin(u * math.pi * 2) * (1 - u))
    if abs(t - 29.85) < 0.35:
        sparkles(im, fpos[0] / FW, fpos[1] / FH, 0.05, t, n=16, amt=1 - abs(t - 29.85) / 0.35)
    light_motes(im, t, amt=0.6)
    im, cam = camera(im, t)
    ma, me, ms = cam(ma), cam(me), cam(ms)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    for t0, t1, who, txt in BTEXTS:
        m = {'A': ma, 'E': me, 'S': ms}[who]
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, m[0], m[1], size=bs(txt))
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    if NOISE5[0] <= t < NOISE5[1]:                               # かじったとたん、ノイズ（1話目と同じ作り）
        u = (t - NOISE5[0]) / (NOISE5[1] - NOISE5[0]); im = glitch(im, math.sin(math.pi * u) ** 0.6, seed=int(t * 1000))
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))     # 風
    rng = np.random.default_rng(5)
    for t0 in np.arange(1.0, NOISE5[0] - 1, 2.8):                                   # 小鳥
        tb = t0 + rng.uniform(0, 1.2)
        for j in range(rng.integers(2, 4)):
            f0 = rng.uniform(2600, 3400); put(sweep(f0, f0 * 1.25, 0.07, 0.025, decay=0.04), tb + j * 0.11)
    sl = noise(1.6, 0.25, lp=0.15, seed=21) * (0.5 + 0.5 * np.sin(np.arange(int(SR * 1.6)) / SR * 2 * np.pi * 6)); put(fade(sl, 0.2, 0.4), 0.4)   # するする
    put(sweep(500, 260, 0.25, 0.08, decay=0.15), 14.0)                                 # どうして？（首をかしげる）
    for k in range(6): put(fade(noise(0.06, 0.12, lp=0.3, seed=40 + k), 0, 0.04), 19.2 + k * 0.5)   # 笑ってゆれる
    put(tone(1200, 0.12, 0.12, decay=0.03), 29.85); put(tone(800, 0.15, 0.08, decay=0.05), 29.87)   # こつん
    put(sweep(1400, 500, 1.0, 0.05, decay=0.6), 29.9)                                   # ひゅーん
    put(fade(noise(0.12, 0.25, lp=0.1, seed=31), 0, 0.1), 30.95)                         # ぽすっ
    put(tone(220, 0.9, 0.05, attack=0.05, decay=0.35), 31.4); put(tone(208, 0.9, 0.05, attack=0.05, decay=0.35), 31.65)   # わるだくみ
    put(fade(noise(0.05, 0.5, lp=0.6, seed=33), 0, 0.03), BITE); put(tone(1800, 0.05, 0.15, decay=0.015), BITE)   # かぷっ
    nz = noise(NOISE5[1] - NOISE5[0], 0.45, lp=0.9, seed=34) * (0.6 + 0.4 * np.sign(np.sin(np.arange(int(SR * (NOISE5[1] - NOISE5[0]))) / SR * 2 * np.pi * 50)))
    put(fade(nz, 0.02, 0.1), NOISE5[0])                                                  # ザザッ（ノイズ）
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
                        os.path.join(OUTDIR, 'ep05_そそのかし.mp4')], check=True)
        print('done')
