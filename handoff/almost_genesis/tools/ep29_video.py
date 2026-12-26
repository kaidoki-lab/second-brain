"""29話目「けっしょう」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep27_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep29_render.py（静止画シート v1、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  胸の結晶がちかちか「……いっぱい」→「……ひかりすぎ？」→ ひびが金色、ぶるぶる、結晶がころん → 結晶の中に思い出
  → イブルがひろう、アベルン「……アベルン」→ ログがこっそり書きかわる →「……ちゃんと、おぼえてる」→ だく → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep29_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 1.6, '02': 5.0, '03': 20.6, '04': 28.0}
WHO = {'01': 'Z', '02': 'A', '03': 'E', '04': 'Z'}
TXT = {'01': '……いっぱい', '02': '……ひかりすぎ？', '03': '……アベルン', '04': '……ちゃんと、おぼえてる'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
LEAN = (3.8, 4.6)                                      # アダモ、のぞきこむ
CRACK = (8.0, 10.0); SHIVER = (9.0, 10.8)              # ひびが金色に、ぶるぶる
POP = 10.8; LAND = 11.6                                # 結晶が出る、ころん
MEM_T = (13.2, 14.2, 15.2); MEM_OUT = (17.4, 18.0)     # 思い出
PICK = (18.2, 19.4)                                    # イブルがひろう（腕をのばす → 手の上へ）
ABE_T = (19.6, 23.0)                                   # アベルン
LOG_T = 23.4; GLITCH_T = (24.6, 25.8)                  # ログ → ざざっ → 書きかわる
HUG = 30.6                                             # だく
BGM_TAIL = 3.0
BGM_START = (VO['04'] + VLEN['04'] * SPEED + 2.6) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)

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
AENV, EENV, ZENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AEZ')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

def adamo_state(t):
    talk = env(AENV, t); u = key([(LEAN[0], 0.0), (LEAN[1], 1.0)], t)
    expr = 'futsu' if t < LEAN[0] else ('konwaku' if t < CRACK[0] else 'odoroki')
    if t > MEM_OUT[1]: expr = 'futsu'
    kw = A(expr, dx=0.06 * u, rot=10 * u * (1 if t < CRACK[0] else 0.3) + 1.5 * math.sin(t * 1.1))
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    return kw

def eve_state(t):
    talk = env(EENV, t)
    if t < LEAN[0]: kw = E('futsu', tilt=3 * math.sin(t * 1.25), **SIT_E)
    elif t < PICK[0]: kw = E('odoroki', tilt=8 * key([(LEAN[0], 0.0), (LEAN[1], 1.0)], t), **SIT_E)
    elif t < HUG:
        u = key([(PICK[0], 0.0), (PICK[0] + 0.7, 1.0)], t); arm = tuple(b * u for b in HOLD_E['armL'])
        kw = E('kanashii' if t > ABE_T[0] else 'odoroki', tilt=10 * u, armL=arm, front=u > 0.5, **SIT_E)
    else:
        u = key([(HUG, 0.0), (HUG + 0.6, 1.0)], t); arm = tuple(a + (b - a) * u for a, b in zip(HOLD_E['armL'], (-20, 110, 0)))
        kw = E('uttori' if u > 0.5 else 'kanashii', tilt=10 + 2 * u, armL=arm, front=True, **SIT_E)
    kw['dy'] = kw.get('dy', 0.0) - 0.006 * talk * abs(math.sin(t * 17))
    return kw

def settsu_state(t):
    talk = env(ZENV, t); pose = dict(face='futsu'); rot = 0.0
    pose['crack'] = key([(CRACK[0], 0.0), (CRACK[1], 1.0), (POP + 0.4, 1.0), (POP + 1.4, 0.0)], t) if CRACK[0] <= t < POP + 1.4 else 0.0
    if t < LEAN[0]: pose['head'] = -6
    elif t < SHIVER[0]: pose['head'] = 4
    if SHIVER[0] <= t < POP: rot = 3 * math.sin(t * 60); pose.update(face='odoroki', armL=20, armR=20)
    elif POP <= t < LAND + 1.0: pose.update(face='odoroki', head=10, armL=20 * (1 - min(1, (t - POP) / 0.8)), armR=20 * (1 - min(1, (t - POP) / 0.8)))
    elif t < MEM_OUT[1]: pose.update(head=10)
    elif t < ABE_T[1]: pose.update(head=-8)
    else: pose.update(head=-10)
    return dict(Z29, rot=rot + 1.2 * math.sin(t * 2.1), sy=1 + 0.01 * math.sin(t * 3) + 0.03 * talk, pose=pose)

def chest_xy():
    """セッツの胸の結晶（画面の割合）"""
    return Z29['x'], Z29['feet'] - KID_H['Z'] * (1 - CRYSTAL[1])

def piece_state(t):
    if t < POP: return None
    cx, cy = chest_xy(); g = P_GROUND
    if t < LAND:                                                        # 胸からぽろっ → ころん
        u = (t - POP) / (LAND - POP); return dict(x=cx + (g['x'] - cx) * u, y=cy + (g['y'] - cy) * u - 0.06 * 4 * u * (1 - u), h=g['h'], rot=g['rot'] * u, glow=1.0)
    if t < PICK[0] + 0.6:
        s = t - LAND; b = 0.012 * math.exp(-s / 0.15) * abs(math.sin(s * 18))
        return dict(g, y=g['y'] - b, glow=0.8 + 0.2 * math.sin(t * 3))
    if t < PICK[1]:                                                     # イブルの手の上へ
        u = key([(PICK[0] + 0.6, 0.0), (PICK[1], 1.0)], t)
        return dict(x=g['x'] + (P_HOLD['x'] - g['x']) * u, y=g['y'] + (P_HOLD['y'] - g['y']) * u, h=g['h'] + (P_HOLD['h'] - g['h']) * u, rot=g['rot'] * (1 - u), glow=1.0)
    if t < HUG: return dict(P_HOLD, glow=0.8 + 0.2 * math.sin(t * 2.5))
    u = key([(HUG, 0.0), (HUG + 0.6, 1.0)], t)
    return dict(x=P_HOLD['x'] + (0.60 - P_HOLD['x']) * u, y=P_HOLD['y'] + (0.70 - P_HOLD['y']) * u, h=0.045, glow=0.7 + 0.15 * math.sin(t * 2))

def mems_state(t):
    out = []
    for (name, x, y, r), t0 in zip([('sheep', 0.24, 0.60, 0.11), ('shirimochi', 0.50, 0.55, 0.11), ('kusu', 0.76, 0.60, 0.11)], MEM_T):
        a = key([(t0, 0.0), (t0 + 0.5, 1.0), (MEM_OUT[0], 1.0), (MEM_OUT[1], 0.0)], t) if t0 <= t < MEM_OUT[1] else 0.0
        if a > 0: out.append((name, x, y - 0.01 * math.sin(t * 2 + x * 5), r * (0.8 + 0.2 * a), a))
    if ABE_T[0] <= t < ABE_T[1]:
        a = key([(ABE_T[0], 0.0), (ABE_T[0] + 0.6, 1.0), (ABE_T[1] - 0.6, 1.0), (ABE_T[1], 0.0)], t)
        out.append(('aberun', 0.82, 0.56 - 0.008 * math.sin(t * 2), 0.13 * (0.85 + 0.15 * a), a))
    return out

def log_state(t):
    if t < LOG_T: return None
    al = min(1.0, (t - LOG_T) / 0.3)
    if t < GLITCH_T[0]: return dict(msg='Aberun : Delete', alpha=al)
    if t < GLITCH_T[1]:
        g = 0.3 + 0.6 * abs(math.sin(t * 13)); u = (t - GLITCH_T[0]) / (GLITCH_T[1] - GLITCH_T[0])
        return dict(msg='Aberun : Delete' if u < 0.6 else 'Aberun : ------', glitch=g, seed=int(t * 24))
    return dict(msg='Aberun : ------')

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    if t < POP: crys = 1.0 + 0.35 * abs(math.sin(t * 7)) * min(1.0, t / 1.0) + 0.3 * (t > CRACK[0])
    elif t < POP + 0.6: crys = 0.3
    else: crys = key([(HUG + 0.4, 0.0), (HUG + 1.6, 0.5)], t) if t > HUG else 0.0
    im = compose29(piece=piece_state(t), mems=mems_state(t), log=log_state(t), kids={'Z': settsu_state(t)}, crystal=crys, t=t, zoom=ZR14,
                   eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=0.0, mood='heijou').convert('RGBA')
    ma, me = LAST
    _, T = zoom_to(Image.new('RGBA', (8, 8)), *ZR14); ma, me = T(ma), T(me)
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    cl = lambda m: (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1])
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        a = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.2)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        if who == 'Z':
            if 'Z' not in KID_LAST: continue
            m, top = KID_LAST['Z']; balloon(lay, txt, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=bs(txt))
        else:
            m = {'A': ma, 'E': me}[who]
            if not m: continue
            balloon(lay, txt, cl(m), max(m[1], FH * 0.22), size=bs(txt))
        arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im.alpha_composite(Image.fromarray(arr))
    if t < 0.6: im = Image.blend(Image.new('RGB', im.size, 'black'), im.convert('RGB'), t / 0.6)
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))             # 朝の風
    for k in range(int(SHIVER[1] / 0.3)): put(tone(2400 + 300 * (k % 2), 0.08, 0.012, decay=0.04), 0.3 + k * 0.3)        # 結晶のちかちか
    put(fade(sweep(300, 900, CRACK[1] - CRACK[0], 0.035), 0.3, 0.2), CRACK[0])              # ひびが光る
    put(fade(noise(SHIVER[1] - SHIVER[0], 0.04, lp=0.3, seed=70) * np.sign(np.sin(np.arange(int(SR * (SHIVER[1] - SHIVER[0]))) / SR * 2 * np.pi * 30)), 0.05, 0.05), SHIVER[0])   # ぶるぶる
    put(sweep(700, 1800, 0.12, 0.12, decay=0.06), POP)                                       # ぽろっ
    put(tone(1900, 0.3, 0.06, decay=0.1), LAND); put(tone(2300, 0.25, 0.04, decay=0.08), LAND + 0.15); put(tone(2100, 0.2, 0.03, decay=0.06), LAND + 0.3)   # ころん（ガラス）
    for t0 in MEM_T: put(fade(sweep(1200, 2400, 0.5, 0.03), 0.1, 0.3), t0)                   # 思い出：ふわん
    put(fade(sweep(900, 1600, 0.6, 0.03), 0.1, 0.4), PICK[1])                                # ひろう
    put(fade(sweep(800, 1400, 0.8, 0.035), 0.2, 0.5), ABE_T[0])                              # アベルン
    for k in range(10): put(fade(noise(0.06, 0.05, lp=0.6, seed=90 + k), 0.003, 0.03), GLITCH_T[0] + k * 0.12)            # ざざっ
    put(fade(sweep(400, 600, 1.5, 0.02), 0.3, 1.0), HUG)                                     # だく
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
                        os.path.join(OUTDIR, 'ep29_けっしょう.mp4')], check=True)
        print('done')
