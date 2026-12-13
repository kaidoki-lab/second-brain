"""7話目「はずかしい」の完成動画を作る（1080x1920、24fps、1.5倍速）。
使い方: python ep07_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  絵は ep07_render.py の compose7 を使う（静止画シート v4、承認2/4）。台本の秒で書き、動画は --speed の速さで進む。
  寝ころがったまま → イヴルが実をわたす → かじる → 裸に気づく → 木のうしろへ歩いてかくれる →
  光がもどって引きの画（ゴッドン左上、木は右下）→ 機構が飛び出す → 殻をバッと閉じる → ドン！→ 終わりの音楽
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC, SPEED = _a('--scale', 0.5), _a('--speed', 1.5)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'ep07_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])
FPS = 24
END = 50.0

# ---- 台本（秒） ----
VO = {'01': 3.6, '02': 8.0, '03': 12.6, '04': 19.6, '05': 22.6, '06': 25.4, '07': 30.6, '08': 31.6, '09': 33.0, '10': 38.6, '11': 42.9}
WHO = {'01': 'E', '02': 'E', '03': 'A', '04': 'G', '05': 'A', '06': 'G', '07': 'A', '08': 'E', '09': 'G', '10': 'E', '11': 'G'}
TXT = {'01': 'はい', '02': '……わたしたち、なにも着てない', '03': 'はずかしい', '05': 'はだかだから、かくれてる', '07': 'イヴルが', '08': 'へびが',
       '10': '……あっちのほうが、はずかしい'}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}
GT = {'04': ([('アダモ、', 0.09), ('どこである？', 0.15)], 0.075), '06': ([('……あの実を、', 0.09), ('食べたであるな？', 0.15)], 0.075),
      '09': ([('へび？ そんなの、', 0.09), ('つくってないのである……やば', 0.15)], 0.06), '11': ([('み、みるなである！', 0.12)], 0.075)}
DON = 45.1                                  # ドン！
BGM_TAIL = 3.0
BGM_START = max(VO['11'] + VLEN['11'] * SPEED, DON + 0.3) / SPEED + 0.12
END = (BGM_START + BGM_TAIL) * SPEED
BTEXTS = [(t0, t0 + max(1.4, VLEN[k] * SPEED + 0.6), WHO[k], TXT[k]) for k, t0 in VO.items() if k in TXT]
GTEXTS = [(t0, t0 + max(1.6, VLEN[k] * SPEED + 0.8), k) for k, t0 in VO.items() if k in GT]

def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]

FADE_IN = 0.8                               # 6話目の暗転からもどる
# 怒り（2026-12-13 まろさん「ゴッドンの怒りをわかりやすくしたい。急に真っ赤になって、その瞬間に機構をだすようにしたい」）
ANGER = 25.1                                # 一瞬で真っ赤 → 同時に機構がポンと出る（そのまま最後に閉じるまで出ている）
RED = (235, 35, 25)
WIDE = [(0, 1.0), (18.0, 1.0), (19.4, 0.5), (99, 0.5)]                  # 光がもどるときに引く（ゴッドン左上、木は右下）
GLOW = [(0, 0.0), (18.2, 0.0), (19.2, 1.0), (99, 1.0)]
MOODLINE = [(0, 'heijou'), (22.4, 'konwaku'), (ANGER, 'ikari'), (32.5, 'konwaku'), (42.55, 'ikari')]
EMERGE = [(0, 0.0), (ANGER, 0.0), (ANGER + 0.15, 1.0), (42.6, 1.0), (42.85, 0.0), (99, 0.0)]   # 機構がポンと出る → バッと閉じる
FLICK = (32.3, 33.0)                        # あせって光が明滅
BITE, NOISE7 = 6.4, (6.45, 6.9)             # かぷっ、小さなノイズ
EAT_END = 7.3                               # 実を食べおわる（実が消える）
COVER = 38.3                                # イヴルが手で目をおおう

def moods_at(t):
    cur = MOODLINE[0][1]; prev = None; since = 99
    for tt, m in MOODLINE:
        if t >= tt: prev, cur, since = cur, m, t - tt
    return cur, prev, since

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
AENV = _env([k for k, w in WHO.items() if w == 'A']); EENV = _env([k for k, w in WHO.items() if w == 'E']); GENV = _env([k for k, w in WHO.items() if w == 'G'])
def env(e, t): return float(np.interp(t, np.arange(len(e)) / 100, e))

# ---- 歩く道すじ（台本の秒、横の位置、足もとの高さ）。足もとが 0.905 より上（奥）のあいだは、木のうしろ ----
# 外へ歩いて（根っこのはしの外で奥へまわり）、幹のはしで半分かくれ、顔だけのぞく。出てくるときは逆
BA, BE = BASE_A, BASE_E
PATH_A = [(0, BA, 0.93), (14.4, BA, 0.93), (15.2, 0.08, 0.93), (16.0, 0.10, 0.86), (16.6, 0.24, 0.86), (17.4, 0.40, 0.84),
          (28.8, 0.40, 0.84), (29.3, 0.10, 0.86), (29.8, 0.08, 0.93), (30.4, BA, 0.93), (99, BA, 0.93)]
PATH_E = [(0, BE, 0.93), (14.4, BE, 0.93), (15.2, 0.95, 0.93), (16.0, 0.94, 0.86), (16.6, 0.86, 0.86), (17.4, 0.72, 0.84),
          (28.8, 0.72, 0.84), (29.3, 0.94, 0.86), (29.8, 0.95, 0.93), (30.4, BE, 0.93), (99, BE, 0.93)]
PEEK_ROT = [(0, 0.0), (16.6, 0.0), (17.4, 1.0), (28.8, 1.0), (29.3, 0.0), (99, 0.0)]
WALKING = [(14.4, 17.4), (28.8, 30.4)]
def walk_kw(t, path, base, rot_peek, ph):
    x = key([(a, b) for a, b, _ in path], t); feet = key([(a, c) for a, _, c in path], t)
    kw = depth(feet, x, base); kw['rot'] = rot_peek * key(PEEK_ROT, t)
    if any(a <= t < b for a, b in WALKING):                      # 足を交互に
        s = math.sin(t * 11 + ph); kw['legR'] = (22 * s, 0, 0); kw['legL'] = (-22 * s, 0, 0); kw['dy'] -= 0.006 * abs(s)
    return kw, feet

# 寝ころがる → 起き上がる（6話目の終わりと同じ位置）
LIE_A, LIE_E = (0.30, 0.88, 78), (0.58, 0.79, -82)
STAND_A, STAND_E = (ADAMO_X + ADX, 0.80, 0), (EVE_X + EDX, 0.70, 0)
UP_A, UP_E = 4.6, 2.0                       # 起き上がりはじめ（0.5秒）
def lie_kw(t, up, stand, lie, ph):
    u = min(1.0, max(0.0, (t - up) / 0.5)); u = 1 - (1 - u) ** 2
    breath = 0.008 * math.sin(t * 9 + ph) * (1 - u)             # はあはあ
    x = lie[0] + (stand[0] - lie[0]) * u; y = lie[1] + (stand[1] - lie[1]) * u - 0.04 * math.sin(math.pi * u) + breath
    return (x, y, lie[2] + (stand[2] - lie[2]) * u)

def adamo_state(t):
    talk = env(AENV, t)
    kw, feet = walk_kw(t, PATH_A, BA, 25, 0.0)
    kw['sx'] *= 1 + 0.04 * talk; kw['sy'] *= (1 - 0.06 * talk) * (1 + 0.012 * math.sin(t * 3.1))
    kw['dy'] += -0.012 * talk * abs(math.sin(t * 18)); kw['rot'] += 2.0 * math.sin(t * 1.3)
    kw.update(expr='futsu', arms='L')
    if t < UP_A + 0.5: kw['lie'] = lie_kw(t, UP_A, STAND_A, LIE_A, 1.7)
    if 3.4 <= t < 8.0: kw['expr'] = 'hoshigaru'
    if 8.0 <= t < 12.4: kw['expr'] = 'odoroki'
    if 12.4 <= t < 14.4:                                          # 手で体をかくそうとするが、片腕
        kw['expr'] = 'konwaku'; r = min(1, (t - 12.4) / 0.3); kw['armL'] = (40 * r, 100 * r, 0)
    if 14.4 <= t < 19.4: kw['expr'] = 'konwaku'
    if 19.4 <= t < 22.4: kw['expr'] = 'odoroki'
    if 22.4 <= t < 25.2: kw['expr'] = 'konwaku'
    if 25.2 <= t < 30.4: kw['expr'] = 'odoroki'
    if 30.4 <= t < 32.6:                                          # 「イヴルが」：イヴルを指さす
        r = min(1, (t - 30.4) / 0.2); kw.update(expr='konwaku', handL='hand_point', armL=(-80 * r, -10 * r, 0))
    if 32.6 <= t < 38.4: kw['expr'] = 'odoroki'
    if t >= 38.4: kw['expr'] = 'futsu'                            # 機構をじっと見る
    return kw, feet

def eve_state(t):
    talk = env(EENV, t)
    kw, feet = walk_kw(t, PATH_E, BE, -22, 1.3)
    kw['sx'] *= 1 + 0.03 * talk; kw['sy'] *= (1 - 0.04 * talk) * (1 + 0.008 * math.sin(t * 2.7 + 1))
    kw['dy'] += -0.008 * talk * abs(math.sin(t * 16)); kw['rot'] += 3 * math.sin(t * 1.6) + 1.5 * math.sin(t * 2.9 + 1.2)
    swing = lambda ph: (-6 + 10 * math.sin(t * 1.9 + ph), 4 + 14 * math.sin(t * 2.4 + ph + 0.8), 8 * math.sin(t * 2.8 + ph))
    kw.update(expr='futsu', tilt=8 * math.sin(t * 1.25 + 0.6), armR=swing(0), armL=swing(2.1))
    if t < UP_E + 0.5: kw['lie'] = lie_kw(t, UP_E, STAND_E, LIE_E, 0.0)
    if 2.6 <= t < 6.4:                                            # 実をひろって、さし出す
        kw['expr'] = 'warudakumi'; r = min(1, max(0, (t - 3.0) / 0.4)) * (1 - min(1, max(0, (t - 6.0) / 0.4)))
        sw = kw['armR']; kw.update(hand='hand_open', armR=(sw[0] + (-65 - sw[0]) * r, sw[1] + (-15 - sw[1]) * r, sw[2] * (1 - r)))
    if 8.0 <= t < 12.4: kw['expr'] = 'odoroki'
    if 12.4 <= t < 14.4: kw['expr'] = 'akire'
    if 14.4 <= t < 22.4: kw['expr'] = 'odoroki'
    if 22.4 <= t < 25.2: kw['expr'] = 'akire'
    if 25.2 <= t < 31.4: kw['expr'] = 'odoroki'
    if 31.4 <= t < 32.8:                                          # 「へびが」：上の枝を指さす
        r = min(1, (t - 31.4) / 0.2); sw = kw['armR']
        kw.update(expr='akire', hand='hand_point', armR=(sw[0] + (-130 - sw[0]) * r, sw[1] + (-30 - sw[1]) * r, sw[2] * (1 - r)))
    if 32.8 <= t < 42.6: kw['expr'] = 'odoroki'
    if t >= 42.6: kw['expr'] = 'akire'
    return kw, feet

# 実：地面（6話目で落ちたところ）→ イヴルがひろってさし出す → アダモの口へ → かぷっ → 食べおわる
fhf = FRUIT_W * 0.74 * FRUIT.height / FRUIT.width * FW / FH
FGROUND = (0.78, 0.92 - fhf * 0.5)
FR = [(0, FGROUND), (2.8, FGROUND), (3.2, (0.68, 0.62)), (3.5, (0.47, 0.57)), (5.6, (0.47, 0.57))]
def fruit_at(t):
    if t >= EAT_END: return None
    if t < 5.6: return ('at', (key([(a, p[0]) for a, p in FR], t), key([(a, p[1]) for a, p in FR], t)))
    return ('lerp', (0.47, 0.57), min(1.0, (t - 5.6) / (BITE - 5.6)))

VK = {v: k for k, v in VO.items()}
def glow_text_upto(im, text, k, col, y, size, t):
    f = ImageFont.truetype(FONT, int(W * size)); dd = ImageDraw.Draw(im)
    w = dd.textlength(text, font=f); sub = text[:k]; ws = dd.textlength(sub, font=f); off = (w - ws) / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); glow_text(lay, sub, col, y=y, size=size, t=t)
    im.alpha_composite(lay.transform(lay.size, Image.AFFINE, (1, 0, off, 0, 1, 0)) if off >= 0.5 else lay)
def draw_god_texts(im, t, mood):
    global W, H
    W0, H0 = W, H; W, H = FW, FH
    try:
        for t0, t1, k in GTEXTS:
            if not (t0 <= t < t1): continue
            lines, size = GT[k]
            a = min(1.0, (t - t0) / 0.18, (t1 - t) / 0.25)
            full = ''.join(l for l, _ in lines); dur = VLEN[k] * SPEED * 0.85
            n = int(np.clip((t - t0) / dur * len(full) + 1, 0, len(full)))
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); before = 0
            sh = 1.0 if k == '11' else 0.0
            for txt, y in lines:
                kk = n - before; before += len(txt)
                if kk > 0: glow_text_upto(lay, txt, min(kk, len(txt)), C(mood), y, size, t)
            if sh: lay = lay.transform(lay.size, Image.AFFINE, (1, 0, 6 * math.sin(t * 60), 0, 1, 4 * math.cos(t * 53)))
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    finally:
        W, H = W0, H0

def shake(im, ox, oy):
    """画面をゆらす。はしに黒いすき間が出ないよう、少し拡大してからずらす"""
    z = 1.04; cx, cy = im.width / 2, im.height / 2
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx - cx / z + ox, 0, 1 / z, cy - cy / z + oy), Image.BICUBIC)

def red_at(t):
    """真っ赤：画面を赤くそめる量（怒った瞬間は強く、そのあとも赤いまま）"""
    cur = moods_at(t)[0]
    if cur != 'ikari': return 0.0
    return 0.22 + 0.30 * math.exp(-max(0.0, t - (ANGER if t < 42.0 else 42.55)) * 2.5)

def make_frame(n):
    t = n / FPS * SPEED
    cur, prev, since = moods_at(t)
    em = key(EMERGE, t); act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.9 if em > 0.9 else 0))
    mech = 'mech_4_kaiho' if t < 42.6 else 'mech_1_shuno'
    gl = key(GLOW, t) * (1 + 0.55 * env(GENV, t))
    if FLICK[0] <= t < FLICK[1]: gl *= 0.6 + 0.4 * (1 if math.sin(t * 23) + 0.6 * math.sin(t * 57) > 0 else 0)
    kwA, fa = adamo_state(t); kwE, fe = eve_state(t)
    hide = fa < 0.905 and fe < 0.905
    at = et = None
    for t0, t1, who, txt in BTEXTS:
        if t0 <= t < t1:
            if who == 'A': at = txt
            if who == 'E': et = txt
    noise = 0.15 * (1 - (t - NOISE7[0]) / (NOISE7[1] - NOISE7[0])) if NOISE7[0] <= t < NOISE7[1] else 0.0
    args = dict(glow=gl, mech=mech, emerge=em, active=act, adamo_kw=kwA, eve_kw=kwE, atext=at, etext=et, hide=hide,
                fruit=fruit_at(t), noise=noise, cover=t >= COVER, ebx=0.93 if t >= 38.0 else 0.0, wide=key(WIDE, t), red=red_at(t))
    im = compose7(t, cur, **args)
    if prev and since < 0.35 and prev != cur and key(GLOW, t) > 0 and cur != 'ikari':   # 怒りは、まぜずに一瞬で
        im = Image.blend(compose7(t, prev, **args).convert('RGBA'), im.convert('RGBA'), since / 0.35)
    im = im.convert('RGBA')
    draw_god_texts(im, t, cur)
    if ANGER <= t < ANGER + 0.5:                                  # 怒った瞬間、画面がゆれる
        s = (ANGER + 0.5 - t) / 0.5
        im = shake(im, 16 * s * math.sin(t * 90), 12 * s * math.cos(t * 77))
    if DON <= t < DON + 0.35:                                     # ドン！で画面がゆれる
        s = (DON + 0.35 - t) / 0.35
        im = shake(im, 14 * s * math.sin(t * 90), 10 * s * math.cos(t * 77))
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
    mix += noise(END, 0.05, lp=0.004, seed=9) * (0.7 + 0.3 * np.sin(tt * 0.9)) * np.interp(tt, [0, 18, 19.4], [1, 1, 0.6])   # 風
    rng = np.random.default_rng(6)
    for t0 in np.arange(1.5, 17.0, 2.8):                                            # 小鳥（ゴッドンが来ると静かになる）
        tb = t0 + rng.uniform(0, 1.2)
        for j in range(rng.integers(2, 4)):
            f0 = rng.uniform(2600, 3400); put(sweep(f0, f0 * 1.25, 0.07, 0.025, decay=0.04), tb + j * 0.11)
    for k in range(5):                                                               # はあはあ
        for j, ph in enumerate((0.0, 0.33)):
            put(fade(noise(0.22, 0.05, lp=0.25, seed=80 + k * 2 + j), 0.05, 0.12), 0.2 + k * 0.62 + ph + j * 0.1)
    put(fade(noise(0.3, 0.07, lp=0.08, seed=73), 0.02, 0.15), 2.9)                  # 実をひろう
    put(sweep(500, 900, 0.12, 0.10, decay=0.08), 3.4)                                # さし出す
    put(fade(noise(0.06, 0.25, lp=0.6, seed=74), 0, 0.04), BITE); put(sweep(1400, 700, 0.08, 0.15, decay=0.04), BITE)   # かぷっ
    nz = noise(NOISE7[1] - NOISE7[0], 0.18, lp=0.9, seed=34); put(fade(nz, 0.01, 0.15), NOISE7[0])                    # 小さなノイズ
    put(sweep(400, 200, 0.18, 0.12, decay=0.1), 7.0)                                 # ごくん
    for k in range(8):                                                               # とことこ（木のうしろへ）
        put(fade(noise(0.05, 0.06, lp=0.3, seed=90 + k), 0, 0.03), 14.5 + k * 0.38)
    put(sweep(200, 600, 1.0, 0.08), 18.2)                                           # 光がもどる
    put(sweep(90, 40, 0.8, 0.45, decay=0.4), ANGER); put(fade(noise(0.4, 0.2, lp=0.05, seed=78), 0, 0.3), ANGER)     # 怒り（ゴゴッ）
    for k in range(5): put(sweep(900, 1300, 0.05, 0.06), FLICK[0] + k * 0.14)       # 明滅
    put(sweep(250, 900, 0.18, 0.25, decay=0.15), ANGER + 0.05); put(fade(noise(0.12, 0.2, lp=0.3, seed=75), 0, 0.08), ANGER + 0.15)   # ポン！
    put(sweep(1500, 300, 0.2, 0.2, decay=0.12), 42.6); put(fade(noise(0.15, 0.3, lp=0.2, seed=76), 0, 0.1), 42.8)      # バッ（殻を閉じる）
    put(sweep(120, 45, 0.6, 0.6, decay=0.25), DON); put(fade(noise(0.25, 0.25, lp=0.05, seed=77), 0, 0.2), DON)       # ドン！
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
                        os.path.join(OUTDIR, 'ep07_はずかしい.mp4')], check=True)
        print('done')
