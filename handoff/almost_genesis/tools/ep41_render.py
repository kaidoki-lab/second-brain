"""41話目「かけら」の絵（夕方、家の入り口の前。ゴッドンが、大人のセッツの胸の結晶のかけらから、子のエノをつくる）
40話目の ep40_render.py（家の外 out=True、大人のセッツ）と、37話目の put_god37（大きなゴッドン）を使う。エノは eno_doll.py
使い方: python ep41_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep40_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("# ---- 40話目の静止画")])
_s37 = open(os.path.join(HERE, 'ep37_render.py'), encoding='utf-8').read()
exec(_s37[_s37.index("def put_god37"):_s37.index("_RS = np.random")])
from eno_doll import Eno
EN = Eno(PARTS); EN_H = 0.12                                            # 生まれたときのエノの背の高さ（画面の割合）
EN_LAST = [None]
def put_eno(im, x, feet, k=1.0, glow=0.0, **pose):
    img, (fx, fy) = EN.draw(**pose); s = FH * EN_H * k / EN.H
    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
    if glow > 0:                                                        # 生まれたて：水色に光る
        a = np.array(img).astype(np.float32); a[..., :3] = a[..., :3] * (1 - 0.5 * glow) + np.array([170, 240, 255]) * 0.5 * glow; img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im.alpha_composite(img, (int(FW * x - fx * s), int(FH * feet - fy * s)))
    EN_LAST[0] = ((FW * x, FH * feet - FH * EN_H * k * 0.55), FH * feet - FH * EN_H * k)

MECH41 = Image.open(os.path.join(PARTS, 'mech_4_kaiho.png')).convert('RGBA')
def put_mech41(im, x, y0, y1, w=0.16, mood='tokui'):
    """創造機構を、ゴッドンの殻の下（y0）から y1 までのばして下ろす（画面の割合）。上ほど光の色"""
    mw = int(FW * w); mh = max(2, int(FH * (y1 - y0))); m = MECH41.resize((mw, mh), Image.LANCZOS)
    a = np.array(m).astype(np.float32); near = np.exp(-np.arange(mh)[:, None] / (mh * 0.35))[..., None]
    a[..., :3] = a[..., :3] * (1 - 0.5 * near) + np.array(MOODS[mood]['col'], np.float32) * 0.5 * near
    im.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (int(FW * x - mw / 2), int(FH * y0)))

def sparkle41(im, x, y, r=0.10, n=40, seed=41):
    """光の粒"""
    rs = np.random.default_rng(seed); d = ImageDraw.Draw(im)
    for _ in range(n):
        a = rs.random() * 6.28; q = rs.random() ** 0.6 * r; px, py = FW * (x + q * math.cos(a)), FH * y + FW * q * math.sin(a); rr = FW * 0.004 * (1 + rs.random())
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(210, 250, 255, int(120 + 135 * rs.random())))

def compose41(god=None, gt=None, mech=None, piece41=None, spark=None, eno=None, etext41=None, **g):
    im = compose40(**g)
    if god: im = put_god37(im, **god)
    if mech: put_mech41(im, **mech)
    if piece41: put_piece(im, **piece41)
    if spark: sparkle41(im, *spark)
    if eno: put_eno(im, **eno)
    if etext41 and EN_LAST[0]:
        m, top = EN_LAST[0]; balloon(im, etext41, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=min(0.06, 0.80 / len(etext41)))
    if gt: god_text(im, gt, god['mood'] if god else 'heijou', size=0.06, t=1.0)
    return im

# ---- 41話目の静止画（企画 v2）----
O41 = dict(out=True, warm=0.6, kids={}, **G36)
ADX = 0.58; CH41 = (ADX, 0.975 - 0.44 * 0.67 * 0.60)                    # 大人のセッツの位置、胸の結晶のあたり（画面の割合）
def AD(**k): return dict(dict(x=ADX, feet=0.975, k=0.67), **k)
GOD = lambda **k: dict(dict(cx=0.5, cy=0.02, R=1.0, glow=1.0, mood='heijou'), **k)
HIDE = dict(adamo_kw=A('futsu', **OFF), eve_kw=E('futsu', **OFF))
PEEK = dict(adamo_kw=A('odoroki', dx=-0.62), eve_kw=E('futsu', **OFF))
BEATS41 = [
  ('1 ひとり', dict(adult=AD(face='futsu', head=-10), **HIDE, **O41)),
  ('2 さびしかろう', dict(adult=AD(face='odoroki', head=-12), god=GOD(), gt=[('ひとりでは、', 0.34), ('さびしかろう', 0.40)], **HIDE, **O41)),
  ('3 さびしい？', dict(adult=AD(face='futsu', head=12), atext40='……さびしい？', god=GOD(glow=0.8, mood='konwaku'), **HIDE, **O41)),
  ('4 材料は……', dict(adult=AD(face='odoroki', head=-8), god=GOD(mood='tokui'), mech=dict(x=0.5, y0=0.36, y1=0.46), gt=[('こどもをつくるのである。', 0.18), ('材料は……', 0.24)], **HIDE, **O41)),
  ('5 かけら', dict(adult=AD(face='odoroki', head=-6), god=GOD(mood='tokui'), mech=dict(x=CH41[0], y0=0.36, y1=CH41[1] - 0.01), piece41=dict(x=CH41[0], y=CH41[1], h=0.035, glow=1.0), **PEEK, **O41)),
  ('6 うまれる', dict(adult=AD(face='odoroki'), god=GOD(mood='yorokobi'), spark=(0.80, 0.93, 0.08, 60), eno=dict(x=0.80, feet=0.975, glow=0.8), **PEEK, **O41)),
  ('7 だれ？', dict(adult=AD(face='futsu', head=-8), god=GOD(glow=0.7), eno=dict(x=0.80, feet=0.975, head=-14), etext41='……だれ？', **PEEK, **O41)),
  ('8 おぼえた', dict(adult=AD(face='warai', head=8), acrystal=1.0, atext40='……おぼえた', god=GOD(glow=0.7), eno=dict(x=0.80, feet=0.975, head=-14), **PEEK, **O41)),
  ('9 かえしてって', dict(adult=AD(face='warai', head=8), god=GOD(glow=0.7), eno=dict(x=0.80, feet=0.975, face='warai'), adamo_kw=A('konwaku', dx=-0.62), eve_kw=E('futsu', dx=-0.50), atext='……かえしてって、いわないの？', **O41)),
  ('10 そだてる', dict(adult=AD(face='warai'), god=GOD(mood='yorokobi'), eno=dict(x=0.80, feet=0.975, face='warai'), gt=[('……そだてるのである', 0.34)], adamo_kw=A('futsu', dx=-0.62), eve_kw=E('uttori', dx=-0.50), **O41)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS41):
        if sel is not None and k not in sel: continue
        set14(D=DOLLHEAD, NI=0.0, MO=1.0)
        im = compose41(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 5, FH // 5; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep41_sheet.png')); print('ok')
