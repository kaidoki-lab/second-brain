"""40話目「おとなになる」の絵（岩かげの家の中、日だまり）。36話目の ep36_render.py を使う
大人のセッツは S-02（parts/settsu_adult_fullbody.png）を settsu_adult_doll.py で動かす
使い方: python ep40_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  子どものセッツが日だまりでねころぶ → 日だまりが何度もめぐり、セッツが大きくなる → 大人のセッツ、日だまりに入りきらない
  → アダモがこしをさすってすわりこむ → セッツがアダモとイヴルを日だまりへ → 夕方、ふたりがうとうと「……あしたも、くるよ」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep36_render.py'), encoding='utf-8').read()
exec(_src[:_src.index("FSHEET = '--faces' in sys.argv")])
sys.path.insert(0, HERE)
from settsu_adult_doll import SettsuAdult
SA = SettsuAdult(PARTS)
SA_H = 0.50                                                             # 大人のセッツの背の高さ（画面の高さに対する割合）
SA_LAST = [None]
def put_adult(im, x, feet, rot=0.0, k=1.0, dark=0.0, **pose):
    """大人のセッツ。x, feet：足もと（画面の割合）。rot：体ごとたおす（ねころぶ）。pose：settsu_adult_doll の draw へ"""
    img, (fx, fy) = SA.draw(**pose); s = FH * SA_H * k / SA.H
    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS); fx, fy = fx * s, fy * s
    if rot:
        c = (fx, fy - SA.H * s * 0.5); img = img.rotate(rot, resample=Image.BICUBIC, center=c); fy = fy - SA.H * s * 0.5; X, Y = FW * x - c[0], FH * feet - c[1]
    else: X, Y = FW * x - fx, FH * feet - fy
    if dark > 0:
        a = np.array(img).astype(np.float32); a[..., :3] *= 1 - dark; img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im.alpha_composite(img, (int(X), int(Y)))
    SA_LAST[0] = ((FW * x, FH * feet - FH * SA_H * k * 0.62), FH * feet - FH * SA_H * k)

def compose40(adult=None, atext40=None, **g):
    im = compose36(**g)
    if adult: put_adult(im, dark=0.25 * g.get('dusk', 0.0), **adult)
    if atext40 and SA_LAST[0]:
        m, top = SA_LAST[0]; balloon(im, atext40, (min(max(m[0], FW * 0.25), FW * 0.75), m[1]), max(top, FH * 0.22), size=min(0.06, 0.80 / len(atext40)))
    return im

# ---- 40話目の静止画 ----
BEATS40 = [
  ('1 ねころぶ', dict(sun=(0.60, 0.91, 0.66, 0.10), kids={}, lying=[ZL('warai', 0.60, 0.885, 88)], **WA, **G36)),
  ('2 めぐる', dict(sun=(0.45, 0.91, 0.50, 0.08, 1.0, 0.6), dusk=0.4, kids={}, adult=dict(x=0.62, feet=0.895, rot=88, k=0.72, face='warai', arm_L=(-15, 0), arm_R=(15, 0)), **WA, **G36)),
  ('3 はいりきらない', dict(sun=(0.62, 0.91, 0.40, 0.08), kids={}, adult=dict(x=0.66, feet=0.90, rot=88, face='warai', arm_L=(-20, 0), arm_R=(20, 0)), **WA, **G36)),
  ('4 すわりこむ', dict(sun=(0.62, 0.91, 0.40, 0.08), kids={}, adamo_kw=A('konwaku', dx=-0.10, **SIT), eve_kw=E('futsu', dx=-0.22, tilt=-8),
                      adult=dict(x=0.74, feet=0.975, face='odoroki'), **G36)),
  ('5 てをひく', dict(sun=(0.62, 0.91, 0.40, 0.08), kids={}, adamo_kw=A('oowarai', dx=0.0), eve_kw=E('warai', dx=-0.16),
                    adult=dict(x=0.70, feet=0.975, face='warai', arm_L=(-55, -10)), **G36)),
  ('6 あしたも、くるよ', dict(sun=(0.32, 0.95, 0.60, 0.09, 1.0, 1.0), dusk=1.0, kids={}, adamo_kw=A('uttori', dx=0.0, **SIT), eve_kw=E('uttori', dx=-0.08, tilt=-10),
                    adult=dict(x=0.84, feet=0.975, face='warai', sit=1.0, head=8, arm_L=(-8, 0), arm_R=(8, 0)), atext40='……あしたも、くるよ', **G36)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS40):
        if sel is not None and k not in sel: continue
        set14(D=DOLLHEAD, NI=0.0, MO=1.0)
        im = compose40(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 3; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep40_sheet.png')); print('ok')
