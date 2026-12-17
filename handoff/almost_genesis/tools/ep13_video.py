"""13話目「つくりかた」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep13_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep13_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  岩かげ（ふたりの家）の少し外。アダモが土をこねる → なかまを、つくる → 人形 → ふーっ → 頭がころっ → うごかない
  → イヴルが種をうめる → はえない → 座りこむ → ゴッドンは、どうやったんだろう → しらないって → つぼみ ぽん、ぽん
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep13_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 1.0, '02': 3.4, '03': 6.6, '04': 13.6, '05': 18.4, '06': 20.8, '07': 24.6}
WHO = {'01': 'E', '02': 'A', '03': 'E', '04': 'A', '05': 'E', '06': 'A', '07': 'E'}
TXT = {'01': '……なにしてるの？', '02': 'なかまを、つくる', '03': '……それ、うごくの？', '04': '……うごかない', '05': '……はえない',
       '06': 'ゴッドンは、どうやったんだろう', '07': '……しらないって、言ってた'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {}
MADE = (5.0, 5.9)     # 土の山 → 人形
PUFF = (10.0, 11.8)   # ふーっ
HEAD_T = 12.3         # 頭がころっ
PICK = (15.3, 15.7, 16.2, 16.5)   # 腕を花へ上げる、種がとれる（きらっ）、腕を胸の前へおろす（はじめ、おわり）
CROUCH_T = (16.4, 99)  # イヴルがしゃがむ（座るまでしゃがんだまま）
SEED = (17.0, 17.35, 17.6)   # 手から落とす、地面に着く、土をかける
SIT_T = 19.8          # ふたりが座りこむ
LOOK_T = 24.0         # 空を見る
BUD_T = (29.6, 30.3)  # つぼみ ぽん、ぽん
BGM_TAIL = 3.0
BGM_START = max(VO['07'] + VLEN['07'] * SPEED, BUD_T[1] + 1.4) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = []

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
MOODLINE = [(0, 'heijou')]
CAM = [(0, Z13), (15.0, Z13), (15.4, Z13F), (16.1, Z13F), (16.6, Z13G), (17.8, Z13G), (18.2, Z13), (23.2, Z13), (24.0, Z13S), (27.8, Z13S), (28.8, Z13H), (99, Z13H)]
def cam_at(t):
    for (t0, a), (t1, b) in zip(CAM, CAM[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u)
            # 倍率は対数で（寄り・引きが同じ速さに見えるように）
            z = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * u)
            return (z, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
    return CAM[-1][1]

def moods_at(t):
    cur = MOODLINE[0][1]; prev = None; since = 99
    for tt, m in MOODLINE:
        if t >= tt: prev, cur, since = cur, m, t - tt
    return cur, prev, since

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
AENV, EENV, SENV, GENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AESG')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))


# ---- 立ち位置 ----
BA, BE = BASE_A, BASE_E
def win(t, a, b, r=0.3):
    """a〜b の間 1（はしは r 秒でなめらかに）"""
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def stand_kw(base): return depth(0.93, base, base)
def legs(w, pose):
    return {k: tuple(v * w for v in pose[k]) for k in ('legR', 'legL')}

def adamo_state(t):
    talk = env(AENV, t)
    kw = stand_kw(BA)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] = 2.0 * math.sin(t * 1.3)
    kw.update(expr='futsu', coat=True, **A1)
    if t < MADE[1]:                                                                  # こねこね
        kw['arm_out'] = (KNEAD[0] + 10 * math.sin(t * 9), KNEAD[1] + 12 * math.sin(t * 9 + 1), 0)
        kw['dy'] += 0.004 * abs(math.sin(t * 9)); kw['rot'] += 6
    if 3.2 <= t < 10.0: kw['expr'] = 'oowarai'
    w = win(t, PUFF[0], PUFF[1], 0.3)                                                 # ふーっ（前へかがむ）
    kw['rot'] += 10 * w; kw['sx'] *= 1 + 0.05 * w * (1 if t < PUFF[0] + 0.5 else 0)
    if HEAD_T <= t < HEAD_T + 0.5: kw['expr'] = 'odoroki'
    if HEAD_T + 0.5 <= t < 19.0: kw['expr'] = 'konwaku'
    if 20.0 <= t < 23.4: kw['expr'] = 'konwaku'
    kw['rot'] -= 6 * win(t, LOOK_T, 99, 0.5)
    return kw

def eve_state(t):
    talk = env(EENV, t)
    kw = stand_kw(BE)
    kw['sy'] *= (1 + 0.008 * math.sin(t * 2.7 + 1)) * (1 - 0.04 * talk); kw['sx'] *= 1 + 0.03 * talk
    kw['dy'] += -0.008 * talk * abs(math.sin(t * 17))
    kw['rot'] = 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    kw.update(expr='futsu', tilt=8 * math.sin(t * 1.25 + 0.6), armR=swing(0), armL=swing(2.1), coat=COAT_E, bloom=1.0)
    if 3.2 <= t < 10.0: kw['expr'] = 'akire'
    if 6.4 <= t < 9.6: kw['tilt'] = 8
    if HEAD_T <= t < HEAD_T + 1.2: kw['expr'] = 'odoroki'
    cr = win(t, CROUCH_T[0], CROUCH_T[1], 0.4); sit = win(t, SIT_T, 99, 0.5)
    k = max(cr, sit); kw.update({x: tuple(a * cr * (1 - sit) + b * sit for a, b in zip(CROUCH_E[x], SIT_E[x])) for x in ('legR', 'legL')})
    up = key([(PICK[0], 0.0), (PICK[1], 1.0), (PICK[2], 1.0), (PICK[3], 0.0)], t)     # 頭の花へ手をのばして種をつまむ
    hold = key([(PICK[2], 0.0), (PICK[3], 1.0), (SEED[0] + 0.2, 1.0), (SEED[0] + 0.6, 0.0)], t)   # 種を持った手（胸の前）
    if up > 0 or hold > 0:
        base = kw['armR']; tgt = PICK_ARM if up > 0 else HOLD_ARM; w = up if up > 0 else hold
        kw['armR'] = tuple(a * (1 - w) + b * w for a, b in zip(base, tgt)); kw['front'] = up > 0.5
    if 16.8 <= t < 20.0: kw['expr'] = 'akire'
    w = win(t, LOOK_T, 99, 0.5)
    if w > 0: kw['tilt'] = kw['tilt'] * (1 - w) - 10 * w; kw['expr'] = 'uttori' if t >= LOOK_T + 0.3 else kw['expr']
    b = lambda t0: key([(t0, 0.0), (t0 + 0.18, 1.35), (t0 + 0.4, 1.0)], t) if t >= t0 else 0.0
    kw['buds'] = (b(BUD_T[0]), b(BUD_T[1]))
    return kw

def doll_state(t):
    made = key([(MADE[0], 0.0), (MADE[1], 1.0)], t)
    head = key([(HEAD_T, 0.0), (HEAD_T + 0.5, 1.0)], t)
    seed = 1.0 if t >= SEED[2] else 0.0
    pick = (t - PICK[1] + 0.1) / 0.5 if PICK[1] - 0.1 <= t < PICK[1] + 0.4 else 0.0
    hold = 1 if PICK[1] <= t < SEED[2] else 0
    fall = 0.0 if t < SEED[0] else min(1.0, (t - SEED[0]) / (SEED[1] - SEED[0]))
    puff = win(t, PUFF[0] + 0.3, PUFF[1], 0.25)
    return dict(doll=0, made=made, head=head, seed=seed, puff=puff, pick=pick, hold=hold, fall=fall)

def shake(im, ox, oy):
    z = 1.04; cx, cy = im.width / 2, im.height / 2
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx - cx / z + ox, 0, 1 / z, cy - cy / z + oy), Image.BICUBIC)

def make_frame(n):
    t = n / FPS * SPEED
    kwA, kwE = adamo_state(t), eve_state(t)
    set13(**doll_state(t))
    im = compose13(zoom=cam_at(t), t=t, glow=0.0, mood='heijou', eve_kw=kwE, adamo_kw=kwA)
    im = im.convert('RGBA')
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *cam_at(t)); ma, me = T(ma), T(me)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        m = {'A': ma, 'E': me}[who]
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * 0.9      # 風
    for k in range(int(MADE[1] / 0.35)):                                                    # こねこね
        put(fade(noise(0.12, 0.05, lp=0.15, seed=k), 0.02, 0.08), 0.2 + k * 0.35)
    put(sweep(500, 900, 0.18, 0.08, decay=0.1), MADE[1] - 0.1)                              # ぽん（人形ができた）
    put(fade(noise(PUFF[1] - PUFF[0] - 0.3, 0.12, lp=0.05, seed=21), 0.15, 0.4), PUFF[0] + 0.3)   # ふーっ
    put(sweep(300, 160, 0.12, 0.15, decay=0.06), HEAD_T + 0.45); put(fade(noise(0.08, 0.15, lp=0.2, seed=22), 0.005, 0.06), HEAD_T + 0.45)   # ころっ
    put(sweep(1400, 2200, 0.15, 0.05, decay=0.08), PICK[1])                                    # きらっ（種がとれた）
    put(fade(noise(0.05, 0.08, lp=0.3, seed=25), 0.003, 0.04), SEED[1])                         # ぽとっ
    put(fade(noise(0.25, 0.08, lp=0.1, seed=23), 0.02, 0.15), SEED[2])                       # 土をかける
    put(fade(noise(0.3, 0.1, lp=0.08, seed=24), 0.02, 0.2), SIT_T + 0.3)                      # すとん
    for k, t0 in enumerate(BUD_T): put(sweep(700 + 200 * k, 1300 + 200 * k, 0.12, 0.1, decay=0.08), t0)   # ぽん、ぽん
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
                        os.path.join(OUTDIR, 'ep13_つくりかた.mp4')], check=True)
        print('done')
