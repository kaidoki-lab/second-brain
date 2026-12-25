"""28話目「おぼえた」の絵（朝の岩かげ、クッション）。27話目の ep27_render.py（セッツの人形、胸の結晶、ログ）をそのまま使う。
使い方: python ep28_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  羊が横切る →「……おぼえた」→ アダモが岩にのぼろうとして、つるっ、どてっ「……いまの、なし」→「……おぼえた」
  →「わすれて！ わすれて！」→「……わすれる、って、なに？」→ アダモがっくり、イブルくすっ →「……おぼえた」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep27_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
SHEEP = (lambda im: im.crop(im.getbbox()))(Image.open(os.path.join(PARTS, 'sheep_fullbody.png')).convert('RGBA'))
SHEEP_H = 0.135
KID_H['Z'] = 0.23                                                       # セッツは回ごとに少しずつ大きくする（まろさん「徐々に大きくしていきたい」）：27話 0.208 → 28話 0.23
def put_sheep(im, x=0.85, feet=0.965, flip=True, rot=0.0, k=1.0, sy=1.0):
    h = FH * SHEEP_H * k; w = SHEEP.width * h / SHEEP.height
    img = SHEEP.resize((max(2, int(w)), max(2, int(h * sy))), Image.LANCZOS)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)               # もとの絵は左向き。flip で右向き
    ya = 0
    if rot:
        h0 = img.height; img = img.rotate(rot, resample=Image.BICUBIC, expand=True); ya = (img.height - h0) / 2
    L = Image.new('RGBA', im.size); L.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * feet - img.height + ya)))
    g = grade(L).convert('RGBA'); g.putalpha(L.getchannel('A')); im.alpha_composite(g)

def compose28(sheep=None, **kw):
    im = compose27(**kw)
    if sheep: put_sheep(im, **sheep)
    return im

# ---- 28話目の静止画 ----
G28 = dict(t=1.0, glow=0.0, mood='heijou')
Z28 = dict(x=0.62, feet=0.975)                                                # イヴルの前、アダモのそば
JUMP_A = dict(dy=-0.12, legR=(40, 0, 0), legL=(-30, 0, 0), rot=-8)           # 岩のでっぱりへ、ぴょん
FALL_A = dict(sy=0.78, legR=(70, 0, 0), legL=(-70, 0, 0))                     # どてっ（しりもち）
WAVE_A = dict(arm_out=(-150, -20, 0), dx=0.04)                               # 手をぶんぶん（動画で上下にふる）
BEATS28 = [
  ('1 あさ', dict(kids=dict(Z=Z28), sheep=dict(x=0.30, feet=0.99, flip=True), zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G28)),
  ('2 おぼえた', dict(kids=dict(Z=dict(Z28, pose=dict(head=8))), sheep=dict(x=0.40, feet=0.99, flip=True), crystal=1.0, kt='……おぼえた', zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G28)),
  ('3a ぴょん', dict(kids=dict(Z=Z28), zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('oowarai', **JUMP_A), **G28)),
  ('3b いまの、なし', dict(kids=dict(Z=dict(Z28, pose=dict(head=8))), zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('konwaku', **FALL_A), atext='……いまの、なし', **G28)),
  ('4 おぼえた', dict(kids=dict(Z=dict(Z28, pose=dict(head=-8))), crystal=1.0, kt='……おぼえた', zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('odoroki', **FALL_A), **G28)),
  ('5 わすれて！', dict(kids=dict(Z=Z28), zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('odoroki', **WAVE_A), atext='わすれて！ わすれて！', **G28)),
  ('6 わすれる？', dict(kids=dict(Z=dict(Z28, rot=-12, pose=dict(head=-16))), kt='……わすれる、って、なに？', zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('odoroki', dx=0.04), **G28)),
  ('7 くすっ', dict(kids=dict(Z=Z28), zoom=ZR14, eve_kw=E('kusuguttai', tilt=-10, **SIT_E), adamo_kw=A('konwaku', dx=0.02, sy=0.9, rot=-6), **G28)),
  ('8 おぼえた', dict(kids=dict(Z=dict(Z28, pose=dict(face='warai', head=-12))), crystal=0.7, kt='……おぼえた', zoom=ZR14, eve_kw=E('warai', tilt=-10, **SIT_E), adamo_kw=A('konwaku', dx=0.02, sy=0.9, rot=-6), **G28)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    for k, (name, g) in enumerate(BEATS28):
        if sel is not None and k not in sel: continue
        im = compose28(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep28_sheet.png')); print('ok')
