"""17話目「しごと」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep17_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep17_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  岩かげの前の地面。カインコが土をほる「ここ、ぼくのはたけ！」→ 芽がぽこぽこ「でた！」→ かかし（泥人形）がぽん
  → メェ → 羊がとことこ → すりすり「……ついてくる」→ 羊が芽をぱくっ「あっ」→「……ごめん」→ 間 →「……いいよ」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep17_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 6.6, '03': 16.2, '04': 21.2, '05': 24.8, '06': 30.0}
WHO = {'01': 'K', '02': 'K', '03': 'B', '04': 'K', '05': 'B', '06': 'K'}
TXT = {'01': 'ここ、ぼくのはたけ！', '02': 'でた！', '03': '……ついてくる', '04': 'あっ', '05': '……ごめん', '06': '……いいよ'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
DIG = (0.3, 3.8)                       # ほりかえす（土が飛ぶ）
POP = [(0.36, 4.8), (0.44, 5.2), (0.66, 5.6), (0.74, 6.0)]   # 芽が、ぽこ、ぽこ（x、出る秒）
DOLL_DROP = (8.4, 8.8)                 # かかしが、ぽん
MEE_T = 11.4                           # メェ
SHEEP_IN = (12.0, 14.8)                # 羊がとことこ来る
RUB = (15.0, 19.0)                     # すりすり
TO_SPR = (19.0, 19.8); EAT = (20.0, 20.7)   # 芽のところへ（口が芽の上）→ ぱくっ（芽がぬけて口の中へ）
CHEW = (20.7, 22.4)                    # もぐもぐ
ZOOM_E = (19.3, 19.8, 20.9, 21.15)     # 羊と芽に寄る → もどる（「あっ」の前）
SHEEP_MOUTH = (-0.147, -0.080)          # 羊の口（羊の足もと中心から、画面の割合。左向き）
EAT_X = 0.66                             # 2026-12-19 まろさん「食べる芽の位置をかえる」→ かかしのすぐ右の芽
BACK = (22.6, 23.4)                    # 羊がアベルンのところへもどる
BGM_TAIL = 3.0
BGM_START = (VO['06'] + VLEN['06'] * SPEED + 1.6) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]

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
KENV, BENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'KB')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))

DIRT_T = [DIG[0] + 0.42 * i for i in range(8)]
def dirt_at(t):
    out = []
    for i, t0 in enumerate(DIRT_T):
        u = (t - t0) / 0.7
        if 0 <= u <= 1:
            out.append((0.27 + (0.10 + 0.04 * (i % 3)) * u, 0.90 - 0.24 * 4 * u * (1 - u) + 0.04 * u, 0.016 + 0.004 * (i % 2)))
    return out
def sprouts_at(t):
    out = []
    for x, t0 in POP:
        s = lin(t, t0, t0 + 0.35); g = s * (1 + 0.3 * math.sin(math.pi * s))
        if x == EAT_X and t >= EAT[0] + 0.35: g = 0.0                    # ぬけた（口の中は eaten_at）
        out.append((x, g))
    return out
def sheep_at(t):
    if t < SHEEP_IN[0]: return {}
    walking = SHEEP_IN[0] <= t < SHEEP_IN[1] + 0.2 or TO_SPR[0] <= t < TO_SPR[1] or BACK[0] <= t < BACK[1]
    x = key([(SHEEP_IN[0], 1.12), (SHEEP_IN[1], 0.80), (TO_SPR[0], 0.80), (TO_SPR[1], EAT_X - SHEEP_MOUTH[0]), (BACK[0], EAT_X - SHEEP_MOUTH[0]), (BACK[1], 0.78)], t)
    feet = key([(SHEEP_IN[1], 0.975), (TO_SPR[0], 0.985), (TO_SPR[1], 0.975), (BACK[0], 0.975), (BACK[1], 0.985)], t)
    rot = 0.0
    if walking: feet -= 0.008 * abs(math.sin(t * 12)); rot += 4 * math.sin(t * 12)
    if RUB[0] <= t < RUB[1]: x += 0.012 * math.sin(t * 7) * win(t, RUB[0], RUB[1], 0.3); rot -= 6 * win(t, RUB[0], RUB[1], 0.3)
    rot += 10 * win(t, TO_SPR[1], EAT[0] + 0.35, 0.2)                             # 頭を下げて、芽をくわえる
    rot -= 6 * win(t, EAT[0] + 0.35, EAT[1] + 0.2, 0.15)                            # ぐいっと、ひっこぬく
    sy = 1 + 0.035 * math.sin((t - CHEW[0]) * 18) * win(t, CHEW[0], CHEW[1], 0.1)   # もぐもぐ
    return dict(x=x, feet=feet, flip=False, rot=rot, sy=sy)

def kid_state(t, who):
    talk = env(KENV if who == 'K' else BENV, t); i = 0 if who == 'K' else 1
    kw = dict(K17 if who == 'K' else B17); kw.update(rot=1.5 * math.sin(t * 2.1 + i), sy=1 + 0.01 * math.sin(t * 3 + i) + 0.04 * talk)
    if who == 'K':
        d = win(t, DIG[0], DIG[1], 0.25)
        kw['rot'] += d * (-14 + 6 * math.sin(t * 2 * math.pi / 0.42)); kw['sy'] *= 1 - 0.05 * d
        kw['feet'] -= 0.03 * abs(math.sin((t - VO['02']) * 8)) * win(t, VO['02'], VO['02'] + 0.9, 0.1)   # でた！ぴょん
        kw['feet'] -= 0.02 * abs(math.sin((t - DOLL_DROP[1]) * 8)) * win(t, DOLL_DROP[1], DOLL_DROP[1] + 0.8, 0.1)
        kw['sy'] *= 1 + 0.06 * win(t, VO['04'] - 0.1, VO['04'] + 0.6, 0.1)       # あっ
        kw['rot'] += 8 * win(t, VO['04'], VO['05'] + 1.0, 0.3)                    # 芽のほうを見る
        kw['rot'] -= 6 * win(t, VO['05'] + 1.0, VO['06'] - 0.2, 0.4)              # だまる
        kw['rot'] += 4 * win(t, VO['06'], 99, 0.4)                                # いいよ
    else:
        kw['feet'] -= 0.02 * abs(math.sin((t - DOLL_DROP[1]) * 8 + 1)) * win(t, DOLL_DROP[1], DOLL_DROP[1] + 0.8, 0.1)
        kw['rot'] += 8 * win(t, MEE_T, RUB[0], 0.3)                                # メェ？
        kw['rot'] -= (8 + 3 * math.sin(t * 5)) * win(t, RUB[0], RUB[1], 0.3)       # なでる
        kw['rot'] -= 12 * win(t, VO['05'] - 0.4, 99, 0.4)                          # ごめん
    return kw

def eaten_at(t, sh):
    """ぬかれた芽：口にくわえられて、もぐもぐでだんだん小さく"""
    if not (EAT[0] + 0.35 <= t < CHEW[1]) or not sh: return None
    mx, my = sh['x'] + SHEEP_MOUTH[0], sh['feet'] + SHEEP_MOUTH[1] + 0.02
    u = lin(t, EAT[0] + 0.35, EAT[1]); g = 1.0 - 0.9 * lin(t, CHEW[0], CHEW[1] - 0.2)
    return (EAT_X + (mx - EAT_X) * u, 0.91 + (my - 0.91) * u, g, -70 * u + 8 * math.sin(t * 18) * lin(t, CHEW[0], CHEW[0] + 0.2))
def zoom_e(t): return key([(ZOOM_E[0], 1.0), (ZOOM_E[1], 1.75), (ZOOM_E[2], 1.75), (ZOOM_E[3], 1.0)], t)
def doll_at(t):
    if t < DOLL_DROP[0]: return None
    u = lin(t, DOLL_DROP[0], DOLL_DROP[1]); bump = 0.012 * abs(math.sin((t - DOLL_DROP[1]) * 10)) * win(t, DOLL_DROP[1], DOLL_DROP[1] + 0.6, 0.05)
    rot = 6 * math.sin((t - DOLL_DROP[1]) * 9) * math.exp(-(t - DOLL_DROP[1]) * 2) if t > DOLL_DROP[1] else 0.0   # 頭がぐらっ、でも落ちない
    return DOLL17['feet'] - 0.30 * (1 - u * u) - bump, rot

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=dict(doll=None), NI=0.0, MO=0.0)
    KIDS.clear(); KIDS.update(K=kid_state(t, 'K'), B=kid_state(t, 'B')); BURST[0] = None
    FIELD[0] = 0.3 + 0.7 * lin(t, DIG[0], DIG[1]); SPROUTS[:] = sprouts_at(t); DIRT[:] = dirt_at(t)
    MEE[0] = (0.90, 0.80) if MEE_T <= t < MEE_T + 1.4 else None
    SHEEP17.clear(); SHEEP17.update(sheep_at(t)); EATEN17[0] = eaten_at(t, SHEEP17)
    d = doll_at(t); DOLL_ON[0] = d is not None
    if d: DOLL16.update(x=DOLL17['x'], feet=d[0]); set16(dict(mode='on', rot=d[1]), 0.0, False); NECK17[0] = 1.0
    im = compose17(zoom=Z17, t=t, glow=0.0, mood='heijou').convert('RGBA')
    zf = zoom_e(t)
    if zf > 1.001:                                                       # 羊と芽に寄る（ふきだしは出ない時間）
        cx, cy = FW * 0.74, FH * 0.86; w, h = FW / zf, FH / zf
        x0 = min(max(cx - w / 2, 0), FW - w); y0 = min(max(cy - h / 2, 0), FH - h)
        im = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((FW, FH), Image.LANCZOS)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        m, top = KID_LAST[who]; balloon(lay, txt, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=bs(txt))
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                 # 昼の風
    for k in range(3):                                                                        # 小鳥
        t0 = 9.0 + k * 0.7
        put(sweep(3200, 4200, 0.07, 0.025, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.02, decay=0.04), t0 + 0.11)
    for i, t0 in enumerate(DIRT_T):                                                           # ざくっ（ほる）
        put(fade(noise(0.09, 0.10, lp=0.15, seed=30 + i), 0.003, 0.06), t0)
    for x, t0 in POP:                                                                         # ぽこっ（芽）
        put(sweep(500, 1100, 0.08, 0.09, decay=0.04), t0 + 0.05)
    put(sweep(300, 150, 0.14, 0.16, decay=0.07), DOLL_DROP[1]); put(fade(noise(0.08, 0.12, lp=0.2, seed=77), 0.005, 0.06), DOLL_DROP[1])   # どすん（かかし）
    put(fade(sweep(520, 470, 0.55, 0.10) * (1 + 0.5 * np.sin(np.arange(int(SR * 0.55)) / SR * 2 * np.pi * 28)), 0.03, 0.2), MEE_T)       # メェ
    for k in range(int((SHEEP_IN[1] - SHEEP_IN[0]) / 0.26)):                                  # とことこ
        put(fade(noise(0.03, 0.04, lp=0.3, seed=50 + k), 0.002, 0.02), SHEEP_IN[0] + k * 0.26)
    for k in range(5): put(fade(noise(0.12, 0.03, lp=0.08, seed=60 + k), 0.03, 0.06), RUB[0] + 0.3 + k * 0.6)   # すりすり
    put(fade(noise(0.06, 0.10, lp=0.3, seed=69), 0.002, 0.04), EAT[0] + 0.3); put(sweep(900, 1500, 0.06, 0.07, decay=0.03), EAT[0] + 0.35)   # ぷちっ（ぬける）
    for k in range(int((CHEW[1] - CHEW[0]) / 0.35)): put(fade(noise(0.06, 0.08, lp=0.25, seed=70 + k), 0.003, 0.04), CHEW[0] + k * 0.35)   # もぐもぐ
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
                        os.path.join(OUTDIR, 'ep17_しごと.mp4')], check=True)
        print('done')
