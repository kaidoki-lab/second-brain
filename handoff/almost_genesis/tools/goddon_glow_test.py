"""ゴッドンの「光とかげろう」の体を、コードで作る試作。

体は輪郭のない光のかたまり（ゆらぎ・明滅・色は全部コード）。
創造機構だけ、絵の部品を重ねる（いまは旧デザインの仮部品）。

使い方:
  python goddon_glow_test.py 部品フォルダ 出力フォルダ [--scale 0.5]
出力: frames/ の連番PNG、静止画シート sheet.png
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PARTS, OUT = sys.argv[1], sys.argv[2]
SCALE = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 0.5
W, H = int(1080 * SCALE), int(1920 * SCALE)
FPS = 24

# 感情ごとの光の設定（色、明るさ、ゆらぎの強さ、ゆらぎの速さ、脈動）
MOODS = {
    'heijou': dict(col=(255, 214, 140), gain=1.0, wob=0.06, spd=0.6, pulse=0.05, pspd=0.5),
    'yorokobi': dict(col=(255, 230, 160), gain=1.25, wob=0.09, spd=1.6, pulse=0.10, pspd=3.0),
    'ikari': dict(col=(255, 110, 80), gain=1.2, wob=0.12, spd=2.2, pulse=0.22, pspd=2.4),
    'shiko': dict(col=(240, 200, 150), gain=0.8, wob=0.03, spd=0.3, pulse=0.08, pspd=0.4),
    'error': dict(col=(200, 140, 255), gain=1.0, wob=0.25, spd=4.0, pulse=0.3, pspd=7.0),
}

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(3)
# なめらかなノイズ（小さい乱数を拡大して使う）
noise_lo = [rng.random((12, 7)).astype(np.float32) for _ in range(4)]
def smooth_noise(t, k):
    a = noise_lo[k % 4]; b = noise_lo[(k + 1) % 4]
    f = (t % 1.0)
    m = a * (1 - f) + b * f
    return np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255


def background():
    # 仮の背景：くすんだ夕方の空の縦グラデーション＋紙の粒
    g = np.linspace(0, 1, H)[:, None, None]
    top = np.array([92, 98, 120], np.float32); bot = np.array([196, 176, 150], np.float32)
    bg = top * (1 - g) + bot * g
    bg = bg + rng.normal(0, 3, (H, W, 1)).astype(np.float32)
    return np.broadcast_to(bg, (H, W, 3)).copy()


BG = background()
MECH = {n: Image.open(os.path.join(PARTS, f'{n}.png')).convert('RGBA') for n in
        ['mech_1_shuno', 'mech_2_tenkai', 'mech_3_tosshutsu', 'mech_4_kaiho', 'mech_5_kaiho', 'mech_6_hoshutsu']}


def glow_body(t, mood, cx, cy, R):
    p = MOODS[mood]
    dx, dy = xx - cx, (yy - cy) * 1.08
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    th = np.arctan2(dy, dx)
    # 輪郭のゆらぎ（角度方向に数本の波）
    wob = sum(math.sin(k * 1.7 + t * p['spd'] * (1 + 0.3 * k)) * np.cos(k * th + t * p['spd'] * 0.7 * k)
              for k in (2, 3, 5)) * p['wob'] / 1.5
    # かげろう：ゆっくり動くノイズで半径をずらす
    hz = (smooth_noise(t * 0.25, int(t * 0.25)) - 0.5) * 0.18
    Rt = R * (1 + wob + hz) * (1 + p['pulse'] * math.sin(t * p['pspd'] * 2 * math.pi))
    q = r / Rt
    halo = np.exp(-q * q * 1.1)                 # 外側のぼんやりした光
    core = np.exp(-q * q * 9.0)                 # 中心の明るい所
    inten = (0.75 * halo + 0.45 * core) * p["gain"]
    if mood == 'error':                          # エラーは光がちらつく
        inten *= 0.6 + 0.4 * (smooth_noise(t * 3, int(t * 3)) > 0.45)
    col = np.array(p['col'], np.float32) / 255
    white = np.array([1, 0.97, 0.9], np.float32)
    mix = np.clip(core * 0.8, 0, 1)[..., None]
    c = col * (1 - mix) + white * mix
    return inten[..., None] * c


def frame(t, mood, mech_name):
    cx, cy, R = W * 0.5, H * 0.40, W * 0.36
    cy += math.sin(t * 2 * math.pi / 3.2) * H * 0.008   # ゆっくり上下に漂う
    g = glow_body(t, mood, cx, cy, R)
    out = 255 - (255 - BG) * (1 - np.clip(g, 0, 1))     # スクリーン合成
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
    m = MECH[mech_name]
    mw = int(W * 0.30); mh = int(m.height * mw / m.width)
    m = m.resize((mw, mh), Image.LANCZOS)
    # 創造機構は光の下半分に、くっきり付く（ゆらがない）
    img.alpha_composite(m, (int(cx - mw / 2), int(cy + R * 0.30)))
    return img.convert('RGB')


def main():
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    # 台本（仮）：平常→喜んで創造（機構が開いて放出）→収納→怒り→思考→エラー
    seq = ['mech_1_shuno', 'mech_2_tenkai', 'mech_3_tosshutsu', 'mech_4_kaiho', 'mech_5_kaiho', 'mech_6_hoshutsu']
    plan = []
    for i in range(int(FPS * 2.5)): plan.append(('heijou', seq[0]))
    for i in range(int(FPS * 2.5)):
        plan.append(('yorokobi', seq[min(5, i // 4)]))
    for i in range(int(FPS * 1.0)): plan.append(('yorokobi', seq[max(0, 5 - i // 3)]))
    for i in range(int(FPS * 2.0)): plan.append(('ikari', seq[0]))
    for i in range(int(FPS * 2.0)): plan.append(('shiko', seq[0]))
    for i in range(int(FPS * 2.0)): plan.append(('error', seq[(i // 2) % 3]))
    shots = []
    for n, (mood, mech) in enumerate(plan):
        im = frame(n / FPS, mood, mech)
        im.save(os.path.join(OUT, 'frames', f'{n:04d}.png'))
        if n % 24 == 12: shots.append((n, mood, im))
    # 静止画シート
    th_w = W // 2; th_h = H // 2; cols = 4
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * th_w, rows * (th_h + 24)), (30, 30, 30))
    try: font = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 16)
    except Exception: font = None
    d = ImageDraw.Draw(sheet)
    for k, (n, mood, im) in enumerate(shots):
        x = (k % cols) * th_w; y = (k // cols) * (th_h + 24)
        sheet.paste(im.resize((th_w, th_h)), (x, y + 24))
        d.text((x + 6, y + 3), f'{n / FPS:4.1f}s  {mood}', fill=(230, 230, 230), font=font)
    sheet.save(os.path.join(OUT, 'sheet.png'))
    print('frames', len(plan))


main()
