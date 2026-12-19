"""16話目「おもちゃ」の絵（昼の岩かげ）。15話目の ep15_render.py（兄弟、岩かげ）をそのまま使う。
使い方: python ep16_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  泥人形（13話目の、頭の取れた人形）を兄弟のおもちゃにする（まろさん「ｂとC」）。人形は画面の上に大きめに描く（13話目の小さい人形は出さない）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep15_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

# ---- 泥人形（画面の割合で描く。ZR14 のとき） ----
DOLL16_H = 0.12                       # 人形の高さ（画面の高さの割合）。兄弟の半分くらい
DOLL16 = dict(x=0.50, feet=0.965)
HEAD16 = dict(mode='off', x=0.56, y=0.955, rot=-100)   # mode：'on'（体の上）、'off'（体と別。x, y は頭のまん中）
WRAP16 = [0.0]                         # 0〜1：イヴルのつるが首に巻きつく
VINE16 = [None]                        # つるの根もと（イヴルの手、画面の割合）。None なら描かない
def doll_k(): return FH * DOLL16_H / DOLL.height
def doll_neck():
    k = doll_k(); x, y = FW * DOLL16['x'], FH * DOLL16['feet']
    hw, hh = DOLL_H.width * k, DOLL_H.height * k
    hx = x - DOLL.width * k / 2 + DOLL_HBOX[0] * k + hw / 2; hy = y - DOLL.height * k + hh / 2
    return hx, hy, hh
def put_doll16(im):
    k = doll_k(); x, y = FW * DOLL16['x'], FH * DOLL16['feet']
    L = Image.new('RGBA', im.size)
    b = DOLL_B.resize((max(2, int(DOLL_B.width * k)), max(2, int(DOLL_B.height * k))), Image.LANCZOS)
    L.alpha_composite(b, (int(x - b.width / 2), int(y - b.height)))
    hx, hy, hh = doll_neck()
    if HEAD16['mode'] == 'on': px, py, rot = hx, hy, HEAD16.get('rot', 0.0)
    else: px, py, rot = FW * HEAD16['x'], FH * HEAD16['y'], HEAD16.get('rot', 0.0)
    h = DOLL_H.resize((max(2, int(DOLL_H.width * k)), max(2, int(DOLL_H.height * k))), Image.LANCZOS)
    if rot: h = h.rotate(rot, expand=True, resample=Image.BICUBIC)
    L.alpha_composite(h, (int(px - h.width / 2), int(py - h.height / 2)))
    if WRAP16[0] > 0:                                                  # 首にぐるぐる（つる）
        d = ImageDraw.Draw(L); w = max(2, int(FW * 0.006)); n = int(1 + 3 * WRAP16[0])
        for i in range(n):
            yy = hy + hh * (0.30 + 0.07 * i)
            d.arc((hx - hh * 0.45, yy - hh * 0.10, hx + hh * 0.45, yy + hh * 0.10), 0, 360 * min(1.0, WRAP16[0] * 4 - i), fill=(96, 150, 60, 255), width=w)
    if VINE16[0] and WRAP16[0] > 0:                                    # イヴルの手から、のびるつる
        (vx, vy) = VINE16[0]; ex, ey = hx + hh * 0.4, hy + hh * 0.33
        pts = [(FW * vx + (ex - FW * vx) * u, FH * vy + (ey - FH * vy) * u - FH * 0.04 * math.sin(u * math.pi)) for u in np.linspace(0, 1, 24)]
        d = ImageDraw.Draw(L); d.line(pts, fill=(96, 150, 60, 255), width=max(2, int(FW * 0.007)), joint='curve')
        for u in (0.3, 0.6):                                           # 小さな葉
            px2, py2 = pts[int(u * 23)]; d.ellipse((px2 - FW * 0.008, py2 - FW * 0.016, px2 + FW * 0.008, py2), fill=(130, 180, 80, 255))
    if MORNING[0] > 0 or NIGHT[0] > 0:
        g = grade(L).convert('RGBA'); g.putalpha(L.getchannel('A')); L = g
    im.alpha_composite(L)

def compose16(**kw):
    """兄弟の前に人形（人形は兄弟より手前の地面の上）"""
    im = compose14(**kw).convert('RGBA')
    for who in ('B', 'K'):
        if who in KIDS: put_kid(im, who, **KIDS[who])
    put_doll16(im)
    put_burst(im)
    return im

# ---- 16話目の静止画 ----
G16 = dict(t=1.0, glow=0.0, mood='heijou')
K16 = dict(x=0.30, feet=0.965); B16 = dict(x=0.72, feet=0.965)
ON = dict(mode='on', rot=0.0)
EVE_HAND16 = (0.60, 0.80)             # イヴルの手のあたり（画面の割合、ZR14）
BEATS16 = [
  ('1 これ、なに？', dict(kt=('K', 'これ、なに？')), dict(K=dict(K16, rot=-10), B=B16), dict(), dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G16)),
  ('2 ぼくがつくった', dict(), dict(K=K16, B=B16), dict(), dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('konwaku', rot=-6), atext='……ぼくが、つくった。うごかない', **G16)),
  ('3 ぽーん', dict(kt=('B', '……いたそう')), dict(K=dict(K16, sy=1.08, rot=6), B=dict(B16, rot=8)), dict(mode='off', x=0.40, y=0.72, rot=40), dict(zoom=ZR14, eve_kw=E('odoroki', **SIT_E), adamo_kw=A('odoroki'), **G16)),
  ('4 おかえり', dict(kt=('B', '……おかえり')), dict(K=K16, B=dict(B16, x=0.62, rot=-10)), ON, dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G16)),
  ('5 ころっ', dict(), dict(K=K16, B=dict(B16, x=0.62)), dict(mode='off', x=0.565, y=0.955, rot=-100), dict(zoom=ZR14, eve_kw=E('akire', **SIT_E), adamo_kw=A('konwaku'), **G16)),
  ('6 もういっかい', dict(kt=('K', 'もういっかい！')), dict(K=dict(K16, x=0.40, sy=1.05), B=B16), dict(mode='on', rot=14), dict(zoom=ZR14, eve_kw=E('akire', **SIT_E), adamo_kw=A('konwaku'), **G16)),
  ('7 おおー', dict(kt=('K', 'おおー'), wrap=1.0), dict(K=dict(K16, feet=0.94, sy=1.06), B=dict(B16, feet=0.94, sy=1.06)), ON, dict(zoom=ZR14, eve_kw=E('warai', armR=(-60, -20, 0), **SIT_E), adamo_kw=A('odoroki'), **G16)),
  ('8 うごかないね', dict(kt=('B', '……でも、うごかないね'), wrap=1.0, novine=True), dict(K=K16, B=dict(B16, rot=-6)), ON, dict(zoom=ZR14, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G16)),
]
def set16(head, wrap=0.0, vine=True):
    HEAD16.clear(); HEAD16.update(head or dict(mode='off', x=0.565, y=0.955, rot=-100))
    WRAP16[0] = wrap; VINE16[0] = EVE_HAND16 if vine else None

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=dict(doll=None), NI=0.0, MO=0.0)
    for k, (name, g, kids, head, kw) in enumerate(BEATS16):
        if sel is not None and k not in sel: continue
        KIDS.clear(); KIDS.update(kids); BURST[0] = None
        set16(head, g.get('wrap', 0.0), not g.get('novine'))
        im = compose16(**kw)
        if 'kt' in g: kid_balloon(im, *g['kt'])
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep16_sheet.png')); print('ok')
