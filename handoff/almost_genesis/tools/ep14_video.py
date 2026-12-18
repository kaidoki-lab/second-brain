"""14話目「よる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep14_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep14_render.py（静止画シート v2、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  夜の岩かげ。蛇が天井からにゅるっ → アダモに耳うち → え？ → アダモがイヴルに耳うち → え？ → ちょっとだけ、なら
  → 外から岩（ガシャン、ギシギシ、ゆれ、湯気、花びら）→ 中をのぞこうと寄る → 蛇の顔が横から画面いっぱい「ここから先は、見せられない」
  → 黒い幕 → 朝。つかれた → つぼみがふくらむ → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep14_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 4.2, '02': 6.6, '07': 10.0, '03': 12.0, '04': 14.0, '05': 26.2, '06': 31.6}
WHO = {'01': 'S', '02': 'A', '07': 'A', '03': 'E', '04': 'E', '05': 'S', '06': 'A'}
TXT = {'02': '……え？', '03': '……え？', '04': '……ちょっとだけ、なら', '06': '……つかれた'}   # 01、07 は耳うち（文字は「ごにょごにょ」）。05 は大きな蛇の顔から
WHISPERS = ('01', '07')
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
DOWN = (2.0, 3.4); WHIS = (3.8, 6.0); UP = (7.6, 8.6)          # 蛇：天井から降りる、耳うち、もどる
LEAN_T = (9.2, 9.6); WHIS2 = (9.8, 11.6)                        # アダモがイヴルに耳うち
DARK1 = (17.6, 18.2); OUT_T = 18.2                              # ふたりは奥へ（暗転）→ 外の画
SHAKE = (19.2, 25.7); STEAM_T = (19.4, 20.4); PET_T = (20.5, 21.3)
PEEK = (23.6, 25.6); POP = (25.7, 25.95); CURT = (29.6, 30.3)  # のぞこうと寄る → 蛇の顔 → 黒い幕
MORN_T = 30.9; BUD_T = (33.6, 34.0)                             # 朝、つぼみがふくらむ
BGM_TAIL = 3.0
BGM_START = max(VO['06'] + VLEN['06'] * SPEED, BUD_T[1] + 1.4) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
STEXT = (VO['05'], VO['05'] + VLEN['05'] * SPEED + 0.8, '……ここから先は、見せられない')

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.6
def lerpcam(a, b, u):
    z = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * u)
    return (z, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
def cam_at(t):
    if t >= MORN_T: return ZR14
    if t >= OUT_T: return lerpcam(ZOUT14, ZPEEK14, key([(PEEK[0], 0.0), (PEEK[1], 1.0)], t))
    return lerpcam(ZR14, ZH14, key([(UP[1], 0.0), (UP[1] + 0.6, 1.0)], t))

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
AENV, EENV, SENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AES')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)

def adamo_state(t):
    talk = env(AENV, t)
    if t >= MORN_T:                                                    # 朝：ぐったり
        kw = A('konwaku', rot=-12 + 2 * math.sin(t * 0.9), dy=0.01)
        kw['dy'] -= 0.006 * talk * abs(math.sin(t * 16)); return kw
    lean = win(t, LEAN_T[0], WHIS2[1], 0.4)
    kw = A('futsu', rot=2.0 * math.sin(t * 1.3) + 10 * lean - 6 * win(t, WHIS[0], WHIS[1], 0.3), dx=0.03 * lean)
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    if VO['02'] <= t < LEAN_T[0]: kw['expr'] = 'odoroki'
    if VO['04'] <= t: kw['expr'] = 'konwaku'
    return kw

def eve_state(t):
    talk = env(EENV, t)
    if t >= MORN_T:
        b = lambda t0, v: key([(t0, 1.0), (t0 + 0.18, v + 0.25), (t0 + 0.45, v)], t) if t >= t0 else 1.0
        return E('uttori', blush=0.6, tilt=-6 + 4 * math.sin(t * 1.1), buds=(b(BUD_T[0], 1.6), b(BUD_T[1], 1.4)), **SIT_E)
    kw = E('futsu', tilt=6 * math.sin(t * 1.25 + 0.6), **SIT_E)
    kw['dy'] = kw.get('dy', 0.0) - 0.006 * talk * abs(math.sin(t * 17))
    if VO['03'] <= t:
        kw.update(expr='odoroki', blush=min(1.0, (t - VO['03']) / 0.3))
    if VO['04'] - 0.3 <= t:
        w = min(1.0, (t - VO['04'] + 0.3) / 0.4); kw.update(expr='akire', blush=1.0, tilt=kw['tilt'] * (1 - w) - 14 * w)
    return kw

def snake_kw_at(t):
    e = key([(DOWN[0], 0.0), (DOWN[1] - 0.3, 1.06), (DOWN[1], 1.0), (UP[0], 1.0), (UP[1], 0.0)], t)
    if e <= 0.01 or t >= UP[1]: return None
    lean = win(t, WHIS[0], WHIS[1], 0.3)
    return dict(**snake_rock(e, t, lean), expr='warudakumi', tongue=0.7 if math.sin(t * 4.3) > 0.85 else 0.0)

def scene_state(t):
    """set14 に渡すもの"""
    if t >= MORN_T: return dict(D=DOLLHEAD, NI=0.0, MO=1.0)
    if t >= OUT_T:
        st = key([(STEAM_T[0], 0.0), (STEAM_T[1], 1.0)], t); pe = key([(PET_T[0], 0.0), (PET_T[1], 1.0)], t)
        return dict(D=DOLLHEAD, IN=1.0, ST=st, PE=pe)
    wh = (0.24, 0.555) if WHIS[0] <= t < WHIS[1] else ((0.42, 0.40) if WHIS2[0] <= t < WHIS2[1] else None)
    return dict(D=DOLLHEAD, WH=wh)

def shake_rock(t):
    """ゆっさゆっさ（岩だけ横にゆれる）。ガシャンのところで強く"""
    if not (SHAKE[0] <= t < POP[0]): return 0.0
    ph = (t - SHAKE[0]) % 0.7
    return 0.006 * math.sin(t * 9) + 0.012 * math.exp(-ph / 0.12) * math.sin(ph * 60)

def blackout(t):
    if DARK1[0] <= t < OUT_T: return min(1.0, (t - DARK1[0]) / (DARK1[1] - DARK1[0]))
    if OUT_T <= t < OUT_T + 0.5: return 1 - (t - OUT_T) / 0.5
    if CURT[1] <= t < MORN_T: return 1.0
    if MORN_T <= t < MORN_T + 0.6: return 1 - (t - MORN_T) / 0.6
    return 0.0

def make_frame(n):
    global ROCK_CX, ROCK_H
    t = n / FPS * SPEED
    set14(**scene_state(t)); z = cam_at(t)
    if OUT_T <= t < MORN_T:
        ROCK_CX, ROCK_H = OUT_CX + shake_rock(t), OUT_H
        im = compose14(zoom=z, t=t, eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0), wide=OUT_WIDE, glow=0.0, mood='heijou').convert('RGBA')
        if t >= POP[0]:
            u = min(1.0, (t - POP[0]) / (POP[1] - POP[0])); e = 1 - (1 - u) ** 3 + 0.05 * math.sin(min(1.0, (t - POP[1]) / 0.3) * math.pi) * (t > POP[1])
            talk = env(SENV, t)
            r = put_bigsnake(im, e, t, tongue=0.7 if (math.sin(t * 4.3) > 0.85 and talk < 0.1) else 0.0)
            s0, s1, txt = STEXT
            if r and s0 <= t < s1:
                a = min(1.0, (t - s0) / 0.1, (s1 - t) / 0.2)
                lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, (min(r[0][0], FW * 0.75), r[0][1]), max(r[1], FH * 0.22), size=0.06)
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
            jx = 8 * math.sin(t * 60) * max(0.0, 1 - (t - POP[0]) / 0.4)
            if abs(jx) > 0.3: im = im.transform(im.size, Image.AFFINE, (1, 0, jx, 0, 1, 0))
        c = key([(CURT[0], 0.0), (CURT[1], 1.0)], t)
        if c > 0: ImageDraw.Draw(im).rectangle((0, 0, FW, int(FH * c)), fill=(8, 6, 10, 255))
    else:
        ROCK_CX, ROCK_H = 0.555, 1.05
        im = compose14(zoom=z, t=t, snake_kw=snake_kw_at(t), eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=0.0, mood='heijou').convert('RGBA')
        ma, me = LAST
        _, T = zoom_to(Image.new('RGBA', (8, 8)), *z); ma, me = T(ma), T(me)
        bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
        cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
        for t0, t1, who, txt in BTEXTS:
            m = {'A': ma, 'E': me}[who]
            if t0 <= t < t1 and m:
                a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
                lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    b = max(blackout(t), 1 - t / FADE_IN if t < FADE_IN else 0.0)
    if b > 0: im = Image.blend(im.convert('RGB'), Image.new('RGB', im.size, (8, 6, 10)), min(1.0, b))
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
    for k in range(int(CURT[1] * 3)):                                                      # 夜：虫の声（蛇の顔が出たら止まる）
        t0 = 0.15 + k * 0.33 + 0.05 * (k % 3)
        if POP[0] - 0.2 <= t0 < POP[0] + 2.5: continue
        put(np.sin(2 * np.pi * 4200 * np.arange(int(SR * 0.05)) / SR) * np.hanning(int(SR * 0.05)) * 0.012, t0)
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * (tt < CURT[1])   # 夜風
    for t0, t1 in (DOWN, UP):                                                               # しゅるしゅる
        for k in range(int((t1 - t0) / 0.18)): put(fade(noise(0.14, 0.05, lp=0.2, seed=40 + k), 0.03, 0.06), t0 + k * 0.18)
    k = 0; t0 = SHAKE[0]
    while t0 < POP[0] - 0.1:                                                                # ガシャン（ゆれ）と、ギシ…ギシ…
        g = 0.6 if t0 > PEEK[0] else 1.0
        put(fade(noise(0.18, 0.10 * g, lp=0.35, seed=80 + k), 0.003, 0.12), t0)
        for h in (1800, 2650, 3900): put(np.sin(2 * np.pi * h * np.arange(int(SR * 0.25)) / SR) * np.exp(-np.arange(int(SR * 0.25)) / SR / 0.06) * 0.02 * g, t0)
        cr = sweep(380, 300, 0.30, 0.05 * g) * (1 + 0.5 * np.sign(np.sin(np.arange(int(SR * 0.30)) / SR * 2 * np.pi * 38)))
        put(fade(cr, 0.03, 0.08), t0 + 0.35)
        t0 += 0.7; k += 1
    put(fade(noise(0.25, 0.12, lp=0.08, seed=77), 0.01, 0.15), POP[0])                     # しゅばっ（飛び出す）
    put(sweep(180, 90, 0.18, 0.25, decay=0.06), POP[1])                                     # どん
    put(fade(noise(0.5, 0.05, lp=0.1, seed=78), 0.05, 0.3), CURT[0])                        # 幕
    for k in range(5):                                                                      # 朝：小鳥
        t0 = MORN_T + 0.4 + k * 0.55 + 0.1 * (k % 2)
        put(sweep(3200, 4200, 0.07, 0.03, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.025, decay=0.04), t0 + 0.11)
    for k, t0 in enumerate(BUD_T): put(sweep(700 + 200 * k, 1300 + 200 * k, 0.12, 0.1, decay=0.08), t0)   # ぷくっ、ぷくっ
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
                        os.path.join(OUTDIR, 'ep14_よる.mp4')], check=True)
        print('done')
