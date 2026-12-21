"""死の見せ方テスト：影絵（2026-12-21 まろさん「影絵もみたい」）。death_test.py の部品を使う。
使い方: python shadow_test.py 部品フォルダ 出力フォルダ [--jobs 4]
  v2（2026-12-21 まろさん「データの世界なので影絵の前になる前にノイズがはしり 影絵 そのあと殺された者は消えている 殺される瞬間はゆっくりアップになる」）
  色の畑 → ノイズが走る → 影絵（白い背景にキャラの黒い影だけ）→ 影のカインコが近づく → ゆっくりアップ、影のアベルンがたおれる
  → ノイズ → 色にもどる：アベルンは消えている（いたところに、ノイズが少し残って消える）。カインコは立ちつくす
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'death_test.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

SEG = [('t', 1.6, '影絵 v3', 'ノイズ → 影絵 → ゆっくりアップ → ログ → 消えている'), ('s', 12.5)]
STARTS = []; _t = 0.0
for s in SEG: STARTS.append(_t); _t += s[1]
END = _t
GL1 = (1.4, 2.2); WALK = (2.4, 4.2); ZOOM = (4.2, 6.4); HIT = 5.4; FALL = (5.6, 7.0); GL2 = (7.6, 8.3); GHOST = (8.3, 9.3)
SH_IN = (GL1[1], GL1[1]); SH_OUT = (GL2[1], GL2[1])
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
import glob as _g
MONO = (_g.glob('/usr/share/fonts/**/DejaVuSansMono.ttf', recursive=True) + _g.glob('/usr/share/fonts/**/*Mono*.ttf', recursive=True) + [FONT])[0]
def glitch(im, u, seed):
    """データのノイズ：横すじのずれ、色のずれ、ざらざら。u は 0〜1（まん中がいちばん強い）"""
    a = np.array(im.convert('RGB')).copy(); H, W = a.shape[:2]; rng = np.random.default_rng(seed)
    p = math.sin(math.pi * u)
    for _ in range(int(4 + 22 * p)):
        y = int(rng.integers(0, H)); h = int(rng.integers(4, int(10 + 80 * p)))
        a[y:y + h] = np.roll(a[y:y + h], int(rng.integers(-1, 2) * rng.integers(10, int(20 + 220 * p))), axis=1)
    sh = int(4 + 24 * p); a[..., 0] = np.roll(a[..., 0], sh, axis=1); a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    n = rng.integers(0, 255, (H // 4, W // 4), dtype=np.uint8).repeat(4, 0).repeat(4, 1)[:H, :W]
    a = (a * (1 - 0.35 * p) + n[..., None] * 0.35 * p).astype(np.uint8)
    return Image.fromarray(a).convert('RGBA')
def black(L):
    a = np.array(L); a[..., :3] = (18, 10, 8); return Image.fromarray(a)
def field_setup():
    KID_H.update(K=0.32, B=0.34); globals()['DOLL16_H'] = 0.19
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=0.18, feet=0.935); NECK17[0] = 1.0
    FIELD[0] = 1.0; SPROUTS[:] = [(x, 1.0) for x in (0.30, 0.38, 0.46, 0.54)]; DIRT[:] = []; MEE[0] = None; DOLL_ON[0] = True
    SHEEP17.clear(); KIDS.clear(); BURST[0] = None; set16(dict(mode='on', rot=0.0), 0.0, False)
def kx(t): return key([(WALK[0], 0.36), (WALK[1], 0.56), (HIT - 0.5, 0.57), (HIT, 0.62), (HIT + 1.0, 0.59)], t)
LOG = [(HIT - 0.1, 'Kainko', '> Aberun'), (FALL[1] - 0.1, 'SYSTEM', 'Aberun : Delete'), (GHOST[1] + 0.3, 'SYSTEM', 'Aberun : not found')]
LOG_OUT = GHOST[1] + 2.8
def put_log(im, t):
    if t < LOG[0][0] or t >= LOG_OUT: return im
    a = 1 - lin(t, LOG_OUT - 0.6, LOG_OUT)
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    shown = [l for l in LOG if t >= l[0]]
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.62); h = lh * 3 + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, int(120 * a)))
    for i, (t0, who, msg) in enumerate(reversed(shown)):                  # 新しい行が下、古い行は上へおしあげ
        y = y1 - int(lh * 0.35) - lh * i - int(lh * 0.5 * (1 - lin(t, t0, t0 + 0.15)) if i == 0 else 0)
        n = len(msg) if i else int(len(msg) * lin(t, t0, t0 + 0.35)) + 1   # 最新行は1文字ずつ
        col = (255, 214, 90) if who == 'SYSTEM' else (150, 210, 255)
        tag = f'[{who}] '; d.text((x0 + lh * 0.3, y), tag, font=f, fill=col + (int(255 * a),), anchor='ls')
        d.text((x0 + lh * 0.3 + d.textlength(tag, font=f), y), msg[:n], font=f, fill=(240, 240, 240, int(255 * a)), anchor='ls')
    return Image.alpha_composite(im.convert('RGBA'), L).convert(im.mode)
def frame_shadow(t):
    field_setup()
    k_x = kx(t); k_rot = 2 * math.sin(t * 2)
    if WALK[0] <= t < WALK[1]: k_rot += 5 * math.sin(t * 9)
    k_rot -= 18 * (key([(HIT - 0.8, 0.0), (HIT, 1.0), (HIT + 1.2, 0.3)], t) if t >= HIT - 0.8 else 0.0)   # ゆっくり
    b_rot = -88 * key([(FALL[0], 0.0), (FALL[1], 1.0)], t) if t >= FALL[0] else 1.5 * math.sin(t * 2.3)
    b_x = 0.82 + 0.02 * (lin(t, FALL[0], FALL[1]))
    base = compose17(zoom=Z17, t=1.0, glow=0.0, mood='heijou')             # 色の画（人形・畑・芽まで）
    s = 1.0 if SH_IN[1] <= t < SH_OUT[0] else 0.0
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
        put_kid(col, 'K', x=0.59 - 0.16 * lin(t, GHOST[1] + 1.2, GHOST[1] + 2.3), feet=0.975, rot=-6)
        if GHOST[0] <= t < GHOST[1]:                                       # いたところに、ノイズの名残が少しだけ
            g = 1 - lin(t, *GHOST); L = Image.new('RGBA', col.size); put_lying(L, 'B', 0.80, 0.985, 0.0, k=0.72)
            arr = np.array(L); rng = np.random.default_rng(int(t * 24))
            for y in range(0, arr.shape[0], 6):
                if rng.random() < 0.5: arr[y:y + 6] = np.roll(arr[y:y + 6], int(rng.integers(-40, 40)), axis=1)
                else: arr[y:y + 6, :, 3] = 0
            arr[..., 3] = (arr[..., 3] * g * 0.8).astype(np.uint8); col.alpha_composite(Image.fromarray(arr))
    out = col if s <= 0 else paper
    z = key([(ZOOM[0], 1.0), (ZOOM[1], 1.7), (GL2[0], 1.7), (GL2[1], 1.0)], t) if ZOOM[0] <= t < GL2[1] else 1.0   # ゆっくりアップ
    if z > 1.0 and s > 0: out = crop_zoom(out, z, 0.74, 0.82)
    out = put_log(out, t)                                               # ゲームのワールドチャットみたいなログ（2026-12-21 まろさん）
    for g0, g1 in (GL1, GL2):                                               # ノイズが走る
        if g0 <= t < g1: out = glitch(out, lin(t, g0, g1), int(t * 24))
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
    for g0, g1 in (GL1, GL2):                                                              # ザザッ（ノイズ）
        d = g1 - g0; x = noise(d, 0.10, lp=0.9, seed=int(g0 * 10)) * (np.random.default_rng(3).random(int(SR * d)) > 0.3)
        put(fade(x + tone(1000, d, 0.03) * np.sign(np.sin(np.arange(int(SR * d)) / SR * 2 * np.pi * 37)), 0.01, 0.05), a0 + g0)
    for k in range(int((WALK[1] - WALK[0]) / 0.4)): put(fade(noise(0.04, 0.05, lp=0.3, seed=20 + k), 0.002, 0.03), a0 + WALK[0] + k * 0.4)   # ざっ、ざっ
    put(fade(tone(55, ZOOM[1] - ZOOM[0], 0.05, attack=0.8), 0.5, 0.6), a0 + ZOOM[0])     # ゆっくり（ひくいうなり）
    put(tone(70, 0.6, 0.12, attack=0.01, decay=0.25), a0 + HIT)                          # どっ
    put(koro(11), a0 + FALL[1] - 0.1, 1.3)                                                # ころ、ころっ
    put(fade(tone(98, 3.0, 0.05, attack=0.5, decay=2.0), 0.3, 1.0), a0 + GHOST[0])         # ひくく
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
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', os.path.join(OUTDIR, 'shadow_test_v3.mp4')], check=True)
        print('done')
