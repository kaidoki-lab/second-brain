"""38話目「ははになる」の絵（屋根の下のまちの中）。34話目の ep34_render.py を使う。
母の新しい姿は M-03（parts/mother_nest.png）、生まれた子は M-04（parts/mother_kid_1〜4.png）
使い方: python ep38_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  夜、ならんだカインコと母（ランプのあかり）→ ランプがきえる → 朝、母の足もとに子「……うまれた」→ ログは _ だけ
  → 時間がとぶ、カインコが夢中で母を大きくする（狂喜）→ 大きな母にもたれる「……もう、ひとりじゃない」→ 赤い目 → ドン
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep34_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
MOTHER_H = 0.36                                                         # 38話：はじめは34話より少し大きく
NEST_IMG = Image.open(os.path.join(PARTS, 'mother_nest.png')).convert('RGBA')
KIDS38 = [Image.open(os.path.join(PARTS, f'mother_kid_{i}.png')).convert('RGBA') for i in range(1, 5)]
NEST = [None]                                                           # (u, 高さ, x, feet)：u 0＝人形のまま → 1＝新しい姿
_MO34 = put_mother
def put_mother(im, x=0.60, feet=0.95, grow=1.0, rot=0.0, a=1.0):
    n = NEST[0]
    if not n or n[0] < 1: _MO34(im, x, feet, grow, rot, a * (1 - (n[0] if n else 0)))
    if n and n[0] > 0:
        u, h, nx, nf = n; img = fit(NEST_IMG, h); p = np.array(img); p[..., 3] = (p[..., 3] * min(1.0, u) * a).astype(np.uint8)
        im.alpha_composite(Image.fromarray(p), (int(FW * nx - img.width / 2), int(FH * nf - img.height)))

def put_kids38(im, kids):
    """生まれた子：(番号0〜3, x, feet, 高さ, 回転, 左右反転)"""
    for i, x, f, h, r, fl in kids:
        img = fit(KIDS38[i], h)
        if fl: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        if r: img = img.rotate(r, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * f - img.height)))

def put_lamp(im, x, y, a):
    """ランプのあたたかいあかり（光だけ。スクリーン合成）"""
    if a <= 0: return im
    yy, xx = np.mgrid[0:im.height, 0:im.width]; r = FW * 0.35
    g = np.exp(-(((xx - FW * x) ** 2 + (yy - FH * y) ** 2) / (r * r))) * a
    c = np.array(im.convert('RGB')).astype(np.float32); col = np.array([255, 170, 90], np.float32)
    c = 255 - (255 - c) * (1 - 0.55 * g[..., None] * col / 255)
    lay = Image.new('RGBA', im.size); d = ImageDraw.Draw(lay); s = FW * 0.012   # 火
    d.ellipse((FW * x - s, FH * y - s * 1.6, FW * x + s, FH * y + s), fill=(255, 220, 140, int(255 * a)))
    out = Image.fromarray(c.astype(np.uint8)).convert('RGBA'); out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2))); return out

def put_eye(im, x, y, op):
    """暗がりに赤い目がひとつ、すっとひらく（op 0〜1）"""
    if op <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); cx, cy = FW * x, FH * y; r = FW * 0.016
    d.ellipse((cx - r * 2.4, cy - r * 2.4 * op, cx + r * 2.4, cy + r * 2.4 * op), fill=(255, 50, 30, int(80 * op)))
    d.ellipse((cx - r, cy - r * 0.8 * op, cx + r, cy + r * 0.8 * op), fill=(255, 110, 60, 255))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.2)))

def compose38(kids38=(), nest=None, lamp=None, black=0.0, eye=None, **g):
    NEST[0] = nest
    im = compose34(**g)
    put_kids38(im, kids38)
    if lamp: im = put_lamp(im, *lamp)
    if eye: put_eye(im, *eye)
    if black > 0: im = Image.blend(im.convert('RGB'), Image.new('RGB', im.size, 'black'), black).convert('RGBA')
    return im

# ---- 38話目の静止画 ----
K38 = dict(K=dict(K33, x=0.36))
SIDE = dict(x=0.62, feet=0.95, grow=1.0, rot=-4)                        # 母はカインコによりそう
TOUCH = dict(face='futsu', head=6, armR=28, elbowR=30)                  # 母のほうへ手をのばす
MAD = dict(face='naki_warai', armL=150, elbowL=40, armR=120, elbowR=60) # 夢中で手を動かす
LEAN = dict(K=dict(K33, x=0.46, rot=-10))                               # 大きな母にもたれる
BABY = [(0, 0.50, 0.97, 0.095, 0, False)]
MANY5 = [(0, 0.50, 0.99, 0.09, 0, False), (1, 0.82, 0.985, 0.09, 0, True), (2, 0.12, 0.995, 0.09, 0, False), (3, 0.92, 0.995, 0.085, 0, True)]
MANY6 = [(0, 0.24, 0.98, 0.09, 0, False), (1, 0.70, 0.985, 0.09, 0, True), (2, 0.10, 0.995, 0.095, 0, False), (3, 0.88, 0.995, 0.095, 0, True),
         (1, 0.16, 0.94, 0.07, 0, False), (0, 0.80, 0.94, 0.07, 0, True), (3, 0.56, 0.995, 0.09, 0, False), (2, 0.36, 0.995, 0.085, 0, True)]
LAMP = (0.48, 0.80, 1.0)
BEATS38 = [
  ('1 よりそう', dict(kids=K38, pose=TOUCH, sheep=SIT33, dolls=D_NIGHT, night=1.0, mother=SIDE, mface=dict(face='hana', head=-6), lamp=LAMP)),
  ('2 ランプがきえる', dict(kids=K38, pose=TOUCH, sheep=SIT33, dolls=D_NIGHT, night=1.0, mother=SIDE, mface=dict(face='hana', head=-6), black=0.9)),
  ('3 うまれた', dict(kids=K38, pose=dict(face='odoroki', head=10), sheep=SIT33, dolls=D_WORK, mother=SIDE, mface=dict(face='hana', head=8), kids38=BABY, ktext='……うまれた')),
  ('4 ログ', dict(kids=K38, pose=dict(face='naki_warai', head=10), sheep=SIT33, dolls=D_WORK, mother=SIDE, mface=dict(face='hana', head=8), kids38=BABY, log=1.0)),
  ('5 大きくする', dict(kids=dict(K=dict(K33, x=0.26)), pose=MAD, sheep=SIT33, dolls=D_WORK, mother=dict(SIDE, x=0.64), nest=(1.0, 0.55, 0.66, 0.97), kids38=MANY5,
                   bits=[('gear', 0.42, 0.62, 0.05, 20), ('leaf', 0.48, 0.55, 0.05, -30), ('turnip', 0.40, 0.50, 0.05, 10)])),
  ('6 ひとりじゃない', dict(kids=LEAN, pose=dict(face='naki_warai', head=-8), sheep=SIT33, dolls=D_WORK, mother=SIDE, nest=(1.0, 0.86, 0.60, 0.99), kids38=MANY6, ktext='……もう、ひとりじゃない')),
  ('7 赤い目', dict(kids=LEAN, pose=dict(face='futsu', head=-8), sheep=SIT33, dolls=D_NIGHT, night=1.0, mother=SIDE, nest=(1.0, 0.86, 0.60, 0.99), kids38=MANY6, eye=(0.10, 0.36, 1.0))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS38):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; SNAKE30[0] = g.pop('snake', None)
        DOLLS31[:] = g.pop('dolls', []); ROOF31[0] = 1.0; POSE32[0] = g.pop('pose', {})
        im = compose38(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep38_sheet.png')); print('ok')
