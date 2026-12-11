"""終わりの音楽（激しいほう）。2026-12-11 まろさん「終わりの音楽を激しいのに」→ v1 は「はげしくない」→ v2
v2：190BPM のメタルふう。入りにドーン（低い衝撃音＋シンバル）、バスドラは8分の連打、スネアは2拍と4拍、
ハイハットは16分、ひずませた分厚いギター（パワーコード＋1オクターブ下）を16分で刻み、毎小節シンバル。
上でトレモロのフレーズ。全部コードで作る（著作物なし）。
  from bgm_hard import hard_bgm
  x = hard_bgm(秒数, sr=48000)   # モノラル、最大 1.0。音圧を上げてあるので、混ぜる量は 0.5 前後
"""
import numpy as np

def hard_bgm(dur, sr=48000, bpm=190, seed=1, gap=0.32):
    """頭に「ドン！」（低い衝撃音、スネア、シンバルを重ねた一発）、gap 秒あけてから激しい曲（2026-12-11 まろさん「ドン！ってあたまにきてから激しいのがいい」）"""
    n = int(sr * dur); x = np.zeros(n); rg = np.random.default_rng(seed + 100)
    tt = np.arange(int(sr * min(dur, 1.5))) / sr
    boom = np.tanh(np.sin(2 * np.pi * np.cumsum(28 + 90 * np.exp(-tt / 0.06)) / sr) * np.exp(-tt / 0.5) * 4)
    slam = np.tanh((rg.normal(0, 1, len(tt)) * 0.9 + np.sin(2 * np.pi * 160 * tt)) * np.exp(-tt / 0.09) * 3)
    cr = rg.normal(0, 1, len(tt)); cr = (cr - np.convolve(cr, np.ones(2) / 2, 'same')) * np.exp(-tt / 0.6)
    hit = boom * 1.0 + slam * 0.6 + cr * 0.45
    x[:len(hit)] += hit / max(np.abs(hit).max(), 1e-6)
    band = _band(dur - gap, sr, bpm, seed)
    i = int(sr * gap); x[i:i + len(band)] += band * 0.95
    x *= np.interp(np.arange(n) / sr, [0, dur - 0.5, dur], [1, 1, 0])
    return x / max(np.abs(x).max(), 1e-6)

def _band(dur, sr=48000, bpm=190, seed=1):
    n = int(sr * dur); out = np.zeros(n); rg = np.random.default_rng(seed)
    beat = 60 / bpm; t = np.arange(n) / sr
    def put(x, at, g=1.0):
        i = int(sr * at); j = min(n, i + len(x))
        if 0 <= i < n: out[i:j] += x[:j - i] * g
    def env(d, dec): tt = np.arange(int(sr * d)) / sr; return np.exp(-tt / dec)
    def hp(x, k): return x - np.convolve(x, np.ones(k) / k, 'same')
    def kick():
        d = 0.18; tt = np.arange(int(sr * d)) / sr; f = 50 + 140 * np.exp(-tt / 0.02)
        click = rg.normal(0, 1, len(tt)) * np.exp(-tt / 0.002) * 0.5
        return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / sr) * env(d, 0.07) + click) * 2.5)
    def snare():
        d = 0.22; tt = np.arange(int(sr * d)) / sr
        return np.tanh((hp(rg.normal(0, 1, len(tt)), 6) * 0.9 + np.sin(2 * np.pi * 200 * tt) * 0.6) * env(d, 0.07) * 2)
    def hat(): d = 0.04; return hp(rg.normal(0, 1, int(sr * d)), 3) * env(d, 0.01)
    def crash(): d = 1.4; return hp(rg.normal(0, 1, int(sr * d)), 2) * env(d, 0.45)
    def saw(f, d): tt = np.arange(int(sr * d)) / sr; return 2 * ((f * tt + rg.random() * 0.1) % 1.0) - 1
    def guitar(root, d, mute=True):   # パワーコード（1度・5度・8度）＋1オクターブ下、強くひずませる
        x = saw(root, d) + saw(root * 1.4983, d) + saw(root * 2, d) * 0.8 + saw(root * 0.5, d) * 0.9 + saw(root * 1.005, d) * 0.6
        x = np.tanh(x * 6)
        x = np.convolve(x, np.ones(6) / 6, 'same')            # 耳に痛い高音を少し丸める
        return x * (env(d, 0.06) if mute else env(d, 0.6))
    prog = [82.41, 82.41, 98.0, 73.42]   # E E G D（ルート Hz）
    bars = int(np.ceil(dur / (4 * beat)))
    for b in range(bars):
        root = prog[b % 4]; b0 = b * 4 * beat
        put(crash(), b0, 0.45)
        for k in range(8): put(kick(), b0 + k * beat / 2, 0.8)               # 8分の連打
        for k in (1, 3): put(snare(), b0 + k * beat, 0.8)
        for k in range(16): put(hat(), b0 + k * beat / 4, 0.3 if k % 2 else 0.45)
        for k in range(16):                                                   # 16分で刻む。各拍の頭はのばす
            put(guitar(root, beat / 4 * 0.95, mute=k % 4 != 0), b0 + k * beat / 4, 0.55)
    for k in range(int(dur / (beat / 4))):                                   # トレモロのフレーズ（上）
        s = [12, 15, 19, 17, 15, 12, 10, 12][(k // 8) % 8]
        f = 164.81 * 2 ** (s / 12)
        put(np.tanh(saw(f, beat / 4 * 0.9) * 4) * env(beat / 4 * 0.9, 0.08) * 0.22, k * beat / 4)
    out = np.tanh(out * 1.6)                                                  # 全体の音圧を上げる
    out *= np.interp(t, [0, 0.005, dur], [0, 1, 1])
    return out / max(np.abs(out).max(), 1e-6)

def duck(bgm, voice, sr=48000, amount=0.55):
    """声が鳴っている間だけ、BGMを下げる（声が聞こえるように）。bgm と voice は同じ長さ・同じ時間軸"""
    hop = int(sr * 0.01); n = len(voice) // hop
    e = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    e = np.clip(e / max(e.max(), 1e-6) * 4, 0, 1)
    k = np.exp(-np.arange(25) / 8); k /= k.sum(); e = np.convolve(e, k)[:n]   # すぐ戻らず、少し尾を引く
    g = 1 - amount * np.repeat(e, hop)
    g = np.pad(g, (0, max(0, len(bgm) - len(g))), constant_values=1)[:len(bgm)]
    return bgm * g
