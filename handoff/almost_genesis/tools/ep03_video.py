"""3話目「ふたりめ」の完成動画を作る（1080x1920、24fps、1.5倍速で約24秒）。
使い方: python ep03_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵の部品は ep03_render.py（静止画シート、承認済み）をそのまま使う。台本の秒で書き、動画は --speed の速さで進む。
  ゴッドン：声の大きさで光が明るくなり、セリフが1文字ずつ出る。アダモとイヴル：しゃべる間、体がはずむ。フキダシ
  音：声フォルダの 01〜12.wav、コードで作る効果音、最後の約7秒だけBGM。音量は −16 LUFS をめざす
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep03_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 36.0

# ---- 台本（秒） ----
VO = {'01': 0.6, '02': 4.0, '03': 6.4, '04': 9.8, '05': 12.6, '07': 18.8, '08': 22.2, '09': 24.8, '10': 26.8, '11': 29.4, '12': 31.6}
WHO = {'02': 'A', '05': 'A', '10': 'A', '07': 'E', '09': 'E', '11': 'E'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
# 終わりの音楽：最後のセリフが終わるまで待ってから「ドン！」→ 激しい曲（2026-12-11 まろさん「ギリギリまでまってから」）。
# 曲のぶん（BGM_TAIL 秒、動画の秒）だけ動画をのばす。END はここで決め直す
BGM_TAIL = 3.0
BGM_START = (VO['12'] + VLEN['12'] * SPEED) / SPEED + 0.12     # 動画の秒
END = (BGM_START + BGM_TAIL) * SPEED

GTEXTS = [
    (0.6, 3.8, [('ひとりでは、', 0.33), ('さびしかろう', 0.41)], 'heijou', 0.075),
    (6.4, 9.4, [('二号機を', 0.09), ('つくるのである', 0.15)], 'tokui', 0.075),
    (9.8, 11.8, [('材料は……', 0.12)], 'shiko', 0.075),
    (22.2, 24.6, [('神である', 0.33)], 'tokui', 0.075),
    (31.6, END, [('……なかよく', 0.30), ('するのである', 0.37)], 'konwaku', 0.075),
]
BTEXTS = [(4.0, 5.6, 'A', 'べつに'), (12.6, 14.0, 'A', 'あっ'), (18.8, 22.0, 'E', '……あんた、だれ？'),
          (24.8, 26.4, 'E', 'ふーん'), (26.8, 29.0, 'A', 'それ、かえして'), (29.4, 31.2, 'E', 'やだ')]

MOODLINE = [(0, 'heijou'), (5.9, 'tokui'), (9.6, 'shiko'), (12.2, 'yorokobi'), (18.2, 'heijou'), (22.0, 'tokui'),
            (24.6, 'heijou'), (31.4, 'konwaku')]
def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
GLOW = [(0, 1.0), (14.2, 1.0), (17.4, 1.5), (18.2, 1.0), (END, 1.0)]
EMERGE = [(0, 0), (6.0, 0), (6.3, 1), (17.6, 1), (18.2, 0), (END, 0)]
def mech_at(t): return 'mech_6_hoshutsu' if 14.2 <= t < 18.2 else 'mech_3_tosshutsu'
PULL = 12.3        # 腕が抜かれる秒
FLASH = 17.8       # 光ってイヴルが生まれる秒
ARM_PATH = [(12.3, (0.15, 0.78, 0, 0)), (13.0, (0.44, 0.52, -30, 0)), (14.2, (0.47, 0.49, 20, 0.2)), (15.4, (0.5, 0.45, 80, 0.8)), (17.6, (0.5, 0.45, 80, 1.0))]
def arm_at(t):
    if not (PULL <= t < FLASH): return None
    pts = ARM_PATH
    for (t0, a), (t1, b) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); v = [x + (y - x) * u for x, y in zip(a, b)]; break
    else: v = list(pts[-1][1])
    if t > 15.4: v[2] += (t - 15.4) * 140      # こねられてくるくる回る
    return dict(x=v[0], y=v[1], ang=v[2], glow=v[3])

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
GENV = _env([k for k in VO if k not in WHO]); AENV = _env([k for k, w in WHO.items() if w == 'A']); EENV = _env([k for k, w in WHO.items() if w == 'E'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    talk = env(AENV, t)
    sx, sy = 1 + 0.04 * talk, (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    dy = -0.012 * talk * abs(math.sin(t * 18))
    kw = dict(expr='oowarai', munch=True)
    if t < 5.8: sy *= 1 + 0.02 * math.sin(t * 16)          # もぐもぐ
    if t >= 2.0: kw['expr'] = 'futsu'
    if t >= 5.8: kw = dict(expr='futsu')
    if t >= 9.6: kw['expr'] = 'konwaku'
    if t >= PULL:
        kw = dict(expr='odoroki', arms='L')
        u = t - PULL; sx *= 1 + 0.08 * math.exp(-u * 6) * math.sin(u * 30)   # すぽっ、のはずみ
    if t >= 18.8: kw['expr'] = 'futsu'
    if t >= 26.5:
        r = min(1, (t - 26.5) / 0.3); kw.update(expr='naki', armL=(-80 * r, 0, 0))
    if t >= 31.2:
        r = min(1, (t - 31.2) / 0.4); kw['armL'] = (-80 * (1 - r), 0, 0)
    return kw, sx, sy, dy

def eve_state(t):
    if t < FLASH: return None
    u = t - FLASH
    pop = 1 + 0.15 * math.exp(-u * 5) * math.sin(u * 20)
    talk = env(EENV, t)
    sx, sy = pop * (1 + 0.03 * talk), (2 - pop) * (1 - 0.04 * talk) * (1 + 0.008 * math.sin(t * 2.7 + 1))
    dy = -0.008 * talk * abs(math.sin(t * 16))
    # フラフラ（2026-12-11 まろさん「イヴルはもっとフラフラしていてほしい」）：足もとから体ごとゆらゆら傾き、
    # 頭は逆に大きくかしげ、腕はぶらぶら、ひざも少し曲がる。周期の違う波を重ねて、規則的に見えないようにする
    rot = 6 * math.sin(t * 1.6) + 2.5 * math.sin(t * 2.9 + 1.2)
    tilt = 12 * math.sin(t * 1.25 + 0.6) - rot * 0.6
    dx = 0.012 * math.sin(t * 1.1 + 0.3)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    knee = lambda ph: (3 * math.sin(t * 1.6 + ph), 6 * max(0.0, math.sin(t * 1.6 + ph)), 0)
    kw = dict(expr='futsu', tilt=tilt, armR=swing(0), armL=swing(2.1), legR=knee(0), legL=knee(math.pi))
    if t >= 24.6: kw['expr'] = 'akire'
    if t >= 29.2: kw.update(expr='warudakumi', tilt=tilt - 8)
    return kw, sx, sy, dy, min(1.0, u / 0.15), rot, dx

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
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            for txt, y in lines:
                k = n - before; before += len(txt)
                if k > 0: glow_text_upto(lay, txt, min(k, len(txt)), C(mood), y, size, t)
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    finally:
        W, H = W0, H0

def make_frame(n):
    t = n / FPS * SPEED
    cur, prev, since = moods_at(t)
    em = key(EMERGE, t); act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.7 if em > 0.9 else 0))
    gl = key(GLOW, t) * (1 + 0.55 * env(GENV, t))
    def god(mood):
        im = scene(t, world_bg(1, 1), mood, mech_at(t), em, act, glow=gl, white=0)
        cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
        g = glow_body(t, mood, cx, cy, R) * GLOW_GAIN * gl
        tint = np.clip(g.mean(-1, keepdims=True) * 1.6, 0, 1) * 0.55
        arr = np.array(im.convert('RGB')).astype(np.float32)
        return Image.fromarray(np.clip(arr * (1 - tint) + np.array(MOODS[mood]['col'], np.float32) * tint, 0, 255).astype(np.uint8))
    im = god(cur)
    if prev and since < 0.35 and prev != cur: im = Image.blend(god(prev), im, since / 0.35)
    im = im.resize((FW, FH), Image.BICUBIC).convert('RGBA')
    sprouts(im, 7, 1.0, eaten=True)
    ma = me = None
    es = eve_state(t)
    if es:
        kw, sx, sy, dy, al, rot, dx = es; me = put_eve(im, sx=sx, sy=sy, dy=dy, alpha=al, rot=rot, dx=dx, **kw)
    kw, sx, sy, dy = adamo_state(t); munch = kw.pop('munch', False)
    ma = put_adamo(im, sx=sx, sy=sy, dy=dy, **kw)
    if munch:
        w = int(FW * 0.06); sp = SP.resize((w, int(SP.height * w / SP.width)), Image.LANCZOS).rotate(70 + 10 * math.sin(t * 16), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(sp, (int(ma[0][0] - sp.width * 0.15), int(ma[0][1] - sp.height * 0.55)))
    arm = arm_at(t)
    if arm: put_arm(im, **arm)
    if 14.2 <= t < FLASH + 1.2:
        amt = min(1.0, (t - 14.2) / 0.8) if t < FLASH else max(0.0, 1 - (t - FLASH) / 1.2)
        sparkles(im, 0.5 if t < FLASH else EVE_X, 0.45 if t < FLASH else 0.7, 0.12 if t < FLASH else 0.2, t, amt=amt)
    if abs(t - FLASH) < 0.6:   # ぱっと白く光る
        a = max(0.0, 1 - abs(t - FLASH) / 0.6) ** 1.5 * 0.85
        im = Image.blend(im, Image.new('RGBA', im.size, (255, 250, 235, 255)), a)
    draw_god_texts(im, t)
    for t0, t1, who, txt in BTEXTS:
        m = ma if who == 'A' else me
        if t0 <= t < t1 and m:
            a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); balloon(lay, txt, m[0], m[1])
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))     # 風
    for k in range(5): put(fade(noise(0.07, 0.4, lp=0.5, seed=30 + k), 0, 0.04), 0.4 + k * 0.55)   # もぐもぐ
    put(sweep(300, 900, 0.09, 0.3, decay=0.04), 6.0); put(tone(620, 0.4, 0.08, decay=0.1), 6.03)   # 機構がポン
    put(tone(392, 0.5, 0.05, decay=0.2), 10.2); put(tone(392, 0.5, 0.05, decay=0.2), 10.6)          # 考える間
    put(sweep(900, 250, 0.12, 0.35, decay=0.06), PULL); put(fade(noise(0.06, 0.4, lp=0.3, seed=7), 0, 0.03), PULL)   # すぽっ
    hm = tone(150, 3.3, 0.06, attack=0.5) * (1 + 0.5 * np.sin(np.arange(int(SR * 3.3)) / SR * 2 * np.pi * 7))
    hm *= np.linspace(0.4, 1.2, len(hm)); put(fade(hm, 0.2, 0.3), 14.2)                               # こねる
    kn = noise(3.3, 0.3, lp=0.004, seed=6) * (0.5 + 0.5 * np.sin(np.arange(int(SR * 3.3)) / SR * 2 * np.pi * 5)); put(fade(kn, 0.2, 0.3), 14.2)
    for k, f in enumerate((523, 659, 784, 1047, 1319)): put(tone(f, 1.2, 0.07, decay=0.4), FLASH - 0.05 + k * 0.04)   # ぱっ
    put(noise(0.3, 0.25, lp=0.3, seed=8) * np.linspace(1, 0, int(SR * 0.3)), 17.6)                    # 引っこむ
    put(sweep(300, 120, 0.6, 0.08, decay=0.4), 26.8)                                                  # しょんぼり
    put(tone(988, 0.15, 0.08, decay=0.05), 29.4); put(tone(740, 0.2, 0.08, decay=0.08), 29.52)       # やだ
    put(tone(330, 0.8, 0.05, attack=0.05, decay=0.3), 31.4); put(tone(311, 0.8, 0.05, attack=0.05, decay=0.3), 31.6)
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
                        os.path.join(OUTDIR, 'ep03_ふたりめ.mp4')], check=True)
        print('done')
