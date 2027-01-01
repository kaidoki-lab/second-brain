"""40話目「おとなになる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep40_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep40_render.py。台本の秒で書き、動画は --speed の速さで進む。
  朝、日だまりで子どものセッツがねころぶ → 日だまりが何度もめぐる。夜のたびに、セッツが少しずつ大きくなる
  （まろさん「いきなり大人にかわりすぎてて」）→ 大人のセッツ、はみでる → アダモがすわりこむ → 手をひく
  → 夕方、アダモとイヴルが日だまりでうとうと、セッツ「……あしたも、くるよ」
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep40_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 33.0}
WHO = {'01': 'Z'}
TXT = {'01': '……あしたも、くるよ'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
CYC0, CYC = 4.0, 3.2                                   # 日だまりがめぐる：始まりと、1日の長さ
DAYS = 5                                               # めぐる回数。夜のたびに少し大きくなる
GROW = [('c', 1.00), ('c', 1.14), ('c', 1.28), ('a', 0.70), ('a', 0.84), ('a', 1.00)]   # 朝ごとの大きさ（c：子ども、a：大人）
B3 = CYC0 + CYC * DAYS                                 # 20.0 はみでる
B4, B5, B6 = B3 + 4.0, B3 + 8.5, B3 + 12.5             # すわりこむ、手をひく、夕方
STAND = (B4, B4 + 0.8)                                 # ねころぶ → 立つ（さっと入れかえ）
SITDOWN = (B4 + 1.2, B4 + 2.6)                         # アダモがすわりこむ
REACH = (B5 + 0.4, B5 + 1.6)                           # 手をのばす
DIP = (B6 - 0.8, B6 + 0.8)                             # 暗くなって夕方へ
CHIME_T = VO['01'] + 3.4
BGM_TAIL = 3.0
BGM_START = (VO['01'] + VLEN['01'] * SPEED + 2.4) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 -2 * u)

def watchers(t, eve='warai', bend=0.0):
    """見守るアダモとイヴル（画面の左にすわる）"""
    return dict(adamo_kw=A('futsu', dx=-0.12, rot=1.2 * math.sin(t * 1.1) + bend, **SIT), eve_kw=E(eve, dx=-0.18, tilt=3 * math.sin(t * 1.2)))

ZK = [1.0]
_put_lying40 = put_lying
def put_lying(im, who, expr, sx, sy, rot, pose=None, squash=1.0):
    """子どものセッツを ZK 倍の大きさで"""
    if who != 'Z' or ZK[0] == 1.0: return _put_lying40(im, who, expr, sx, sy, rot, pose, squash)
    sp = sprite(who, expr, pose); sp = sp.resize((int(sp.width * ZK[0]), int(sp.height * ZK[0])), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(sp, (int(FW * sx - sp.width / 2), int(FH * sy - sp.height / 2)))

def day_at(t):
    """めぐる日の中：(何日目, 日の中の 0〜1, 夜の暗さ 0〜1)"""
    d = int((t - CYC0) // CYC); u = ((t - CYC0) % CYC) / CYC
    night = win(u, 0.70, 1.0, 0.12) if d < DAYS else 0.0
    return d, u, night

def scene_at(t):
    """(compose40 に渡すもの, 画面全体の夜の暗さ)"""
    g = dict(G36); br = math.sin(t * 1.4); ZK[0] = 1.0
    if t < CYC0:                                                            # 1 ねころぶ
        g.update(sun=(0.60, 0.91, 0.66, 0.10), kids={}, lying=[ZL('warai', 0.60, 0.885 + 0.003 * br, 88)], **watchers(t))
        return g, 0.0
    if t < B3:                                                              # 2 日だまりがめぐる。夜のまん中で大きさがかわる
        d, u, night = day_at(t)
        kind, k = GROW[d + 1] if u >= 0.85 else GROW[d]
        sx = 0.42 + 0.34 * sm(min(1.0, u / 0.72)); warm = sm(lin(u, 0.45, 0.72))
        sun = (sx, 0.91, 0.56, 0.09, 1.0 - sm(lin(u, 0.62, 0.74)), warm)
        w = watchers(t, 'warai' if d % 2 else 'futsu', bend=-3 * (d + u) / DAYS)
        if kind == 'c':
            ZK[0] = k; g.update(sun=sun, kids={}, lying=[ZL('warai', 0.60, 0.885 - 0.01 * (k - 1) + 0.003 * br, 88)], **w)
        else:
            g.update(sun=sun, kids={}, adult=dict(x=0.62 + 0.04 * (k - 0.7), feet=0.895, rot=88, k=k, face='warai', arm_L=(-15, 0), arm_R=(15, 0)), **w)
        return g, night
    if t < B4:                                                              # 3 はみでる
        g.update(sun=(0.62, 0.91, 0.40, 0.08), kids={}, adult=dict(x=0.66, feet=0.90 + 0.002 * br, rot=88, face='warai', arm_L=(-20, 0), arm_R=(20, 0)), **watchers(t, bend=-3))
        return g, 0.0
    if t < B5:                                                              # 4 アダモがこしをさすって、すわりこむ
        s = sm(lin(t, *SITDOWN))
        ad = A('konwaku' if t >= SITDOWN[0] else 'futsu', dx=-0.12 + 0.02 * s, rot=-3 - 4 * s + 2 * math.sin(t * 7) * (0 < s < 1), **SIT)
        g.update(sun=(0.62, 0.91, 0.40, 0.08), kids={}, adamo_kw=ad, eve_kw=E('futsu' if t < SITDOWN[1] else 'kanashii' if 'kanashii' in str(E) else 'futsu', dx=-0.18 - 0.04 * s, tilt=-8 * s),
                 adult=dict(x=0.74, feet=0.975, face='odoroki' if t >= SITDOWN[0] else 'futsu', head=-6 * s))
        return g, 0.0
    if t < B6:                                                              # 5 手をひく
        r = sm(lin(t, *REACH)); up = sm(lin(t, REACH[1] + 0.4, REACH[1] + 1.6))
        g.update(sun=(0.62, 0.91, 0.40, 0.08), kids={}, adamo_kw=A('oowarai' if up > 0.3 else 'konwaku', dx=-0.12 + 0.12 * up, **({} if up > 0.5 else SIT)), eve_kw=E('warai', dx=-0.22 + 0.06 * up),
                 adult=dict(x=0.74 - 0.04 * r, feet=0.975, face='warai', arm_L=(-55 * r, -10 * r), head=-4 * r))
        return g, 0.0
    g.update(sun=(0.32, 0.95, 0.60, 0.09, 1.0, 1.0), dusk=1.0, kids={}, adamo_kw=A('uttori', dx=0.0, rot=0.8 * br, **SIT), eve_kw=E('uttori', dx=-0.08, tilt=-10 + 1.5 * br),
             adult=dict(x=0.84, feet=0.975, face='warai', sit=1.0, head=8 + 2 * br, arm_L=(-8, 0), arm_R=(8, 0)))
    return g, 0.0

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    g, night = scene_at(t)
    for t0, t1, who, txt in BTEXTS:
        if t0 <= t < t1: g['atext40'] = txt
    im = compose40(**g).convert('RGB')
    if night > 0:                                                         # 夜：部屋ごと暗く青く
        a = np.array(im).astype(np.float32); a = a * (1 - 0.72 * night) + np.array([14, 16, 36]) * 0.72 * night; im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if STAND[0] <= t < STAND[1]:                                          # ねころぶ → 立つ（さっと入れかえ）
        pass
    dip = win(t, DIP[0], DIP[1], 0.7)
    if dip > 0: im = Image.blend(im, Image.new('RGB', im.size, 'black'), dip)
    if t < 0.6: im = Image.blend(Image.new('RGB', im.size, 'black'), im, t / 0.6)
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
    mix += noise(END, 0.02, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.8))                 # しずかな風
    put(fade(tone(392, 3.0, 0.015, attack=0.5, decay=2.0) + tone(587, 3.0, 0.01, attack=0.5, decay=2.0), 0.5, 1.0), 0.6)   # ぽかぽか
    for d in range(DAYS):                                                                       # めぐる日：朝の小鳥、夜の虫、大きくなる「ぽん」
        t0 = CYC0 + d * CYC
        for j in range(2): put(fade(sweep(2600, 3400, 0.07, 0.012), 0.005, 0.03), t0 + 0.3 + j * 0.11)
        put(fade(noise(CYC * 0.3, 0.012, lp=0.5, seed=d) * np.sin(np.arange(int(SR * CYC * 0.3)) / SR * 2 * np.pi * 30), 0.1, 0.2), t0 + CYC * 0.70)
        put(fade(tone(523 + 60 * d, 0.5, 0.02, attack=0.01, decay=0.25), 0.01, 0.2), t0 + CYC * 0.86)
    for k, f in enumerate((392, 494, 587)): put(fade(tone(f, 2.0, 0.014, attack=0.2, decay=1.0), 0.2, 0.8), B3 + 0.2 + k * 0.3)   # おとなになった
    for k in range(4): put(fade(tone(170, 0.06, 0.03, attack=0.003, decay=0.025), 0.002, 0.03), SITDOWN[0] + k * 0.35)   # よいしょ
    put(fade(sweep(500, 380, 0.6, 0.015), 0.1, 0.3), SITDOWN[1])                                # こし
    put(fade(sweep(400, 700, 0.5, 0.015), 0.05, 0.25), REACH[0])                                # 手をのばす
    for k, f in enumerate((330, 415, 494)): put(fade(tone(f, 2.4, 0.016, attack=0.3, decay=1.2), 0.3, 0.9), B6 + 0.4 + k * 0.4)   # 夕方
    for k, f in enumerate((523, 659, 784, 1046)): put(fade(tone(f, 2.4, 0.022, attack=0.01, decay=1.1), 0.01, 1.0), CHIME_T + k * 0.25)   # ぽろろん（しめ）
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
                        os.path.join(OUTDIR, 'ep40_おとなになる.mp4')], check=True)
        print('done')
