"""34話目「めざめる」の絵（屋根の下のまちの中）。33話目の ep33_render.py を使う。人形の顔は tools/mother_doll.py（M-02）
使い方: python ep34_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  夜、人形を抱いてねむるカインコ → ヘビが光る息「……ほら、おきなよ」→ 胸の歯車がまわり光る
  → 朝、人形が目をあける（花もひらく）→ わらう、カインコおどろく → なき笑い「……おはよう」→ うなずく、ログは _ だけ
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep33_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
from mother_doll import mother
MOTHER_H = 0.34                                                         # 34話：少し大きく（33話 0.32）
MFACE = [dict()]                                                        # mother() の引数（face, head, glow）
_MO_ORIG = put_mother
def put_mother(im, x=0.60, feet=0.95, grow=1.0, rot=0.0, a=1.0):
    globals()['MOTHER'] = mother(PARTS, **MFACE[0]); return _MO_ORIG(im, x, feet, grow, rot, a)
def put_breath(im, x0, y0, x1, y1, u, t=0.0):
    """ヘビの光る息：口から人形の顔へ、光のつぶがながれる"""
    if u <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); rng = np.random.default_rng(3)
    for i in range(18):
        p = (i / 18 + t * 0.6) % 1.0
        if p > u: continue
        x = x0 + (x1 - x0) * p + 0.012 * math.sin(p * 9 + i); y = y0 + (y1 - y0) * p + 0.008 * math.sin(p * 7 + i * 2)
        r = FW * (0.004 + 0.005 * rng.random()); al = int(255 * min(1.0, 1.4 - abs(p - 0.5)))
        d.ellipse((FW * x - r, FH * y - r, FW * x + r, FH * y + r), fill=(255, 236, 170, al))
    G = L.filter(ImageFilter.GaussianBlur(FW * 0.008)); im.alpha_composite(G); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.002)))
_C33 = compose33
def zoom(im, cx, cy, z):
    """(cx, cy) を中心に z 倍に寄る"""
    if z <= 1.0: return im
    w, h = FW / z, FH / z; x0 = min(max(FW * cx - w / 2, 0), FW - w); y0 = min(max(FH * cy - h / 2, 0), FH - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((FW, FH), Image.LANCZOS)
def compose34(breath=None, log=0.0, mface=None, zm=None, **g):
    MFACE[0] = mface or {}
    stext, ktext = g.pop('stext', None), g.pop('ktext', None)
    if not zm:                                                           # 寄らない画は、ふつうのフキダシ（カインコの頭の上、ヘビの口のそば）
        g['stext'], g['ktext'] = stext, ktext; stext = ktext = None
    im = _C33(**g)
    if breath: put_breath(im, *breath)
    if zm: im = zoom(im, *zm)
    if stext or ktext:                                                   # フキダシは寄ったあとに描く
        if stext: balloon(im, stext, (FW * 0.62, FH * 0.30), FH * 0.20, size=min(0.06, 0.80 / len(stext)))
        if ktext: balloon(im, ktext, (FW * 0.30, FH * 0.40), FH * 0.26, size=min(0.06, 0.80 / len(ktext)))
    if log > 0: im = log_empty(im.convert('RGBA'), log, True).convert('RGBA')
    return im

# ---- 34話目の静止画 ----
HUGK = dict(K=dict(K33, x=0.48, rot=-4))
HUGM = dict(x=0.53, feet=0.99, grow=1.0, rot=8)
HANG_DOWN = dict(HANG33, pts=[(x, y + 0.13) for x, y in HANG33['pts']], expr='futsu', tongue=0.0)
BREATH = (0.64, 0.645, 0.565, 0.70, 1.0, 0.3)
WAKE = dict(HUG, face='futsu', head=2)
LOOSE = dict(HUG, armL=8, elbowL=70, armR=4, elbowR=60)                 # 腕を少しゆるめて、胸の歯車が見える
ZM = (0.52, 0.70, 1.9)                                                  # 抱いた人形に寄る
K34 = dict(K=dict(K33, x=0.30))
STAND = dict(x=0.62, feet=0.95, grow=1.0)                               # 朝：カインコがおどろいて手をはなし、人形はとなりに立つ
BEATS34 = [
  ('1 ねむる', dict(kids=HUGK, pose=HUG, sheep=SIT33, dolls=D_NIGHT, night=1.0, hug=HUGM, snake=dict(HANG33, expr='futsu', tongue=0.0))),
  ('2 おきなよ', dict(kids=HUGK, pose=HUG, sheep=SIT33, dolls=D_NIGHT, night=1.0, hug=HUGM, snake=HANG_DOWN, stext='……ほら、おきなよ', breath=BREATH, zm=(0.56, 0.68, 1.6))),
  ('3 歯車', dict(kids=HUGK, pose=LOOSE, sheep=SIT33, dolls=D_NIGHT, night=1.0, hug=dict(HUGM, front=True), mface=dict(glow=1.0), zm=ZM)),
  ('4 目をあける', dict(kids=HUGK, pose=dict(LOOSE, face='futsu'), sheep=SIT33, dolls=D_WORK, hug=dict(HUGM, front=True), mface=dict(face='hana', glow=0.4), zm=ZM)),
  ('5 わらう', dict(kids=K34, pose=dict(face='odoroki', armL=20, armR=30, elbowR=40), sheep=SIT33, dolls=D_WORK, mother=STAND, mface=dict(face='warai', head=8, glow=0.4))),
  ('6 おはよう', dict(kids=K34, pose=dict(face='naki_warai'), sheep=SIT33, dolls=D_PASS, mother=STAND, mface=dict(face='warai', head=8, glow=0.4), ktext='……おはよう')),
  ('7 うなずく', dict(kids=K34, pose=dict(face='naki_warai'), sheep=SIT33, dolls=D_PASS, mother=STAND, mface=dict(face='hana', head=14, glow=0.4), log=1.0)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS34):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; SNAKE30[0] = g.pop('snake', None)
        DOLLS31[:] = g.pop('dolls', []); ROOF31[0] = 1.0; POSE32[0] = g.pop('pose', {})
        im = compose34(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep34_sheet.png')); print('ok')
