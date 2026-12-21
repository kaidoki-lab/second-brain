"""死の見せ方テスト：寿命と洪水（2026-12-21 まろさん「みせて」）。shadow_test.py の部品（ノイズ、ログ）を使う。
使い方: python life_flood_test.py 部品フォルダ 出力フォルダ [--jobs 4]
  型（案）：殺される＝ノイズ → 影絵 → アップ → ログ → 消えている（shadow_test.py）
            寿命＝ノイズも影絵もなし。静かに色がうすくなって消え、ログが1行だけ（Adamo : timeout）
            洪水＝水がふえる → 画面ぜんたいにノイズ → みんな消えている → Delete のログが大量に流れる
  この世界でおきたことはすべてログに残る。画面に出すのは大きな出来事だけ（未決定リスト 2-12）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'shadow_test.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

SA, SF = 9.5, 10.5
SEG = [('t', 1.6, '寿命（アダモ）', '静かにうすくなって消える → ログ1行'), ('d', SA), ('t', 1.6, '洪水', '水 → ノイズ → みんな消える → ログが流れる'), ('f', SF)]
STARTS = []; _t = 0.0
for s in SEG: STARTS.append(_t); _t += s[1]
END = _t

def draw_log(im, t, lines, t_out, rows=3, type_on=True):
    """ゲームのワールドチャットみたいなログ（左下）。lines：(出る秒, だれ, 文)"""
    shown = [l for l in lines if t >= l[0]]
    if not shown or t >= t_out: return im
    a = 1 - lin(t, t_out - 0.6, t_out)
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.66); h = lh * rows + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, int(120 * a)))
    for i, (t0, who, msg) in enumerate(reversed(shown[-rows:])):
        y = y1 - int(lh * 0.35) - lh * i - (int(lh * 0.5 * (1 - lin(t, t0, t0 + 0.15))) if i == 0 else 0)
        n = int(len(msg) * lin(t, t0, t0 + 0.35)) + 1 if (i == 0 and type_on) else len(msg)
        col = (255, 214, 90) if who == 'SYSTEM' else (150, 210, 255)
        tag = f'[{who}] '; d.text((x0 + lh * 0.3, y), tag, font=f, fill=col + (int(255 * a),), anchor='ls')
        d.text((x0 + lh * 0.3 + d.textlength(tag, font=f), y), msg[:n], font=f, fill=(240, 240, 240, int(255 * a)), anchor='ls')
    return Image.alpha_composite(im.convert('RGBA'), L)

# ---- 寿命（アダモ）
FADE = (2.0, 6.2); LOG_A = [(6.6, 'SYSTEM', 'Adamo : timeout')]
def frame_life(t):
    KID_H.update(K=0.267, B=0.283)
    set14(D=dict(doll=None), NI=0.0, MO=0.0); KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); DOLL16.update(x=1.5)
    u = lin(t, *FADE)
    ekw = E('futsu' if t < 3.0 else 'odoroki' if t < 7.5 else 'futsu', tilt=-6 * lin(t, 7.0, 8.5), **SIT_E)
    akw = A('futsu', rot=-5 * u + 1.5 * math.sin(t * 1.2) * (1 - u))
    a = compose14(zoom=Z18, t=1.0, glow=0.0, mood='heijou', eve_kw=ekw, adamo_kw=akw).convert('RGBA')
    if u > 0:
        b = compose14(zoom=Z18, t=1.0, glow=0.0, mood='heijou', eve_kw=ekw, adamo_kw=dict(akw, dx=3.0)).convert('RGBA')
        m = (np.abs(np.array(a).astype(np.int16) - np.array(b).astype(np.int16))[..., :3].sum(-1) > 18).astype(np.uint8) * 255
        M = Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
        v = u * u * (3 - 2 * u)
        if u > 0.8 and int(t * 24) % 3 == 0: v = min(1.0, v + 0.25)     # さいごに少しだけ、ちらつく
        a = Image.composite(Image.blend(a, b, v), a, M)
    return draw_log(a, t, LOG_A, SA - 0.4, rows=1)

# ---- 洪水
GLF = (3.6, 4.6)
_rng = np.random.default_rng(7)
LOG_F = [(GLF[1] + 0.15 + i * 0.09 * (0.6 + 0.8 * _rng.random()), 'SYSTEM', f'Hito_{int(_rng.integers(1, 9999)):04d} : Delete') for i in range(48)]
LOG_F.append((LOG_F[-1][0] + 0.6, 'SYSTEM', 'Delete x 4,816'))
def frame_flood2(t):
    KID_H.update(K=0.30, B=0.32)
    set14(D=dict(doll=None), NI=0.15, MO=0.0); KIDS.clear(); BURST[0] = None
    im = compose14(zoom=Z18, t=1.0, glow=0.0, mood='heijou', eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0)).convert('RGBA')
    water = key([(0.0, 1.02), (GLF[1], 0.62), (SF, 0.52)], t)
    if t < (GLF[0] + GLF[1]) / 2:                                        # ノイズのあとは、もういない
        for i, (x, who, _) in enumerate(FLOOD):
            put_kid(im, who, x=x, feet=0.93 + (0.05 if i >= 4 else 0), rot=4 * math.sin(t * 3 + i), k=0.85 if i >= 4 else 1.0)
    W = Image.new('RGBA', im.size); d = ImageDraw.Draw(W); y0 = FH * water
    pts = [(0, FH)] + [(x, y0 + FH * 0.006 * math.sin(x / FW * 14 + t * 2.2)) for x in range(0, FW + 1, 8)] + [(FW, FH)]
    d.polygon(pts, fill=(70, 96, 120, 200)); d.line(pts[1:-1], fill=(170, 196, 210, 220), width=max(2, int(FW * 0.004)))
    im.alpha_composite(W)
    if GLF[0] <= t < GLF[1]: im = glitch(im, lin(t, *GLF), int(t * 24))
    return draw_log(im, t, LOG_F, SF - 0.3, rows=8, type_on=False)

def make_frame(n):
    T = n / FPS; s, t = seg_at(T)
    if s[0] == 't': im = title(s[2], s[3]); a = min(1.0, t / 0.3, (s[1] - t) / 0.3)
    else: im = (frame_life(t) if s[0] == 'd' else frame_flood2(t)).convert('RGB'); a = min(1.0, t / 0.4, (s[1] - t) / 0.6)
    Image.blend(Image.new('RGB', im.size, 'black'), im, max(0.0, a)).save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png')); return n

def make_audio(path):
    L = int(SR * END); mix = np.zeros(L)
    def put(x, t, g=1.0):
        i = int(SR * t); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * g
    def tick(seed, amp=0.05): return fade(tone(1800 + 200 * (seed % 3), 0.03, amp, attack=0.001, decay=0.01), 0.001, 0.01)
    a = STARTS[1]
    put(fade(noise(SA, 0.03, lp=0.004, seed=5), 0.8, 1.5), a)                                   # しずかな風
    put(fade(tone(196, FADE[1] - FADE[0], 0.025, attack=1.0, decay=3.0), 0.8, 1.5), a + FADE[0])  # うすくなる音（ひくく、やわらかく）
    put(tick(1, 0.06), a + LOG_A[0][0]); put(fade(tone(98, 2.5, 0.04, attack=0.3, decay=1.5), 0.2, 1.0), a + LOG_A[0][0])
    f = STARTS[3]
    put(fade(noise(SF, 0.09, lp=0.02, seed=8), 1.0, 1.0), f)                                    # 水（ざーっ）
    d = GLF[1] - GLF[0]; x = noise(d, 0.14, lp=0.9, seed=31) * (np.random.default_rng(4).random(int(SR * d)) > 0.3)
    put(fade(x + tone(1000, d, 0.04) * np.sign(np.sin(np.arange(int(SR * d)) / SR * 2 * np.pi * 37)), 0.01, 0.05), f + GLF[0])   # ザザッ
    for i, (t0, _, _) in enumerate(LOG_F): put(tick(i), f + t0)                                # ログが流れる音（ぴぴぴ）
    put(fade(tone(73, 3.0, 0.05, attack=0.4, decay=2.0), 0.3, 1.0), f + LOG_F[-1][0])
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
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', os.path.join(OUTDIR, 'life_flood_test_v1.mp4')], check=True)
        print('done')
