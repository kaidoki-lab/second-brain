"""29話目「けっしょう」の絵（朝の岩かげ）。28話目の ep28_render.py（セッツの人形、羊、ログ）をそのまま使う。
使い方: python ep29_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  胸の結晶がちかちか「……いっぱい」→「……ひかりすぎ？」→ ひびが金色に光って、結晶がころん → 結晶の中に思い出
  → イブルがひろって「……アベルン」→ ログが Aberun : Delete から Aberun : ------ にこっそり書きかわる →「……ちゃんと、おぼえてる」→ だく
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep28_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
KID_H['Z'] = 0.24                                                      # 回ごとに少しずつ大きく（27話 0.208 → 28話 0.23 → 29話 0.24）
PIECE = Image.open(os.path.join(PARTS, 'settsu_crystal_piece.png')).convert('RGBA')   # 体から出てくる結晶
MEM = {n: Image.open(os.path.join(PARTS, f'memory_{n}.png')).convert('RGBA') for n in ('sheep', 'shirimochi', 'kusu', 'aberun')}

def put_piece(im, x, y, h=0.05, rot=0.0, glow=1.0):
    """結晶（x, y は画面の割合、y は結晶の真ん中）"""
    p = PIECE.resize((max(2, int(PIECE.width * FH * h / PIECE.height)), max(2, int(FH * h))), Image.LANCZOS)
    if rot: p = p.rotate(rot, resample=Image.BICUBIC, expand=True)
    X, Y = FW * x, FH * y
    if glow > 0:
        L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
        for s, a in ((0.07, 60), (0.04, 110), (0.02, 200)):
            R = FW * s; d.ellipse((X - R, Y - R * 1.3, X + R, Y + R * 1.3), fill=(150, 255, 245, int(a * glow)))
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.012)))
    im.alpha_composite(p, (int(X - p.width / 2), int(Y - p.height / 2)))

def put_memory(im, name, x, y, r=0.10, a=1.0):
    """結晶の中の思い出（まるい絵）。x, y は真ん中、r は半径（画面のはばの割合）"""
    if a <= 0: return
    m = MEM[name].resize((int(FW * r * 2), int(FW * r * 2)), Image.LANCZOS)
    al = np.asarray(m)[..., 3].astype(float) * a; m.putalpha(Image.fromarray(al.astype(np.uint8)))
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); X, Y, R = FW * x, FH * y, FW * r
    d.ellipse((X - R * 1.12, Y - R * 1.12, X + R * 1.12, Y + R * 1.12), fill=(170, 255, 245, int(90 * a)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.01))); im.alpha_composite(m, (int(X - R), int(Y - R)))

GLITCH = '#%&@*?!/\\<>[]{}=+'
def log29(im, msg, glitch=0.0, seed=0, alpha=1.0):
    """左下のログ（1行）。glitch：ざざっとノイズ（文字がまざる、横にずれる）"""
    if alpha <= 0: return im
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.66); h = lh * 3 + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, int(120 * alpha)))
    rnd = random.Random(seed); y = y1 - int(lh * 0.35)
    tag = '[SYSTEM] '; s = ''.join(rnd.choice(GLITCH) if (c != ' ' and rnd.random() < glitch) else c for c in msg)
    dx = int(FW * 0.02 * glitch * (rnd.random() - 0.5) * 2)
    d.text((x0 + lh * 0.3 + dx, y), tag, font=f, fill=(255, 214, 90, int(255 * alpha)), anchor='ls')
    d.text((x0 + lh * 0.3 + dx + d.textlength(tag, font=f), y), s, font=f, fill=(240, 240, 240, int(255 * alpha)), anchor='ls')
    if glitch > 0:                                                    # 横じま
        for k in range(int(6 * glitch) + 1):
            yy = y1 - rnd.random() * h; d.rectangle((x0, yy, x0 + w, yy + rnd.randint(1, 4)), fill=(200, 255, 250, int(120 * glitch * alpha)))
    return Image.alpha_composite(im.convert('RGBA'), L)

def compose29(piece=None, mems=(), log=None, **kw):
    im = compose28(**kw).convert('RGBA')
    for m in mems: put_memory(im, *m)
    if piece: put_piece(im, **piece)
    if log: im = log29(im, **log)
    return im

# ---- 29話目の静止画 ----
G29 = dict(t=1.0, glow=0.0, mood='heijou')
Z29 = dict(x=0.74, feet=0.975)
HOLD_E = dict(armL=(-40, 120, 0), front=True)                          # イブルの左腕（画面の右）を前へ：結晶を持つ
P_HOLD = dict(x=0.62, y=0.685, h=0.045)                                 # イブルの手の結晶
P_GROUND = dict(x=0.58, y=0.95, h=0.04, rot=70)                        # 地面にころがった結晶
BEATS29 = [
  ('1 いっぱい', dict(kids=dict(Z=dict(Z29, pose=dict(head=-6))), crystal=1.3, kt='……いっぱい', zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G29)),
  ('2 ひかりすぎ？', dict(kids=dict(Z=Z29), crystal=1.3, zoom=ZR14, eve_kw=E('odoroki', tilt=8, **SIT_E), adamo_kw=A('konwaku', dx=0.06, rot=10), atext='……ひかりすぎ？', **G29)),
  ('3 ころん', dict(kids=dict(Z=dict(Z29, rot=4, pose=dict(face='odoroki', crack=1.0, armL=20, armR=20))), piece=dict(x=0.70, y=0.88, h=0.04, rot=30), zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki', dx=0.06), **G29)),
  ('4 おもいで', dict(kids=dict(Z=dict(Z29, pose=dict(head=10))), piece=P_GROUND, mems=[('sheep', 0.24, 0.60, 0.11), ('shirimochi', 0.50, 0.55, 0.11), ('kusu', 0.76, 0.60, 0.11)],
                    zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki', dx=0.06), **G29)),
  ('5 アベルン', dict(kids=dict(Z=Z29), piece=P_HOLD, mems=[('aberun', 0.82, 0.56, 0.13)], zoom=ZR14, eve_kw=E('kanashii', tilt=10, **HOLD_E, **SIT_E), adamo_kw=A('futsu', dx=0.06), etext='……アベルン', **G29)),
  ('6 かきかわる', dict(kids=dict(Z=Z29), piece=P_HOLD, log=dict(msg='Aberun : D#l?te', glitch=0.5, seed=3), zoom=ZR14, eve_kw=E('kanashii', tilt=10, **HOLD_E, **SIT_E), adamo_kw=A('futsu', dx=0.06), **G29)),
  ('7 おぼえてる', dict(kids=dict(Z=dict(Z29, pose=dict(head=-10))), piece=P_HOLD, log=dict(msg='Aberun : ------'), kt='……ちゃんと、おぼえてる', zoom=ZR14, eve_kw=E('kanashii', tilt=10, **HOLD_E, **SIT_E), adamo_kw=A('futsu', dx=0.06), **G29)),
  ('8 だく', dict(kids=dict(Z=dict(Z29, pose=dict(head=-10))), crystal=0.6, piece=dict(x=0.60, y=0.70, h=0.045, glow=0.7), log=dict(msg='Aberun : ------'), zoom=ZR14, eve_kw=E('uttori', tilt=12, armL=(-20, 110, 0), front=True, **SIT_E), adamo_kw=A('futsu', dx=0.06), **G29)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    for k, (name, g) in enumerate(BEATS29):
        if sel is not None and k not in sel: continue
        im = compose29(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep29_sheet.png')); print('ok')
