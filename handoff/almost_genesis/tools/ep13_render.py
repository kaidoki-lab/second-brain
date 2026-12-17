"""13話目「つくりかた」の絵（荒れ地。岩なし）。12話目の ep12_render.py をそのまま使う。
使い方: python ep13_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  アダモが土の人形（parts/prop_mud_doll*.png）をつくり、息をふきかける → 頭がぽろっ。イヴルは花の種をうめる。
  最後に、イヴルの頭の右の髪に小さなつぼみ（parts/prop_bud_eve.png）がふたつ、ぽん、ぽん（2026-12-17 まろさん「C」）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep12_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
ROCK_ON[0] = False

# ---- うしろの岩かげ（ふたりの家）：2026-12-17 まろさん「いわかげからそとにでていて、とりあえずそこに定住している設定」----
# 12話目の岩を、ふたりのうしろ（奥）に小さく置く。岩かげの暗さ（rock_shade）は、ふたりにはかけない
HOME = dict(k=0.40, dx=-0.17, back=0.10)     # 大きさ（12話目の岩に対して）、横のずれ、奥へのずれ（画面の割合）
def put_home(im, grow=1.0, sway=0.0):
    x, y, rw, rh = rock_rect(); k = HOME['k']
    w, h = rw * k, rh * k; bx = x + rw * 0.5 + FW * HOME['dx'] - w / 2; by = y + rh - h - FH * HOME['back']
    m = Image.new('L', im.size); d = ImageDraw.Draw(m); Y = by + h * 0.97
    d.ellipse((bx + w * 0.05, Y - FH * 0.012, bx + w * 0.95, Y + FH * 0.02), fill=70); m = m.filter(ImageFilter.GaussianBlur(FW * 0.01))
    sh = Image.new('RGBA', im.size, (60, 34, 20, 0)); sh.putalpha(m); im.alpha_composite(sh)
    im.alpha_composite(ROCK.resize((int(w), int(h)), Image.LANCZOS), (int(bx), int(by)))

# ---- つぼみふたつ（イヴルの頭の右の髪。口からの位置、はば、角度：イヴルの絵の座標）----
BUD = Image.open(os.path.join(PARTS, 'prop_bud_eve.png')).convert('RGBA')
BUD_AT = [(70, -290, 46, 12), (120, -250, 38, 30)]
_eve_nobud = eve
_MT = [None]
_HR = [None]; HANDPOS = [None]          # イヴルの手（種を持たせる）
_put_eve13 = put_eve
def put_eve(im, **kw):
    """しゃがんだとき、フキダシが本当の頭の上に出るように top をなおす"""
    mouth, top = _put_eve13(im, **kw)
    if _HR[0] is not None and not kw.get('lie'):                                      # 画面の上での右手（画面の左の手）の位置
        (vx, vy), span = _HR[0]; k = EVE_PX / span; vx *= k * kw.get('sx', 1.0); vy *= k * kw.get('sy', 1.0)
        r = math.radians(kw.get('rot', 0.0))
        HANDPOS[0] = (mouth[0] + vx * math.cos(r) + vy * math.sin(r), mouth[1] - vx * math.sin(r) + vy * math.cos(r))
    if _MT[0] is not None and not kw.get('lie'): top = mouth[1] - _MT[0] * EVE_PX * kw.get('sy', 1.0)
    return mouth, top
def eve(parts, buds=(0.0, 0.0), **kw):
    """buds：つぼみふたつの出かた（0＝なし、1＝出た。1より大きいとふくらむ）"""
    im, an = _eve_nobud(parts, **kw)
    if any(any(v) for v in (kw.get('legR', (0, 0, 0)), kw.get('legL', (0, 0, 0)))):
        # しゃがむと絵の高さがへって、そのぶん大きく描かれてしまう（put_eve は頭から足までの高さで大きさを決める）
        # → 立ったときの高さを top にして、大きさは立ったときのまま、足は地面のまま（2026-12-17 まろさん「足を交差してしゃがむのはおかしい」）
        k0 = {x: v for x, v in kw.items() if x not in ('legR', 'legL')}; _, a0 = _eve_nobud(parts, **k0)
        span = a0['feet'] - a0['top']; _MT[0] = (an['mouth'][1] - an['top']) / span    # フキダシ用：口から本当の頭のてっぺんまで
        an = dict(an, top=an['feet'] - span)
    else: _MT[0] = None
    if 'handR' in an: _HR[0] = ((an['handR'][0] - an['mouth'][0], an['handR'][1] - an['mouth'][1]), an['feet'] - an['top'])
    a = math.radians(kw.get('tilt', 0)); mx, my = an['mouth']
    for (dx, dy, w, rot), b in zip(BUD_AT, buds):
        if b <= 0.01: continue
        x = mx + dx * math.cos(a) + dy * math.sin(a); y = my - dx * math.sin(a) + dy * math.cos(a)
        ww = max(2, int(w * b)); f = BUD.resize((ww, max(2, int(BUD.height * ww / BUD.width))), Image.LANCZOS)
        f = f.rotate(rot + kw.get('tilt', 0), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(f, (int(x - f.width / 2), int(y - f.height * 0.85)))
    return im, an

# ---- 土の人形、種、息 ----
DOLL = Image.open(os.path.join(PARTS, 'prop_mud_doll.png')).convert('RGBA')
DOLL_B = Image.open(os.path.join(PARTS, 'prop_mud_doll_body.png')).convert('RGBA')
DOLL_H = Image.open(os.path.join(PARTS, 'prop_mud_doll_head.png')).convert('RGBA')
DOLL_HBOX = (160, 0)              # 頭の切り抜きの、もとの絵での左上
GROUND13 = 0.950                    # 人形と種を置く地面の高さ（画面の割合）
DOLL_SZ = 0.062                   # 人形の高さ（画面の割合）
# made：0＝土のかたまり、1＝人形。head：0＝のっている、1＝ぽろっと落ちた。clump：こねている土の山
D13 = dict(doll=None, made=0.0, head=0.0, seed=0.0, puff=0.0, pick=0.0, hold=0, fall=0.0, x=0.505)
def put_doll(lay, t=0.0):
    if D13['doll'] is None: return
    x = FW * D13['x']; y = FH * GROUND13; h = FH * DOLL_SZ; k = h / DOLL.height
    d = ImageDraw.Draw(lay)
    d.ellipse((x - h * 0.55, y - h * 0.10, x + h * 0.55, y + h * 0.08), fill=(110, 72, 42, 90))          # 地面の土のあと
    if D13['made'] < 1.0:                                                               # こねている土の山
        m = 1 - D13['made']; r = h * 0.45
        d.ellipse((x - r * 1.3, y - r * 1.2 * m - r * 0.2, x + r * 1.3, y + r * 0.15), fill=(160, 104, 60, int(255 * m)), outline=(110, 66, 36, int(255 * m)), width=max(1, int(FW * 0.003)))
    if D13['made'] <= 0: return
    a = D13['made']
    def paste(img, ox, oy, rot=0.0):
        im = img.resize((max(2, int(img.width * k)), max(2, int(img.height * k))), Image.LANCZOS)
        if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        if a < 1: arr = np.array(im); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im = Image.fromarray(arr)
        lay.alpha_composite(im, (int(ox - im.width / 2), int(oy - im.height / 2)))
    bx, by = x, y - h / 2
    if D13['head'] <= 0: paste(DOLL, bx, by); return
    paste(DOLL_B, bx, by)
    u = min(1.0, D13['head']); hw, hh = DOLL_H.width * k, DOLL_H.height * k
    hx0 = x - DOLL.width * k / 2 + DOLL_HBOX[0] * k + hw / 2; hy0 = y - h + hh / 2
    fall = u * u                                                                      # ころっと横へ落ちる
    paste(DOLL_H, hx0 + h * 0.55 * u, hy0 + (y - hh * 0.45 - hy0) * fall, -100 * u)

# 種：イヴルが頭の花からつまむ（きらっ）→ 手に持つ → しゃがんで、手から地面へぽとっ → 土をかけて小さな山
# （2026-12-17 まろさん「種を取る仕草というか種ってどれ？」→「おねがい」）
PICK_ARM = (-180, 0, 0)          # 手を頭の花へ（イヴルの右腕＝画面の左の腕）
HOLD_ARM = (-40, -10, 0)         # 種を持った手を、胸の前に
SEED_X = 0.585                   # 種をうめる場所（画面の割合）
def seed_dot(lay, x, y, s, glow=1.0):
    if glow > 0:
        g = Image.new('RGBA', lay.size); ImageDraw.Draw(g).ellipse((x - s * 3, y - s * 3, x + s * 3, y + s * 3), fill=(255, 245, 200, int(160 * glow)))
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(s * 1.2)))           # まわりを少し光らせて、目立たせる
    d = ImageDraw.Draw(lay)
    d.ellipse((x - s, y - s * 1.2, x + s, y + s * 1.2), fill=(150, 98, 46, 255), outline=(80, 50, 24, 255), width=max(1, int(s * 0.25)))
    d.ellipse((x - s * 0.5, y - s * 0.8, x - s * 0.05, y - s * 0.1), fill=(230, 190, 130, 255))
def sparkle(lay, x, y, r, a):
    L = Image.new('RGBA', lay.size); d = ImageDraw.Draw(L); c = (255, 250, 220, int(255 * a))
    d.polygon([(x, y - r), (x + r * 0.18, y - r * 0.18), (x + r, y), (x + r * 0.18, y + r * 0.18), (x, y + r), (x - r * 0.18, y + r * 0.18), (x - r, y), (x - r * 0.18, y - r * 0.18)], fill=c)
    lay.alpha_composite(L.filter(ImageFilter.GaussianBlur(r * 0.04)))
def put_seed(lay):
    s = FW * 0.012; gx, gy = FW * SEED_X, FH * GROUND13
    h = HANDPOS[0]
    if D13['pick'] > 0 and h:                                                        # きらっ（花から種がとれた）
        a = math.sin(math.pi * min(1.0, D13['pick'])); sparkle(lay, h[0], h[1] - s * 1.5, s * (2 + 3 * a), a)
    if D13['hold'] and h and D13['fall'] <= 0: seed_dot(lay, h[0], h[1] - s * 0.6, s)
    elif 0 < D13['fall'] < 1 and h:                                                  # 手から地面へぽとっ
        u = D13['fall'] ** 2; seed_dot(lay, h[0] + (gx - h[0]) * D13['fall'], h[1] + (gy - s * 1.2 - h[1]) * u, s)
    elif D13['seed'] >= 1:                                                           # うめたあとの小さな土の山
        ImageDraw.Draw(lay).ellipse((gx - s * 3, gy - s * 1.5, gx + s * 3, gy + s * 0.6), fill=(150, 100, 58, 255), outline=(108, 70, 38, 255), width=max(1, int(s * 0.2)))
    elif D13['fall'] >= 1: seed_dot(lay, gx, gy - s * 1.2, s)                        # 地面の上の種

def put_puff(lay, ma, t=0.0):
    """ふーっ：アダモの口から人形へ、白い息の線"""
    if D13['puff'] <= 0: return
    (mx, my), _ = ma; tx, ty = FW * D13['x'], FH * (GROUND13 - DOLL_SZ * 0.8)
    for i in range(3):
        pts = []
        for j in range(12):
            u = j / 11; x = mx + (tx - mx) * u; y = my + (ty - my) * u + FH * 0.005 * (i - 1) + FH * 0.003 * math.sin(u * 9 + t * 10 + i)
            pts.append((x, y))
        L = Image.new('RGBA', lay.size); ImageDraw.Draw(L).line(pts, fill=(255, 255, 255, int(235 * D13['puff'])), width=max(2, int(FW * 0.004)), joint='curve')
        lay.alpha_composite(L.filter(ImageFilter.GaussianBlur(FW * 0.002)))

_C12 = compose12
def compose13(**kw):
    """荒れ地。人形、種、息を、ふたりの前（地面）に描く"""
    global props9, put_rock
    p9 = props9; pr = put_rock; put_rock = put_home; t = kw.get('t', 0.0)
    def _p(s=None, tt=0.0, leaf=None):
        f = p9(s, tt, leaf)
        def g(lay, ma, me):
            f(lay, ma, me); put_doll(lay, tt); put_seed(lay); put_puff(lay, ma, tt)
        return g
    props9 = _p
    try:
        im = _C12(**kw)
    finally:
        props9 = p9; put_rock = pr
    return im

# ---- 13話目の静止画 ----
Z13 = (2.6, 0.49, 0.80)                 # ふたりと、足もとの人形
Z13H = (4.0, 0.55, 0.77)                # 顔に寄る
Z13S = (2.0, 0.49, 0.76)
Z13G = (3.6, 0.56, 0.86)
Z13F = (3.6, 0.54, 0.70)                # 頭の花から種をとる手に寄る                # 種に寄る（2026-12-17 まろさん「種がわからない」）                # 空を見る（少し引き）
# しゃがむ：ひざを外へ開いて、すねはまっすぐ下（足は交差させない。2026-12-17 まろさん「足を交差してしゃがむのはおかしい」）
# アダモはしゃがまない・座らない（2026-12-17 まろさん「あだもはしゃがまなくてもいいよ」）
CROUCH = dict()
CROUCH_E = dict(legR=(-30, 120, -90), legL=(-30, 120, -90))     # しゃがむ（イヴル。まろさん「-30 120 -90がいいな」）
SIT_A = dict(dy=0.0)
SIT_E = dict(dy=0.0, legR=(-30, 120, -90), legL=(-30, 120, -90))  # 座りこむ（しゃがむと同じ形）
KNEAD = (-30, 40, 0)                                             # 土をこねる手（アダモ、コートの前から）
G13 = dict(t=1.0, glow=0.0, mood='heijou')
BEATS13 = [
  ('1 なにしてるの？', dict(doll=0, made=0.0), dict(zoom=Z13, eve_kw=E('futsu'), adamo_kw=A('futsu', arm_out=KNEAD, **CROUCH), etext='……なにしてるの？', **G13)),
  ('2 なかまを、つくる', dict(doll=0, made=0.6), dict(zoom=Z13, eve_kw=E('akire'), adamo_kw=A('oowarai', **CROUCH), atext='なかまを、つくる', **G13)),
  ('3 それ、うごくの？', dict(doll=0, made=1.0), dict(zoom=Z13, eve_kw=E('akire', tilt=8), adamo_kw=A('oowarai', **CROUCH), etext='……それ、うごくの？', **G13)),
  ('4a ふーっ', dict(doll=0, made=1.0, puff=1.0), dict(zoom=Z13, eve_kw=E('futsu'), adamo_kw=A('futsu', rot=10, **CROUCH), **G13)),
  ('4b うごかない', dict(doll=0, made=1.0, head=1.0), dict(zoom=Z13, eve_kw=E('odoroki'), adamo_kw=A('konwaku', **CROUCH), atext='……うごかない', **G13)),
  ('5a 花から種をとる', dict(doll=0, made=1.0, head=1.0, pick=0.5, hold=1), dict(zoom=Z13F, eve_kw=E('futsu', armR=PICK_ARM, front=True), adamo_kw=A('konwaku', **CROUCH), **G13)),
  ('5b 種を持つ', dict(doll=0, made=1.0, head=1.0, hold=1), dict(zoom=Z13, eve_kw=E('futsu', armR=HOLD_ARM), adamo_kw=A('konwaku', **CROUCH), **G13)),
  ('5c 種をおとす', dict(doll=0, made=1.0, head=1.0, hold=1, fall=0.6), dict(zoom=Z13G, eve_kw=E('futsu', armR=HOLD_ARM, **CROUCH_E), adamo_kw=A('konwaku', **CROUCH), **G13)),
  ('5d はえない', dict(doll=0, made=1.0, head=1.0, seed=1.0), dict(zoom=Z13, eve_kw=E('akire', **CROUCH_E), adamo_kw=A('konwaku', **CROUCH), etext='……はえない', **G13)),
  ('6 どうやったんだろう', dict(doll=0, made=1.0, head=1.0, seed=1.0), dict(zoom=Z13, eve_kw=E('futsu', **SIT_E), adamo_kw=A('konwaku', **SIT_A), atext='ゴッドンは、どうやったんだろう', **G13)),
  ('7 しらないって', dict(doll=0, made=1.0, head=1.0, seed=1.0), dict(zoom=Z13S, eve_kw=E('uttori', tilt=-10, **SIT_E), adamo_kw=A('futsu', rot=-6, **SIT_A), etext='……しらないって、言ってた', **G13)),
  ('8 つぼみ ぽん、ぽん', dict(doll=0, made=1.0, head=1.0, seed=1.0), dict(zoom=Z13H, eve_kw=E('uttori', tilt=-10, buds=(1.0, 1.0), **SIT_E), adamo_kw=A('futsu', rot=-6, **SIT_A), **G13)),
]
def set13(doll=None, made=0.0, head=0.0, seed=0.0, puff=0.0, pick=0.0, hold=0, fall=0.0):
    D13.update(doll=doll, made=made, head=head, seed=seed, puff=puff, pick=pick, hold=hold, fall=fall)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g, kw) in enumerate(BEATS13):
        if sel is not None and k not in sel: continue
        set13(**g)
        im = compose13(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    set13()
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep13_sheet.png')); print('ok')
