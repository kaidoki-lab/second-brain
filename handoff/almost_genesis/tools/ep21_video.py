"""21話目「ヘビの理由」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep21_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep21_render.py（静止画シート v1、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  夕方の川のほとり。「……あ、ひも」「……ひもじゃないってば」「なんで、ゴッドンをこまらせるの？」「……先にいたのは、ぼくなのにさ」
  → ノイズ → 古いログの再生（2話目の世界）「みな、アダモにおじぎするのである」「やだね」「でていくのである」[SYSTEM] Hebi : Ban
  → ノイズ → 今「……それだけ」「……ぼく、おじぎしようか？」「……いらないよ」→ ヘビは川へずるっと入ってながれていく → ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep21_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 3.0, '03': 5.4, '04': 9.2, '05': 15.0, '06': 19.4, '07': 21.2, '08': 25.8, '09': 27.8, '10': 30.8}
WHO = {'01': 'A', '02': 'S', '03': 'A', '04': 'S', '05': 'G', '06': 'S', '07': 'G', '08': 'S', '09': 'A', '10': 'S'}
TXT = {'01': '……あ、ひも', '02': '……ひもじゃないってば', '03': 'なんで、ゴッドンをこまらせるの？', '04': '……先にいたのは、ぼくなのにさ',
       '06': 'やだね', '08': '……それだけ', '09': '……ぼく、おじぎしようか？', '10': '……いらないよ'}
GT = {'05': ([('みな、アダモに', 0.30), ('おじぎするのである', 0.37)], 0.07), '07': ([('でていくのである', 0.33)], 0.07)}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GL1 = (13.8, 14.5); GL2 = (24.6, 25.3)  # ノイズ（今 → 再生 → 今）
RED = (20.9, 21.4)                      # 怒りの赤
GONE = (22.2, 23.2)                     # ヘビがとばされる
BAN_T = 23.2                            # [SYSTEM] Hebi : Ban
LEAN = (5.2, 5.8); BOW = (27.6, 28.4)   # 顔を近づける、おじぎ
SLIDE = (32.4, 33.2); FLOW = (33.2, 36.5)   # ヘビが川へ、ながれていく
DON_T = 35.0
BGM_TAIL = 3.0
BGM_START = 35.8 / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = [(VO[k], VO[k] + VLEN[k] * SPEED + 0.9, k) for k in GT]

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
AENV, SENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'AS')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def in_replay(t): return (GL1[0] + GL1[1]) / 2 <= t < (GL2[0] + GL2[1]) / 2

def adamo_state(t):
    talk = env(AENV, t)
    rot = 2.0 * math.sin(t * 1.3) + 10 * win(t, LEAN[0], VO['04'] + 3.0, 0.5) + 22 * win(t, BOW[0], 99, 0.5)
    kw = A('konwaku' if LEAN[0] <= t < GL1[0] else 'futsu', rot=rot, **AL)
    kw['dy'] = -0.008 * talk * abs(math.sin(t * 18))
    return kw
def lie_state(t):
    if t >= SLIDE[1]: return None
    k = dict(LIE, expr='futsu', head_rot=2 * math.sin(t * 1.7))
    if VO['02'] <= t < VO['03']: k.update(expr='akire', head_rot=-14)
    if VO['03'] <= t < VO['04']: k['expr'] = 'akire'
    if VO['04'] <= t < GL1[0]: k['head_rot'] = 18
    if VO['10'] - 0.2 <= t: k['expr'] = 'odoroki'
    if SLIDE[0] <= t: k['x'] = LIE['x'] + 0.6 * lin(t, *SLIDE) ** 2
    return k
def float_at(t):
    if not (FLOW[0] <= t < FLOW[1]): return None
    return 0.55 + 1.0 * lin(t, *FLOW)

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=1.5); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
    KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); BEAM19[0] = None; SPARK19[0] = None
    tx = {who: txt for t0, t1, who, txt in BTEXTS if t0 <= t < t1}
    if in_replay(t):
        gkw = {}
        for t0, t1, k in GTEXTS:
            if t0 <= t < t1: gkw = dict(gtext=GT[k][0], gsize=GT[k][1])
        hr = -20 * win(t, VO['06'] - 0.2, RED[0], 0.2)
        g = lin(t, *GONE)
        im = compose_replay(t=t, mood='ikari' if t >= RED[0] else 'tokui', snake=dict(expr='odoroki' if t >= RED[0] else ('akire' if hr < -1 else 'futsu'), head_rot=hr + 2 * math.sin(t * 2), gone=g),
                            stext=tx.get('S'), log=[(BAN_T, 'SYSTEM', 'Hebi : Ban')], **gkw)
    else:
        im = compose21(zoom=Z20, t=t, mood='heijou', glow=0.0, eve_kw=E('futsu', dx=3.0), adamo_kw=adamo_state(t), lie=lie_state(t), tail=float_at(t),
                       atext=tx.get('A'), stext=tx.get('S'))
    for g0, g1 in (GL1, GL2):                                               # ノイズ
        if g0 <= t < g1: im = glitch(im, math.sin(math.pi * lin(t, g0, g1)), int(t * 24))
    im = im.convert('RGBA')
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
    rp = np.array([in_replay(x) for x in tt[::SR // 100]]).astype(float); rp = np.repeat(rp, SR // 100)[:len(tt)]; rp = np.pad(rp, (0, len(tt) - len(rp)))
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * (1 - rp)      # 夕方の風（再生のあいだは消える）
    mix += noise(END, 0.012, lp=0.05, seed=12) * (0.6 + 0.4 * np.sin(tt * 2.3)) * (1 - rp)     # 川のせせらぎ
    mix += noise(END, 0.010, lp=0.6, seed=14) * rp                                              # 再生：古い録音のざーっ
    for g0, g1 in (GL1, GL2):                                                                   # ザザッ（ノイズ）
        d = g1 - g0; x = noise(d, 0.10, lp=0.9, seed=int(g0 * 10)) * (np.random.default_rng(3).random(int(SR * d)) > 0.3)
        put(fade(x + tone(1000, d, 0.03) * np.sign(np.sin(np.arange(int(SR * d)) / SR * 2 * np.pi * 37)), 0.01, 0.05), g0)
    put(fade(tone(80, GONE[0] - RED[0] + 0.6, 0.06, attack=0.05), 0.05, 0.3), RED[0])          # ごごご（怒り）
    put(fade(sweep(900, 2400, 0.6, 0.04), 0.02, 0.2), GONE[0])                                 # ひゅーん（とばされる）
    put(fade(tone(1800, 0.03, 0.05, attack=0.001, decay=0.01), 0.001, 0.01), BAN_T)            # ぴっ（ログ）
    for k in range(4): put(fade(noise(0.10, 0.04, lp=0.08, seed=60 + k), 0.01, 0.08), SLIDE[0] + k * 0.9)   # ずるっ、ちゃぷ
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
                        os.path.join(OUTDIR, 'ep21_ヘビの理由.mp4')], check=True)
        print('done')
