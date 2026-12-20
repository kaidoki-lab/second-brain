"""18話目「おくりもの」の絵（昼の岩かげの前）。17話目の ep17_render.py（羊、畑）と16話目の家族の画（ZR14）を使う。
使い方: python ep18_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  アダモ「くしゅん」→ カインコがカブをあげる → イヴルびくっ（顔をかくす）→ アベルンが羊ごと「これ」→ アダモがもこもこ → ありがとう
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep17_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

Z18 = (2.8, 0.50, 0.80)                 # 家族に寄る（16話目の ZR14 より近い）。兄弟・人形・羊・カブは画面の割合で、寄ったぶん大きく
KID_H.update(K=0.267, B=0.283); DOLL16_H = 0.16; SHEEP_H = 0.135
TURNIP = (lambda im: im.crop(im.getbbox()))(Image.open(os.path.join(PARTS, 'prop_turnip.png')).convert('RGBA'))
TURNIP_H = 0.09
TURNIP18 = [None]                       # (x, y, 回転)：カブの中心（画面の割合）
SHEEP18 = {}                            # put_sheep の引数。'held'=True ならアダモにだかれている（アダモより手前）
EVE_COVER = (-150, -120, -30)           # 自分の腕で顔（目）をかくす
EVE_PEEK = (-160, -140, -10)            # かくしたまま、片目でそーっと見る
def put_turnip(im):
    if not TURNIP18[0]: return
    x, y, r = TURNIP18[0]; h = FH * TURNIP_H; w = TURNIP.width * h / TURNIP.height
    t = TURNIP.resize((max(2, int(w)), max(2, int(h))), Image.LANCZOS)
    if r: t = t.rotate(r, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(t, (int(FW * x - t.width / 2), int(FH * y - t.height / 2)))
def compose18(**kw):
    im = compose14(**kw).convert('RGBA')
    put_doll16(im); put_neck17(im)
    sh = {k: v for k, v in SHEEP18.items() if k != 'held'}
    if SHEEP18 and not SHEEP18.get('held'): put_sheep(im, **sh)
    for who in ('B', 'K'):
        if who in KIDS: put_kid(im, who, **KIDS[who])
    if SHEEP18.get('held'): put_sheep(im, **sh)
    put_turnip(im)
    return im

# ---- 18話目の静止画 ----
G18 = dict(t=1.0, glow=0.0, mood='heijou')
DOLL18 = dict(x=0.88, feet=0.93)                                        # 人形はうしろに立っているだけ
K18 = dict(x=0.50, feet=0.965); B18 = dict(x=0.72, feet=0.965); OFF = dict(x=1.4, feet=0.965)
EH = (0.672, 0.612)                                                     # イヴルがカブをだっこするところ（うでの上）
EVE_HUG = (-20, 120, 0)                 # カブをだっこするうで
HELD = dict(held=True, x=0.31, feet=0.80, flip=True, rot=-4, k=1.25)    # アダモのむねに羊
BEATS18 = [
  ('1 くしゅん', dict(), dict(K=OFF, B=OFF), None, {}, dict(zoom=Z18, eve_kw=E('futsu', **SIT_E), adamo_kw=A('konwaku', rot=-8), atext='……くしゅん', **G18)),
  ('2 はい！', dict(kt=('K', 'はい！ぼくのはたけの！')), dict(K=dict(K18, rot=-6), B=OFF), (0.60, 0.74, 8), {}, dict(zoom=Z18, eve_kw=E('futsu', **SIT_E), adamo_kw=A('futsu'), **G18)),
  ('3 たべていいやつ？', dict(), dict(K=dict(K18, rot=-6), B=OFF), (0.60, 0.74, 8), {}, dict(zoom=Z18, eve_kw=E('odoroki', armR=EVE_PEEK, armL=EVE_PEEK, front=True, **SIT_E), adamo_kw=A('odoroki'), etext='……こ、これは……たべていいやつ？', **G18)),
  ('4 うん！', dict(kt=('K', 'うん！')), dict(K=dict(K18, sy=1.05, rot=4), B=OFF), (EH[0], EH[1], 0), {}, dict(zoom=Z18, eve_kw=E('warai', armR=EVE_HUG, armL=EVE_HUG, front=True, **SIT_E), adamo_kw=A('futsu'), **G18)),
  ('5 これ', dict(kt=('B', '……これ')), dict(K=dict(K18, x=0.40), B=dict(B18, rot=-6)), (EH[0], EH[1], 0), dict(x=0.86, feet=0.975, flip=False), dict(zoom=Z18, eve_kw=E('warai', armR=EVE_HUG, armL=EVE_HUG, front=True, **SIT_E), adamo_kw=A('odoroki'), **G18)),
  ('6 あったかい', dict(), dict(K=dict(K18, x=0.40), B=B18), (EH[0], EH[1], 0), HELD, dict(zoom=Z18, eve_kw=E('futsu', armR=EVE_HUG, armL=EVE_HUG, front=True, **SIT_E), adamo_kw=A('naki'), atext='……あったかい', **G18)),
  ('7 ありがとう', dict(), dict(K=dict(K18, x=0.42, rot=6), B=dict(B18, x=0.64, rot=-6)), (EH[0], EH[1], 0), HELD, dict(zoom=Z18, eve_kw=E('warai', tilt=-6, armR=EVE_HUG, armL=EVE_HUG, front=True, **SIT_E), adamo_kw=A('naki'), etext='……ふたりとも、ありがとう', **G18)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(DOLL18); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
    for k, (name, g, kids, tn, sheep, kw) in enumerate(BEATS18):
        if sel is not None and k not in sel: continue
        KIDS.clear(); KIDS.update({w: v for w, v in kids.items() if v['x'] < 1.2}); BURST[0] = None
        TURNIP18[0] = tn; SHEEP18.clear(); SHEEP18.update(sheep)
        im = compose18(**kw)
        if 'kt' in g: kid_balloon(im, *g['kt'])
        im = im.convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep18_sheet.png')); print('ok')
