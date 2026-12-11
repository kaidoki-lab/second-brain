"""1話目「ひかりあれ」の静止画シート（と、あとで動画）を作る。
使い方: python ep01_render.py 部品フォルダ 出力フォルダ [--scale 0.5]
goddon_glow_test.py の体・殻・機構の描き方をそのまま使い、背景・光る文字・お知らせ枠を足す。
文字の書体は仮（IPAゴシック）。"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'goddon_glow_test.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0]
exec(src)
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
BOLD = float(sys.argv[sys.argv.index('--bold') + 1]) if '--bold' in sys.argv else 0.05   # 文字の太さ（2026-12-11 まろさん「文字太くしたい」）

def paper(base, amp=4, seed=11):
    r = np.random.default_rng(seed)
    n = r.normal(0, amp, (H // 3 + 1, W // 3 + 1, 1)).astype(np.float32)
    n = np.array(Image.fromarray(np.clip(n[..., 0] + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)[..., None] - 128
    return np.clip(np.array(base, np.float32) + n + r.normal(0, 2, (H, W, 1)), 0, 255)
DARK = paper((18, 16, 20)); WHITE = paper((250, 246, 236), amp=3)

def glow_text(im, text, col, y=0.40, size=0.075, shake=0.0, t=0.0):
    f = ImageFont.truetype(FONT, int(W * size))
    d0 = ImageDraw.Draw(im); w = d0.textlength(text, font=f)
    x = (W - w) / 2 + math.sin(t * 37) * shake * W * 0.01; yy0 = H * y + math.cos(t * 41) * shake * W * 0.01
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sw = max(2, int(W * size * (0.10 + BOLD)))
    d.text((x, yy0), text, font=f, fill=(70, 40, 20, 200), stroke_width=sw, stroke_fill=(70, 40, 20, 200))
    lay = lay.filter(ImageFilter.GaussianBlur(sw * 0.6))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).text((x, yy0), text, font=f, fill=col + (255,), stroke_width=sw, stroke_fill=col + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(sw * 1.5))
    im.alpha_composite(lay); im.alpha_composite(glow)
    bold = max(1, int(W * size * BOLD))   # 文字を太くする（同じ色のふちで太らせる）
    ImageDraw.Draw(im).text((x, yy0), text, font=f, fill=(255, 252, 240, 255), stroke_width=bold, stroke_fill=(255, 252, 240, 255))

def plain_text(im, text, col, y=0.5, size=0.05):
    f = ImageFont.truetype(FONT, int(W * size)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f); d.text(((W - w) / 2, H * y), text, font=f, fill=col, stroke_width=max(1, int(W * size * BOLD)), stroke_fill=col)

def notice(im, lines):
    f = ImageFont.truetype(FONT, int(W * 0.05)); d = ImageDraw.Draw(im)
    bw, bh = W * 0.78, W * 0.30; x0, y0 = (W - bw) / 2, H * 0.47
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=W * 0.02, fill=(255, 255, 255, 255), outline=(90, 80, 70, 255), width=max(2, W // 200))
    for i, l in enumerate(lines):
        w = d.textlength(l, font=f); d.text(((W - w) / 2, y0 + bh * (0.22 + 0.36 * i)), l, font=f, fill=(60, 50, 45), stroke_width=max(1, int(W * 0.05 * BOLD)), stroke_fill=(60, 50, 45))

_shell_layer = shell_layer
SHELL_VIS = [1.0]
def shell_layer(t, cx, cy, R, mood, opened=0.0):   # 殻の見え方は光の強さに合わせる（光がないと殻も見えない）
    im, pos = _shell_layer(t, cx, cy, R, mood, opened)
    a = np.array(im); a[..., 3] = (a[..., 3] * min(1.0, SHELL_VIS[0])).astype(np.uint8)
    return Image.fromarray(a), pos

def scene(t, bg, mood, mech='mech_1_shuno', emerge=0.0, active=0.0, glow=1.0, white=0.0):
    """white：まぶしい白い世界の度合い。白い所では光が見えないので、体の色で紙を染めて見せる"""
    global BG, GLOW_GAIN
    g0 = GLOW_GAIN; SHELL_VIS[0] = glow
    if white <= 0:
        BG = bg; GLOW_GAIN = g0 * glow
        im = frame(t, mood, mech, emerge, active).convert('RGBA'); GLOW_GAIN = g0
        return im
    BG = bg * (1 - white) + WHITE * white
    GLOW_GAIN = g0 * glow * (1 - white)
    im = frame(t, mood, mech, emerge, active); GLOW_GAIN = g0
    cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
    gl = glow_body(t, mood, cx, cy, R) * g0 * glow * white
    col = np.array(MOODS[mood]['col'], np.float32)
    a = np.array(im).astype(np.float32)
    tint = np.clip(gl.mean(-1, keepdims=True) * 1.6, 0, 1)
    a = a * (1 - tint * 0.55) + (col * 0.85) * (tint * 0.55)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

M = MOODS
def C(m): return M[m]['col']
BEATS = [
  ('1 はじめに', lambda: (lambda im: (plain_text(im, 'はじめに、なにもなかった', (200, 190, 175, 255), y=0.47), im)[1])(scene(0.5, DARK, 'heijou', glow=0.0))),
  ('2 光がともる', lambda: (lambda im: (glow_text(im, 'わたしは神である', C('heijou')), im)[1])(scene(4.0, DARK, 'heijou', glow=0.8))),
  ('3 得意げ', lambda: (lambda im: (glow_text(im, '世界をつくるのである。', C('tokui'), y=0.37), glow_text(im, 'まずは光なのだ', C('tokui'), y=0.45), im)[2])(scene(8.0, DARK, 'tokui'))),
  ('4 ひかりあれ！', lambda: (lambda im: (glow_text(im, 'ひかりあれ！', C('yorokobi'), size=0.11), im)[1])(scene(11.0, DARK, 'yorokobi'))),
  ('5 何も起きない', lambda: (lambda im: (glow_text(im, '……ひかり、あれ？', C('konwaku')), im)[1])(scene(14.0, DARK, 'konwaku'))),
  ('6 力む', lambda: (lambda im: (glow_text(im, 'んんん……！', C('ikari'), size=0.10, shake=1.0, t=18.0), im)[1])(scene(18.0, DARK, 'ikari'))),
  ('7 機構が飛び出す', lambda: (lambda im: (glow_text(im, 'あっ、ちょ、まって', C('yorokobi'), y=0.30), im)[1])(scene(21.5, DARK, 'yorokobi', 'mech_4_kaiho', 1.0, 0.9))),
  ('8 引っこめる', lambda: (lambda im: (glow_text(im, 'ふう……', C('heijou'), y=0.33), glow_text(im, 'じぇねっちゃうとこだった', C('heijou'), y=0.41), im)[2])(scene(24.5, DARK, 'heijou', 'mech_1_shuno', 0.15, 0.8))),
  ('9 じわっと白く', lambda: (lambda im: (glow_text(im, '……ちょっと、じぇねってた', C('konwaku'), size=0.065), im)[1])(scene(27.5, DARK, 'konwaku', white=0.55))),
  ('10 まぶしい', lambda: (lambda im: (glow_text(im, 'まぶしいのである。', C('fuman'), y=0.37), glow_text(im, '明るさを下げるのだ', C('fuman'), y=0.45), im)[2])(scene(31.0, DARK, 'fuman', white=0.9))),
  ('11 お知らせ', lambda: (lambda im: (notice(im, ['この操作には', '神さまの許可が必要です']), im)[1])(scene(35.0, DARK, 'fuman', white=0.9))),
  ('12 わたしだよ', lambda: (lambda im: (glow_text(im, 'わたしだよ', C('teishi'), size=0.09), im)[1])(scene(38.5, DARK, 'teishi', glow=3.0, white=0.9))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    shots = []
    for name, fn in BEATS:
        im = fn().convert('RGB'); im.save(os.path.join(OUT, f'beat_{len(shots)+1:02d}.png')); shots.append((name, im))
    cols = 4; tw, th = W // 2, H // 2; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep01_sheet.png')); print('ok')
