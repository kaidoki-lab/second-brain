"""27話目「セッツ」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep27_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep27_render.py（静止画シート v4、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  夜の岩かげを外から（ゆれ、湯気、花びら、ログが ■ で黒くつぶれる）→ 暗転 → 朝。……また、むずむずする → ぽんっ（ひとつ）→ ころん
  → ログ Settsu : Create →「……ひとり？」→ ログを見上げて、胸の結晶が光る「……おぼえた」→ 空が光って「アベルンの、かわりであるな」
  →「……かわりじゃない」（セッツはきょとん）→ イヴルのそばへ、頭をなでる「……セッツ」→ ドン
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep27_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

# ---- 台本（秒） ----
SHAKE = (0.8, 5.6); STEAM_T = (1.0, 2.0); PET_T = (2.0, 3.0); NLOG_T = 2.6     # 夜
DARK = (5.6, 6.3); MORN_T = 6.6                                                   # 暗転 → 朝
VO = {'01': 7.3, '02': 14.6, '03': 17.3, '04': 20.2, '05': 23.9, '06': 27.6}
WHO = {'01': 'E', '02': 'A', '03': 'Z', '04': 'G', '05': 'E', '06': 'E'}
TXT = {'01': '……また、むずむずする', '02': '……ひとり？', '03': '……おぼえた', '05': '……かわりじゃない', '06': '……セッツ'}
WHISPERS = ()
GT = [('アベルンの、', 0.09), ('かわりであるな', 0.15)]
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
SWELL = (10.3, 11.5); POP = 11.7; LAND = 13.1; LOG_T = 13.4         # ふくらむ、ぽんっ、ころん、ログ
LOOKUP = (16.0, 19.2); CRYS = (16.7, 17.1, 18.8, 19.3)              # ログを見上げる、結晶が光る
LIGHT_T = 19.6; GOD_END27 = 23.8                                       # 空が光る（ゴッドン）
IKARI_T = 23.6; KYOTON_T = 24.0                                      # イヴルが怒る、セッツがきょとん
WALK = (25.0, 26.2); NADE = (26.0, 26.9)                             # セッツがイヴルのそばへ、イヴルが手をのばす
BGM_TAIL = 3.0
BGM_START = (VO['06'] + VLEN['06'] * SPEED + 0.9) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
NLOG = [(NLOG_T, 'SYSTEM', 'Adamo + Evru : ■■■■■■')]
ZLOG = [(LOG_T, 'SYSTEM', 'Settsu : Create')]
Z_NADE = dict(x=0.725, feet=0.94)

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

def shake_rock(t):
    if not (SHAKE[0] <= t < SHAKE[1]): return 0.0
    ph = (t - SHAKE[0]) % 0.7
    return 0.006 * math.sin(t * 9) + 0.012 * math.exp(-ph / 0.12) * math.sin(ph * 60)

def adamo_state(t):
    talk = env(AENV, t)
    if t < POP: kw = A('konwaku', rot=-12 + 2 * math.sin(t * 0.9), dy=0.01)          # 朝：ぐったり
    else:
        kw = A('odoroki', rot=2.0 * math.sin(t * 1.3) * 0.4)
        if VO['02'] - 0.3 <= t < VO['03']: kw.update(expr='konwaku', rot=kw['rot'] + 8 * win(t, VO['02'] - 0.3, VO['03'], 0.3))
        if t >= GOD_END27 + 1.0: kw['expr'] = 'futsu'
    kw['dy'] = kw.get('dy', 0.0) - 0.008 * talk * abs(math.sin(t * 18))
    return kw

def eve_state(t):
    talk = env(EENV, t)
    if t < POP:
        wig = 0.06 * math.sin(t * 13) * (1 if t > MORN_T + 0.4 else 0)
        g = key([(0, 1.0), (SWELL[0], 1.0), (SWELL[1], 1.9)], t)
        kw = E('konwaku', blush=0.4, tilt=-8 + 3 * math.sin(t * 2), buds=(1.6 * g * 0.85 + wig, 1.4 * g * 0.85 - wig), **SIT_E)
        if t > SWELL[0]: kw['expr'] = 'odoroki'
    elif t < IKARI_T:
        kw = E('odoroki', tilt=4 * math.sin(t * 1.25 + 0.6), buds=(0.0, 0.0), **SIT_E)
    elif t < NADE[0]:
        kw = E('ikari', tilt=-6 + 1.5 * math.sin(t * 1.4), buds=(0.0, 0.0), **SIT_E)
    else:
        up = key([(NADE[0], 0.0), (NADE[1], 1.0)], t); pat = 4 * math.sin((t - NADE[1]) * 5) * (t > NADE[1])
        arm = tuple(b * up for b in NADE27['armL']); arm = (arm[0] + pat, arm[1], arm[2])
        kw = E('kanashii', tilt=14 * up - 6 * (1 - up), buds=(0.0, 0.0), armL=arm, front=up > 0.5, **SIT_E)
    kw['dy'] = kw.get('dy', 0.0) - 0.006 * talk * abs(math.sin(t * 17))
    return kw

def arc(t, t0, t1, p0, p1, h):
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - h * 4 * u * (1 - u), u
def settsu_state(t):
    if t < POP: return None
    g = Z_GROUND; talk = env(ZENV, t)
    if t < LAND:                                                         # つぼみから飛び出して、ころん
        x, f, u = arc(t, POP, LAND, (BUD_HEAD[0] + 0.03, BUD_HEAD[1] + 0.02), (g['x'], g['feet']), 0.12)
        return dict(x=x, feet=f, rot=-360 * u, k=0.6 + 0.4 * u, pose=dict(face='odoroki', armL=70, armR=70))
    s = t - LAND
    sq = 1 - 0.18 * math.exp(-s / 0.12) * math.cos(s * 30)              # 着地でぷにっ
    rot = 14 * key([(LAND, 1.0), (LAND + 0.3, 1.0), (LAND + 0.8, 0.0)], t)
    pose = dict(face='odoroki' if t < LAND + 1.3 else 'futsu', armL=30 * key([(LAND, 1.0), (LAND + 0.8, 0.0)], t), armR=30 * key([(LAND, 1.0), (LAND + 0.8, 0.0)], t))
    x, f = g['x'], g['feet']
    if t < LOOKUP[0]: pose['head'] = 8 * math.sin((t - LAND) * 2.2) * (t > LAND + 1.0)          # きょろきょろ
    elif t < LIGHT_T:
        u = win(t, LOOKUP[0], LOOKUP[1], 0.35); pose.update(head=-10 * u, armL=12 * u, armR=12 * u); rot -= 4 * u
    elif t < KYOTON_T: pose.update(face='odoroki', head=8 * win(t, LIGHT_T, KYOTON_T, 0.3))
    else:
        pose.update(head=-14)
        w = key([(WALK[0], 0.0), (WALK[1], 1.0)], t)                    # イヴルのそばへ、てくてく
        x = g['x'] + (Z_NADE['x'] - g['x']) * w; f = g['feet'] + (Z_NADE['feet'] - g['feet']) * w
        if WALK[0] < t < WALK[1]: f -= 0.008 * abs(math.sin((t - WALK[0]) * 10)); rot += 4 * math.sin((t - WALK[0]) * 10)
        if t >= WALK[1]: rot += -8 * key([(WALK[1], 0.0), (WALK[1] + 0.4, 1.0)], t); pose['head'] = -10
        if t >= VO['06'] + 0.3: pose['face'] = 'warai'
    return dict(x=x, feet=f, rot=rot + 1.2 * math.sin(t * 2.1), sy=sq * (1 + 0.01 * math.sin(t * 3) + 0.03 * talk), pose=pose)

def light(im, t):
    g = key([(LIGHT_T, 0.0), (LIGHT_T + 0.6, 1.0), (GOD_END27 - 0.6, 1.0), (GOD_END27, 0.0)], t) if LIGHT_T <= t < GOD_END27 else 0.0
    if g <= 0: return im
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for k in range(6):
        w = FW * (0.35 + 0.12 * k)
        d.polygon([(FW * 0.5 - w * 0.25, 0), (FW * 0.5 + w * 0.25, 0), (FW * 0.5 + w * 0.6, FH), (FW * 0.5 - w * 0.6, FH)], fill=(255, 250, 225, int(45 * g)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.03))); return im

def blackout(t):
    if t < 0.6: return 1 - t / 0.6
    if DARK[0] <= t < MORN_T: return min(1.0, (t - DARK[0]) / (DARK[1] - DARK[0]))
    if MORN_T <= t < MORN_T + 0.6: return 1 - (t - MORN_T) / 0.6
    return 0.0

def make_frame(n):
    t = n / FPS * SPEED
    if t < MORN_T:
        st = key([(STEAM_T[0], 0.0), (STEAM_T[1], 1.0)], t); pe = key([(PET_T[0], 0.0), (PET_T[1], 1.0)], t)
        im = night27(NLOG, t, type_on=True, shake=shake_rock(t), st=st, pe=pe).convert('RGBA')
    else:
        set14(D=DOLLHEAD, NI=0.0, MO=1.0)
        z = settsu_state(t); kids = {'Z': z} if z else {}
        bu = (t - POP) / 1.0
        gl = key([(LIGHT_T, 0.0), (LIGHT_T + 0.6, 1.0), (GOD_END27 - 0.6, 1.0), (GOD_END27, 0.0)], t) if LIGHT_T <= t < GOD_END27 else 0.0
        crys = key([(CRYS[0], 0.0), (CRYS[1], 1.0), (CRYS[2], 1.0), (CRYS[3], 0.0)], t) * (1 + 0.1 * math.sin(t * 9))
        log = ZLOG if LOG_T <= t < LIGHT_T else ()
        gt = GT if VO['04'] <= t < GOD_END27 else None
        im = compose27(kids, burst=bu if 0 <= bu < 1 else None, log=log, crystal=crys if CRYS[0] <= t < CRYS[3] else 0.0, t=t, type_on=True,
                       hand_front=t >= NADE[0] + 0.5, zoom=ZR14, eve_kw=eve_state(t), adamo_kw=adamo_state(t),
                       glow=gl, mood='tokui' if gl > 0 else 'heijou', gtext=gt).convert('RGBA')
        im = light(im, t)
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
    b = blackout(t)
    if b > 0: im = Image.blend(im.convert('RGB'), Image.new('RGB', im.size, 'black'), b)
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
    mix += noise(END, 0.03, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * ((tt < DARK[1]) | (tt > MORN_T))   # 夜風、朝の風
    for k in range(5):                                                                        # 夜：虫
        put(np.sin(2 * np.pi * 4200 * np.arange(int(SR * 0.05)) / SR) * np.hanning(int(SR * 0.05)) * 0.012, 0.2 + k * 0.13)
    k = 0; t0 = SHAKE[0]
    while t0 < SHAKE[1] - 0.2:                                                                # ガシャン（ゆれ）と、ギシ…ギシ…（14話目と同じ）
        put(fade(noise(0.18, 0.10, lp=0.35, seed=80 + k), 0.003, 0.12), t0)
        for h in (1800, 2650, 3900): put(np.sin(2 * np.pi * h * np.arange(int(SR * 0.25)) / SR) * np.exp(-np.arange(int(SR * 0.25)) / SR / 0.06) * 0.02, t0)
        cr = sweep(380, 300, 0.30, 0.05) * (1 + 0.5 * np.sign(np.sin(np.arange(int(SR * 0.30)) / SR * 2 * np.pi * 38)))
        put(fade(cr, 0.03, 0.08), t0 + 0.35)
        t0 += 0.7; k += 1
    for k in range(14): put(fade(noise(0.025, 0.05, lp=0.5, seed=300 + k), 0.002, 0.01), NLOG_T + k * 0.025)   # ログ：カタカタ
    put(sweep(140, 60, 0.4, 0.12, decay=0.2), NLOG_T + 0.45)                                  # ブツッ（黒くつぶれる）
    for k in range(6):                                                                        # 朝：小鳥
        t0 = MORN_T + 0.2 + k * 0.6 + 0.1 * (k % 2)
        put(sweep(3200, 4200, 0.07, 0.03, decay=0.04), t0); put(sweep(3600, 4400, 0.06, 0.025, decay=0.04), t0 + 0.11)
    for k in range(int((SWELL[1] - MORN_T - 0.6) / 0.25)):                                    # むずむず
        put(sweep(500 + 40 * (k % 3), 620, 0.08, 0.03, decay=0.05), MORN_T + 0.6 + k * 0.25)
    put(fade(sweep(300, 700, SWELL[1] - SWELL[0], 0.04), 0.2, 0.1), SWELL[0])                 # ふくらむ
    put(sweep(600, 1500, 0.14, 0.16, decay=0.07), POP); put(fade(noise(0.06, 0.1, lp=0.3, seed=30), 0.003, 0.05), POP)   # ぽんっ
    put(sweep(240, 160, 0.10, 0.14, decay=0.05), LAND); put(sweep(200, 150, 0.08, 0.08, decay=0.04), LAND + 0.16)       # ころん
    for k in range(14): put(fade(noise(0.025, 0.05, lp=0.5, seed=200 + k), 0.002, 0.01), LOG_T + k * 0.025)             # ログ：カタカタ
    put(fade(sweep(1800, 2600, 0.9, 0.035), 0.2, 0.5), CRYS[0]); put(tone(2600, 0.6, 0.03, decay=0.25), CRYS[1])       # 結晶：キラン
    put(fade(sweep(200, 1200, 1.2, 0.05), 0.3, 0.5), LIGHT_T)                                 # 光
    for k in range(int((WALK[1] - WALK[0]) / 0.3)): put(sweep(420, 300, 0.06, 0.05, decay=0.03), WALK[0] + k * 0.3)      # てくてく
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
                        os.path.join(OUTDIR, 'ep27_セッツ.mp4')], check=True)
        print('done')
