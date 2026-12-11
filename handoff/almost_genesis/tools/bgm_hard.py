"""終わりの音楽（激しいほう）。全部コードで作る（著作物なし）。
経緯（2026-12-11 まろさん）：
  「終わりの音楽を激しいのに」→ v1 ロックふう160BPM →「はげしくない」→ v2 メタルふう190BPM
  →「ギリギリまでまってから」「ドン！ってあたまにきてから」→ 最後のセリフのあとに「ドン！」、少しあけて曲
  →「まだまだ小さい」＝迫力（音が軽い・薄い）→ v3：重く分厚く
v3：低いチューニング（D）、ギターは4本重ねて左右にずらしたような厚み、ひずみのあとにキャビネットふうの高音カット、
  サブベース（ルートの1オクターブ下のサイン波）、深いバスドラ、残響つきの大きなスネア、全体に部屋の残響。
  「ドン！」はサブの落ちる音、スネア、シンバル、残響を重ねる。
  from bgm_hard import hard_bgm
  x = hard_bgm(秒数, sr=48000)   # モノラル、最大 1.0
"""
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve

def _f(x, sr, kind, fc, order=2):
    b, a = butter(order, fc / (sr / 2), kind); return lfilter(b, a, x)

def _reverb(x, sr, dec=0.35, length=1.0, wet=0.3, seed=5):
    rg = np.random.default_rng(seed); tt = np.arange(int(sr * length)) / sr
    ir = rg.normal(0, 1, len(tt)) * np.exp(-tt / dec); ir = _f(ir, sr, 'low', 5000); ir /= np.sqrt(np.sum(ir ** 2))
    y = fftconvolve(x, ir)[:len(x)]
    return x * (1 - wet) + y * wet * 0.6

def hard_bgm(dur, sr=48000, bpm=190, seed=1, gap=0.32):
    """頭に「ドン！」、gap 秒あけてから激しい曲"""
    n = int(sr * dur); x = np.zeros(n); rg = np.random.default_rng(seed + 100)
    tt = np.arange(int(sr * min(dur, 1.8))) / sr
    sub = np.sin(2 * np.pi * np.cumsum(25 + 110 * np.exp(-tt / 0.05)) / sr) * np.exp(-tt / 0.7)
    boom = np.tanh(sub * 5)
    slam = np.tanh((rg.normal(0, 1, len(tt)) * 0.9 + np.sin(2 * np.pi * 170 * tt)) * np.exp(-tt / 0.1) * 3)
    cr = _f(rg.normal(0, 1, len(tt)), sr, 'high', 3000) * np.exp(-tt / 0.8)
    hit = _reverb(boom * 1.0 + slam * 0.55 + cr * 0.5, sr, dec=0.6, length=1.6, wet=0.45)
    x[:len(hit)] += hit / max(np.abs(hit).max(), 1e-6)
    band = _band(dur - gap, sr, bpm, seed)
    i = int(sr * gap); x[i:i + len(band)] += band * 0.95
    x *= np.interp(np.arange(n) / sr, [0, dur - 0.5, dur], [1, 1, 0])
    return x / max(np.abs(x).max(), 1e-6)

def _band(dur, sr=48000, bpm=190, seed=1):
    n = int(sr * dur); rg = np.random.default_rng(seed)
    beat = 60 / bpm; t = np.arange(n) / sr
    drums = np.zeros(n); gtr = np.zeros(n); bass = np.zeros(n); lead = np.zeros(n)
    def put(buf, x, at, g=1.0):
        i = int(sr * at); j = min(n, i + len(x))
        if 0 <= i < n: buf[i:j] += x[:j - i] * g
    def env(d, dec): tt = np.arange(int(sr * d)) / sr; return np.exp(-tt / dec)
    def kick():
        d = 0.32; tt = np.arange(int(sr * d)) / sr; f = 42 + 150 * np.exp(-tt / 0.025)
        body = np.sin(2 * np.pi * np.cumsum(f) / sr) * env(d, 0.12)
        click = _f(rg.normal(0, 1, len(tt)), sr, 'high', 2500) * np.exp(-tt / 0.003) * 0.6
        return np.tanh((body + click) * 2.2)
    def snare():
        d = 0.35; tt = np.arange(int(sr * d)) / sr
        nz = _f(_f(rg.normal(0, 1, len(tt)), sr, 'high', 900), sr, 'low', 8000)
        return np.tanh((nz * 1.0 + np.sin(2 * np.pi * 185 * tt) * 0.8 + np.sin(2 * np.pi * 330 * tt) * 0.3) * env(d, 0.09) * 2.5)
    def hat(): d = 0.05; return _f(rg.normal(0, 1, int(sr * d)), sr, 'high', 7000) * env(d, 0.012)
    def crash(): d = 1.4; return _f(rg.normal(0, 1, int(sr * d)), sr, 'high', 3500) * env(d, 0.5)
    def saw(f, d, ph=0.0): tt = np.arange(int(sr * d)) / sr; return 2 * ((f * tt + ph) % 1.0) - 1
    def guitar(root, d, mute):
        # パワーコード（1度・5度・8度）を、少しずつ音程をずらした4本で重ねる
        x = np.zeros(int(sr * d))
        for c in (-9, -3, 4, 10):
            m = 2 ** (c / 1200)
            x += saw(root * m, d, rg.random()) + saw(root * 1.4983 * m, d, rg.random()) * 0.8 + saw(root * 2 * m, d, rg.random()) * 0.6
        x = _f(x, sr, 'high', 90)                  # 低音のもたつきを切ってから
        x = np.tanh(x * 9)                          # 強くひずませ
        x = _f(x, sr, 'low', 4200, 4)               # スピーカーのように高音を落とす
        e = env(d, 0.07) if mute else env(d, 0.9); m = min(len(x), len(e))
        return x[:m] * e[:m]
    prog = [73.42, 73.42, 87.31, 65.41]   # D D F C（ルート Hz、低めのチューニング）
    bars = int(np.ceil(dur / (4 * beat)))
    for b in range(bars):
        root = prog[b % 4]; b0 = b * 4 * beat
        put(drums, crash(), b0, 0.5)
        for k in range(8): put(drums, kick(), b0 + k * beat / 2, 0.85)
        for k in (1, 3): put(drums, snare(), b0 + k * beat, 0.9)
        for k in range(16): put(drums, hat(), b0 + k * beat / 4, 0.25 if k % 2 else 0.35)
        for k in range(16):
            open_ = k % 4 == 0
            put(gtr, guitar(root, beat / 4 * (0.98 if open_ else 0.9), mute=not open_), b0 + k * beat / 4, 1.0 if open_ else 0.8)
            e = env(beat / 4 * 0.95, 0.12)   # サブベース（ルートの1オクターブ下）
            put(bass, np.sin(2 * np.pi * root / 2 * np.arange(len(e)) / sr) * e, b0 + k * beat / 4)
            e = env(beat / 4 * 0.95, 0.1)
            put(bass, np.tanh(saw(root, beat / 4 * 0.95)[:len(e)] * 4) * e[:len(saw(root, beat / 4 * 0.95))] * 0.5, b0 + k * beat / 4)
    for k in range(int(dur / (beat / 4))):
        s = [12, 15, 19, 17, 15, 12, 10, 12][(k // 8) % 8]
        sw = saw(146.83 * 2 ** (s / 12), beat / 4 * 0.9); e = env(beat / 4 * 0.9, 0.08); m = min(len(sw), len(e))
        put(lead, np.tanh(sw[:m] * 5) * e[:m], k * beat / 4)
    gtr = gtr / max(np.abs(gtr).max(), 1e-6); bass = _f(bass, sr, 'low', 400); bass /= max(np.abs(bass).max(), 1e-6)
    drums /= max(np.abs(drums).max(), 1e-6); lead = _f(lead, sr, 'low', 5000); lead /= max(np.abs(lead).max(), 1e-6)
    mix = gtr * 0.75 + bass * 0.7 + drums * 0.85 + lead * 0.18
    mix = _reverb(mix, sr, dec=0.25, length=0.8, wet=0.22)
    mix = np.tanh(mix * 1.4)
    return mix / max(np.abs(mix).max(), 1e-6)

def duck(bgm, voice, sr=48000, amount=0.55):
    """声が鳴っている間だけ、BGMを下げる（声が聞こえるように）。bgm と voice は同じ長さ・同じ時間軸"""
    hop = int(sr * 0.01); n = len(voice) // hop
    e = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    e = np.clip(e / max(e.max(), 1e-6) * 4, 0, 1)
    k = np.exp(-np.arange(25) / 8); k /= k.sum(); e = np.convolve(e, k)[:n]
    g = 1 - amount * np.repeat(e, hop)
    g = np.pad(g, (0, max(0, len(bgm) - len(g))), constant_values=1)[:len(bgm)]
    return bgm * g
