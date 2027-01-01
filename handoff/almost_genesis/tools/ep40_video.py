"""40話目「おとなになる」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep40_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep40_render.py。台本の秒で書き、動画は --speed の速さで進む。
  企画 v4（静止画シート v6）：子どものセッツ「……おぼえた」→ 家の入り口の前で、毎日「いってきます」「ただいま」
  → もどるたびに少しずつ大きく → 大人のセッツがもどる → 家の中、アダモがすわりこむ、手をのばす → 夕方、うとうと「……おぼえた」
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
VO = {'01': 1.8, '02': 33.2}
WHO = {'01': 'Z', '02': 'Z'}
TXT = {'01': '……おぼえた', '02': '……おぼえた'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
B2 = 5.0                                               # 家の外へ
DAY = 4.0; DAYS = 4                                    # 1日（朝いってきます＋夕方ただいま）の長さと、くりかえす日数
WHO_D = [('c', 1.00), ('c', 1.15), ('a', 0.56), ('a', 0.62)]   # 日ごとのセッツ（c：子ども k 倍、a：大人の k）
B4 = B2 + DAY * DAYS                                   # 21.0 大人がもどる
B5, B6 = B4 + 4.0, B4 + 9.0                            # 家の中（すわりこむ）、夕方
SITDOWN = (B5 + 0.8, B5 + 2.2); REACH = (B5 + 2.4, B5 + 3.6)
DIPS = [(B2 - 0.4, B2 + 0.4), (B5 - 0.4, B5 + 0.4), (B6 - 0.6, B6 + 0.6)] + [(B2 + d * DAY + 1.8, B2 + d * DAY + 2.2) for d in range(DAYS)] + [(B2 + d * DAY - 0.2, B2 + d * DAY + 0.2) for d in range(1, DAYS + 1)]
CHIME_T = VO['02'] + 3.4
BGM_TAIL = 3.0
BGM_START = (VO['02'] + VLEN['02'] * SPEED + 2.4) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)
DOOR = 0.34                                            # 入り口の前（画面の割合）

def walker(kind, k, x, t, face='warai', wave_=False):
    """歩くセッツ（家の外）。kind c：子ども（ZW35 の k 倍）、a：大人（k）"""
    bob = 0.006 * abs(math.sin(t * 9)); sw = 4 * math.sin(t * 9)
    if kind == 'c':
        return dict(kids=dict(Z=dict(ZW35, x=x, k=ZW35['k'] * k, feet=ZW35['feet'] - bob, rot=sw * 0.5, pose=dict(face=face, armL=20, armR=150 if wave_ else 20))))
    return dict(kids={}, adult=dict(x=x, feet=0.975 - bob, k=k, face=face, arm_R=(120, 10) if wave_ else (sw * 2, 0), arm_L=(-sw * 2, 0)))

def scene_at(t):
    """(compose40 に渡すもの, 夜の暗さ)"""
    g = dict(G36); br = math.sin(t * 1.4)
    if t < B2:                                                              # 1 おぼえた
        cr = win(t, 1.4, 4.2, 0.4)
        g.update(sun=SUN, kids=dict(Z=dict(ZIN, x=0.74, pose=dict(head=8))), crystal=cr, adamo_kw=A('futsu', dx=-0.10, rot=0.8 * br, **SIT), eve_kw=E('warai', dx=-0.20, tilt=2 * br))
        return g, 0.0
    if t < B4:                                                              # 2〜3 いってきます／ただいま を日ごとに
        d = int((t - B2) // DAY); u = (t - B2) % DAY; kind, k = WHO_D[d]; bend = -2.0 * (d + u / DAY)
        g['out'] = True
        if u < 2.0:                                                         # 朝：入り口から出て、画面の右へ
            x = DOOR + (1.15 - DOOR) * sm(lin(u, 0.2, 1.9)); g.update(walker(kind, k, x, t, wave_=u < 0.6))
            g.update(adamo_kw=A('oowarai', dx=-0.02, rot=bend), eve_kw=E('warai', dx=-0.14))
        else:                                                               # 夕方：右からもどる
            x = 1.15 - (1.15 - DOOR - 0.12) * sm(lin(u, 2.1, 3.6)); g.update(walker(kind, k, x, t, wave_=u > 3.4))
            g.update(warm=0.6, adamo_kw=A('oowarai', dx=-0.02, rot=bend), eve_kw=E('warai', dx=-0.14))
        return g, 0.0
    if t < B5:                                                              # 4 大人がもどる
        x = 1.15 - (1.15 - 0.58) * sm(lin(t, B4, B4 + 1.8)); g['out'] = True
        g.update(walker('a', 0.67, x, t if t < B4 + 1.8 else 0, wave_=t > B4 + 1.8), warm=0.6, adamo_kw=A('oowarai', dx=-0.02, rot=-8), eve_kw=E('uttori', dx=-0.14))
        return g, 0.0
    if t < B6:                                                              # 5 すわりこむ、手をのばす
        s = sm(lin(t, *SITDOWN)); r = sm(lin(t, *REACH))
        g.update(sun=SUN, kids={}, adamo_kw=A('konwaku' if t >= SITDOWN[0] else 'futsu', dx=-0.10, rot=-8 - 3 * s + 2 * math.sin(t * 7) * (0 < s < 1), **SIT),
                 eve_kw=E('futsu', dx=-0.20 - 0.04 * s, tilt=-8 * s), adult=dict(x=0.74 - 0.04 * r, feet=0.975, face='odoroki' if s > 0.3 and r < 0.2 else 'warai', arm_L=(-55 * r, -10 * r)))
        return g, 0.0
    g.update(sun=(0.32, 0.95, 0.60, 0.09, 1.0, 1.0), dusk=1.0, kids={}, adamo_kw=A('uttori', dx=0.0, rot=0.8 * br, **SIT), eve_kw=E('uttori', dx=-0.08, tilt=-10 + 1.5 * br),
             adult=dict(x=0.80, feet=0.975, face='futsu', head=8 + 2 * br), acrystal=win(t, VO['02'] - 0.6, END, 0.6))
    return g, 0.0

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    g, night = scene_at(t)
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        if g.get('adult'): g['atext40'] = txt
        else: g['stext'] = txt
    im = compose40(**g).convert('RGB')
    dip = max([win(t, a, b, 0.2) for a, b in DIPS] + [0])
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
    put(fade(tone(1568, 0.5, 0.02, attack=0.005, decay=0.2) + tone(2093, 0.5, 0.012, attack=0.005, decay=0.15), 0.005, 0.2), 1.4)   # 結晶ぴかっ
    for d in range(DAYS + 1):
        t0 = B2 + d * DAY
        for j in range(2): put(fade(sweep(2600, 3400, 0.07, 0.012), 0.005, 0.03), t0 + 0.2 + j * 0.11)   # 朝の小鳥
        for j in range(5): put(fade(tone(210 + 20 * min(d, 3), 0.05, 0.02, attack=0.002, decay=0.02), 0.002, 0.02), t0 + (0.3 if d < DAYS else 0.0) + j * 0.32)   # 足音
        put(fade(tone(440 + 30 * d, 0.6, 0.012, attack=0.05, decay=0.3) + tone(554 + 37 * d, 0.6, 0.008, attack=0.05, decay=0.3), 0.05, 0.3), t0 + 3.4 if d < DAYS else B4 + 1.8)   # ただいま
    for k in range(4): put(fade(tone(170, 0.06, 0.03, attack=0.003, decay=0.025), 0.002, 0.03), SITDOWN[0] + k * 0.35)   # よいしょ
    put(fade(sweep(500, 380, 0.6, 0.015), 0.1, 0.3), SITDOWN[1])                                # こし
    put(fade(sweep(400, 700, 0.5, 0.015), 0.05, 0.25), REACH[0])                                # 手をのばす
    for k, f in enumerate((330, 415, 494)): put(fade(tone(f, 2.4, 0.016, attack=0.3, decay=1.2), 0.3, 0.9), B6 + 0.4 + k * 0.4)   # 夕方
    put(fade(tone(1568, 0.8, 0.016, attack=0.05, decay=0.4), 0.05, 0.3), VO['02'] - 0.5)       # 結晶がやさしく光る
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
