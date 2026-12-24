"""27話目「セッツ」の絵（朝の岩かげ）。15話目の ep15_render.py（岩かげ、朝の色、つぼみ、兄弟の生まれ方）をそのまま使う。
使い方: python ep27_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  夜の岩かげ（14話目と同じ、見せない：岩の外から、ゆれ・湯気・花びら。ログは Adamo + Evru : ■■■■ と黒くつぶれる）→ 朝
  → イヴルのつぼみがはじけて、セッツ（3人目）がひとりだけ生まれる（15話目と同じ動き）→ ログ Settsu : Create →「……ひとり？」
  → 胸の結晶が光る「……おぼえた」→ ゴッドン「アベルンの、かわりであるな」→ イヴル「……かわりじゃない」→「……セッツ」
  セッツはまろさんの部品シート（assets/settsu_parts_v1.png）の全身（parts/settsu_fullbody.png）
"""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep15_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
import glob as _g
MONO = (_g.glob('/usr/share/fonts/**/DejaVuSansMono.ttf', recursive=True) + [FONT])[0]
def lin(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))

sys.path.insert(0, HERE); from settsu_doll import doll, CRYSTAL_XY as CRYSTAL   # セッツは部品を組んだ人形（まろさんの部品シート）
KID_IMG['Z'] = doll(PARTS)
KID_H['Z'] = 0.208                                                     # 兄たちより少し小さい（人形の絵は上に少し余白がある）

LOGCOL = {'SYSTEM': (255, 214, 90)}
def log27(im, t, lines, rows=3, type_on=True):
    """23話目と同じワールドチャットのログ（左下）"""
    shown = [l for l in lines if t >= l[0]]
    if not shown: return im
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.66); h = lh * rows + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, 120))
    for i, (t0, who, msg) in enumerate(reversed(shown[-rows:])):
        y = y1 - int(lh * 0.35) - lh * i
        n = int(len(msg) * lin(t, t0, t0 + 0.35)) + 1 if (i == 0 and type_on) else len(msg)
        tag = f'[{who}] '; d.text((x0 + lh * 0.3, y), tag, font=f, fill=LOGCOL.get(who, (255, 214, 90)) + (255,), anchor='ls')
        xm = x0 + lh * 0.3 + d.textlength(tag, font=f); vis = msg[:n]
        if '■' in vis:                                                  # 黒くつぶれたログ（見せられない）
            i0 = vis.index('■'); d.text((xm, y), vis[:i0], font=f, fill=(240, 240, 240, 255), anchor='ls')
            bx = xm + d.textlength(vis[:i0], font=f); bw = d.textlength(vis[i0:], font=f)
            d.rectangle((bx, y - lh * 0.62, bx + bw, y + lh * 0.12), fill=(6, 6, 8, 255), outline=(150, 150, 150, 255), width=max(1, int(FW * 0.002)))
        else:
            d.text((xm, y), vis, font=f, fill=(240, 240, 240, 255), anchor='ls')
    return Image.alpha_composite(im.convert('RGBA'), L)

def put_crystal(im, g):
    """胸の結晶が光る（水色）。g は 0〜1"""
    if g <= 0 or 'Z' not in KIDS: return
    k = KIDS['Z']; src = KID_IMG['Z']; h = FH * KID_H['Z'] * k.get('k', 1.0) * k.get('sy', 1.0); w = src.width * FH * KID_H['Z'] * k.get('k', 1.0) / src.height
    x = FW * k['x'] + (CRYSTAL[0] - 0.5) * w; y = FH * k['feet'] - h * (1 - CRYSTAL[1])
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for s, a in ((0.05, 70), (0.028, 130), (0.012, 240)):
        R = FW * s; d.ellipse((x - R, y - R * 1.2, x + R, y + R * 1.2), fill=(150, 255, 245, int(a * g)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.012)))
    rays = Image.new('RGBA', im.size); dr = ImageDraw.Draw(rays)
    for i in range(8):
        a = i * math.pi / 4 + 0.3; R = FW * (0.025 + 0.035 * g)
        dr.line((x, y, x + R * math.cos(a), y + R * math.sin(a)), fill=(200, 255, 250, int(160 * g)), width=max(2, int(FW * 0.004)))
    im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(1.5)))

def night27(log=(), t=1.0, type_on=False, shake=0.0, st=1.0, pe=1.0):
    """夜の岩かげを外から（14話目の 6 と同じ）。ふたりは奥（画面の外）"""
    global ROCK_CX, ROCK_H
    KIDS.clear(); BURST[0] = None
    set14(D=DOLLHEAD, IN=1.0, ST=st, PE=pe, NI=1.0, MO=0.0); ROCK_CX, ROCK_H = OUT_CX + shake, OUT_H
    im = compose14(zoom=ZOUT14, eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0), wide=OUT_WIDE, t=t, glow=0.0, mood='heijou').convert('RGBA')
    ROCK_CX, ROCK_H = 0.555, 1.05; set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    return log27(im, t, list(log), type_on=type_on)

def compose27(kids, burst=None, log=(), crystal=0.0, kt=None, t=1.0, type_on=False, night=False, hand_front=False, **kw):
    if night: return night27(log, t, type_on)
    KIDS.clear(); KIDS.update(kids)
    BURST[0] = (BUD_HEAD[0], BUD_HEAD[1], burst) if burst is not None else None
    im = compose14(t=t, **kw).convert('RGBA'); base = im.copy() if hand_front else None
    if 'Z' in KIDS:
        z = dict(KIDS['Z']); KID_IMG['Z'] = doll(PARTS, **z.pop('pose', {})); put_kid(im, 'Z', **z)
    if hand_front:                                                     # イヴルの手をセッツの頭の上に（イヴルなしの絵との差でイヴルだけぬく）
        keep = list(LAST); noeve = compose14(t=t, **dict(kw, eve_kw=dict(kw['eve_kw'], dx=3.0))).convert('RGBA'); LAST[:] = keep
        dif = np.abs(np.asarray(base, int)[..., :3] - np.asarray(noeve, int)[..., :3]).sum(-1) > 30
        zx, zf = KIDS['Z']['x'], KIDS['Z']['feet']; box = np.zeros_like(dif)
        box[:int(FH * (zf - KID_H['Z'] * 0.76)), int(FW * (zx - 0.10)):int(FW * (zx + 0.10))] = True
        m = Image.fromarray(((dif & box) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
        im.paste(base, (0, 0), m)
    put_burst(im)
    put_crystal(im, crystal)
    if kt: kid_balloon(im, 'Z', kt)
    return log27(im, t, list(log), type_on=type_on)

# ---- 27話目の静止画 ----
G27 = dict(t=1.0, glow=0.0, mood='heijou')
Z_GROUND = dict(x=0.77, feet=0.965)                                     # 右（ログにかからない）
LOG27 = [(0.0, 'SYSTEM', 'Settsu : Create')]
NADE27 = dict(armL=(-35, 25, 0), front=True)                          # イヴルの左腕（画面の右）でセッツの頭をなでる
BEATS27 = [
  ('0 よる', dict(kids={}, night=True, log=[(0.0, 'SYSTEM', 'Adamo + Evru : ■■■■■■')])),
  ('1 また、むずむず', dict(kids={}, zoom=ZR14, eve_kw=E('konwaku', blush=0.4, buds=(1.6, 1.4), tilt=-8, **SIT_E), adamo_kw=A('konwaku', **TIRED_A), etext='……また、むずむずする', **G27)),
  ('2 ぽんっ', dict(kids=dict(Z=dict(x=0.66, feet=0.48, rot=20, k=0.8, pose=dict(face='odoroki', armL=70, armR=70))), burst=0.35, zoom=ZR14, eve_kw=E('odoroki', buds=(0.0, 0.0), tilt=6, **SIT_E), adamo_kw=A('odoroki'), **G27)),
  ('3 ころん', dict(kids=dict(Z=dict(Z_GROUND, rot=14, sy=0.92, pose=dict(face='odoroki', armL=30, armR=30))), log=LOG27, zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), **G27)),
  ('4 ひとり？', dict(kids=dict(Z=dict(Z_GROUND, pose=dict(head=-6))), log=LOG27, zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('konwaku', rot=8), atext='……ひとり？', **G27)),
  ('5 おぼえた', dict(kids=dict(Z=dict(Z_GROUND, rot=-4, pose=dict(head=-10, armL=12, armR=12))), log=LOG27, crystal=1.0, kt='……おぼえた', zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), **G27)),
  ('6 かわりであるな', dict(kids=dict(Z=dict(Z_GROUND, pose=dict(face='odoroki', head=8))), zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), t=1.0, glow=1.0, mood='tokui',
                         gtext=[('アベルンの、', 0.09), ('かわりであるな', 0.15)])),
  ('7 かわりじゃない', dict(kids=dict(Z=dict(Z_GROUND, pose=dict(face='futsu', head=-14))), zoom=ZR14, eve_kw=E('ikari', tilt=-6, **SIT_E), adamo_kw=A('odoroki'), etext='……かわりじゃない', t=1.0, glow=0.5, mood='konwaku')),
  ('8 セッツ', dict(kids=dict(Z=dict(Z_GROUND, x=0.725, feet=0.94, rot=-8, pose=dict(face='warai', head=-10))), zoom=ZR14, hand_front=True, eve_kw=E('kanashii', tilt=14, **NADE27, **SIT_E), adamo_kw=A('futsu'), etext='……セッツ', **G27)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    for k, (name, g) in enumerate(BEATS27):
        if sel is not None and k not in sel: continue
        im = compose27(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep27_sheet.png')); print('ok')
