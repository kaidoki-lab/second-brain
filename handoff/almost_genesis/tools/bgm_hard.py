"""終わりの音楽（激しいほう）。2026-12-11 まろさん「終わりの音楽を激しいのに」
160BPM のロックふう：バスドラ、スネア、ハイハット、ひずんだベース、パワーコードの刻み。全部コードで作る（著作物なし）。
  from bgm_hard import hard_bgm
  x = hard_bgm(秒数, sr=48000)   # モノラル、最大およそ 1.0
"""
import numpy as np

def hard_bgm(dur, sr=48000, bpm=160, seed=1):
    n = int(sr * dur); out = np.zeros(n); rg = np.random.default_rng(seed)
    beat = 60 / bpm; t = np.arange(n) / sr
    def put(x, at, g=1.0):
        i = int(sr * at); j = min(n, i + len(x))
        if i < n: out[i:j] += x[:j - i] * g
    def env(d, dec): tt = np.arange(int(sr * d)) / sr; return np.exp(-tt / dec)
    def kick():
        d = 0.25; tt = np.arange(int(sr * d)) / sr; f = 45 + 90 * np.exp(-tt / 0.03)
        return np.sin(2 * np.pi * np.cumsum(f) / sr) * env(d, 0.09)
    def snare():
        d = 0.2; nz = rg.normal(0, 1, int(sr * d)); nz = nz - np.convolve(nz, np.ones(8) / 8, 'same')
        tt = np.arange(int(sr * d)) / sr
        return (nz * 0.7 + np.sin(2 * np.pi * 190 * tt) * 0.5) * env(d, 0.06)
    def hat():
        d = 0.05; nz = rg.normal(0, 1, int(sr * d)); nz = nz - np.convolve(nz, np.ones(4) / 4, 'same')
        return nz * env(d, 0.012)
    def crash():
        d = 1.6; nz = rg.normal(0, 1, int(sr * d)); nz = nz - np.convolve(nz, np.ones(3) / 3, 'same')
        return nz * env(d, 0.5)
    def saw(f, d):
        tt = np.arange(int(sr * d)) / sr; return 2 * ((f * tt) % 1.0) - 1
    # 1小節＝4拍。コード進行 E→C→D→E（ルートの周波数、Hz）
    prog = [82.41, 65.41, 73.42, 82.41]
    bars = int(np.ceil(dur / (4 * beat)))
    put(crash(), 0, 0.35)
    for b in range(bars):
        root = prog[b % 4]; b0 = b * 4 * beat
        for k in range(4):
            put(kick(), b0 + k * beat, 0.9)
            if k in (1, 3): put(snare(), b0 + k * beat, 0.55)
        put(kick(), b0 + 2.5 * beat, 0.6)
        for k in range(8):
            put(hat(), b0 + k * beat / 2, 0.25 if k % 2 else 0.35)
            bs = saw(root, beat / 2 * 0.9) * env(beat / 2 * 0.9, 0.12)       # ベースは8分で刻む
            put(np.tanh(bs * 3) * 0.35, b0 + k * beat / 2)
            pc = (saw(root * 2, beat / 2 * 0.8) + saw(root * 3, beat / 2 * 0.8) + saw(root * 4, beat / 2 * 0.8)) / 3   # パワーコード
            put(np.tanh(pc * 4) * 0.22 * env(beat / 2 * 0.8, 0.15), b0 + k * beat / 2)
        if b % 2 == 1: put(crash(), b0 + 4 * beat - 0.001, 0.2)
    lead = [4, 7, 9, 7, 11, 9, 7, 4]   # 上で鳴る短いフレーズ（半音、E3から）
    for k, s in enumerate(lead * bars):
        at = k * beat; f = 164.81 * 2 ** (s / 12)
        if at < dur: put(np.tanh(saw(f, beat * 0.9) * 2.5) * env(beat * 0.9, 0.25) * 0.12, at)
    out *= np.interp(t, [0, 0.02, dur - 0.8, dur], [0, 1, 1, 0])
    return out / max(np.abs(out).max(), 1e-6)
