"""20話目「にせの光」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep20_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep20_render.py（静止画シート v6、承認2/4）を使う。台本の秒で書き、動画は --speed の速さで進む。
  夕方の川のほとり。イヴル「……らくえん、いまごろどうなってるのかな」→ 緑っぽい光 →「らくえんに、もどしてやるのである」→「ほんとう！？」
  →「ついてくるのである」→ アダモが来る「……これ、ゴッドン？」→ 文字がちらつく「……さあね」→ 光がぷつっと消える
  → うしろの川をヘビがぷかぷかながれていく（ふたりは気がつかない）→ イヴル「……いまの、だれ？」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep20_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 0.8, '02': 8.0, '03': 15.0, '04': 17.4, '05': 23.0, '06': 26.2, '07': 31.0}
WHO = {'01': 'E', '02': 'N', '03': 'E', '04': 'N', '05': 'A', '06': 'N', '07': 'E'}
TXT = {'01': '……らくえん、いまごろどうなってるのかな', '03': 'ほんとう！？', '05': '……これ、ゴッドン？', '07': '……いまの、だれ？'}
GT = {'02': ([('イヴルよ……らくえんに、', 0.09), ('もどしてやるのである', 0.15)], 0.06), '04': ([('ついてくるのである', 0.12)], None), '06': ([('……さあね', 0.12)], None)}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
LIGHT_T = 6.0                          # 空が緑っぽく光る
PRAY_T = (14.6, 15.0)                  # 両手をあわせる
STEP_T = (19.4, 20.6)                  # 一歩ふみだす
ENTER = (20.4, 22.4)                   # アダモが左から来る
FLICK = (26.2, 28.4)                   # 文字と光がちらつく
OFF_T = 28.4                           # ぷつっと消える
FLOW = (28.8, 36.0)                    # ヘビが川をながれていく（左の外 → 右の外）
BGM_TAIL = 3.0
BGM_START = 35.4 / SPEED + 0.12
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
EENV, AENV = (_env([k for k, w in WHO.items() if w == x]) for x in 'EA')
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))
def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


def flick(t):
    """ちらつき：FLICK のあいだ、ときどき消える"""
    if not (FLICK[0] <= t < OFF_T): return 1.0
    r = np.random.default_rng(int(t * 24)).random()
    return 0.0 if r < 0.12 + 0.5 * lin(t, FLICK[0], OFF_T) else 1.0
def glow_at(t):
    if t >= OFF_T: return 0.0
    return key([(LIGHT_T, 0.0), (LIGHT_T + 1.0, 0.7), (VO['02'], 1.0), (ENTER[1], 1.0), (VO['05'] + 2.0, 0.85)], t) * flick(t)

def eve_state(t):
    talk = env(EENV, t)
    kw = E('futsu', tilt=-6 * win(t, 0.0, LIGHT_T, 0.5) + 2 * math.sin(t * 1.25 + 0.6))
    if LIGHT_T <= t < PRAY_T[0]: kw['expr'] = 'odoroki'
    if PRAY_T[0] <= t < VO['04']: kw.update(expr='warai', armR=(-60, 95, 0), armL=(-60, 95, 0))
    if VO['04'] <= t < VO['05']: kw['expr'] = 'uttori'
    if FLICK[0] <= t < OFF_T + 1.5: kw['expr'] = 'odoroki'
    if OFF_T + 1.5 <= t: kw.update(expr='akire', tilt=-6)
    kw['dx'] = kw.get('dx', 0.0) + 0.05 * lin(t, *STEP_T)
    kw['dy'] = kw.get('dy', 0.0) - 0.006 * talk * abs(math.sin(t * 18)) - 0.012 * abs(math.sin((t - STEP_T[0]) * 6)) * win(t, *STEP_T, 0.2)
    return kw
def adamo_state(t):
    talk = env(AENV, t)
    if t < ENTER[0]: return A('futsu', dx=3.0)
    u = lin(t, *ENTER)
    kw = A('konwaku', dx=-0.02 - 0.6 * (1 - u * u * (3 - 2 * u)), rot=2.0 * math.sin(t * 1.3) + 5 * math.sin(t * 9) * win(t, *ENTER, 0.2))
    kw['dy'] = -0.01 * abs(math.sin(t * 9)) * win(t, *ENTER, 0.2) - 0.008 * talk * abs(math.sin(t * 18))
    return kw
def float_at(t):
    if not (FLOW[0] <= t < FLOW[1]): return None
    return -0.30 + 1.75 * lin(t, *FLOW)

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=1.5); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
    KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); BEAM19[0] = None; SPARK19[0] = None
    gkw = {}
    for t0, t1, k in GTEXTS:
        if t0 <= t < min(t1, OFF_T if k == '06' else t1) and (k != '06' or flick(t) > 0):
            lines, gs = GT[k]; gkw['gtext'] = lines
            if gs: gkw['gsize'] = gs
    tkw = {}
    for t0, t1, who, txt in BTEXTS:
        if t0 <= t < t1: tkw['etext' if who == 'E' else 'atext'] = txt
    im = compose20(tail=float_at(t), zoom=Z20, t=t, eve_kw=eve_state(t), adamo_kw=adamo_state(t), glow=glow_at(t), mood='nise', **gkw, **tkw).convert('RGBA')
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9))                 # 夕方の風
    mix += noise(END, 0.012, lp=0.05, seed=12) * (0.6 + 0.4 * np.sin(tt * 2.3))                # 川のせせらぎ
    put(fade(sweep(300, 1450, 1.2, 0.05) + sweep(310, 1530, 1.2, 0.035), 0.3, 0.5), LIGHT_T)   # キーン（少しずれた音が2つ）
    put(fade(tone(1450, OFF_T - LIGHT_T - 1.0, 0.007) + tone(1530, OFF_T - LIGHT_T - 1.0, 0.005), 0.5, 0.05), LIGHT_T + 1.0)
    put(fade(noise(OFF_T - FLICK[0], 0.03, lp=0.9, seed=21) * (np.random.default_rng(5).random(int(SR * (OFF_T - FLICK[0]))) > 0.7), 0.05, 0.05), FLICK[0])   # じじっ（ちらつき）
    put(fade(tone(90, 0.12, 0.09, attack=0.002, decay=0.05), 0.001, 0.05), OFF_T)                # ぷつっ
    for k in range(5): put(fade(noise(0.10, 0.04, lp=0.08, seed=60 + k), 0.01, 0.08), FLOW[0] + 0.4 + k * 1.3)   # ちゃぷ、ちゃぷ（ヘビ）
    for k in range(3): put(tone(620 + 80 * k, 0.25, 0.02, attack=0.01, decay=0.1), STEP_T[0] + k * 0.35)          # ふみだす（かるい音）
    for k in range(5): put(fade(noise(0.04, 0.04, lp=0.3, seed=30 + k), 0.002, 0.03), ENTER[0] + k * 0.4)      # ざっ、ざっ（アダモ）
    put(tone(110, 1.6, 0.06, attack=0.2, decay=0.9), 34.6)                                      # どん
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
                        os.path.join(OUTDIR, 'ep20_にせの光.mp4')], check=True)
        print('done')
