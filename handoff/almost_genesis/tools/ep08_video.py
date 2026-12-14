"""8話目「ふく」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep08_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep08_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  ずっと引きの画（ゴッドン左上、木は右下）。ゴッドンが話すときは引き、ふたりが話すときはカメラで寄る。
  木のうしろからのぞく → 出てくる → 機構が出る → ジェネっ！！（バケツ）→ ジェネっ！！（葉っぱ）→ ジェネっ！！（コート）
  → 「で、あんたは？」→ 紫にチカチカ → 殻をバッと閉じる → ドン！→ 終わりの音楽
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep08_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 1.2, '02': 4.7, '03': 6.0, '04': 11.0, '05': 12.4, '06': 13.6, '07': 16.0, '08': 17.8, '09': 19.6, '10': 21.0,
      '11': 22.6, '12': 27.2, '13': 30.1, '14': 34.2}
WHO = {'01': 'G', '02': 'E', '03': 'G', '04': 'G', '05': 'A', '06': 'G', '07': 'G', '08': 'E', '09': 'G', '10': 'A',
       '11': 'G', '12': 'E', '13': 'G', '14': 'E'}
TXT = {'02': 'ふく？', '05': '……くらい', '08': 'ちいさい', '10': '……あったかい', '12': '……で、あんたは？', '14': 'さっき、みるなって言った'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {'01': ([('……ふむ。', 0.09), ('服がいるのである', 0.15)], 0.075),
      '03': ([('着るものである。', 0.09), ('ちょっと、じぇねるのである', 0.15)], 0.065),
      '04': ([('ジェネっ！！', 0.12)], 0.085), '06': ([('……ちがったのである', 0.12)], 0.07), '07': ([('ジェネっ！！', 0.12)], 0.085),
      '09': ([('ジェネっ！！', 0.12)], 0.11), '11': ([('神の服である。', 0.09), ('ありがたく着るのである', 0.15)], 0.065),
      '13': ([('か、神は、', 0.09), ('はずかしくないのである', 0.15)], 0.065)}
DON = 39.3
BGM_TAIL = 3.0
BGM_START = max(VO['14'] + VLEN['14'] * SPEED, DON + 0.3) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = [(t0, t0 + max(1.2, VLEN[k] * SPEED + 0.6), k) for k, t0 in VO.items() if k in GT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6                               # 7話目の終わりからもどる
POPS = [11.0, 16.0, 19.6]                   # ジェネっ！！（バケツ、葉っぱ、コート）
BUCKET_T, LEAF_T, COATS_T = 11.15, 16.15, 19.85
MOODLINE = [(0, 'heijou'), (1.0, 'shiko'), (4.6, 'heijou'), (6.0, 'tokui'), (11.0, 'yorokobi'), (13.5, 'konwaku'), (19.4, 'yorokobi'),
            (22.4, 'tokui'), (26.9, 'heijou'), (29.9, 'konwaku'), (37.9, 'error')]
EMERGE = [(0, 0.0), (7.0, 0.0), (7.3, 1.0), (38.8, 1.0), (39.05, 0.0), (99, 0.0)]   # 機構がにゅっと出る → 最後にバッと閉じる
FLICK = [(30.0, 30.8), (37.9, 38.8)]        # あせり（光が明滅）、エラー（紫にチカチカ）
# カメラ：(秒, 寄り 0〜1)。1 のとき ZOOM（ふたりに1.7倍）。ゴッドンが話すときは引き、ふたりが話すときは寄る
CAM = [(0, 0.0), (11.25, 0.0), (11.6, 1.0), (13.3, 1.0), (13.55, 0.0), (16.2, 0.0), (16.5, 1.0), (19.1, 1.0), (19.35, 0.0), (20.3, 0.0),
       (20.6, 1.0), (22.2, 1.0), (22.45, 0.0), (26.9, 0.0), (27.1, 1.0), (29.7, 1.0), (29.95, 0.0), (33.9, 0.0), (34.1, 1.0), (37.7, 1.0),
       (37.95, 0.0), (99, 0.0)]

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
AENV = _env([k for k, w in WHO.items() if w == 'A']); EENV = _env([k for k, w in WHO.items() if w == 'E']); GENV = _env([k for k, w in WHO.items() if w == 'G'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

# ---- 木のうしろから出てくる（7話目と同じ道すじ。根っこのはしの外をまわる） ----
BA, BE = BASE_A, BASE_E
PATH_A = [(0, 0.40, 0.84), (5.6, 0.40, 0.84), (6.1, 0.10, 0.86), (6.6, 0.08, 0.93), (7.2, BA, 0.93), (99, BA, 0.93)]
PATH_E = [(0, 0.72, 0.84), (5.6, 0.72, 0.84), (6.1, 0.94, 0.86), (6.6, 0.95, 0.93), (7.2, BE, 0.93), (99, BE, 0.93)]
PEEK_ROT = [(0, 1.0), (5.6, 1.0), (6.1, 0.0), (99, 0.0)]
WALKING = [(5.6, 7.2)]
def walk_kw(t, path, base, rot_peek, ph):
    x = key([(a, b) for a, b, _ in path], t); feet = key([(a, c) for a, _, c in path], t)
    kw = depth(feet, x, base); kw['rot'] = rot_peek * key(PEEK_ROT, t)
    if any(a <= t < b for a, b in WALKING):
        s = math.sin(t * 11 + ph); kw['legR'] = (22 * s, 0, 0); kw['legL'] = (-22 * s, 0, 0); kw['dy'] -= 0.006 * abs(s)
    return kw, feet

def adamo_state(t):
    talk = env(AENV, t)
    kw, feet = walk_kw(t, PATH_A, BA, 25, 0.0)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] += 2.0 * math.sin(t * 1.3)
    kw.update(expr='konwaku', arms='L')
    if 4.6 <= t < 7.0: kw['expr'] = 'futsu'
    if 7.0 <= t < BUCKET_T: kw['expr'] = 'odoroki'
    if t >= BUCKET_T: kw['expr'] = 'futsu'
    if COATS_T <= t < COATS_T + 0.6: kw['expr'] = 'odoroki'
    if BUCKET_T <= t < BUCKET_T + 0.4: kw['sy'] *= 1 - 0.12 * math.sin(math.pi * (t - BUCKET_T) / 0.4)    # バケツがかぶさって、ぐしゃっ
    return kw, feet

def eve_state(t):
    talk = env(EENV, t)
    kw, feet = walk_kw(t, PATH_E, BE, -22, 1.3)
    kw['sx'] *= 1 + 0.03 * talk; kw['sy'] *= (1 - 0.04 * talk) * (1 + 0.008 * math.sin(t * 2.7 + 1))
    kw['dy'] += -0.008 * talk * abs(math.sin(t * 16)); kw['rot'] += 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    kw.update(expr='odoroki', tilt=8 * math.sin(t * 1.25 + 0.6), armR=swing(0), armL=swing(2.1))
    if 4.4 <= t < 6.0: kw['expr'] = 'futsu'
    if 6.0 <= t < 11.0: kw['expr'] = 'odoroki'
    if 11.0 <= t < 16.0: kw['expr'] = 'odoroki' if t < 12.0 else 'akire'
    if 16.0 <= t < COATS_T: kw['expr'] = 'akire'
    if COATS_T <= t < 27.0: kw['expr'] = 'futsu'
    if t >= 27.0:                                                 # ゴッドン（の機構）を見上げて、じとっと
        r = min(1, (t - 27.0) / 0.4); kw['expr'] = 'akire'; kw['tilt'] = kw['tilt'] * (1 - r) + 14 * r
    if t >= COATS_T: kw['coat'] = COAT_E
    return kw, feet

def leaf_at(t):
    """葉っぱ：上からひらひら落ちて、イヴルの腰の前へ → コートのときに地面へ"""
    if t < LEAF_T: return None
    if t < COATS_T:
        u = min(1.0, (t - LEAF_T) / 1.4); x = 0.66 + 0.05 * math.sin(u * 9) * (1 - u); y = 0.30 + (0.70 - 0.30) * u
        return ((x, y), 25 + 35 * math.sin(u * 9) * (1 - u), 1.8)
    u = min(1.0, (t - COATS_T) / 0.4)
    return ((0.66 + (0.80 - 0.66) * u, 0.70 + (0.92 - 0.70) * u * u), 25 + 55 * u, 1.8 - 0.2 * u)

def bucket_at(t):
    if t < BUCKET_T or t >= COATS_T: return False
    u = min(1.0, (t - BUCKET_T) / 0.25); return u * u

VK = {v: k for k, v in VO.items()}
def glow_text_upto(im, text, k, col, y, size, t):
    f = ImageFont.truetype(FONT, int(W * size)); dd = ImageDraw.Draw(im)
    w = dd.textlength(text, font=f); sub = text[:k]; ws = dd.textlength(sub, font=f); off = (w - ws) / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); glow_text(lay, sub, col, y=y, size=size, t=t)
    im.alpha_composite(lay.transform(lay.size, Image.AFFINE, (1, 0, off, 0, 1, 0)) if off >= 0.5 else lay)
def draw_god_texts(im, t, mood):
    global W, H
    W0, H0 = W, H; W, H = FW, FH
    try:
        for t0, t1, k in GTEXTS:
            if not (t0 <= t < t1): continue
            lines, size = GT[k]
            a = min(1.0, (t - t0) / 0.12, (t1 - t) / 0.25)
            full = ''.join(l for l, _ in lines); dur = VLEN[k] * SPEED * 0.85
            n = int(np.clip((t - t0) / dur * len(full) + 1, 0, len(full)))
            if k in ('04', '07', '09'): n = len(full)                 # ジェネっ！！は一気に
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            for txt, y in lines:
                kk = n - before; before += len(txt)
                if kk > 0: glow_text_upto(lay, txt, min(kk, len(txt)), C(mood), y, size, t)
            if k in ('04', '07', '09', '13'):                         # ふるえる
                s = 1.0 if k != '13' else 0.5
                lay = lay.transform(lay.size, Image.AFFINE, (1, 0, 6 * s * math.sin(t * 60), 0, 1, 4 * s * math.cos(t * 53)))
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    finally:
        W, H = W0, H0

def shake(im, ox, oy):
    z = 1.04; cx, cy = im.width / 2, im.height / 2
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx - cx / z + ox, 0, 1 / z, cy - cy / z + oy), Image.BICUBIC)

def make_frame(n):
    t = n / FPS * SPEED
    cur, prev, since = moods_at(t)
    em = key(EMERGE, t)
    pop = max([math.exp(-max(0.0, t - p) * 5) * (t >= p - 0.1) for p in POPS] + [0.0])
    mech = 'mech_1_shuno' if t >= 38.8 else ('mech_6_hoshutsu' if any(p - 0.1 <= t < p + 0.9 for p in POPS) else 'mech_4_kaiho')
    act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.8 if em > 0.9 else 0) + pop)
    gl = 1.0 * (1 + 0.55 * env(GENV, t)) + pop * (1.2 if t >= POPS[2] - 0.1 else 0.6)
    for a, b in FLICK:
        if a <= t < b: gl *= 0.6 + 0.4 * (1 if math.sin(t * 23) + 0.6 * math.sin(t * 57) > 0 else 0)
    kwA, fa = adamo_state(t); kwE, fe = eve_state(t)
    if t >= COATS_T: kwA = dict(kwA, coat=True)
    hide = fa < 0.905 and fe < 0.905
    args = dict(glow=gl, mech=mech, emerge=em, active=act, adamo_kw=kwA, eve_kw=kwE, hide=hide, wide=0.5,
                extra=props(bucket=bucket_at(t), coatA=t >= COATS_T, leaf=leaf_at(t)))
    im = compose7(t, cur, **args)
    if prev and since < 0.35 and prev != cur:
        im = Image.blend(compose7(t, prev, **args).convert('RGBA'), im.convert('RGBA'), since / 0.35)
    im = im.convert('RGBA'); ma, me = LAST
    c = key(CAM, t); z = 1 + (ZOOM[0] - 1) * c
    im, T = zoom_to(im, z, 0.5 + (ZOOM[1] - 0.5) * c, 0.5 + (ZOOM[2] - 0.5) * c); ma, me = T(ma), T(me)
    if COATS_T <= t < COATS_T + 0.5:                              # コートができた光
        im = Image.blend(im, Image.new('RGBA', im.size, (255, 245, 220, 255)), 0.6 * (1 - (t - COATS_T) / 0.5))
    draw_god_texts(im, t, cur)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        m = ma if who == 'A' else me
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    for p in POPS:                                                # ジェネっ！！で画面がゆれる
        if p <= t < p + 0.35:
            s = (p + 0.35 - t) / 0.35 * (1.4 if p == POPS[2] else 1.0); im = shake(im, 12 * s * math.sin(t * 90), 9 * s * math.cos(t * 77))
    if DON <= t < DON + 0.35:
        s = (DON + 0.35 - t) / 0.35; im = shake(im, 14 * s * math.sin(t * 90), 10 * s * math.cos(t * 77))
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
    mix += noise(END, 0.04, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                   # 風
    for k in range(5): put(fade(noise(0.05, 0.06, lp=0.3, seed=90 + k), 0, 0.03), 5.7 + k * 0.32)   # とことこ
    put(sweep(250, 700, 0.3, 0.2, decay=0.25), 7.0)                                               # にゅっ（機構）
    for k, p in enumerate(POPS):                                                                  # ジェネっ！！：ガシャガシャ → ポン！
        g = 1.4 if k == 2 else 1.0
        for j in range(4): put(fade(noise(0.06, 0.12 * g, lp=0.4, seed=100 + k * 10 + j), 0, 0.04), p - 0.45 + j * 0.1)
        put(sweep(250, 1000, 0.15, 0.25 * g, decay=0.12), p + 0.1); put(fade(noise(0.1, 0.2 * g, lp=0.3, seed=120 + k), 0, 0.07), p + 0.12)
    put(fade(noise(0.25, 0.35, lp=0.15, seed=130), 0, 0.15), BUCKET_T + 0.25); put(sweep(300, 120, 0.4, 0.25, decay=0.2), BUCKET_T + 0.25)   # ゴワン（バケツ）
    for j in range(3): put(sweep(2200, 1700, 0.12, 0.04, decay=0.08), LEAF_T + 0.2 + j * 0.45)              # ひらひら
    put(fade(noise(0.3, 0.25, lp=0.2, seed=131), 0, 0.2), COATS_T); put(tone(880, 0.6, 0.08, decay=0.3), COATS_T)   # ガシャン（コート）＋キラッ
    put(tone(1320, 0.5, 0.05, decay=0.3), COATS_T + 0.05)
    for k in range(6): put(sweep(900, 1300, 0.05, 0.06), FLICK[0][0] + k * 0.13)                # あせりの明滅
    for k in range(7): put(sweep(500, 300, 0.06, 0.07), FLICK[1][0] + k * 0.12)                 # エラー
    put(sweep(1500, 300, 0.2, 0.2, decay=0.12), 38.8); put(fade(noise(0.15, 0.3, lp=0.2, seed=76), 0, 0.1), 38.95)   # バッ
    put(sweep(120, 45, 0.6, 0.6, decay=0.25), DON); put(fade(noise(0.25, 0.25, lp=0.05, seed=77), 0, 0.2), DON)        # ドン！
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
        put(v, t0 / SPEED, 1.15 if k == '09' else 0.95)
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
                        os.path.join(OUTDIR, 'ep08_ふく.mp4')], check=True)
        print('done')
