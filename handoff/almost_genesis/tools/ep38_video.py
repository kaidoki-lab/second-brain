"""38話目「ははになる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep38_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep38_render.py（静止画シート v1、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  夜、ランプのあかりでよりそう → ランプがきえる → 朝、母の足もとに子「……うまれた」→ ログは _ だけ
  → 時間がとぶ（昼と夜がどんどん速く）、カインコが夢中で母を大きくする（狂喜）、子がふえる
  → 大きな母にもたれる、つるがつつむ「……もう、ひとりじゃない」→ 夜、赤い目がひらく → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep38_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 11.4, '02': 28.8}
WHO = {'01': 'K', '02': 'K'}
TXT = {'01': '……うまれた', '02': '……もう、ひとりじゃない'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
REACH = (1.4, 4.0)                      # 母のほうへ手をのばす
LAMP_OFF = (5.8, 6.6)                   # ランプがゆらいで、きえる
BLACK = (6.6, 8.8); DAY = 9.6           # まっ暗 → 朝
BABY_T = 9.9                            # 子がいる（ぴょこっ）
LOG_T = 15.4
MAD = (18.0, 27.0)                      # 時間がとぶ、夢中で母を大きくする
LEAN_T = 27.2                           # 大きな母にもたれる
WRAP = (31.2, 34.4)                     # つるがつつむ（まろさん「もう一人じゃないといったあとに そっと」）
NIGHT_T = (34.8, 35.8); EYE_T = (36.0, 36.6)
DON_T = 37.4
BGM_TAIL = 3.0
BGM_START = DON_T / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

FADE_IN = 0.6
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)

BIRTH = [MAD[0] + 1.5, MAD[0] + 3.4, MAD[0] + 4.8, MAD[0] + 5.9, MAD[0] + 6.8, MAD[0] + 7.4, MAD[0] + 7.9, MAD[0] + 8.3]   # 子がふえる時（だんだん速く）

def kids_at(t, many):
    out = []
    for k, (i, x, f, h, r, fl) in enumerate(many):
        b = BABY_T if k == 0 else BIRTH[k]
        if t < b: continue
        p = lin(t, b, b + 0.35); pop = 1 + 0.25 * math.sin(math.pi * p) * (p < 1)
        bob = 0.006 * abs(math.sin(t * (3 + k % 3) + k)); wob = 4 * math.sin(t * (2 + k % 2) + k * 1.3)
        out.append((i, x + 0.01 * math.sin(t * 0.7 + k), f - bob, h * min(1.0, 0.4 + p) * pop, wob, fl))
    return out

VINE_IMG = {}
def vine_img(k):
    """M-05 のつる（parts/mother_vine_1〜3.png）を、カインコの体にまきつくように、まん中を下へまげる"""
    if k not in VINE_IMG:
        src = Image.open(os.path.join(PARTS, f'mother_vine_{k + 1}.png')).convert('RGBA')
        w = int(FW * 0.66); h = int(src.height * w / src.width * 1.8); src = src.resize((w, h), Image.LANCZOS)   # 太めに
        A = int(FH * 0.022); a = np.array(src); out = np.zeros((h + A, w, 4), np.uint8)
        for x in range(w):
            dy = int(A * math.sin(math.pi * x / w)); out[dy:dy + h, x] = a[:, x]
        sh = Image.fromarray(out).getchannel('A').filter(ImageFilter.MaxFilter(5)); dark = Image.new('RGBA', sh.size, (55, 45, 25, 0)); dark.putalpha(sh)   # 暗いふちどりで、カインコのつると見分ける
        dark.alpha_composite(Image.fromarray(out)); VINE_IMG[k] = dark
    return VINE_IMG[k]
VINE_POS = ((0.69, -6), (0.76, 5), (0.83, -3))                         # (高さ, 回転)
def vines(im, u, t):
    """母のつるが、右（母のほう）からのびて、カインコをそっとつつむ（u 0〜1）"""
    if u <= 0: return
    for k, (y, r) in enumerate(VINE_POS):
        uk = min(1.0, max(0.0, u * 1.4 - 0.2 * k))
        if uk <= 0: continue
        img = vine_img(k); w = img.width; vis = int(w * uk)
        c = img.crop((w - vis, 0, w, img.height)); full = Image.new('RGBA', img.size); full.paste(c, (w - vis, 0))
        full = full.rotate(r + 1.0 * math.sin(t * 0.9 + k), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(full, (int(FW * 0.47 - full.width / 2), int(FH * y - full.height / 2)))

def scene_at(t):
    """compose38 に渡すものと、カインコのポーズ"""
    br = 0.5 + 0.5 * math.sin(t * 1.6)
    side = dict(SIDE, rot=-4 + 0.8 * math.sin(t * 1.2))
    if t < DAY:                                                             # 夜、よりそう → ランプがきえる
        r = sm(lin(t, *REACH)); pose = dict(TOUCH, armR=round(28 * r), elbowR=round(30 * r))
        la = 1.0 if t < LAMP_OFF[0] else max(0.0, 1 - lin(t, *LAMP_OFF)) * (0.6 + 0.4 * abs(math.sin(t * 23)))
        lamp = (LAMP[0], LAMP[1], la * (0.92 + 0.08 * math.sin(t * 9))) if la > 0 else None
        blk = sm(lin(t, LAMP_OFF[0] + 0.4, BLACK[0])) if t < BLACK[1] else 1 - sm(lin(t, BLACK[1], DAY))
        return dict(kids=dict(K=dict(K38['K'], rot=0.6 * math.sin(t * 1.1))), night=1.0, mother=side, mface=dict(face='hana', head=-6), lamp=lamp, black=min(1.0, blk)), pose, D_NIGHT
    if t < MAD[0]:                                                          # 朝、うまれた → ログ
        kf = 'odoroki' if t < VO['01'] + 1.6 else 'naki_warai'
        jump = math.exp(-(t - BABY_T - 0.4) * 5) * math.sin((t - BABY_T - 0.4) * 30) * 3 if t > BABY_T + 0.4 else 0
        lg = sm(lin(t, LOG_T, LOG_T + 0.3)) * (1 - sm(lin(t, MAD[0] - 0.4, MAD[0])))
        return dict(kids=dict(K=dict(K38['K'], rot=jump + 0.8 * math.sin(t * 1.3))), mother=side, mface=dict(face='hana', head=8), kids38=kids_at(t, MANY6), log=lg), dict(face=kf, head=10), D_WORK
    if t < LEAN_T:                                                          # 時間がとぶ：夢中で母を大きくする
        u = lin(t, *MAD); ph = (t - MAD[0]) * (0.55 + 2.2 * u)             # 昼と夜：だんだん速く
        night = round(0.5 - 0.5 * math.cos(ph * 2 * math.pi), 1) * 0.85
        hz = 3 + 9 * u                                                      # 手もだんだん速く
        sw = math.sin((t - MAD[0]) * hz)
        pose = dict(face='naki_warai' if math.sin((t - MAD[0]) * 1.3) > -0.3 else 'warai', armL=round(140 + 25 * sw), elbowL=round(40 + 20 * sw), armR=round(115 - 25 * sw), elbowR=round(60 - 20 * sw), head=round(-4 + 4 * sw))
        g = sm(lin(t, MAD[0] + 0.8, MAD[1] - 0.6))
        nest = (min(1.0, g * 3), 0.40 + 0.46 * g, 0.66 - 0.06 * g, 0.97 + 0.02 * g)
        bits = []
        for k in range(3):                                                  # 泥や部品を、母へなげつける
            p = ((t - MAD[0]) * hz / (2 * math.pi) + k / 3) % 1.0
            bits.append((('gear', 'leaf', 'turnip')[k], 0.36 + 0.22 * p, 0.62 - 0.12 * math.sin(math.pi * p) - 0.06 * k, 0.045, 360 * p))
        return dict(kids=dict(K=dict(K33, x=0.26, rot=2 * sw, feet=0.95 - 0.006 * abs(sw))), night=night, mother=dict(side, x=0.64), nest=nest, kids38=kids_at(t, MANY6), bits=bits), pose, D_WORK
    wr = sm(lin(t, *WRAP)); nt = sm(lin(t, *NIGHT_T))                       # もたれる → つるがつつむ → 夜、赤い目
    walk = sm(lin(t, LEAN_T, LEAN_T + 0.8))
    kd = dict(K33, x=0.26 + 0.20 * walk, rot=-10 * walk + 0.8 * math.sin(t * 1.2), feet=0.95 - 0.01 * abs(math.sin(t * 9)) * (walk < 1))
    face = 'naki_warai' if t < NIGHT_T[0] else 'futsu'
    eye = (0.10, 0.36, sm(lin(t, *EYE_T))) if t >= EYE_T[0] else None
    return dict(kids=dict(K=kd), night=round(nt, 2), mother=side, nest=(1.0, 0.86, 0.60, 0.99), kids38=kids_at(t, MANY6), eye=eye, wrap=wr), dict(face=face, head=-8), (D_WORK if nt < 0.5 else D_NIGHT)

def dolls_at(t, base):
    out = []
    for i, d in enumerate(base):
        sp = 0.35 + 0.12 * (i % 3); ph = t * sp + i * 1.9; amp = (0.10 if d['feet'] > 0.9 else 0.06) * (0.7 if t < DAY else 1.0)
        out.append(dict(d, x=d['x'] + amp * math.sin(ph), feet=d['feet'] - 0.004 * abs(math.sin(t * 8 + i)), rot=d.get('rot', 0) * 0.3 + 5 * math.sin(t * 8 + i)))
    return out

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; ROOF31[0] = 1.0; SNAKE30[0] = None
    g, pose, dl = scene_at(t); POSE32[0] = pose; DOLLS31[:] = dolls_at(t, dl)
    wr = g.pop('wrap', 0.0); eye = g.pop('eye', None); blk = g.pop('black', 0.0)
    im = compose38(ktext=tx.get('K'), t=t, **g)
    vines(im, wr, t)
    if eye: put_eye(im, *eye)
    im = im.convert('RGB')
    if blk > 0: im = Image.blend(im, Image.new('RGB', im.size, 'black'), blk)
    if t < FADE_IN:
        im = Image.blend(Image.new('RGB', im.size, 'black'), im, t / FADE_IN)
    im.save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))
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
    mix += noise(END, 0.025, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.7))                 # 屋根の下の、こもった風
    put(fade(noise(LAMP_OFF[0], 0.012, lp=0.3, seed=4), 0.5, 0.3), 0.0)                          # ランプのぱちぱち
    put(fade(noise(0.3, 0.04, lp=0.1, seed=5) + sweep(600, 200, 0.3, 0.01), 0.01, 0.2), LAMP_OFF[1] - 0.2)   # ふっ（きえる）
    for k, f in enumerate((523, 659, 784)): put(fade(tone(f, 1.2, 0.02, attack=0.05, decay=0.6), 0.05, 0.4), DAY + k * 0.3)   # 朝
    put(fade(tone(1175, 0.4, 0.03, attack=0.005, decay=0.15) + tone(1760, 0.4, 0.012, attack=0.005, decay=0.1), 0.005, 0.2), BABY_T)   # ぴょこっ
    for k in range(int((MAD[0] - LOG_T) / 0.5)): put(tone(900, 0.04, 0.012, attack=0.002, decay=0.02), LOG_T + k * 0.5)   # カーソル
    t0 = MAD[0]; k = 0                                                                           # 夢中：とんかん、だんだん速く高く
    while t0 < MAD[1]:
        u = lin(t0, *MAD); f = 300 + 500 * u
        put(fade(tone(f, 0.07, 0.03, attack=0.002, decay=0.03) + noise(0.07, 0.015, lp=0.3, seed=k), 0.002, 0.03), t0)
        t0 += 0.42 - 0.32 * u; k += 1
    put(fade(sweep(200, 900, MAD[1] - MAD[0], 0.012), 1.0, 0.4), MAD[0])                        # うなり（だんだん高く）
    for b in BIRTH[1:]: put(fade(tone(1175, 0.25, 0.018, attack=0.005, decay=0.1), 0.005, 0.1), b)   # ぴょこっ（子がふえる）
    for k, f in enumerate((392, 494, 587, 784)): put(fade(tone(f, 2.4, 0.016, attack=0.3, decay=1.2), 0.3, 0.9), WRAP[0] + k * 0.4)   # つつむ
    put(fade(sweep(300, 120, 1.0, 0.015), 0.2, 0.5), NIGHT_T[0])                                 # 夜になる
    put(tone(110, 1.6, 0.06, attack=0.2, decay=0.9), DON_T)                                     # どん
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
            kk = 16; v = np.convolve(v, np.ones(kk) / kk, 'same') * 0.75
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
                        os.path.join(OUTDIR, 'ep38_ははになる.mp4')], check=True)
        print('done')
