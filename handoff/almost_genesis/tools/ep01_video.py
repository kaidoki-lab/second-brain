"""1話目「ひかりあれ」の完成動画を作る（1080x1920、24fps、約41秒）。
使い方: python ep01_video.py 部品フォルダ 声フォルダ 出力フォルダ [--scale 0.5] [--from 秒 --to 秒] [--jobs 4] [--speed 1.5]
  --speed：全体の速さ（2026-12-11 まろさん「全体的に1.5倍速」）。台本の秒はそのまま、動画ではその速さで進む。
    声は同じ倍率で速く読ませたもの（voicevox_ep01.py --mul 1.5）を使う。--from/--to は動画の秒
  ep01_render.py（静止画シート）の背景・光る文字・お知らせ枠をそのまま使う。
  絵は --scale の大きさで作って 1080x1920 に拡大し、文字は拡大したあとに 1080x1920 で描く（文字をくっきりさせるため）。
  音：声フォルダの 02〜12.wav（ゴッドンの二重声）、コードで作る効果音、最後の約7秒だけBGM。
"""
import sys, os, math, subprocess, wave
import numpy as np

PARTS, VOICE, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
def _a(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
T_FROM, T_TO, JOBS = _a('--from', 0.0), _a('--to', None), int(_a('--jobs', 4))
SC = _a('--scale', 0.5)
SPEED = _a('--speed', 1.0)
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', str(SC)]
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'ep01_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0]
exec(src.replace('exec(src)', 'exec(src, globals())'))
FW, FH, FPS = 1080, 1920, 24
END = 41.0

# ---- 台本（秒）。声の開始時刻と長さは声ファイルから決める ----
VO = {  # 番号: 声の開始秒（台本の秒）。01 はナレーション
    '01': 0.25, '02': 3.6, '03': 6.3, '04': 10.7, '05': 14.0, '06': 17.6, '07': 20.4,
    '08': 23.6, '09': 28.0, '10': 30.7, '12': 38.2}
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
VO = {k: v for k, v in VO.items() if os.path.exists(os.path.join(VOICE, k + '.wav'))}
VLEN = {k: wav_len(os.path.join(VOICE, k + '.wav')) for k in VO}

# 文字：（出る秒, 消える秒, 行のリスト[(文字, y)], 気分, 大きさ, 揺れ）
TEXTS = [
    (0.25, 3.35, 'V', None, 0, 0),   # 縦書きで画面いっぱい（2026-12-11 まろさん）
    (3.6, 5.9, [('わたしは神である', 0.40)], 'heijou', 0.075, 0),
    (6.3, 10.4, [('世界をつくるのである。', 0.37), ('まずは光なのだ', 0.45)], 'tokui', 0.075, 0),
    (10.7, 12.9, [('ひかりあれ！', 0.40)], 'yorokobi', 0.11, 0),
    (14.0, 16.4, [('……ひかり、あれ？', 0.40)], 'konwaku', 0.075, 0),
    (17.6, 19.4, [('んんん……！', 0.40)], 'ikari', 0.10, 1.0),
    (20.4, 22.7, [('あっ、ちょ、まって', 0.30)], 'yorokobi', 0.075, 0.4),
    (23.6, 26.7, [('ふう……', 0.33), ('じぇねっちゃうとこだった', 0.41)], 'heijou', 0.075, 0),
    (28.0, 30.5, [('……ちょっと、じぇねってた', 0.40)], 'konwaku', 0.065, 0),
    (30.7, 34.6, [('まぶしいのである。', 0.37), ('明るさを下げるのだ', 0.45)], 'fuman', 0.075, 0),
    (38.2, END, [('わたしだよ', 0.40)], 'teishi', 0.09, 0),
]
NOTICE = (34.8, 37.6)

# 気分の切りかわり（秒, 気分）。切りかわりは 0.35 秒かけて混ぜる
MOODLINE = [(0, 'heijou'), (6.1, 'tokui'), (10.5, 'yorokobi'), (13.0, 'heijou'), (14.0, 'konwaku'),
            (17.2, 'ikari'), (19.6, 'yorokobi'), (22.9, 'heijou'), (27.8, 'konwaku'), (30.5, 'fuman'), (37.6, 'teishi')]
def key(points, t):   # 折れ線（なめらかにつなぐ）
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
GLOW = [(0, 0), (3.0, 0), (4.6, 0.8), (6.2, 0.8), (7.2, 1.0), (10.6, 1.0), (10.9, 1.45), (12.6, 1.3), (13.0, 0.85),
        (17.2, 0.9), (19.4, 1.3), (22.8, 1.2), (23.6, 0.9), (37.6, 0.9), (38.4, 3.0), (END, 3.0)]
WHITE_K = [(0, 0), (26.9, 0), (28.2, 0.55), (30.5, 0.6), (31.4, 0.9), (END, 0.9)]
EMERGE = [(0, 0), (19.55, 0), (20.25, 1.0), (22.8, 1.0), (23.25, 0.15), (24.2, 0.15), (25.0, 0.0), (END, 0)]
def mech_at(t):
    if t < 20.9: return 'mech_3_tosshutsu'
    if t < 21.7: return 'mech_4_kaiho'
    if t < 22.8: return 'mech_6_hoshutsu'
    return 'mech_1_shuno'

def moods_at(t):
    cur = MOODLINE[0][1]; prev = None; since = 99
    for tt, m in MOODLINE:
        if t >= tt: prev, cur, since = cur, m, t - tt
    return cur, prev, since

def render_scene(t):
    g, wh, em = key(GLOW, t), key(WHITE_K, t), key(EMERGE, t)
    act = min(1.0, abs(key(EMERGE, t + 0.04) - key(EMERGE, t - 0.04)) * 6 + (0.6 if mech_at(t).endswith(('kaiho', 'hoshutsu')) and em > 0.9 else 0))
    cur, prev, since = moods_at(t)
    im = scene(t, DARK, cur, mech_at(t), em, act, glow=g, white=wh).convert('RGB')
    if prev and since < 0.35 and prev != cur:
        im0 = scene(t, DARK, prev, mech_at(t), em, act, glow=g, white=wh).convert('RGB')
        im = Image.blend(im0, im, since / 0.35)
    return im

VCOLS = ['はじめに、', 'なにもなかった']   # 右の列から
def vertical_text(im, a):
    cs = int(FH * 0.125)   # 1文字の大きさ。7文字で画面の高さの約9割
    f = ImageFont.truetype(FONT, cs); d = ImageDraw.Draw(im)
    col = (215, 205, 188, int(255 * a)); bold = max(1, int(cs * BOLD))
    n = max(len(c) for c in VCOLS); y0 = (FH - n * cs) / 2
    gap = cs * 0.45; total = len(VCOLS) * cs + (len(VCOLS) - 1) * gap
    for k, line in enumerate(VCOLS):
        x = FW / 2 + total / 2 - cs - k * (cs + gap)
        for i, ch in enumerate(line):
            dx = dy = 0
            if ch in '、。': dx, dy = cs * 0.62, -cs * 0.62        # 縦書きの句読点は右上
            elif ch in 'ぁぃぅぇぉっゃゅょ': dx, dy = cs * 0.12, -cs * 0.12   # 小さい字は少し右上
            w = d.textlength(ch, font=f)
            d.text((x + (cs - w) / 2 + dx, y0 + i * cs + dy), ch, font=f, fill=col, stroke_width=bold, stroke_fill=col)

def draw_texts(im, t):
    global W, H
    W0, H0 = W, H; W, H = FW, FH   # 文字は 1080x1920 で描く
    try:
        for t0, t1, lines, mood, size, shake in TEXTS:
            if not (t0 <= t < t1): continue
            a = min(1.0, (t - t0) / 0.18, (t1 - t) / 0.25)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
            if lines == 'V':
                vertical_text(lay, 1.0); lines = []
            for txt, y in lines:
                if mood is None: plain_text(lay, txt, (200, 190, 175, 255), y=y, size=size)
                else:
                    pop = 1.0 + 0.12 * max(0.0, 1 - (t - t0) / 0.25) if size >= 0.1 else 1.0
                    glow_text(lay, txt, C(mood), y=y, size=size * pop, shake=shake, t=t)
            if a < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
        if NOTICE[0] <= t < NOTICE[1]:
            a = min(1.0, (t - NOTICE[0]) / 0.12, (NOTICE[1] - t) / 0.2)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); notice(lay, ['この操作には', '神さまの許可が必要です'])
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
            im.alpha_composite(Image.fromarray(arr))
    finally:
        W, H = W0, H0
    return im

def make_frame(n):
    t = n / FPS * SPEED   # 台本の秒
    im = render_scene(t).resize((FW, FH), Image.BICUBIC).convert('RGBA')
    if t < 1.2: im = Image.blend(Image.new('RGBA', im.size, (0, 0, 0, 255)), im, min(1, t / 1.2))   # 黒から入る
    im = draw_texts(im, t).convert('RGB')
    im.save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))
    return n

# ---- 音（48kHz、ステレオ） ----
SR = 48000
def tone(f, dur, amp, attack=0.01, decay=None):
    tt = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, tt / attack) * (np.exp(-tt / decay) if decay else 1)
    return np.sin(2 * np.pi * f * tt) * env * amp
def noise(dur, amp, lp=0.02):
    r = np.random.default_rng(int(dur * 1000)).normal(0, 1, int(SR * dur))
    k = max(1, int(1 / lp)); r = np.convolve(r, np.ones(k) / k, 'same') * math.sqrt(k)
    return r * amp
def fade(x, a, b):
    e = np.ones(len(x)); na, nb = int(SR * a), int(SR * b)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] = np.linspace(1, 0, nb)
    return x * e
def make_audio(path):
    L = int(SR * END); mix = np.zeros(L)
    def put(x, t, g=1.0):
        i = int(SR * t); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * g
    # 空気の音：暗闇の低いうなり（白くなると高い音に）
    tt = np.arange(L) / SR
    drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.5 * tt + np.sin(tt * 0.7))) * 0.025
    denv = np.interp(tt, [0, 2, 13, 13.3, 14.2, 26.9, 28, END], [0, 1, 1, 0, 1, 1, 0.3, 0.3]); mix += drone * denv
    # 2 光がともる：ふわっと上がる和音
    sw = sum(tone(f, 2.4, 0.05, attack=1.2) for f in (220, 330, 440)); put(fade(sw, 0, 1.0), 3.0)
    # 4 ひかりあれ：きらきら（何も起きないので途中で消える）
    for k in range(10): put(tone(880 * 2 ** (k / 7), 0.5, 0.04, decay=0.15), 10.8 + k * 0.07)
    # 6 力む：低いうなりが強くなる
    rum = noise(2.0, 0.25, lp=0.003) * np.linspace(0.2, 1, int(SR * 2.0)); put(fade(rum, 0.1, 0.3), 17.4)
    # 7 機構が飛び出す：ガシャッ＋金属音、開いてからのうなり
    put(fade(noise(0.18, 0.5, lp=0.2), 0, 0.12), 19.6)
    put(tone(620, 0.6, 0.12, decay=0.15) + tone(931, 0.6, 0.08, decay=0.12), 19.65)
    put(tone(480, 0.4, 0.1, decay=0.1), 20.9)
    wh = tone(140, 1.9, 0.06, attack=0.3) * (1 + 0.5 * np.sin(np.arange(int(SR * 1.9)) / SR * 2 * np.pi * 9)); put(fade(wh, 0, 0.4), 21.0)
    # 8 引っこめる：シュッ＋カチッ
    sh = noise(0.35, 0.3, lp=0.3) * np.linspace(1, 0, int(SR * 0.35)); put(sh, 22.85)
    put(tone(1500, 0.08, 0.15, decay=0.02), 23.25)
    # 9 じわっと白く：高いきらきらがふくらむ
    hi = sum(tone(f, 3.0, 0.02, attack=1.3) for f in (1320, 1760, 2640)); put(fade(hi, 0, 1.4), 26.9)
    # 11 お知らせ：ピンポン
    put(tone(1046.5, 0.5, 0.16, decay=0.18), 34.8); put(tone(784, 0.7, 0.16, decay=0.25), 35.05)
    # 12 光がしぼむ：下がる音
    f = np.linspace(440, 150, int(SR * 0.8)); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0.1, 0, len(f)), 37.6)
    # BGM：最後の約7秒だけ（オルゴールふうの短い旋律）
    notes = [72, 76, 79, 76, 74, 71, 67, 69, 72, 0, 76, 74, 72]
    for k, m in enumerate(notes):
        if m: put(tone(440 * 2 ** ((m - 69) / 12), 1.2, 0.07, decay=0.35) + tone(440 * 2 ** ((m - 57) / 12), 1.2, 0.025, decay=0.5), 34.2 + k * 0.5)
    for k, m in enumerate([48, 55, 52, 53]):
        put(tone(440 * 2 ** ((m - 69) / 12), 1.9, 0.05, attack=0.05, decay=0.9), 34.2 + k * 1.75)
    mix *= np.interp(tt, [0, 39.6, END], [1, 1, 0.0])
    if SPEED != 1.0:   # 効果音とBGMを、音の高さを変えずに速くする
        tmp = path + '.bed.wav'; fast = path + '.bedfast.wav'
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={SPEED}', '-ar', str(SR), '-ac', '1', fast], check=True)
        with wave.open(fast) as w: mix = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
        os.remove(tmp); os.remove(fast)
        L = int(SR * END / SPEED); mix = np.pad(mix, (0, max(0, L - len(mix))))[:L].copy()
    # 声（動画の秒に置く）
    for k, t0 in VO.items():
        with wave.open(os.path.join(VOICE, k + '.wav')) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
        put(v, t0 / SPEED, 0.95 if k != '01' else 0.9)
    peak = np.abs(mix).max(); mix = mix / max(peak, 1e-6) * 0.89
    st = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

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
                        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', os.path.join(OUTDIR, 'ep01_ひかりあれ.mp4')], check=True)
        print('done')
