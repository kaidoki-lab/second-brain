"""31話目「かくす」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep26_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep31_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  泥人形3体が石をはこぶ → 光の帯 → ヘビ「あれ、ゴッドンの光だよ。……見つかっちゃうよ？」→ 石を高く → 屋根
  → 夜、光が通りすぎる → ゴッドン「……なにも、ないのである」（ログは _ だけ）→ 赤い目3組、ヘビ「ね。見えないでしょ」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep31_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 9.2, '02': 29.6, '03': 33.8}
WHO = {'01': 'S', '02': 'G', '03': 'S'}
TXT = {'01': 'あれ、ゴッドンの光だよ。……見つかっちゃうよ？', '02': '……なにも、ないのである', '03': 'ね。見えないでしょ'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
BEAM_T = (5.0, 31.0)                    # 光の帯
STARTLE = 5.8                           # カインコ、びくっ
PEEK_T = (8.2, 9.0); HIDE1 = (15.6, 16.4)
BUILD = (15.6, 21.6)                    # つむ（早回し）
ROOF_T = (21.8, 23.0)
NIGHT_T = (22.0, 25.0)
PASS = (25.0, 29.6)                     # 光がまちの上を通りすぎる
LOG_T = 30.0
RED_T = (32.4, 33.4); PEEK2 = (32.8, 33.5)
DON_T = 37.0
BGM_TAIL = 3.0
BGM_START = (VO['03'] + VLEN['03'] * SPEED + 1.6) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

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

def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def sm(u): return u * u * (3 - 2 * u)
def beam_at(t):
    if not (BEAM_T[0] <= t < BEAM_T[1]): return None
    a = win(t, BEAM_T[0], BEAM_T[1], 1.2)
    x = key([(BEAM_T[0], 1.25), (6.6, 0.95), (8.0, 0.93), (BUILD[0], 0.90), (BUILD[1], 0.80), (PASS[0], 0.82), (PASS[1], 0.02), (BEAM_T[1], -0.25)], t)
    return (x, a * (0.85 + 0.15 * (PASS[0] <= t < PASS[1])))
def snake_at(t):
    sw = lambda p: [(x + 0.004 * math.sin(t * 2.2 + i), y) for i, (x, y) in enumerate(p)]
    if PEEK_T[0] <= t < HIDE1[1]:
        u = sm(lin(t, *PEEK_T)) * (1 - sm(lin(t, *HIDE1))); return dict(PEEK31 if False else dict(PEEK, expr='warudakumi'), pts=sw([(x, y + 0.10 * (1 - u)) for x, y in PEEK['pts']])), False
    if t >= PEEK2[0]:
        u = sm(lin(t, *PEEK2)); return dict(PEEK31, pts=sw([(x + 0.06 * (1 - u), y + 0.04 * (1 - u)) for x, y in PEEK31['pts']])), True
    return None, False
def wall_at(t): return 4.5 * sm(lin(t, *BUILD))
def dark_at(t): return 0.3 * sm(lin(t, STARTLE, STARTLE + 2.4)) + 0.1 * sm(lin(t, 10.0, 14.0)) + 0.3 * sm(lin(t, *BUILD))
def kain_at(t):
    rot = 1.5 * math.sin(t * 1.3)
    if t < STARTLE: rot += 8 * (0.5 + 0.5 * math.sin(t * 2.2))                      # 石をおく
    elif t < BUILD[0]: rot += -6 * sm(lin(t, STARTLE, STARTLE + 0.2)) + 2 * math.sin(t * 25) * win(t, STARTLE, STARTLE + 0.6, 0.1)
    elif t < BUILD[1]: rot += 10 * abs(math.sin((t - BUILD[0]) * 3))
    return dict(K31, rot=rot)
def held_at(t):
    if t < STARTLE: return (0.47, 0.84 - 0.03 * (0.5 + 0.5 * math.sin(t * 2.2)))
    if BUILD[0] <= t < BUILD[1]:
        u = lin(t, *BUILD); return (0.45, 0.84 - 0.16 * u - 0.02 * abs(math.sin((t - BUILD[0]) * 3)))
    return None
def dolls_at(t):
    if t < BUILD[0] + 0.6:                                                    # 石をはこぶ（とことこ）
        out = []
        for i, d in enumerate(D3):
            ph = t * 1.3 + i * 2.1; x = d['x'] + 0.03 * math.sin(ph)
            out.append(dict(d, x=x, feet=d['feet'] - 0.006 * abs(math.sin(t * 9 + i)), rot=d.get('rot', 0) + 4 * math.sin(t * 9 + i)))
        return out, False
    u = sm(lin(t, BUILD[0] + 0.6, BUILD[0] + 1.8))
    return [dict(b, x=a['x'] + (b['x'] - a['x']) * u, feet=b['feet'], h=b['h'], rot=3 * math.sin(t * 6 + i) * (1 - u)) for i, (a, b) in enumerate(zip(D3, D3_IN))], True
def roof_at(t): return 0.0 if t < ROOF_T[0] else min(1.0, lin(t, *ROOF_T))

def make_frame(n):
    t = n / FPS * SPEED
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    STONES[0] = NST; HELD26[0] = held_at(t); WALL[0] = wall_at(t); ROOF31[0] = roof_at(t)
    sn, front = snake_at(t); SNAKE30[0] = sn
    ds, din = dolls_at(t); DOLLS31[:] = ds; DOLL_IN[0] = din
    ev = 0.55 + 0.45 * sm(lin(t, 0, NIGHT_T[0])); ni = sm(lin(t, *NIGHT_T)) + 0.3 * sm(lin(t, BUILD[0], NIGHT_T[0])) * (1 - sm(lin(t, *NIGHT_T)))
    lg = sm(lin(t, LOG_T, LOG_T + 0.3)); cur = int(t * 2) % 2 == 0
    red = lin(t, *RED_T) if t >= RED_T[0] else 0.0
    im = compose31(kids=dict(K=kain_at(t)), sheep=SH31, stext=tx.get('S'), gtext=tx.get('G'), evening=ev, night=min(1.0, ni), dark=dark_at(t), t=t,
                   snake_front=front, log=lg, cursor=cur, beam=beam_at(t), red=red).convert('RGBA')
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
    mix += noise(END, 0.045, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.7))                 # 荒れ地の風
    for k in range(5): put(fade(tone(190 + 20 * (k % 3), 0.1, 0.05, attack=0.002, decay=0.04) + noise(0.1, 0.02, lp=0.15, seed=40 + k), 0.002, 0.05), 0.8 + k * 0.9)   # ごとっ（はこぶ）
    hum = tone(220, BEAM_T[1] - BEAM_T[0], 0.018, attack=1.5) + tone(330, BEAM_T[1] - BEAM_T[0], 0.010, attack=2.0)   # 光のうなり
    put(fade(hum, 1.5, 2.5), BEAM_T[0])
    put(fade(sweep(140, 90, 2.0, 0.03), 0.4, 0.8), STARTLE)                                      # ぞわ
    put(fade(noise(0.9, 0.03, lp=0.08, seed=11), 0.3, 0.4), PEEK_T[0])                            # しゅるる
    for k in range(14): put(fade(tone(170 + 30 * (k % 4), 0.1, 0.06, attack=0.002, decay=0.035) + noise(0.1, 0.025, lp=0.15, seed=60 + k), 0.002, 0.05), BUILD[0] + 0.2 + k * (BUILD[1] - BUILD[0]) / 14)   # ごとごと（つむ）
    put(fade(noise(0.5, 0.06, lp=0.06, seed=80) + tone(90, 0.5, 0.06, attack=0.005, decay=0.15), 0.005, 0.3), ROOF_T[1])   # ばさっ（屋根）
    for k in range(int((DON_T - LOG_T) / 0.5)): put(tone(900, 0.04, 0.012, attack=0.002, decay=0.02), LOG_T + k * 0.5)   # カーソル
    for i in range(3): put(tone(1500 - 150 * i, 0.2, 0.04, decay=0.07), RED_T[0] + i * (RED_T[1] - RED_T[0]) / 3)        # ぽつ、ぽつ、ぽつ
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
                        os.path.join(OUTDIR, 'ep31_かくす.mp4')], check=True)
        print('done')
