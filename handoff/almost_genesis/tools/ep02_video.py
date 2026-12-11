"""2話目「つちから」の完成動画を作る（1080x1920、24fps、1.5倍速で約26秒）。
使い方: python ep02_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵の部品は ep02_render.py（静止画シート、承認済み）をそのまま使う。台本の秒で書き、動画は --speed の速さで進む。
  ゴッドン：声の大きさで光が明るくなり、セリフが1文字ずつ出る（1話目と同じ）。アダモ：しゃべる間、体がはずむ。フキダシ
  音：声フォルダの 01〜13.wav、コードで作る効果音、最後の約7秒だけBGM。音量は −16 LUFS をめざす
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep02_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 39.0

# ---- 台本（秒） ----
VO = {'01': 0.5, '02': 3.8, '03': 6.1, '04': 8.4, '05': 10.9, '06': 13.4,
      '08': 20.0, '09': 21.6, '10': 26.8, '11': 28.8, '12': 30.6, '13': 35.4}
ADAMO_LINES = {'08', '10', '11'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
# 終わりの音楽：最後のセリフが終わるまで待ってから「ドン！」→ 激しい曲（2026-12-11 まろさん「ギリギリまでまってから」）。
# 曲のぶん（BGM_TAIL 秒、動画の秒）だけ動画をのばす。END はここで決め直す
BGM_TAIL = 3.0
BGM_START = (VO['13'] + VLEN['13'] * SPEED) / SPEED + 0.12     # 動画の秒
END = (BGM_START + BGM_TAIL) * SPEED

# ゴッドンの文字：（出る秒, 消える秒, 行, 気分, 大きさ）
GTEXTS = [
    (0.5, 3.5, [('世界づくりの', 0.33), ('つづきである', 0.41)], 'heijou', 0.075),
    (3.8, 5.7, [('空、あれ', 0.56)], 'yorokobi', 0.09),
    (6.1, 8.0, [('陸、あれ', 0.56)], 'yorokobi', 0.09),
    (8.4, 10.3, [('草、あれ', 0.56)], 'yorokobi', 0.09),
    (10.9, 13.1, [('……つかれたのである', 0.40)], 'fuman', 0.075),
    (13.4, 15.7, [('手伝いをつくるのだ', 0.40)], 'tokui', 0.075),
    (21.6, 26.4, [('神である。', 0.30), ('おまえは世界の', 0.37), ('つづきをつくるのだ', 0.44)], 'tokui', 0.07),
    (30.6, 34.4, [('それは、', 0.33), ('さっきつくった草である', 0.41)], 'konwaku', 0.07),
    (35.4, END, [('……仕様である', 0.40)], 'heijou', 0.075),
]
# アダモのフキダシ：（出る秒, 消える秒, 文字）
ATEXTS = [(20.0, 21.4, '……だれ？'), (26.8, 28.3, 'はらへった'), (28.8, 30.4, 'うまい！')]

MOODLINE = [(0, 'heijou'), (3.6, 'yorokobi'), (10.5, 'fuman'), (13.2, 'tokui'), (15.7, 'yorokobi'),
            (19.1, 'heijou'), (21.4, 'tokui'), (30.4, 'konwaku'), (34.6, 'heijou')]
def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
GLOW = [(0, 1.0), (10.5, 1.0), (11.0, 0.65), (13.0, 0.65), (13.4, 1.0), (34.5, 1.0), (35.2, 0.8), (END, 0.8)]
WHITE_K = [(0, 0.9), (3.8, 0.9), (4.8, 0.0), (END, 0)]
SKY_K = [(0, 0), (4.0, 0), (5.0, 1), (END, 1)]
LAND_K = [(0, 0), (6.3, 0), (7.3, 1), (END, 1)]
# 機構：つくるたびにポンと出て、引っこむ
EMERGE = [(0, 0), (3.6, 0), (3.85, 1), (5.6, 1), (5.85, 0.25), (6.0, 0.25), (6.2, 1), (7.9, 1), (8.1, 0.25), (8.25, 0.25),
          (8.45, 1), (10.2, 1), (10.7, 0), (15.8, 0), (16.3, 1), (18.6, 1), (19.1, 0), (END, 0)]
def mech_at(t): return 'mech_6_hoshutsu' if 15.8 <= t < 19.1 else 'mech_3_tosshutsu'
SPROUT_T = [8.6, 8.8, 9.0, 9.2, 9.4, 9.6, 9.8]   # 芽が1本ずつ生える秒
MOUND = [(0, 0), (16.3, 0), (18.6, 1.0), (END, 1.0)]
BIRTH = 19.2   # 土のかたまりがアダモになる秒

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
GENV = _env([k for k in VO if k not in ADAMO_LINES]); AENV = _env([k for k in VO if k in ADAMO_LINES])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    """アダモの表情と手足。（kw, sx, sy, dy）"""
    if t < BIRTH: return None
    u = t - BIRTH
    limbs = min(1.0, u / 0.4)
    pop = 1 + 0.18 * math.exp(-u * 5) * math.sin(u * 22)        # 生まれた時のぷるん
    talk = env(AENV, t)
    sx, sy = pop * (1 + 0.04 * talk), (2 - pop) * (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))   # 呼吸
    dy = -0.012 * talk * abs(math.sin(t * 18))
    kw = dict(expr='odoroki', limbs=limbs, face=u > 0.5)
    if t >= 21.4: kw['expr'] = 'futsu'
    if t >= 26.4:   # はらへった：芽のほうへ手をのばす
        r = min(1, (t - 26.4) / 0.3); kw.update(expr='hoshigaru', armR=(-80 * r, 0, 0), armL=(-80 * r, 0, 0))
    if t >= 28.4:   # 食べる：両手を上げて大笑い、口に芽
        r = min(1, (t - 28.4) / 0.25); kw.update(expr='oowarai', armR=(-80 - 70 * r, -10 * r, 0), armL=(-80 - 70 * r, -10 * r, 0), hand='hand_fist', munch=t < 30.6)
    if t >= 30.4:
        r = min(1, (t - 30.4) / 0.4); kw.update(armR=(-150 * (1 - r), -10 * (1 - r), 0), armL=(-150 * (1 - r), -10 * (1 - r), 0))
    if t >= 34.6: kw['expr'] = 'futsu'
    return kw, sx, sy, dy

VK = {v: k for k, v in VO.items()}
def glow_text_upto(im, text, k, col, y, size, t):
    f = ImageFont.truetype(FONT, int(W * size)); dd = ImageDraw.Draw(im)
    w = dd.textlength(text, font=f); sub = text[:k]; ws = dd.textlength(sub, font=f); off = (w - ws) / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); glow_text(lay, sub, col, y=y, size=size, t=t)
    im.alpha_composite(lay.transform(lay.size, Image.AFFINE, (1, 0, off, 0, 1, 0)) if off >= 0.5 else lay)

def draw_god_texts(im, t):
    global W, H
    W0, H0 = W, H; W, H = FW, FH
    try:
        for t0, t1, lines, mood, size in GTEXTS:
            if not (t0 <= t < t1): continue
            a = min(1.0, (t - t0) / 0.18, (t1 - t) / 0.25)
            full = ''.join(l for l, _ in lines); dur = VLEN[VK[t0]] * SPEED * 0.85 if t0 in VK else 0.01
            n = int(np.clip((t - t0) / dur * len(full) + 1, 0, len(full)))
            pop = 1.0 + 0.12 * max(0.0, 1 - (t - t0) / 0.25) if size >= 0.09 else 1.0
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            for txt, y in lines:
                k = n - before; before += len(txt)
                if k > 0: glow_text_upto(lay, txt, min(k, len(txt)), C(mood), y, size * pop, t)
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    finally:
        W, H = W0, H0

def make_frame(n):
    t = n / FPS * SPEED
    cur, prev, since = moods_at(t)
    em = key(EMERGE, t); act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.7 if em > 0.9 else 0))
    gl = key(GLOW, t) * (1 + 0.55 * env(GENV, t)); wh = key(WHITE_K, t); sky = key(SKY_K, t); land = key(LAND_K, t)
    def god(mood):
        bg = world_bg(sky, land)
        im = scene(t, bg, mood, mech_at(t), em, act, glow=gl, white=wh)
        if sky > 0 and wh < 1:
            cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
            g = glow_body(t, mood, cx, cy, R) * GLOW_GAIN * gl
            tint = np.clip(g.mean(-1, keepdims=True) * 1.6, 0, 1) * 0.55 * min(1.0, sky) * (1 - wh)
            arr = np.array(im.convert('RGB')).astype(np.float32)
            im = Image.fromarray(np.clip(arr * (1 - tint) + np.array(MOODS[mood]['col'], np.float32) * tint, 0, 255).astype(np.uint8))
        return im.convert('RGB')
    im = god(cur)
    if prev and since < 0.35 and prev != cur: im = Image.blend(god(prev), im, since / 0.35)
    im = im.resize((FW, FH), Image.BICUBIC).convert('RGBA')
    grow = [0 if t < st else min(1.0, (t - st) / 0.18) * (1 + 0.25 * math.exp(-(t - st) * 8)) for st in SPROUT_T]
    sprouts(im, 7, grow, eaten=t >= 28.4)
    m = key(MOUND, t)
    if t < BIRTH and m > 0.01:
        put_adamo(im, mound=m, sx=1 + 0.05 * math.sin(t * 14) * (t > 16.3))   # こねられてぷるぷる
    st = adamo_state(t); mouth = None
    if st:
        kw, sx, sy, dy = st; munch = kw.pop('munch', False)
        mouth = put_adamo(im, sx=sx, sy=sy, dy=dy, **kw)
        if munch:
            w = int(FW * 0.06); sp = SP.resize((w, int(SP.height * w / SP.width)), Image.LANCZOS).rotate(70 + 8 * math.sin(t * 20), expand=True, resample=Image.BICUBIC)
            im.alpha_composite(sp, (int(mouth[0][0] - sp.width * 0.15), int(mouth[0][1] - sp.height * 0.55)))
    draw_god_texts(im, t)
    for t0, t1, txt in ATEXTS:
        if t0 <= t < t1 and mouth:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, mouth[0], mouth[1])
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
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
    # 白い世界のかすかな高い音 → 空ができたら風の音
    hum = (np.sin(2 * np.pi * 660 * tt) + np.sin(2 * np.pi * 990 * tt)) * 0.008 * np.interp(tt, [0, 0.5, 3.8, 4.8], [0, 1, 1, 0])
    wind = noise(END, 0.05, lp=0.004, seed=9) * np.interp(tt, [0, 4.2, 5.2, END], [0, 0, 1, 1]) * (0.7 + 0.3 * np.sin(tt * 0.9)); mix += hum + wind
    for t0 in (3.6, 6.0, 8.3, 15.8):   # 機構がポン
        put(sweep(300, 900, 0.09, 0.3, decay=0.04), t0); put(tone(620, 0.4, 0.08, decay=0.1), t0 + 0.03)
    for t0 in (5.6, 7.9, 10.2, 18.6):   # 引っこむシュッ
        put(noise(0.25, 0.25, lp=0.3, seed=int(t0 * 10)) * np.linspace(1, 0, int(SR * 0.25)), t0)
    put(fade(noise(1.2, 0.3, lp=0.05, seed=3), 0.5, 0.5) * np.linspace(0.3, 1, int(SR * 1.2)), 4.0)   # 空がひろがる
    put(fade(noise(1.2, 0.5, lp=0.003, seed=4), 0.2, 0.5), 6.3)                                      # 陸がせり上がる
    for k, t0 in enumerate(SPROUT_T): put(sweep(500 + 60 * k, 1300 + 80 * k, 0.07, 0.18, decay=0.03), t0)   # 芽がぽこぽこ
    kn = noise(2.3, 0.4, lp=0.004, seed=6) * (0.5 + 0.5 * np.sin(np.arange(int(SR * 2.3)) / SR * 2 * np.pi * 5)); put(fade(kn, 0.2, 0.3), 16.3)   # こねる
    put(sweep(180, 620, 0.35, 0.25, decay=0.2), BIRTH)                                                # ぽよん
    for k in range(6): put(tone(1400 * 2 ** (k / 5), 0.3, 0.05, decay=0.1), BIRTH + 0.05 + k * 0.05)
    for k in range(3): put(fade(noise(0.08, 0.5, lp=0.5, seed=20 + k), 0, 0.05), 28.4 + k * 0.13)    # むしゃっ
    put(tone(330, 0.8, 0.05, attack=0.05, decay=0.3), 30.4); put(tone(311, 0.8, 0.05, attack=0.05, decay=0.3), 30.6)   # 困惑の間
    mix *= np.interp(tt, [0, END - 1.5, END], [1, 1, 0])
    if SPEED != 1.0:
        tmp, fast = path + '.bed.wav', path + '.bedfast.wav'
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={SPEED}', '-ar', str(SR), '-ac', '1', fast], check=True)
        with wave.open(fast) as w: mix = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
        os.remove(tmp); os.remove(fast)
        Lv = int(SR * END / SPEED); mix = np.pad(mix, (0, max(0, Lv - len(mix))))[:Lv].copy()
    # BGM：最後の約7秒（動画の秒）。激しいロックふう（2026-12-11 まろさん「全部激しいのにして」）。速めずに動画の秒で足す
    from bgm_hard import hard_bgm, duck
    BGM_ADD = (hard_bgm(BGM_TAIL, SR) * 0.55, BGM_START); pre = mix.copy()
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
                        os.path.join(OUTDIR, 'ep02_つちから.mp4')], check=True)
        print('done')
