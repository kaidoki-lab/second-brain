"""7話目「はずかしい」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep07_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
6話目の ep06_render.py（楽園、大きな木、ふたりを近づける、寝ころがる）をそのまま使い、
ゴッドンの光と機構をもどし（3話目の compose3）、木のかげにかくれる、イヴルが手で目をおおう、を足す。
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep06_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])

_HAND = None
TREE_FEET = 0.90   # 7話目：木の根もとを手前へ（0.78→0.90）。ふたりが木のうしろへ歩いていけるように、木とふたりの大きさをそろえる（2026-12-13 まろさん「木の高さと二人の高さがあってない」）
EYE_UP = 0.035     # 口から目までの高さ（画面の割合）。手は目の上に重ねる
def eye_hand(im, mouth, k=1.0):
    """イヴルが手で目をおおい、指のすきまからのぞく：開いた手を、口と目のあいだに重ねる（目は指の上に見える）"""
    global _HAND
    if _HAND is None: _HAND = Image.open(os.path.join(PARTS, 'eve_R_hand_open.png')).convert('RGBA')
    w = int(FW * 0.11 * k); h = _HAND.resize((w, int(_HAND.height * w / _HAND.width)), Image.LANCZOS).rotate(-80, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(h, (int(mouth[0] - h.width * 0.5), int(mouth[1] - h.height * 0.5 - FH * EYE_UP)))

# 引きの画で、ゴッドンを左上、木を右下に置く（2026-12-13 まろさん「機構が木を貫通してるから、引きにしたときに木を右下、ゴッドンを左上に配置できる？」）
GOD_OFF = [0.0, 0.0]          # ゴッドン（光、殻、機構）の中心のずれ（画面の幅・高さの割合）
GOD_WIDE = (-0.30, -0.10)     # 引きの画でのゴッドンのずれ
TREE_WIDE_DX = 0.09           # 引きの画で、木とふたりを右へずらす（画面の幅の割合）
_glow_body0, _shell_layer0 = glow_body, shell_layer
def glow_body(t, mood, cx, cy, R):
    return _glow_body0(t, mood, cx + GOD_OFF[0] * W, cy + GOD_OFF[1] * H, R)
GOD_OPEN = [None]             # 引きの画では機構を frame() で描かないので、殻の開き方だけをここで渡す（2026-12-13 まろさん「ゴッドンひらいてないな」）
def shell_layer(t, cx, cy, R, mood, opened=0.0):
    if GOD_OPEN[0] is not None: opened = GOD_OPEN[0]
    im, pos = _shell_layer0(t, cx, cy, R, mood, opened)
    return im, (pos[0] + int(GOD_OFF[0] * W), pos[1] + int(GOD_OFF[1] * H))

def mech_front(im, t, mood, mech, emerge, active, glow, shell=True):
    """飛び出した創造機構だけを、木の葉より前に重ねる（大きな木にかくれて見えないので。7話目のオチに要る）。
    ゴッドンの frame() と同じ大きさと位置で、機構の絵だけを描き直す。出口のところは光らせる"""
    cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
    sh, pos = shell_layer(t, cx, cy, R, mood, opened=min(1.0, emerge * 4))
    exit_y = pos[1] + sh.height * SHELL_EXIT
    k = FW / W                                                    # ゴッドンの絵の大きさ → 画面
    # 殻の下の部分（コートのように左右に開く板）も、木の前に重ねる。上は木の葉にかくれたまま
    if shell:
      shp = sh.resize((int(sh.width * k), int(sh.height * k)), Image.LANCZOS); sa = np.array(shp).astype(np.float32)
      ys = np.arange(shp.height)[:, None] + pos[1] * k
      sa[..., 3] *= np.clip((ys - (exit_y * k - FH * 0.16)) / (FH * 0.05), 0, 1) * 0.95
      im.alpha_composite(Image.fromarray(sa.astype(np.uint8)), (int(pos[0] * k), int(pos[1] * k)))
    m = MECH[mech]; mw = int(W * MECH_W * k); mh = int(m.height * mw / m.width * MECH_STRETCH.get(mech, 1.0))
    if mood in ('yorokobi', 'ikari') and emerge > 0.99: mh = int(mh * (1 + 0.05 * (0.5 + 0.5 * math.sin(t * (14 if mood == 'ikari' else 8)))))
    m = m.resize((mw, mh), Image.LANCZOS); e = 1 - (1 - emerge) ** 3
    # 殻のゆれ（shell_layer と同じ傾き）に合わせて、出口の位置と機構の向きを動かす
    # （2026-12-13 まろさん「ゴッドンの揺れに合わせて機構もうごかせない？」）
    ang = math.sin(t * 0.7) * 4; ra = math.radians(ang)
    scx, scy = (pos[0] + sh.width / 2) * k, (pos[1] + sh.height / 2) * k    # 殻の中心（画面）
    d = exit_y * k - scy                                          # 殻の中心から出口まで（傾ける前）
    ex_x, ex = scx + d * math.sin(ra), scy + d * math.cos(ra)     # 傾いた出口
    top = -mh + mh * 0.97 * e                                     # 出口から見た機構の上のはし（まっすぐのとき）
    if mood == 'ikari': top += math.sin(t * 40) * 2 * k
    a = np.array(m).astype(np.float32); rows = np.arange(mh)[:, None] + top
    fe = max(3, mh * 0.04); a[..., 3] *= np.clip((rows + fe) / (2 * fe), 0, 1)
    gc = np.array(MOODS[mood]['col'], np.float32); near = np.exp(-np.clip(rows, 0, None) / (mh * 0.35))[..., None]
    a[..., :3] = a[..., :3] * (1 - 0.45 * near) + gc * 0.45 * near
    # 出口を中心にしたキャンバスに置いて、殻と同じだけ回す
    Rc = int(mh + mw) + 4; cv = Image.new('RGBA', (2 * Rc, 2 * Rc))
    cv.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (int(Rc - mw / 2), int(Rc + top)))
    cv = cv.rotate(ang, resample=Image.BICUBIC)
    im.alpha_composite(cv, (int(ex_x - Rc), int(ex - Rc)))
    # 出口の光
    r = int(mw * 0.8); yy, xx = np.mgrid[-r:r, -r:r] / r
    q = xx ** 2 + (yy * 3) ** 2; al = np.exp(-q * 2.5) * 0.85 * glow
    halo = np.zeros((2 * r, 2 * r, 4), np.uint8); halo[..., :3] = np.clip(gc * 0.5 + 255 * 0.5, 0, 255).astype(np.uint8); halo[..., 3] = (al * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(halo).rotate(ang, resample=Image.BICUBIC), (int(ex_x - r), int(ex - r)))

LAST = [None, None]      # 最後に描いたふたりの口もと（アダモ、イヴル）
WIDE_C = (0.5, 0.93)     # 引きの画で、木とふたりを小さくするときの中心（足もとの線）
def compose7(t, mood='heijou', glow=0.0, mech='mech_1_shuno', emerge=0.0, active=0.0, gtext=None, gsize=0.075,
             adamo_kw=None, eve_kw=None, atext=None, etext=None, hide=False, fruit=None, noise=0.0, cover=False, ebx=0.0, wide=1.0, red=0.0, extra=None):
    """fruit：None（なし）、('ground', x)（地面）、('at', (x, y))（画面の割合）、('adamo',)（アダモの口もと）
    hide：ふたりを木の幹のうしろに（幹をふたりの上にもう一度描く）
    wide：引きの画（2026-12-13 まろさん「ごっどんでたときは引きにして。木を小さくゴッドンをでかくみせて」）。
          木とふたりを、足もとの線を中心に wide 倍に小さくする。空とゴッドンはそのままなので、ゴッドンが大きく見える"""
    global sprouts, world_bg
    _orig = sprouts
    def _sp(im, *a, **k):
        far_trees(im); grass(im); _orig(im, *a, **k)
    sprouts = _sp; world_bg = world_bg_para
    shifted = wide != 1.0
    wu = min(1.0, (1.0 - wide) / 0.5)                # 引きの度合い 0〜1（動画で、だんだん引くとき）
    if shifted: GOD_OFF[:] = [GOD_WIDE[0] * wu, GOD_WIDE[1] * wu]; GOD_OPEN[0] = min(1.0, emerge * 4)
    try:   # 引きの画では、機構は frame() で描かず（位置が真ん中のままなので）、mech_front でずらして描く
        im = compose3(t, mood, glow=glow, mech=mech, emerge=0.0 if shifted else emerge, active=0.0 if shifted else active, adamo_kw=None, eve_kw=None)
    finally:
        sprouts = _orig; world_bg = _world_bg_orig
    M = int(FH * 0.6); MX = int(FW * 0.5)            # 引きの画で木が切れないよう、上と左右に広げたキャンバスに描く
    tall = Image.new('RGBA', (FW + 2 * MX, FH + M))
    def tree_on(c):
        global TREE_FEET, TREE_X
        f0, x0 = TREE_FEET, TREE_X; TREE_FEET = f0 + M / FH; TREE_X = x0 + MX / FW
        try: put_tree(c, 1.0)                        # 実は、もう木にはない
        finally: TREE_FEET, TREE_X = f0, x0
    tree_on(tall)
    lay = Image.new('RGBA', im.size)
    e = dict(eve_kw or dict(expr='futsu')); a = dict(adamo_kw or dict(expr='futsu')); a.setdefault('arms', 'L')
    if not e.get('lie'): e['dx'] = e.get('dx', 0) + EDX
    if not a.get('lie'): a['dx'] = a.get('dx', 0) + ADX
    me = put_eve(lay, **e); ma = put_adamo4(lay, **a)
    if cover: eye_hand(lay, me[0])
    if extra: extra(lay, ma, me)                     # 8話目：バケツ、葉っぱ、アダモのコートなど（ふたりの絵の座標で）
    fh = FW * FRUIT_W * 0.74 * FRUIT.height / FRUIT.width
    if fruit:
        if fruit[0] == 'ground': put_fruit(lay, (fruit[1] * FW, 0.92 * FH - fh * 0.5), 0.74, 0.5, t, swing=60)
        if fruit[0] == 'at': put_fruit(lay, (fruit[1][0] * FW, fruit[1][1] * FH), 0.74, 0.8, t)
        if fruit[0] == 'adamo': put_fruit(lay, (ma[0][0] + FW * 0.03, ma[0][1] - fh * 0.5), 0.6, 0.8, t)
        if fruit[0] == 'lerp':                       # ('lerp', (x, y), u)：画面の割合の位置から、アダモの口もとへ u だけ近づける
            p0 = (fruit[1][0] * FW, fruit[1][1] * FH); p1 = (ma[0][0] + FW * 0.03, ma[0][1] - fh * 0.5); u = fruit[2]
            put_fruit(lay, (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u), 0.74 - 0.14 * u, 0.8, t)
    tall.alpha_composite(lay, (MX, M))
    if hide: tree_on(tall)                           # 木の幹を、ふたりの上にもう一度描く
    cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH
    tx = FW * TREE_WIDE_DX * wu
    P = lambda m: (((m[0][0] - cx) * wide + cx + tx, (m[0][1] - cy) * wide + cy), (m[1] - cy) * wide + cy)
    sm = tall.resize((int(tall.width * wide), int(tall.height * wide)), Image.LANCZOS) if shifted else tall
    im.alpha_composite(sm, (int(cx - (cx + MX) * wide + tx), int(cy - (cy + M) * wide)))
    if shifted: ma, me = P(ma), P(me)
    if emerge > 0.05: mech_front(im, t, mood, mech, emerge, active, glow, shell=not shifted)
    GOD_OFF[:] = [0.0, 0.0]; GOD_OPEN[0] = None
    light_motes(im, t, amt=0.4)
    if red > 0: im = Image.blend(im, Image.new('RGBA', im.size, (235, 35, 25, 255)), red)   # 怒りの真っ赤（文字とフキダシはそめない）
    if gtext: god_text(im, gtext, mood, size=gsize, t=t)       # 神さまの文字は、木とふたりより上に（木の葉にかくれないように）
    LAST[:] = [ma, me]                               # 8話目：寄ったあとにフキダシを描くため
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    if atext: balloon(im, atext, ma[0], ma[1], size=bs(atext))
    if etext: balloon(im, etext, me[0], (FH * ebx if ebx else me[1]), size=bs(etext))   # ebx：フキダシの下のはしを、画面のこの高さに
    if noise: im = glitch(im, noise, seed=int(t * 100))
    return im

# 木のうしろへ歩いていく（2026-12-13 まろさん「かくれかたがわるいな。あるいてきのうしろにあるいていくようにみせれない？」
# 「木の高さと二人の高さがあってない」「ねっこのしたからあしがみえるのはおかしい」）。
# 遠近をそろえる：地平線（y=0.668）に近いほど小さい。ふだんの足もと 0.93 で1倍、根っこのうしろ 0.84 で約0.66倍。木の根もとは 0.90 に下げた
HORIZON = 0.668
def depth(feet, x, base):
    """足もとの高さ feet、横の位置 x（画面の割合）に立たせる。base はふだんの横の位置（ずれ dx を出すため）"""
    k = (feet - HORIZON) / (0.93 - HORIZON)
    return dict(dy=feet - 0.93, sx=k, sy=k, dx=x - base)
BASE_A, BASE_E = ADAMO_X + ADX, EVE_X + EDX
WALK_A = dict(depth(0.86, 0.24, BASE_A), legR=(22, 0, 0), legL=(-18, 0, 0))       # 幹のはしへ歩いて半分かくれたところ（足は根っこより上＝うしろ）
WALK_E = dict(depth(0.86, 0.86, BASE_E), legR=(-18, 8, 0), legL=(20, 0, 0))
PEEK_A = dict(depth(0.84, 0.40, BASE_A), rot=25)     # 幹の左から顔だけのぞく（足は根っこのうしろ）
PEEK_E = dict(depth(0.84, 0.72, BASE_E), rot=-22)    # 幹の右から顔だけのぞく
A1 = dict(arms='L')
POINT_A = dict(arms='L', handL='hand_point', armL=(-80, -10, 0))     # アダモ：イヴルを指さす
POINT_E = dict(hand='hand_point', armR=(-130, -30, 0))               # イヴル：上の枝を指さす
BEATS7 = [
  ('1 はあはあ', dict(t=1.5, adamo_kw=dict(expr='futsu', lie=(0.30, 0.88, 78), **A1), eve_kw=dict(expr='futsu', lie=(0.58, 0.79, -82)),
                     fruit=('ground', 0.80))),
  ('2 はい', dict(t=4.5, eve_kw=dict(expr='warudakumi', hand='hand_open', armR=(-65, -15, 0)), adamo_kw=dict(expr='hoshigaru', **A1), fruit=('at', (0.47, 0.57)), etext='はい')),
  ('3 かぷっ', dict(t=7.5, adamo_kw=dict(expr='hoshigaru', **A1), fruit=('adamo',), noise=0.15)),
  ('4 なにも着てない', dict(t=11.0, eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='odoroki', **A1), etext='……わたしたち、なにも着てない')),
  ('5 はずかしい', dict(t=14.5, eve_kw=dict(expr='akire'), adamo_kw=dict(expr='konwaku', arms='L', armL=(40, 100, 0)), atext='はずかしい')),
  ('6 かくれる', dict(t=17.5, hide=True, eve_kw=dict(expr='odoroki', **WALK_E), adamo_kw=dict(expr='konwaku', **A1, **WALK_A))),
  ('7 どこである', dict(t=21.0, hide=True, glow=1.0, mood='heijou', eve_kw=dict(expr='odoroki', **PEEK_E), adamo_kw=dict(expr='odoroki', **A1, **PEEK_A), wide=0.5,
                      gtext=[('アダモ、', 0.09), ('どこである？', 0.15)])),
  ('8 かくれてる', dict(t=24.5, hide=True, glow=1.0, mood='konwaku', eve_kw=dict(expr='akire', **PEEK_E), adamo_kw=dict(expr='konwaku', **A1, **PEEK_A), wide=0.5,
                      atext='はだかだから、かくれてる')),
  ('9 食べたであるな', dict(t=28.0, hide=True, glow=1.0, mood='ikari', eve_kw=dict(expr='odoroki', **PEEK_E), adamo_kw=dict(expr='odoroki', **A1, **PEEK_A), wide=0.5,
                         gtext=[('……あの実を、', 0.09), ('食べたであるな？', 0.15)])),
  ('10 イヴルが／へびが', dict(t=31.5, glow=1.0, mood='ikari', eve_kw=dict(expr='akire', **POINT_E), adamo_kw=dict(expr='konwaku', **POINT_A),
                            atext='イヴルが', etext='へびが', wide=0.5)),
  ('11 やば', dict(t=34.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='odoroki'),
                  adamo_kw=dict(expr='odoroki', **A1), gtext=[('へび？ そんなの、', 0.09), ('つくってないのである……やば', 0.15)], gsize=0.06, wide=0.5)),
  ('12 はずかしい', dict(t=36.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='odoroki'), cover=True, ebx=0.93,
                       adamo_kw=dict(expr='futsu', **A1), etext='……あっちのほうが、はずかしい', wide=0.5)),
  ('13 みるな', dict(t=38.5, glow=1.0, mood='ikari', mech='mech_1_shuno', emerge=0.08, active=0.8, eve_kw=dict(expr='akire'),
                    adamo_kw=dict(expr='futsu', **A1), gtext=[('み、みるなである！', 0.12)], wide=0.5)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS7):
        if sel and k + 1 not in sel: continue
        im = compose7(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 7; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep07_sheet.png')); print('ok')
