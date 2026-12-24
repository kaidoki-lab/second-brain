"""25話目「さがしもの」の絵（畑、アダモとイブル）。23話目の ep23_render.py（畑・首のない泥人形・ログ）を使う。
使い方: python ep25_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  畑に二人 → アダモ「アベルーン！ カインコー！」→ 泥人形の首をひろって「……ちがう」→ 畑をほる「ここかー！」
  （2026-12-23 まろさん「アダモにはしりまわってほしい」→ アダモが畑を右に左に走り回る）
  → イブルだけがログを見る（Aberun : Delete / Kainko : Protected）→「……アダモ」→ 土から顔だけ「いたー？」→「……ううん」
  → イブルがアダモをそっと抱きしめる「……イブル？」
  ふたりは岩かげの寄りの画（Z20）でえがき、ちがい（ふたりあり／なし）で切りぬいて、畑の上にかさねる。
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep23_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

OFFY25 = 0.10                            # ふたりを下へずらす（畑の地面に足をつける）
HOLE = [None]                            # (x, y, 深さ 0〜1)：アダモがほった穴（画面の割合）
FLY = []                                 # 飛ぶ土 (x, y, 大きさ)
HELDHEAD = [None]                        # (x, y, 回転)：アダモがもつ泥人形の首
def field25(t=1.0):
    setup23({})
    if HELDHEAD[0]: set16(dict(mode='off', x=HELDHEAD[0][0], y=2.0, rot=0), 0.0, False)   # 地面の首は消す（手にある）
    set14(D=dict(doll=None), NI=0.0, MO=0.0)
    return compose17(zoom=Z17, t=t, glow=0.0, mood='heijou').convert('RGBA')
def _cut(base, eve_kw, adamo_kw, atext=None, etext=None):
    full = compose14(**dict(base, eve_kw=eve_kw, adamo_kw=adamo_kw, atext=atext, etext=etext)).convert('RGB')
    none = compose14(**dict(base, eve_kw=dict(eve_kw, dx=3.0), adamo_kw=dict(adamo_kw, dx=3.0))).convert('RGB')
    m = (np.abs(np.array(full).astype(np.int16) - np.array(none).astype(np.int16)).sum(2) > 18).astype(np.uint8) * 255
    L = full.convert('RGBA'); L.putalpha(Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.0)))
    out = Image.new('RGBA', L.size); out.alpha_composite(L, (0, int(FH * OFFY25)))
    return out
def people(kw):
    """アダモの層とイブルの層（フキダシつき）を、べつべつに切りぬく"""
    base = dict(zoom=Z20, t=kw.get('t', 1.0), glow=0.0, mood='heijou')
    Al = _cut(base, dict(kw['eve_kw'], dx=3.0), kw['adamo_kw'], atext=kw.get('atext'))
    El = _cut(base, kw['eve_kw'], dict(kw['adamo_kw'], dx=3.0), etext=kw.get('etext'))
    return Al, El
def dirt_mound(im, x, y, w, front=True):
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for k, (c, s) in enumerate((((96, 62, 38), 1.0), ((122, 80, 48), 0.86), ((146, 98, 60), 0.66))):
        d.ellipse((FW * (x - w * s / 2), FH * (y - 0.03 * s), FW * (x + w * s / 2), FH * (y + 0.035 * s)), fill=c + (255,))
    rng = np.random.default_rng(7)
    for _ in range(14):
        px = x + (rng.random() - 0.5) * w * 0.9; py = y + (rng.random() - 0.6) * 0.04; r = FW * (0.006 + 0.01 * rng.random())
        d.ellipse((FW * px - r, FH * py - r, FW * px + r, FH * py + r), fill=(84, 54, 32, 255))
    im.alpha_composite(L)
DUST = []                                # 走るけむり (x, y, 大きさ)
def put_dust(im):
    if not DUST: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for x, y, s in DUST:
        r = FW * s; d.ellipse((FW * x - r, FH * y - r * 0.7, FW * x + r, FH * y + r * 0.7), fill=(225, 196, 150, 170))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.006)))
def put_fly(im):
    if not FLY: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    for x, y, s in FLY:
        r = FW * s; d.ellipse((FW * x - r, FH * y - r * 0.8, FW * x + r, FH * y + r * 0.8), fill=(110, 72, 44, 255))
    im.alpha_composite(L)
def put_head(im):
    if not HELDHEAD[0]: return
    x, y, r = HELDHEAD[0]; L = Image.new('RGBA', im.size)
    set16(dict(mode='off', x=x, y=y, rot=r), 0.0, False); DOLL16_x = DOLL16['x']; DOLL16['x'] = 5.0     # 首だけ描く（体は画面の外）
    put_doll16(L); DOLL16['x'] = DOLL16_x; im.alpha_composite(L)

def compose25(eve_kw, adamo_kw, atext=None, etext=None, log=(), t=1.0, type_on=False, eve_front=False, hug=False):
    im = field25(t)
    Al, El = people(dict(eve_kw=eve_kw, adamo_kw=adamo_kw, atext=atext, etext=etext, t=t))
    inside = HOLE[0] is not None and HOLE[0][2] >= 0                     # deep < 0 なら、アダモは穴の外（穴はうしろ）
    if HOLE[0]: hx, hy, deep = HOLE[0]; hw = 0.34 * (0.35 + 0.65 * min(1.0, abs(deep) / 0.3))
    if inside:                                                          # 穴：アダモは穴のふちから下が見えない
        a = np.array(Al); X0, X1 = int(FW * (hx - hw / 2)), int(FW * (hx + hw / 2)); a[int(FH * hy):, X0:X1, 3] = 0; Al = Image.fromarray(a)
    elif HOLE[0]: dirt_mound(im, hx, hy, hw)
    for L in ((Al, El) if eve_front else (El, Al)):
        im.alpha_composite(L)
        if L is Al and inside: dirt_mound(im, hx, hy, hw)
    if hug:                                                             # 抱きしめる：イブルの体はアダモのうしろ、うでだけアダモの前（2026-12-23 まろさん「もっと抱き締める感じに」）
        ek = {k: v for k, v in eve_kw.items() if k not in ('armR', 'armL', 'front')}
        _, Ed = people(dict(eve_kw=ek, adamo_kw=adamo_kw, t=t))
        m = (np.abs(np.array(El).astype(np.int16) - np.array(Ed).astype(np.int16)).sum(3 if False else 2) > 30).astype(np.uint8) * 255
        m = np.minimum(m, np.array(El.getchannel('A')))
        arm = El.copy(); arm.putalpha(Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.0)))
        im.alpha_composite(arm)
    if eve_front and atext:                                             # アダモのフキダシは、いちばん上に
        A0, _ = people(dict(eve_kw=eve_kw, adamo_kw=adamo_kw, t=t))
        m = (np.abs(np.array(Al).astype(np.int16) - np.array(A0).astype(np.int16)).sum(2) > 24).astype(np.uint8) * 255
        im.paste(Al, (0, 0), Image.fromarray(m).filter(ImageFilter.MaxFilter(5)))
    put_head(im); put_fly(im); put_dust(im)
    return log23(im, t, list(log), type_on=type_on)

# 抱きしめ（2026-12-23 まろさん「イブルの顔が違うのとうでが貫通」→ かなしい顔 E-06 を作る、「案A うしろから」：うしろでひざをつき、頭をよせる。うでは見せない）
# ---- 25話目の静止画 ----
AL25 = dict(dx=-0.08); EL25 = dict(dx=0.0)
SHOUT = dict(armR=(-150, 20, 0), armL=(-150, 20, 0))                    # 口に手（大声）
HOLD = dict(armR=(-70, 70, 0), armL=(-70, 70, 0))                        # 首を両手でもつ
DIG = dict(armR=(40, 40, 0), armL=(-40, 60, 0))
LOG25 = [(0.0, 'SYSTEM', 'Aberun : Delete'), (0.0, 'SYSTEM', 'Kainko : Protected')]
HUG25 = dict(armR=(-70, 60, 0), armL=(30, 80, 0), front=True)        # アダモのむねにうでをまわす（v2）
BEATS25 = [
  ('1 アベルーン！', dict(adamo_kw=A('oowarai', **AL25, **SHOUT), eve_kw=E('futsu', **EL25), atext='アベルーン！ カインコー！')),
  ('1b はしりまわる', dict(adamo_kw=A('oowarai', dx=0.46, rot=-12, **SHOUT), eve_kw=E('odoroki', **EL25), atext='アベルーン！'), dict(dust=[(0.66, 0.95, 0.030), (0.58, 0.96, 0.024), (0.51, 0.955, 0.018)])),
  ('2 ……ちがう', dict(adamo_kw=A('konwaku', **AL25, **HOLD), eve_kw=E('futsu', **EL25), atext='……ちがう'), dict(head=(0.27, 0.80, 0))),
  ('3 ここかー！', dict(adamo_kw=A('oowarai', dx=-0.08, dy=0.07, **DIG), eve_kw=E('odoroki', **EL25), atext='ここかー！'), dict(hole=(0.27, 0.90, 0.3), fly=[(0.20, 0.62, 0.012), (0.33, 0.55, 0.010), (0.40, 0.66, 0.014)])),
  ('4 ログ', dict(adamo_kw=A('futsu', dx=-0.08, dy=0.22), eve_kw=E('futsu', tilt=4, **EL25), log=LOG25), dict(hole=(0.27, 0.90, 0.6))),
  ('5 ……アダモ', dict(adamo_kw=A('futsu', dx=-0.08, dy=0.22), eve_kw=E('kanashii', tilt=6, **EL25), etext='……アダモ', log=LOG25), dict(hole=(0.27, 0.90, 0.6))),
  ('6 いたー？', dict(adamo_kw=A('oowarai', dx=-0.08, dy=0.07), eve_kw=E('kanashii', tilt=6, **EL25), atext='いたー？', log=LOG25), dict(hole=(0.27, 0.90, 0.6))),
  ('7 ……ううん', dict(adamo_kw=A('futsu', **AL25), eve_kw=E('kanashii', tilt=8, dx=-0.06), etext='……ううん', log=LOG25)),
  ('8 ぎゅっ', dict(adamo_kw=A('odoroki', **AL25), eve_kw=E('kanashii', tilt=22, dx=-0.22, **SIT_E), atext='……イブル？')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, b in enumerate(BEATS25):
        if sel is not None and k not in sel: continue
        name, g = b[0], b[1]; o = b[2] if len(b) > 2 else {}
        HOLE[0] = o.get('hole'); FLY[:] = o.get('fly', []); DUST[:] = o.get('dust', []); HELDHEAD[0] = o.get('head')
        im = compose25(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep25_sheet.png')); print('ok')
