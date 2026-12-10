"""ゴッドンの「光とかげろう」の体を、コードで作る試作。

体は輪郭のない光のかたまり（ゆらぎ・明滅・色は全部コード）。
光の中に、外殻がうっすら透けて見える（絵の部品を薄く重ね、光で洗う）。
創造機構は、興奮したときや感情的になったときだけ光の中から出てくる。
（外殻と創造機構は、いまは旧デザインの仮部品）

使い方:
  python goddon_glow_test.py 部品フォルダ 出力フォルダ [--scale 0.5]
出力: frames/ の連番PNG、静止画シート sheet.png
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PARTS, OUT = sys.argv[1], sys.argv[2]
# 2026-12-10 決定版：新しい外殻（幅1.1）と創造機構の4状態を初期値にする。--old で旧デザインの仮部品に戻す
if '--old' not in sys.argv:
    for _f in ('--shell-new', '--mech-states'):
        if _f not in sys.argv: sys.argv.append(_f)
    if '--shell-w' not in sys.argv: sys.argv += ['--shell-w', '1.1']
    if '--body-cy' not in sys.argv: sys.argv += ['--body-cy', '0.05']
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
    # 設定資料 8.4 の感情表に合わせて追加（2026-12-10、案）
    'tokui': dict(col=(255, 200, 110), gain=1.15, wob=0.05, spd=0.9, pulse=0.04, pspd=0.8),
    'konwaku': dict(col=(245, 210, 160), gain=0.9, wob=0.10, spd=2.5, pulse=0.18, pspd=5.3),
    'fuman': dict(col=(220, 180, 130), gain=0.6, wob=0.04, spd=0.4, pulse=0.03, pspd=0.3),
    'fuan': dict(col=(130, 220, 230), gain=0.9, wob=0.07, spd=1.2, pulse=0.08, pspd=1.5),
    'teishi': dict(col=(160, 150, 140), gain=0.12, wob=0.01, spd=0.1, pulse=0.0, pspd=0.1),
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
SHELL = Image.open(os.path.join(PARTS, 'body_closed.png')).convert('RGBA')
SHELL_OPEN = None
if '--shell-new' in sys.argv:   # 新しい外殻（G-00c）。閉じた殻と、底が開いた殻
    SHELL = Image.open(os.path.join(PARTS, 'goddon_shell_closed.png')).convert('RGBA')
    SHELL_OPEN = Image.open(os.path.join(PARTS, 'goddon_shell_open.png')).convert('RGBA')
MECH = {n: Image.open(os.path.join(PARTS, f'{n}.png')).convert('RGBA') for n in
        ['mech_1_shuno', 'mech_2_tenkai', 'mech_3_tosshutsu', 'mech_4_kaiho', 'mech_5_kaiho', 'mech_6_hoshutsu']}
# --mech ファイル名：新しい創造機構の絵を、全部の状態に使う（状態違いの絵がまだないとき）
MECH_W = 0.30
def _arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
# 体の大きさ（画面幅に対する光の半径）と中心の高さ（画面の高さに対する位置。マイナスは画面の上の外）
BODY_R = _arg('--body-r', 1.0)    # 2026-12-10 まろさん：A（画面いっぱい）に決定
BODY_CY = _arg('--body-cy', 0.10)
# 光の強さ（体が大きいときは下げないと画面が白く飛ぶ）
GLOW_GAIN = _arg('--glow-gain', 0.6)
if '--mech' in sys.argv:
    _m = Image.open(os.path.join(PARTS, sys.argv[sys.argv.index('--mech') + 1])).convert('RGBA')
    MECH = {k: _m for k in MECH}
    MECH_W = 0.22
# --mech-states：決まった創造機構の4状態（収納、突出、開放、放出）を使う。展開は収納をコードで縦に伸ばしてつなぐ
MECH_STRETCH = {}
if '--mech-states' in sys.argv:
    _s = {k: Image.open(os.path.join(PARTS, f'goddon_mech_{k}.png')).convert('RGBA')
          for k in ['1_shuno', '2_tosshutsu', '3_kaiho', '4_hoshutsu']}
    MECH = {'mech_1_shuno': _s['1_shuno'], 'mech_2_tenkai': _s['1_shuno'], 'mech_3_tosshutsu': _s['2_tosshutsu'],
            'mech_4_kaiho': _s['3_kaiho'], 'mech_5_kaiho': _s['3_kaiho'], 'mech_6_hoshutsu': _s['4_hoshutsu']}
    MECH_STRETCH = {'mech_2_tenkai': 1.15}
    sys.argv.append('--mech')   # 大きさの初期値は --mech と同じ
    sys.argv.append('goddon_mech_1_shuno.png')
MECH_W = _arg('--mech-w', 0.22 if '--mech' in sys.argv else MECH_W)   # 体のわりに小さく（2026-12-10 まろさん：0.22に決定）
# 大きさの目安に、地面と芽を置く（--ground）
GROUND = '--ground' in sys.argv
SPROUT = Image.open(os.path.join(PARTS, 'prop_sprout.png')).convert('RGBA') if GROUND else None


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
    inten = (0.75 * halo + 0.45 * core) * p["gain"] * GLOW_GAIN
    if mood == 'error':                          # エラーは光がちらつく
        inten *= 0.6 + 0.4 * (smooth_noise(t * 3, int(t * 3)) > 0.45)
    col = np.array(p['col'], np.float32) / 255
    white = np.array([1, 0.97, 0.9], np.float32)
    mix = np.clip(core * 0.8, 0, 1)[..., None]
    c = col * (1 - mix) + white * mix
    return inten[..., None] * c


def shell_layer(t, cx, cy, R, mood, opened=0.0):
    """外殻：光の中にうっすら見える。色を抜いて薄くし、ゆっくり揺らす
    opened：底の開き具合 0〜1（新しい外殻のとき、閉じた殻と開いた殻を重ねて切り替える）"""
    src = SHELL
    if SHELL_OPEN is not None and opened > 0:
        src = Image.blend(SHELL, SHELL_OPEN, min(1.0, opened))
    sw = int(R * SHELL_W); sh = int(src.height * sw / src.width)
    sc = 1 + 0.02 * math.sin(t * 1.3)
    sw2, sh2 = int(sw * sc), int(sh * sc)
    im = src.resize((sw2, sh2), Image.LANCZOS).rotate(math.sin(t * 0.7) * 4, resample=Image.BICUBIC)
    a = np.array(im).astype(np.float32)
    gray = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = a[..., :3] * 0.4 + gray * 0.6          # 色を抜く
    vis = 0.22 + 0.06 * math.sin(t * 2.1)
    if mood == 'error': vis *= 2.2                       # エラーのときは殻が透けて見える
    a[..., 3] *= vis
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (int(cx - im.width / 2), int(cy - im.height / 2))


# 創造機構の出口：外殻の上端からの割合（いまの仮の外殻では、底の花弁の付け根）
SHELL_EXIT = _arg('--shell-exit', 0.84 if '--shell-new' in sys.argv else 0.87)
SHELL_W = _arg('--shell-w', 1.55)   # 外殻の幅（光の半径に対する倍率）
PRNG = np.random.default_rng(7)


def frame(t, mood, mech_name, emerge, active=0.0):
    """emerge：創造機構の出具合 0=体の中に隠れている 1=出きっている
    active：出入りの勢い（0〜1）。境目のエフェクトの強さに使う"""
    cx, cy, R = W * 0.5, H * BODY_CY, W * BODY_R
    cy += math.sin(t * 2 * math.pi / 3.2) * H * 0.008   # ゆっくり上下に漂う
    base = Image.fromarray(BG.astype(np.uint8)).convert('RGBA')
    if GROUND:   # 仮の地面と、大きさの目安の芽
        d = ImageDraw.Draw(base)
        gy = int(H * 0.86)
        d.rectangle([0, gy, W, H], fill=(150, 112, 74, 255))
        d.line([0, gy, W, gy], fill=(96, 62, 36, 255), width=max(2, W // 270))
        sw = int(W * 0.07); sp = SPROUT.resize((sw, int(SPROUT.height * sw / SPROUT.width)), Image.LANCZOS)
        base.alpha_composite(sp, (int(W * 0.30), gy - sp.height + int(sp.height * 0.15)))
    sh, pos = shell_layer(t, cx, cy, R, mood, opened=min(1.0, emerge * 4))
    base.alpha_composite(sh, pos)
    exit_y = pos[1] + sh.height * SHELL_EXIT              # 出口（殻の底）の高さ
    g = glow_body(t, mood, cx, cy, R)

    mech_mask = None
    if emerge > 0.01:
        m = MECH[mech_name]
        mw = int(W * MECH_W); mh = int(m.height * mw / m.width * MECH_STRETCH.get(mech_name, 1.0))
        if mood in ('yorokobi', 'ikari') and emerge > 0.99:   # 高ぶると、ピストンのように伸び縮みする
            mh = int(mh * (1 + 0.05 * (0.5 + 0.5 * math.sin(t * (14 if mood == 'ikari' else 8)))))
        m = m.resize((mw, mh), Image.LANCZOS)
        e = 1 - (1 - emerge) ** 3                           # にゅっと出て、最後はゆっくり
        top = exit_y - mh + mh * 0.97 * e                    # 体の中から、出口を通って下へせり出す
        if mood == 'ikari': top += math.sin(t * 40) * 2      # 怒りのときは小刻みに震える
        x0, y0 = int(cx - mw / 2), int(top)
        a = np.array(m).astype(np.float32)
        # 出口より上（体の中）は見せない。境目はやわらかくぼかす
        rows = np.arange(mh)[:, None] + y0
        feather = max(3, mh * 0.04)
        a[..., 3] *= np.clip((rows - (exit_y - feather)) / (2 * feather), 0, 1)
        # 出口に近いほど、体の光の色に染まる（体から出てきた感じ）
        glow_col = np.array(MOODS[mood]['col'], np.float32)
        near = np.exp(-np.clip(rows - exit_y, 0, None) / (mh * 0.35))[..., None]
        a[..., :3] = a[..., :3] * (1 - 0.55 * near) + glow_col * 0.55 * near
        # 機構を背景に置き、あとで光を「弱めて」かける（上ほど強く、下はほぼかけない）
        layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
        layer.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0))
        base.alpha_composite(layer)
        mech_mask = np.array(layer)[..., 3].astype(np.float32) / 255
        k = 0.15 + 0.85 * np.exp(-np.clip(yy - exit_y, 0, None) / (mh * 0.25))
        g = g * (1 - mech_mask[..., None] * (1 - k[..., None]))

    # 出口のエフェクト：出入りのときに、殻の底が光ってもやが広がり、光の粒がこぼれる
    fx = min(1.0, active + 0.25 * emerge)
    if fx > 0.02:
        ew, eh = W * MECH_W * 0.75, W * MECH_W * 0.20
        q = ((xx - cx) / ew) ** 2 + ((yy - exit_y) / eh) ** 2
        ring = np.exp(-q * 1.5) * (0.9 * fx) * (1 + 0.15 * math.sin(t * 30))
        col = np.array(MOODS[mood]['col'], np.float32) / 255
        g = g + ring[..., None] * (col * 0.5 + 0.5)
        n = int(30 * fx)
        sp = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sp)
        for i in range(n):
            ph = (t * 0.9 + i * 0.137) % 1.0
            px = cx + (PRNG.random() - 0.5) * ew * 1.6 * (0.4 + ph)
            py = exit_y + ph * W * MECH_W * 1.1
            rr = max(1.5, W * 0.006 * (1 - ph))
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=int(255 * (1 - ph)))
        g = g + (np.array(sp).astype(np.float32) / 255)[..., None] * 0.9 * col

    bg = np.array(base.convert('RGB')).astype(np.float32)
    out = 255 - (255 - bg) * (1 - np.clip(g, 0, 1))      # スクリーン合成（殻も機構の上の方も光に洗われる）
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def main():
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    # 台本（仮）：平常（機構は隠れている）→喜んで興奮、機構が出てきて開き放出→閉じて引っこむ
    #            →怒りで機構が出てきて震える→思考（隠れる）→エラー（殻が透け、機構が出たり引っこんだり）
    seq = ['mech_1_shuno', 'mech_2_tenkai', 'mech_3_tosshutsu', 'mech_4_kaiho', 'mech_5_kaiho', 'mech_6_hoshutsu']
    plan = []
    def add(sec, mood, mech, em):
        n = int(FPS * sec)
        for i in range(n): plan.append((mood, mech(i, n), em(i, n)))
    add(2.5, 'heijou', lambda i, n: seq[0], lambda i, n: 0)
    add(0.6, 'yorokobi', lambda i, n: seq[0], lambda i, n: i / (n - 1))
    add(2.2, 'yorokobi', lambda i, n: seq[min(5, i // 4)], lambda i, n: 1)
    add(0.8, 'yorokobi', lambda i, n: seq[max(0, 5 - i // 3)], lambda i, n: 1)
    add(0.6, 'heijou', lambda i, n: seq[0], lambda i, n: 1 - i / (n - 1))
    add(0.6, 'ikari', lambda i, n: seq[0], lambda i, n: 0)
    add(1.6, 'ikari', lambda i, n: seq[0], lambda i, n: min(1, i / 8))
    add(0.5, 'shiko', lambda i, n: seq[0], lambda i, n: 1 - i / (n - 1))
    add(1.5, 'shiko', lambda i, n: seq[0], lambda i, n: 0)
    add(2.0, 'error', lambda i, n: seq[(i // 2) % 3], lambda i, n: 1.0 if (i // 5) % 2 else 0.0)
    shots = []
    prev = 0.0
    for n, (mood, mech, em) in enumerate(plan):
        active = min(1.0, abs(em - prev) * 12 + (0.6 if mech.endswith(('kaiho', 'hoshutsu')) else 0.0))
        prev = em
        im = frame(n / FPS, mood, mech, em, active)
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
