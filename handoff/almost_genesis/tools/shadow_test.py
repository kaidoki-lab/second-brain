"""死の見せ方テスト：影絵（2026-12-21 まろさん「影絵もみたい」）。death_test.py の部品を使う。
使い方: python shadow_test.py 部品フォルダ 出力フォルダ [--jobs 4]
  色の畑 → 影絵にかわる（白い背景にキャラの黒い影だけ。畑・芽・人形は出さない）→ 影のカインコが近づき、影のアベルンがたおれる「ころっ」
  → 色にもどる → 横たわるアベルンが土の色になる。カインコは立ちつくす
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'death_test.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

SEG = [('t', 1.6, '影絵', '殺す瞬間だけ影絵 → 色にもどって「土にかえる」'), ('s', 12.0)]
STARTS = []; _t = 0.0
for s in SEG: STARTS.append(_t); _t += s[1]
END = _t
SH_IN = (1.6, 2.4); WALK = (2.6, 4.6); HIT = 4.9; FALL = (5.0, 5.6); SH_OUT = (7.0, 7.8); SOIL = (8.2, 10.4)
PAPER = None
def sunset(im):
    """影絵の紙：明るさだけ残して、夕やけの色に"""
    a = np.array(im.convert('RGB')).astype(np.float32)
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.55 + a[..., 2] * 0.15)[..., None] / 255
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    top, bot = np.array([250, 196, 120], np.float32), np.array([200, 70, 40], np.float32)
    c = top * (1 - yy) + bot * yy
    out = c * (0.75 + 0.35 * lum)
    cx, cy = a.shape[1] * 0.5, a.shape[0] * 0.55; Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    v = 1 - 0.45 * np.clip(((X - cx) / a.shape[1]) ** 2 * 2.2 + ((Y - cy) / a.shape[0]) ** 2 * 2.2, 0, 1)   # まわりを暗く（ランプのあかり）
    return Image.fromarray((out * v[..., None]).clip(0, 255).astype(np.uint8)).convert('RGBA')
def black(L):
    a = np.array(L); a[..., :3] = (18, 10, 8); return Image.fromarray(a)
def field_setup():
    KID_H.update(K=0.32, B=0.34); globals()['DOLL16_H'] = 0.19
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=0.18, feet=0.935); NECK17[0] = 1.0
    FIELD[0] = 1.0; SPROUTS[:] = [(x, 1.0) for x in (0.30, 0.38, 0.46, 0.54)]; DIRT[:] = []; MEE[0] = None; DOLL_ON[0] = True
    SHEEP17.clear(); KIDS.clear(); BURST[0] = None; set16(dict(mode='on', rot=0.0), 0.0, False)
def kx(t): return key([(WALK[0], 0.36), (WALK[1], 0.56), (HIT - 0.15, 0.56), (HIT, 0.62), (HIT + 0.5, 0.58)], t)
def frame_shadow(t):
    field_setup()
    k_x = kx(t); k_rot = 2 * math.sin(t * 2)
    if WALK[0] <= t < WALK[1]: k_rot += 5 * math.sin(t * 9)
    k_rot -= 18 * (key([(HIT - 0.3, 0.0), (HIT, 1.0), (HIT + 0.6, 0.3)], t) if t >= HIT - 0.3 else 0.0)
    b_rot = -88 * key([(FALL[0], 0.0), (FALL[1], 1.0)], t) if t >= FALL[0] else 1.5 * math.sin(t * 2.3)
    b_x = 0.82 + 0.02 * (lin(t, FALL[0], FALL[1]))
    base = compose17(zoom=Z17, t=1.0, glow=0.0, mood='heijou')             # 色の画（人形・畑・芽まで）
    s = key([(SH_IN[0], 0.0), (SH_IN[1], 1.0), (SH_OUT[0], 1.0), (SH_OUT[1], 0.0)], t)
    # 影絵の画：紙（背景を夕やけに）＋黒い影（人形・兄弟・畑のふち）
    if s > 0:
        paper = Image.new('RGBA', base.size, (250, 248, 244, 255))        # 背景は白（2026-12-21 まろさん「キャラだけの影絵にして 背景は白 オブジェクトは影絵にしない」）
        # 影絵のあいだは、畑・芽・人形も出さない（2026-12-21 まろさん「オブジェクトはいらない」）
        L = Image.new('RGBA', base.size)
        put_kid(L, 'B', x=b_x, feet=0.94 if b_rot > -10 else 0.94 + 0.04 * lin(t, FALL[0], FALL[1]), rot=b_rot)
        put_kid(L, 'K', x=k_x, feet=0.975, rot=k_rot)
        paper.alpha_composite(black(L))                                     # キャラだけ影
    # 色の画：はじめは兄弟が立っている、もどったら横たわるアベルンと立ちつくすカインコ
    col = base.copy()
    if t < SH_IN[1]:
        put_kid(col, 'B', x=0.82, feet=0.94, rot=1.5 * math.sin(t * 2.3)); put_kid(col, 'K', x=0.36, feet=0.975, rot=2 * math.sin(t * 2))
    else:
        put_kid(col, 'K', x=0.58 - 0.16 * lin(t, SH_OUT[1] + 2.5, SH_OUT[1] + 3.6), feet=0.975, rot=-6)
        put_lying(col, 'B', 0.80, 0.985, lin(t, *SOIL), k=0.72)
    out = col if s <= 0 else (paper if s >= 1 else Image.blend(col.convert('RGB'), paper.convert('RGB'), s).convert('RGBA'))
    if HIT <= t < HIT + 0.12: out = Image.blend(out.convert('RGB'), Image.new('RGB', out.size, (255, 240, 220)), 0.5).convert('RGBA')   # ぱっ
    return out

def make_frame(n):
    T = n / FPS; s, t = seg_at(T)
    if s[0] == 't':
        im = title(s[2], s[3]); a = min(1.0, t / 0.3, (s[1] - t) / 0.3)
    else:
        im = frame_shadow(t).convert('RGB'); a = min(1.0, t / 0.4, (s[1] - t) / 0.6)
    Image.blend(Image.new('RGB', im.size, 'black'), im, max(0.0, a)).save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png')); return n

def make_audio(path):
    L = int(SR * END); mix = np.zeros(L)
    def put(x, t, g=1.0):
        i = int(SR * t); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * g
    a0 = STARTS[1]
    put(fade(noise(SEG[1][1], 0.04, lp=0.004, seed=9), 0.5, 1.0), a0)                    # 風
    put(fade(sweep(200, 120, 0.8, 0.05), 0.2, 0.4), a0 + SH_IN[0])                         # 影絵にかわる（ひくく）
    for k in range(int((WALK[1] - WALK[0]) / 0.4)): put(fade(noise(0.04, 0.05, lp=0.3, seed=20 + k), 0.002, 0.03), a0 + WALK[0] + k * 0.4)   # ざっ、ざっ
    put(tone(70, 0.5, 0.12, attack=0.005, decay=0.15), a0 + HIT)                          # どっ（ひくく、短く）
    put(koro(11), a0 + FALL[1] - 0.05, 1.3)                                                # ころっ
    put(fade(tone(98, 3.0, 0.05, attack=0.5, decay=2.0), 0.3, 1.0), a0 + SOIL[0])          # ひくく
    mix = mix / max(np.abs(mix).max(), 1e-6) * 0.85
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(os.path.join(OUTDIR, 'frames'), exist_ok=True)
    todo = [int(x) for x in ONLY[0][9:].split(',')] if ONLY else list(range(int(END * FPS)))
    todo = [n for n in todo if not os.path.exists(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))]
    with Pool(JOBS) as p:
        for k, _ in enumerate(p.imap_unordered(make_frame, todo, chunksize=4)):
            if k % 96 == 0: print('frame', k, '/', len(todo), flush=True)
    if not ONLY:
        make_audio(os.path.join(OUTDIR, 'audio.wav'))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(OUTDIR, 'frames', '%04d.png'),
                        '-i', os.path.join(OUTDIR, 'audio.wav'), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', os.path.join(OUTDIR, 'shadow_test.mp4')], check=True)
        print('done')
