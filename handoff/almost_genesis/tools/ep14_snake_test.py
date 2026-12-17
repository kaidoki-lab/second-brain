"""14話目：蛇の出方テスト（声なし、フキダシだけ）。台本の秒＝動画の秒（1倍速）"""
import sys, os, math, subprocess, wave
import numpy as np
TOOLS = '/home/user/second-brain/handoff/almost_genesis/tools'
# 使い方: python ep14_snake_test.py 部品フォルダ 出力フォルダ（2026-12-17 まろさん「ヘビのでかたがわからないから動画でみせて」）
PARTS, OUTDIR = sys.argv[1], os.path.abspath(sys.argv[2])
sys.argv = [sys.argv[0], PARTS, OUTDIR, '--scale', '0.5']
sys.path.insert(0, TOOLS)
__file__ = os.path.join(TOOLS, 'ep14_render.py')
_src = open(os.path.join(TOOLS, 'ep14_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
FPS = 24; END = 11.0
def key(points, t):
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1; u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return points[0][1] if t < points[0][0] else points[-1][1]
CUT = 5.6
DOWN = (0.6, 1.5); WHIS = (1.9, 3.2); EH = (3.3, 4.4); UP = (4.6, 5.3)
SIDE = (6.6, 7.6); STXT = (8.0, 10.6); CURT = (9.0, 10.2)
def cam(t):
    if t < CUT: return ZR14
    u = key([(7.6, 0.0), (8.0, 1.0)], t); a, b = ZOUT14, ZTOP14
    z = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * u)
    return (z, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
def make_frame(n):
    t = n / FPS
    if t < CUT:
        globals()['ROCK_CX'], globals()['ROCK_H'] = 0.555, 1.05
        e = key([(DOWN[0], 0.0), (DOWN[1] - 0.25, 1.06), (DOWN[1], 1.0), (UP[0], 1.0), (UP[1], 0.0)], t)
        lean = key([(WHIS[0] - 0.3, 0.0), (WHIS[0], 1.0), (WHIS[1], 1.0), (WHIS[1] + 0.3, 0.0)], t)
        set14(D=DOLLHEAD, WH=(0.24, 0.555) if WHIS[0] <= t < WHIS[1] else None)
        sk = dict(**snake_rock(e, t, lean), expr='warudakumi', tongue=0.7 if math.sin(t * 4.3) > 0.8 else 0.0) if e > 0.01 else None
        ad = 'odoroki' if EH[0] <= t else 'futsu'
        im = compose14(zoom=ZR14, t=t, snake_kw=sk, eve_kw=E('futsu', **SIT_E), adamo_kw=A(ad, rot=-6 * lean), atext='……え？' if EH[0] <= t < EH[1] else None, glow=0.0, mood='heijou')
    else:
        set14(D=DOLLHEAD, IN=1.0, ST=1.0, PE=1.0, CU=key([(CURT[0], 0.0), (CURT[1], 0.25)], t))
        e = key([(SIDE[0], 0.0), (SIDE[1] - 0.2, 1.04), (SIDE[1], 1.0)], t)
        sk = None
        if e > 0.01:
            sk = dict(**SNAKE_TOP); dx = (1 - e) * 0.40 * FW
            sk['pts'] = [(x + dx + 6 * math.sin(t * 2 + k), y) for k, (x, y) in enumerate(sk['pts'])]; sk['head'] = (sk['head'][0] + dx / FW, sk['head'][1])
            sk.update(expr='warudakumi', tongue=0.7 if math.sin(t * 4.3) > 0.8 else 0.0)
        globals()['ROCK_CX'], globals()['ROCK_H'] = OUT_CX, OUT_H
        im = compose14(zoom=cam(t), t=t, snake_kw=sk, eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0), wide=OUT_WIDE,
                       stext='……ここから先は、見せられない' if STXT[0] <= t < STXT[1] else None, glow=0.0, mood='heijou')
    im.convert('RGB').save(os.path.join(OUTDIR, 'frames', f'{n:04d}.png')); return n
SR = 48000
def noise(dur, amp, lp=0.02, seed=1):
    r = np.random.default_rng(seed).normal(0, 1, int(SR * dur)); k = max(1, int(1 / lp))
    return np.convolve(r, np.ones(k) / k, 'same') * math.sqrt(k) * amp
def fade(x, a, b):
    e = np.ones(len(x)); na, nb = int(SR * a), int(SR * b); e[:na] = np.linspace(0, 1, na); e[-nb:] = np.linspace(1, 0, nb); return x * e
def make_audio(path):
    L = int(SR * END); mix = np.zeros(L); tt = np.arange(L) / SR
    def put(x, t, g=1.0):
        i = int(SR * t); j = min(L, i + len(x)); mix[i:j] += x[:j - i] * g
    for k in range(int(END * 3)):                                         # 虫の声（夜）
        put(np.sin(2 * np.pi * 4200 * np.arange(int(SR * 0.05)) / SR) * np.hanning(int(SR * 0.05)) * 0.012, 0.15 + k * 0.33 + 0.05 * (k % 3))
    for t0, t1 in (DOWN, UP, SIDE):                                        # しゅるしゅる
        for k in range(int((t1 - t0) / 0.18)): put(fade(noise(0.14, 0.05, lp=0.2, seed=40 + k), 0.03, 0.06), t0 + k * 0.18)
    for k in range(10): put(fade(noise(0.07, 0.025, lp=0.3, seed=60 + k), 0.01, 0.03), WHIS[0] + k * 0.12)   # ごにょごにょ（ささやき）
    mix = mix / max(np.abs(mix).max(), 1e-6) * 0.6
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(os.path.join(OUTDIR, 'frames'), exist_ok=True)
    todo = [n for n in range(int(END * FPS)) if not os.path.exists(os.path.join(OUTDIR, 'frames', f'{n:04d}.png'))]
    with Pool(4) as p:
        for k, _ in enumerate(p.imap_unordered(make_frame, todo, chunksize=4)):
            if k % 48 == 0: print('frame', k, '/', len(todo), flush=True)
    make_audio(os.path.join(OUTDIR, 'audio.wav'))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(OUTDIR, 'frames', '%04d.png'), '-i', os.path.join(OUTDIR, 'audio.wav'),
                    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', os.path.join(OUTDIR, 'snake_test.mp4')], check=True)
    print('done')
