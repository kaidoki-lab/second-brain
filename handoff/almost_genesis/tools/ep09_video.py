"""9話目「ばつ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep09_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep09_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  ずっと引きの画。ゴッドンが話すときは引き、蛇とアダモが話すときはカメラで寄る。
  ゴッドン（怒り）「へび。出てくるのである」→ 蛇が枝からおりてくる → 罰（はらばい）→「もともと、足ないけど」→ ちり → アダモ「ちり、うまい？」
  → アダモに罰（汗）→「あせ、でない」→ 紫にチカチカ「ばつは、あとで考えるのである」、殻を閉じる → 蛇がイヴルの耳もとで「ね。なんにも知らないのさ」→ ドン！
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep09_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 52.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 5.0, '03': 7.8, '04': 12.0, '05': 13.8, '06': 19.8, '07': 23.2, '08': 27.2, '09': 29.6, '10': 35.9,
      '11': 38.4, '12': 43.0}
WHO = {'01': 'G', '02': 'S', '03': 'G', '04': 'S', '05': 'G', '06': 'S', '07': 'G', '08': 'A', '09': 'G', '10': 'A', '11': 'G', '12': 'S'}
TXT = {'02': 'やあ。よんだかい？', '04': 'さあね', '06': 'もともと、足ないけど', '08': 'ちり、うまい？', '10': 'あせ、でない', '12': 'ね。なんにも知らないのさ'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {'01': ([('へび。', 0.09), ('出てくるのである', 0.15)], 0.075),
      '03': ([('おまえ、だれが', 0.09), ('つくったのである？', 0.15)], 0.065),
      '05': ([('ばつである。おまえは一生、', 0.09), ('はらばいで歩くのである', 0.15)], 0.06),
      '07': ([('……では、', 0.09), ('ちりを食べるのである', 0.15)], 0.065),
      '09': ([('アダモ！ おまえは汗を流して、', 0.09), ('土をたがやすのである', 0.15)], 0.055),
      '11': ([('……ばつは、', 0.09), ('あとで考えるのである', 0.15)], 0.065)}
SHAKE_T = {'01': 0.4, '05': 0.5, '09': 0.6}
DON = 46.0
BGM_TAIL = 3.0
BGM_START = max(VO['12'] + VLEN['12'] * SPEED, DON + 0.3) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = [(t0, t0 + max(1.2, VLEN[k] * SPEED + 0.6), k) for k, t0 in VO.items() if k in GT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6                               # 8話目の終わりからもどる
MOODLINE = [(0, 'ikari'), (7.5, 'shiko'), (13.2, 'ikari'), (22.6, 'konwaku'), (29.4, 'ikari'), (37.9, 'error'), (42.8, 'heijou')]
EMERGE = [(0, 0.0), (13.2, 0.0), (13.5, 1.0), (42.2, 1.0), (42.45, 0.0), (99, 0.0)]   # 罰のときに機構が出る → 最後にしまう
ANGRY = [13.2, 29.4]                         # 怒りの瞬間：赤く光って、画面がゆれる
FLICK = [(22.6, 23.2), (37.9, 42.2)]         # こまり（光がゆれる）、エラー（紫にチカチカ）
# カメラ：(秒, 寄り 0〜1)。寄る先は、蛇が話すときは ZS（蛇とふたり）、アダモが話すときは ZOOM（ふたり）
CAM = [(0, 0.0), (4.6, 0.0), (5.0, 1.0), (7.3, 1.0), (7.6, 0.0), (11.6, 0.0), (11.9, 1.0), (13.0, 1.0), (13.3, 0.0), (19.4, 0.0),
       (19.7, 1.0), (22.5, 1.0), (22.8, 0.0), (26.8, 0.0), (27.1, 1.0), (29.2, 1.0), (29.5, 0.0), (35.5, 0.0), (35.8, 1.0), (37.7, 1.0),
       (38.0, 0.0), (42.6, 0.0), (42.9, 1.0), (99, 1.0)]
def cam_target(t): return ZOOM if (26.0 <= t < 39.0) else ZS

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
AENV = _env([k for k, w in WHO.items() if w == 'A']); SENV = _env([k for k, w in WHO.items() if w == 'S']); GENV = _env([k for k, w in WHO.items() if w == 'G'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))


# ---- 立ち位置（ふたりはコートを着て、木の前に立ったまま） ----
BA, BE = BASE_A, BASE_E
def stand_kw(base): return depth(0.93, base, base)

def adamo_state(t):
    talk = env(AENV, t)
    kw = stand_kw(BA)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] = 2.0 * math.sin(t * 1.3)
    kw.update(expr='odoroki', coat=True, **A1)
    if 4.0 <= t < 13.2: kw['expr'] = 'futsu'
    if 13.2 <= t < 15.0: kw['expr'] = 'odoroki'
    if 15.0 <= t < 26.4: kw['expr'] = 'futsu'
    if 26.4 <= t < 29.4: kw['expr'] = 'hoshigaru'                 # ちり、うまい？
    if 29.4 <= t < 35.6: kw['expr'] = 'odoroki'
    if t >= 35.6: kw['expr'] = 'futsu'
    if 35.6 <= t < 38.0: kw['rot'] += 8 * min(1, (t - 35.6) / 0.3)   # 自分の体を見下ろす
    return kw

def eve_state(t):
    kw = stand_kw(BE)
    kw['sy'] *= 1 + 0.008 * math.sin(t * 2.7 + 1); kw['rot'] = 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    kw.update(expr='odoroki', tilt=8 * math.sin(t * 1.25 + 0.6), armR=swing(0), armL=swing(2.1), coat=COAT_E)
    if 4.0 <= t < 13.2: kw['expr'] = 'akire' if t >= 5.0 else 'futsu'
    if 13.2 <= t < 15.0: kw['expr'] = 'odoroki'
    if 15.0 <= t < 29.4: kw['expr'] = 'akire' if t >= 20.0 else 'futsu'
    if 29.4 <= t < 31.0: kw['expr'] = 'odoroki'
    if t >= 31.0: kw['expr'] = 'akire'
    if t >= 42.6:                                                  # 蛇のほうへ、じとっと
        r = min(1, (t - 42.6) / 0.4); kw['tilt'] = kw['tilt'] * (1 - r) - 10 * r
    return kw

SNAKE_IN = 4.0
SPATH = [(4.0, (0.60, 0.30)), (5.2, (0.46, 0.48)), (7.4, (0.46, 0.48)), (7.9, (0.45, 0.55)), (42.6, (0.45, 0.55)), (43.0, (0.71, 0.49)), (99, (0.71, 0.49))]
def snake_state(t):
    if t < SNAKE_IN: return None
    talk = env(SENV, t)
    hx = key([(a, p[0]) for a, p in SPATH], t); hy = key([(a, p[1]) for a, p in SPATH], t) - 0.006 * talk * abs(math.sin(t * 15))
    kw = dict(head=(hx, hy), expr='futsu', sway=0.6 + 0.6 * talk, head_rot=4 * math.sin(t * 1.7),
              tongue=0.7 if math.sin(t * 4.3) > 0.85 else 0.0)
    if 11.8 <= t < 13.2: kw.update(expr='warudakumi', head_rot=14)          # さあね
    if 19.6 <= t < 22.6: kw.update(expr='akire', sway=1.4)                   # もともと、足ないけど
    if 26.4 <= t < 29.4: kw['expr'] = 'odoroki'                              # ちり、うまい？
    if 36.0 <= t < 42.6: kw.update(expr='oowarai', sway=1.3)                # 笑う
    if t >= 42.6: kw.update(expr='warudakumi', tongue=0.7)                   # 耳もとで
    return kw

def snake_mouth(wide, c, T):
    """蛇の口とてっぺんを、引きの画・寄りに合わせて画面の座標に"""
    if not SN[0]: return None
    (mx, my), top = SN[0]
    cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH; tx = FW * TREE_WIDE_DX
    return T((((mx - cx) * wide + cx + tx, (my - cy) * wide + cy), (top - cy) * wide + cy))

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
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            for txt, y in lines:
                kk = n - before; before += len(txt)
                if kk > 0: glow_text_upto(lay, txt, min(kk, len(txt)), C(mood), y, size, t)
            if k in SHAKE_T:                                          # ふるえる（怒り）
                s = SHAKE_T[k]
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
    mech = 'mech_1_shuno' if t >= 42.2 else 'mech_4_kaiho'
    act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.8 if em > 0.9 else 0))
    hit = max([math.exp(-max(0.0, t - a) * 4) * (t >= a) for a in ANGRY] + [0.0])
    gl = 1.0 * (1 + 0.55 * env(GENV, t)) + 0.8 * hit
    for a, b in FLICK:
        if a <= t < b: gl *= 0.6 + 0.4 * (1 if math.sin(t * 23) + 0.6 * math.sin(t * 57) > 0 else 0)
    kwA, kwE, kwS = adamo_state(t), eve_state(t), snake_state(t)
    base = props9(kwS, t)
    def extra(lay, ma, me):
        base(lay, ma, me)
        if 26.6 <= t < 29.4: drool(lay, ma[0])                     # よだれ
    args = dict(glow=gl, mech=mech, emerge=em, active=act, adamo_kw=kwA, eve_kw=kwE, wide=0.5, red=0.35 * hit, extra=extra)
    im = compose7(t, cur, **args)
    if prev and since < 0.35 and prev != cur:
        im = Image.blend(compose7(t, prev, **args).convert('RGBA'), im.convert('RGBA'), since / 0.35)
    im = im.convert('RGBA'); ma, me = LAST
    c = key(CAM, t); Z = cam_target(t); z = 1 + (Z[0] - 1) * c
    im, T = zoom_to(im, z, 0.5 + (Z[1] - 0.5) * c, 0.5 + (Z[2] - 0.5) * c); ma, me = T(ma), T(me)
    ms = snake_mouth(0.5, c, T)
    draw_god_texts(im, t, cur)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        m = {'A': ma, 'E': me, 'S': ms}[who]
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    for a in ANGRY:                                                # 怒りで画面がゆれる
        if a <= t < a + 0.4:
            s = (a + 0.4 - t) / 0.4; im = shake(im, 12 * s * math.sin(t * 90), 9 * s * math.cos(t * 77))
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
    put(sweep(90, 60, 1.0, 0.25, decay=0.6), 0.6)                                               # ゴゴゴ（怒り）
    for k in range(6): put(fade(noise(0.12, 0.05, lp=0.2, seed=40 + k), 0.03, 0.06), SNAKE_IN + k * 0.2)   # しゅるしゅる（蛇がおりる）
    for a in ANGRY:
        put(sweep(110, 50, 0.6, 0.35, decay=0.3), a); put(fade(noise(0.3, 0.2, lp=0.05, seed=int(a)), 0, 0.2), a)   # ドッ（怒り）
    put(sweep(250, 700, 0.3, 0.2, decay=0.25), 13.3)                                              # にゅっ（機構）
    for k in range(5): put(sweep(900, 1300, 0.05, 0.06), FLICK[0][0] + k * 0.13)                # こまりの明滅
    put(fade(noise(0.06, 0.08, lp=0.3, seed=60), 0, 0.04), 27.0)                                 # じゅるっ
    for k in range(9): put(sweep(500, 300, 0.06, 0.07), FLICK[1][0] + k * 0.12)                 # エラー
    put(sweep(1500, 300, 0.2, 0.2, decay=0.12), 42.2); put(fade(noise(0.15, 0.3, lp=0.2, seed=76), 0, 0.1), 42.35)   # バッ（しまう）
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
                        os.path.join(OUTDIR, 'ep09_ばつ.mp4')], check=True)
        print('done')
