"""41話目「かけら」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep41_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep41_render.py。台本の秒で書き、動画は --speed の速さで進む。
  企画 v2（静止画シート v1）：夕方、ひとりのセッツ → ゴッドン「ひとりでは、さびしかろう」→「……さびしい？」→ 機構が胸の結晶のかけらを取る
  → かけらから エノ が生まれる「……だれ？」→「……おぼえた」→ アダモ「……かえしてって、いわないの？」→ ゴッドン「……そだてるのである」
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep41_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
VO = {'01': 5.2, '02': 9.4, '03': 11.8, '04': 25.6, '05': 27.6, '06': 30.0, '07': 33.8}
WHO = {'01': 'G', '02': 'Z', '03': 'G', '04': 'N', '05': 'Z', '06': 'A', '07': 'G'}
TXT = {'01': [('ひとりでは、', 0.34), ('さびしかろう', 0.40)], '02': '……さびしい？', '03': [('こどもをつくるのである。', 0.18), ('材料は……', 0.24)],
       '04': '……だれ？', '05': '……おぼえた', '06': '……かえしてって、いわないの？', '07': [('……そだてるのである', 0.34)]}
MOOD = {'01': 'heijou', '03': 'tokui', '07': 'yorokobi'}
WHISPERS = ()
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
DESC = (2.6, 5.0)                                      # ゴッドンが下りてくる
POP = 12.4                                             # 機構がポン
REACH = (16.4, 18.6); TAKE = 19.0; BACK = (19.6, 21.2) # 機構が胸までのびる、かけらを取る、もどる
DROP = (21.2, 22.4)                                    # かけらが地面へ
BIRTH = (22.4, 24.4)                                   # 光って、エノが生まれる
PEEK = 16.0; EVE_T = 29.4                              # アダモがのぞく、イヴルも出てくる
ENO_X, CX, CY = 0.80, CH41[0], CH41[1]
CHIME_T = VO['07'] + VLEN['07'] * SPEED + 0.6
BGM_TAIL = 3.0
BGM_START = (CHIME_T + 1.2) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items()]

def win(t, a, b, r=0.3):
    u = min(1.0, max(0.0, (t - a) / r), max(0.0, (b - t) / r)); return u * u * (3 - 2 * u)
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def sm(u): return u * u * (3 - 2 * u)

def scene_at(t):
    g = dict(O41, **HIDE); br = math.sin(t * 1.4)
    # セッツ
    look = -10 if t < VO['02'] else (12 if t < VO['02'] + 1.6 else -8)
    face = 'futsu'
    if DESC[0] + 1.0 < t < VO['02'] or POP < t < BIRTH[1] + 1.0: face = 'odoroki'
    if t >= VO['05'] - 0.2: face = 'warai'
    g['adult'] = AD(face=face, head=look + 1.5 * br); g['acrystal'] = win(t, VO['05'] - 0.4, VO['06'] + 1.0, 0.5) if t >= VO['05'] - 0.4 else 0.0
    # ゴッドン
    if t >= DESC[0]:
        mood = 'heijou'
        for k in ('01', '03', '07'):
            if t >= VO[k] - 0.3: mood = MOOD[k]
        if VO['02'] - 0.2 < t < VO['03'] - 0.3: mood = 'konwaku'
        if BIRTH[0] < t < VO['07'] - 0.3: mood = 'yorokobi'
        u = sm(lin(t, *DESC)); g['god'] = GOD(cy=-0.45 + 0.47 * u, glow=u * (0.75 + 0.25 * math.sin(t * 1.8)), mood=mood, t=t)
    # 機構
    if POP <= t < BACK[1]:
        e = sm(lin(t, POP, POP + 0.5)); y1 = 0.36 + 0.10 * e; x = 0.5
        if t >= REACH[0]:
            r = sm(lin(t, *REACH)); x = 0.5 + (CX - 0.5) * r; y1 = 0.46 + (CY - 0.01 - 0.46) * r
        if t >= BACK[0]:
            r = sm(lin(t, *BACK)); x = CX + (0.5 - CX) * r; y1 = (CY - 0.01) + (0.36 - (CY - 0.01)) * r
        g['mech'] = dict(x=x, y0=0.36, y1=y1)
        if t >= TAKE:                                                       # かけらを先につけて運ぶ
            g['piece41'] = dict(x=x, y=y1 + 0.01, h=0.035, glow=1.0)
    # かけら → 地面 → エノ
    if DROP[0] <= t < BIRTH[0] + 0.6:
        r = lin(t, *DROP); px = 0.5 + (ENO_X - 0.5) * r; py = 0.37 + (0.955 - 0.37) * (r * r)
        g['piece41'] = dict(x=px, y=py, h=0.035, rot=200 * r, glow=1.0 + 0.5 * lin(t, BIRTH[0], BIRTH[0] + 0.6))
    if BIRTH[0] <= t < BIRTH[1] + 1.2:
        g['spark'] = (ENO_X, 0.93, 0.03 + 0.07 * lin(t, BIRTH[0], BIRTH[1]), int(20 + 50 * win(t, BIRTH[0], BIRTH[1] + 1.2, 0.6)), int(t * 8))
    if t >= BIRTH[0] + 0.6:
        s = sm(lin(t, BIRTH[0] + 0.6, BIRTH[1])); gl = 1 - lin(t, BIRTH[1], BIRTH[1] + 1.5)
        head = -14 if VO['04'] - 0.6 < t < VO['06'] else 2 * br
        g['eno'] = dict(x=ENO_X, feet=0.975, k=0.3 + 0.7 * s, glow=gl * 0.8, head=head, face='warai' if t >= VO['06'] else 'futsu')
    # アダモ、イヴル
    if t >= PEEK:
        g['adamo_kw'] = A('konwaku' if t >= VO['06'] - 0.3 else 'odoroki', dx=-0.62, rot=0.6 * br)
    if t >= EVE_T:
        g['eve_kw'] = E('uttori' if t >= VO['07'] else 'futsu', dx=-0.50 - 0.3 * (1 - sm(lin(t, EVE_T, EVE_T + 0.8))))
    return g, 0.0

def make_frame(n):
    t = n / FPS * SPEED
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    g, night = scene_at(t)
    for t0, t1, who, txt in BTEXTS:
        if not (t0 <= t < t1): continue
        if who == 'G': g['gt'] = txt
        elif who == 'Z': g['atext40'] = txt
        elif who == 'N': g['etext41'] = txt
        elif who == 'A': g['atext'] = txt
    if 'gt' in g and 'god' not in g: g.pop('gt')
    im = compose41(**g).convert('RGB')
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
    for k, f in enumerate((196, 247, 294)): put(fade(tone(f, 3.0, 0.02, attack=0.8, decay=1.5), 0.8, 1.0), DESC[0] + k * 0.3)   # ゴッドンが下りてくる
    put(sweep(300, 900, 0.09, 0.3, decay=0.04), POP); put(tone(620, 0.4, 0.08, decay=0.1), POP + 0.03)                  # 機構がポン
    put(fade(sweep(200, 420, REACH[1] - REACH[0], 0.02), 0.2, 0.3), REACH[0])                                              # 機構がのびる
    put(fade(tone(1568, 0.5, 0.03, attack=0.005, decay=0.2) + tone(2349, 0.5, 0.015, attack=0.005, decay=0.15), 0.005, 0.2), TAKE)   # かけらを取る（ちりん）
    put(fade(sweep(420, 220, BACK[1] - BACK[0], 0.02), 0.2, 0.3), BACK[0])                                                 # もどる
    put(fade(sweep(1800, 700, DROP[1] - DROP[0], 0.012), 0.05, 0.2), DROP[0])                                              # 落ちる
    put(fade(tone(2093, 0.3, 0.03, attack=0.002, decay=0.1), 0.002, 0.1), DROP[1])                                         # ころん
    for k, f in enumerate((784, 988, 1175, 1568, 1976)): put(fade(tone(f, 1.6, 0.016, attack=0.01, decay=0.6), 0.01, 0.6), BIRTH[0] + k * 0.18)   # 光の粒
    put(fade(tone(1568, 0.8, 0.016, attack=0.05, decay=0.4), 0.05, 0.3), VO['05'] - 0.4)       # 結晶がやさしく光る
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
                        os.path.join(OUTDIR, 'ep41_かけら.mp4')], check=True)
        print('done')
