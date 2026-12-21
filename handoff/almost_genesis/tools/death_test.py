"""死の見せ方「土にかえる」のテスト動画（2026-12-21 まろさん「ちょっと全部を動画にして作成してみてくれない？」）。
使い方: python death_test.py 部品フォルダ 出力フォルダ [--jobs 4]
  1 アベルン（殺される）：畑の泥人形のアップ → 首が「ころっ」→ 引くと、土の色になったアベルンが人形のとなりに横たわる
  2 洪水（大勢）：水がふえる。ひとりずつ「ころっ」と土の色になって、しずむ
  3 アダモの最期（寿命）：芽がしおれるように、静かに土の色になる。「ころっ」は鳴らさない
  型：原因は見せない → 色がぬけて土の色（芽も） → 「ころっ」（寿命のときは鳴らさない）
"""
import os, sys, math, subprocess, wave
import numpy as np
PARTS_, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2])
JOBS = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 4
ONLY = [a for a in sys.argv if a.startswith('--frames=')]
sys.argv = [sys.argv[0], PARTS_, OUTDIR]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep18_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24

def soil(img, u):
    """色をぬいて土の色に（u：0〜1）。明るさは残す"""
    if u <= 0: return img
    a = np.array(img.convert('RGBA')).astype(np.float32)
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.55 + a[..., 2] * 0.15)[..., None] / 255
    dark, light = np.array([78, 50, 30], np.float32), np.array([196, 146, 100], np.float32)
    s = dark + (light - dark) * np.clip(lum * 1.15, 0, 1)
    a[..., :3] = a[..., :3] * (1 - u) + s * u
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def put_lying(im, who, x, ground, u, k=1.0):
    src = KID_IMG[who]; h = FH * KID_H[who] * k; w = src.width * h / src.height
    img = soil(src.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS), u).rotate(90, expand=True, resample=Image.BICUBIC)   # 頭が左
    im.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * ground - img.height)))
def crop_zoom(im, z, cx, cy):
    if z <= 1.001: return im
    w, h = FW / z, FH / z; x0 = min(max(FW * cx - w / 2, 0), FW - w); y0 = min(max(FH * cy - h / 2, 0), FH - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((FW, FH), Image.LANCZOS)
def title(txt, sub):
    im = Image.new('RGB', (FW, FH), (14, 12, 12)); d = ImageDraw.Draw(im)
    d.text((FW / 2, FH * 0.46), txt, font=ImageFont.truetype(FONT, int(FW * 0.07)), fill=(240, 232, 220), anchor='mm')
    d.text((FW / 2, FH * 0.53), sub, font=ImageFont.truetype(FONT, int(FW * 0.04)), fill=(190, 180, 170), anchor='mm')
    return im

# ---- 区切り（秒） ----
T1 = 1.6; S1 = 11.0                     # タイトル、1 アベルン
T2 = 1.6; S2 = 9.0                      # 2 洪水
T3 = 1.6; S3 = 9.0                      # 3 アダモ
SEG = [('t', T1, '1 アベルン', '殺される（原因は見せない）'), ('a', S1), ('t', T2, '2 洪水', '大勢がいっぺんに'), ('f', S2), ('t', T3, '3 アダモの最期', '寿命（「ころっ」は鳴らさない）'), ('d', S3)]
STARTS = []; _t = 0.0
for s in SEG: STARTS.append(_t); _t += s[1]
END = _t
FALL1 = 3.0                             # 1：首がころっ
def seg_at(T):
    for i, s in enumerate(SEG):
        if STARTS[i] <= T < STARTS[i] + s[1]: return s, T - STARTS[i]
    return SEG[-1], SEG[-1][1]

def frame_aberun(t):
    KID_H.update(K=0.32, B=0.34); globals()['DOLL16_H'] = 0.19
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=0.55, feet=0.935); NECK17[0] = 1.0
    FIELD[0] = 1.0; SPROUTS[:] = [(x, 1.0) for x in (0.36, 0.44, 0.66, 0.74)]; DIRT[:] = []; MEE[0] = None; DOLL_ON[0] = True
    SHEEP17.clear(); KIDS.clear(); BURST[0] = None
    if t < FALL1: set16(dict(mode='on', rot=1.5 * math.sin(t * 2)), 0.0, False)
    else:
        nx, ny, _ = doll_neck(); u = lin(t, FALL1, FALL1 + 0.5); uu = u * u * (3 - 2 * u)
        set16(dict(mode='off', x=nx / FW + (0.62 - nx / FW) * uu, y=ny / FH + (0.955 - ny / FH) * uu - 0.03 * 4 * u * (1 - u), rot=-100 * uu), 0.0, False)
        NECK17[0] = 0.0 if u > 0.2 else 1.0                           # 首のつるも、ほどける
    im = compose17(zoom=Z17, t=1.0, glow=0.0, mood='heijou')
    put_lying(im, 'B', 0.88, 0.985, lin(t, 6.0, 8.5), k=0.72)                  # 引いたときには、もう横たわっている
    z = key([(0.0, 3.2), (FALL1 + 0.9, 3.2), (FALL1 + 2.6, 1.0)], t)
    return crop_zoom(im, z, 0.50, 0.80)

FLOOD = [(0.18, 'K', 0.8), (0.42, 'B', 2.0), (0.64, 'K', 1.4), (0.86, 'B', 2.6), (0.30, 'B', 3.2), (0.76, 'K', 3.8)]   # (x, だれ, ころっの秒)
def frame_flood(t):
    KID_H.update(K=0.30, B=0.32)
    set14(D=dict(doll=None), NI=0.15, MO=0.0); KIDS.clear(); BURST[0] = None
    im = compose14(zoom=Z18, t=1.0, glow=0.0, mood='heijou', eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0)).convert('RGBA')
    water = key([(0.0, 1.02), (S2 - 1.5, 0.50)], t)                    # 水面（画面の割合）
    for i, (x, who, tk) in enumerate(FLOOD):
        u = lin(t, tk, tk + 0.25); sink = 0.04 * lin(t, tk + 0.3, S2)
        L = Image.new('RGBA', im.size); put_kid(L, who, x=x, feet=0.93 + (0.05 if i >= 4 else 0) + sink * 4, rot=2 * math.sin(t * 2 + i) * (1 - u), k=0.85 if i >= 4 else 1.0)
        im.alpha_composite(soil(L, u))
    W = Image.new('RGBA', im.size); d = ImageDraw.Draw(W); y0 = FH * water
    pts = [(0, FH)] + [(x, y0 + FH * 0.006 * math.sin(x / FW * 14 + t * 2.2)) for x in range(0, FW + 1, 8)] + [(FW, FH)]
    d.polygon(pts, fill=(70, 96, 120, 200)); d.line(pts[1:-1], fill=(170, 196, 210, 220), width=max(2, int(FW * 0.004)))
    im.alpha_composite(W)
    return im

def frame_adamo(t):
    KID_H.update(K=0.267, B=0.283)
    set14(D=dict(doll=None), NI=0.0, MO=0.0); KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); DOLL16.update(x=1.5)
    u = lin(t, 2.0, 6.5)
    ekw = E('futsu' if t < 2.5 else ('odoroki' if t < 6.5 else 'futsu'), tilt=-6 * lin(t, 6.5, 8.0), **SIT_E)
    akw = A('futsu', rot=-6 * lin(t, 2.0, 6.5) + 1.5 * math.sin(t * 1.2) * (1 - u))
    a = compose14(zoom=Z18, t=1.0, glow=0.0, mood='heijou', eve_kw=ekw, adamo_kw=akw).convert('RGBA')
    if u <= 0: return a
    b = compose14(zoom=Z18, t=1.0, glow=0.0, mood='heijou', eve_kw=ekw, adamo_kw=dict(akw, dx=3.0)).convert('RGBA')
    m = (np.abs(np.array(a).astype(np.int16) - np.array(b).astype(np.int16))[..., :3].sum(-1) > 18).astype(np.uint8) * 255
    M = Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    return Image.composite(soil(a, u), a, M)

from PIL import ImageFilter
def make_frame(n):
    T = n / FPS; s, t = seg_at(T)
    if s[0] == 't':
        im = title(s[2], s[3]); a = min(1.0, t / 0.3, (s[1] - t) / 0.3)
        im = Image.blend(Image.new('RGB', im.size, 'black'), im, max(0.0, a))
    else:
        im = {'a': frame_aberun, 'f': frame_flood, 'd': frame_adamo}[s[0]](t).convert('RGB')
        a = min(1.0, t / 0.4, (s[1] - t) / 0.5)
        im = Image.blend(Image.new('RGB', im.size, 'black'), im, max(0.0, a))
    im.save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png')); return n

# ---- 音 ----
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
def koro(seed):
    """ころ、ころっ：土のかたまりが軽くころがる音（2026-12-21 まろさん「コロってよりもバシっにきこえるからかえたい」→ 木のような、こもった小さな音を3つ）"""
    out = np.zeros(int(SR * 0.45)); rng = np.random.default_rng(seed)
    for t0, g in ((0.0, 1.0), (0.13, 0.55), (0.24, 0.3)):
        f = 420 + 60 * rng.random()
        x = tone(f, 0.12, 0.10 * g, attack=0.004, decay=0.035); y = tone(f * 1.52, 0.08, 0.04 * g, attack=0.003, decay=0.02); x[:len(y)] += y
        x = np.convolve(x, np.ones(12) / 12, 'same')                      # こもらせる
        i = int(SR * t0); out[i:i + len(x)] += x
    return out
def make_audio(path):
    L = int(SR * END); mix = np.zeros(L)
    def put(x, t, g=1.0):
        i = int(SR * t); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * g
    a0, f0, d0 = STARTS[1], STARTS[3], STARTS[5]
    put(fade(noise(S1, 0.05, lp=0.004, seed=9), 0.5, 1.0), a0)                         # 1：風だけ
    put(koro(11), a0 + FALL1 + 0.45, 1.3)
    put(fade(tone(98, 3.0, 0.05, attack=0.5, decay=2.0), 0.3, 1.0), a0 + 6.0)          # ひくく
    put(fade(noise(S2, 0.07, lp=0.01, seed=21), 1.0, 1.0), f0)                         # 2：水のごうごう
    for i, (x, w, tk) in enumerate(FLOOD): put(koro(30 + i), f0 + tk, 0.9)
    put(fade(noise(S3, 0.025, lp=0.004, seed=41), 0.5, 1.0), d0)                       # 3：静かな風
    for k, f in enumerate((392, 330, 262)): put(tone(f, 1.6, 0.03, attack=0.1, decay=1.0), d0 + 2.5 + k * 1.3)   # やさしく下がる音
    mix = mix / max(np.abs(mix).max(), 1e-6) * 0.85
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(os.path.join(OUTDIR, 'frames'), exist_ok=True)
    only = ONLY
    todo = [int(x) for x in only[0][9:].split(',')] if only else list(range(int(END * FPS)))
    todo = [n for n in todo if not os.path.exists(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))]
    with Pool(JOBS) as p:
        for k, _ in enumerate(p.imap_unordered(make_frame, todo, chunksize=4)):
            if k % 96 == 0: print('frame', k, '/', len(todo), flush=True)
    if not only:
        make_audio(os.path.join(OUTDIR, 'audio.wav'))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(OUTDIR, 'frames', '%04d.png'),
                        '-i', os.path.join(OUTDIR, 'audio.wav'), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', os.path.join(OUTDIR, 'death_test.mp4')], check=True)
        print('done')
