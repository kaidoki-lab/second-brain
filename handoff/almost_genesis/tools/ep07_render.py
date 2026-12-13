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

HIDE_A, HIDE_E = -0.22, 0.24      # 木のかげ：アダモは幹の左、イヴルは幹の右に、顔だけ出す（ふだんの位置からのずれ）
_HAND = None
EYE_UP = 0.035     # 口から目までの高さ（画面の割合）。手は目の上に重ねる
def eye_hand(im, mouth, k=1.0):
    """イヴルが手で目をおおい、指のすきまからのぞく：開いた手を、口と目のあいだに重ねる（目は指の上に見える）"""
    global _HAND
    if _HAND is None: _HAND = Image.open(os.path.join(PARTS, 'eve_R_hand_open.png')).convert('RGBA')
    w = int(FW * 0.11 * k); h = _HAND.resize((w, int(_HAND.height * w / _HAND.width)), Image.LANCZOS).rotate(-80, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(h, (int(mouth[0] - h.width * 0.5), int(mouth[1] - h.height * 0.5 - FH * EYE_UP)))

def mech_front(im, t, mood, mech, emerge, active, glow):
    """飛び出した創造機構だけを、木の葉より前に重ねる（大きな木にかくれて見えないので。7話目のオチに要る）。
    ゴッドンの frame() と同じ大きさと位置で、機構の絵だけを描き直す。出口のところは光らせる"""
    cx, cy, R = W * 0.5, H * BODY_CY + math.sin(t * 2 * math.pi / 3.2) * H * 0.008, W * BODY_R
    sh, pos = shell_layer(t, cx, cy, R, mood, opened=min(1.0, emerge * 4))
    exit_y = pos[1] + sh.height * SHELL_EXIT
    k = FW / W                                                    # ゴッドンの絵の大きさ → 画面
    # 殻の下の部分（コートのように左右に開く板）も、木の前に重ねる。上は木の葉にかくれたまま
    shp = sh.resize((int(sh.width * k), int(sh.height * k)), Image.LANCZOS); sa = np.array(shp).astype(np.float32)
    ys = np.arange(shp.height)[:, None] + pos[1] * k
    sa[..., 3] *= np.clip((ys - (exit_y * k - FH * 0.16)) / (FH * 0.05), 0, 1) * 0.95
    im.alpha_composite(Image.fromarray(sa.astype(np.uint8)), (int(pos[0] * k), int(pos[1] * k)))
    m = MECH[mech]; mw = int(W * MECH_W * k); mh = int(m.height * mw / m.width * MECH_STRETCH.get(mech, 1.0))
    if mood in ('yorokobi', 'ikari') and emerge > 0.99: mh = int(mh * (1 + 0.05 * (0.5 + 0.5 * math.sin(t * (14 if mood == 'ikari' else 8)))))
    m = m.resize((mw, mh), Image.LANCZOS); e = 1 - (1 - emerge) ** 3
    ex = exit_y * k; top = ex - mh + mh * 0.97 * e
    if mood == 'ikari': top += math.sin(t * 40) * 2 * k
    a = np.array(m).astype(np.float32); rows = np.arange(mh)[:, None] + top
    fe = max(3, mh * 0.04); a[..., 3] *= np.clip((rows - (ex - fe)) / (2 * fe), 0, 1)
    gc = np.array(MOODS[mood]['col'], np.float32); near = np.exp(-np.clip(rows - ex, 0, None) / (mh * 0.35))[..., None]
    a[..., :3] = a[..., :3] * (1 - 0.45 * near) + gc * 0.45 * near
    im.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (int(FW / 2 - mw / 2), int(top)))
    # 出口の光
    r = int(mw * 0.8); yy, xx = np.mgrid[-r:r, -r:r] / r
    q = xx ** 2 + (yy * 3) ** 2; al = np.exp(-q * 2.5) * 0.85 * glow
    halo = np.zeros((2 * r, 2 * r, 4), np.uint8); halo[..., :3] = np.clip(gc * 0.5 + 255 * 0.5, 0, 255).astype(np.uint8); halo[..., 3] = (al * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(halo), (int(FW / 2 - r), int(ex - r)))

def compose7(t, mood='heijou', glow=0.0, mech='mech_1_shuno', emerge=0.0, active=0.0, gtext=None, gsize=0.075,
             adamo_kw=None, eve_kw=None, atext=None, etext=None, hide=False, fruit=None, noise=0.0, cover=False, ebx=0.0):
    """fruit：None（なし）、('ground', x)（地面）、('at', (x, y))（画面の割合）、('adamo',)（アダモの口もと）"""
    global sprouts, world_bg
    _orig = sprouts
    def _sp(im, *a, **k):
        far_trees(im); grass(im); _orig(im, *a, **k); put_tree(im, 1.0)     # 実は、もう木にはない
    sprouts = _sp; world_bg = world_bg_para
    try:
        im = compose3(t, mood, glow=glow, mech=mech, emerge=emerge, active=active, adamo_kw=None, eve_kw=None)
    finally:
        sprouts = _orig; world_bg = _world_bg_orig
    e = dict(eve_kw or dict(expr='futsu')); a = dict(adamo_kw or dict(expr='futsu')); a.setdefault('arms', 'L')
    if not e.get('lie'): e['dx'] = e.get('dx', 0) + EDX + (HIDE_E if hide else 0)
    if not a.get('lie'): a['dx'] = a.get('dx', 0) + ADX + (HIDE_A if hide else 0)
    me = put_eve(im, **e); ma = put_adamo4(im, **a)
    if hide:                                       # 木の幹を、ふたりの上にもう一度描く（顔だけ出る）
        put_tree(im, 1.0)
    if cover: eye_hand(im, me[0])
    fh = FW * FRUIT_W * 0.74 * FRUIT.height / FRUIT.width
    if fruit:
        if fruit[0] == 'ground': put_fruit(im, (fruit[1] * FW, 0.92 * FH - fh * 0.5), 0.74, 0.5, t, swing=60)
        if fruit[0] == 'at': put_fruit(im, (fruit[1][0] * FW, fruit[1][1] * FH), 0.74, 0.8, t)
        if fruit[0] == 'adamo': put_fruit(im, (ma[0][0] + FW * 0.03, ma[0][1] - fh * 0.5), 0.6, 0.8, t)
    if emerge > 0.05: mech_front(im, t, mood, mech, emerge, active, glow)
    light_motes(im, t, amt=0.4)
    if gtext: god_text(im, gtext, mood, size=gsize, t=t)       # 神さまの文字は、木とふたりより上に（木の葉にかくれないように）
    bs = lambda txt: min(0.06, 0.80 / max(1, len(txt)))
    if atext: balloon(im, atext, ma[0], ma[1], size=bs(atext))
    if etext: balloon(im, etext, me[0], (FH * ebx if ebx else me[1]), size=bs(etext))   # ebx：フキダシの下のはしを、画面のこの高さに（機構と顔にかからないよう、下へ）
    if noise: im = glitch(im, noise, seed=int(t * 100))
    return im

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
  ('6 かくれる', dict(t=17.5, hide=True, eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='konwaku', **A1))),
  ('7 どこである', dict(t=21.0, hide=True, glow=1.0, mood='heijou', eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='odoroki', **A1),
                      gtext=[('アダモ、', 0.09), ('どこである？', 0.15)])),
  ('8 かくれてる', dict(t=24.5, hide=True, glow=1.0, mood='konwaku', eve_kw=dict(expr='akire'), adamo_kw=dict(expr='konwaku', **A1),
                      atext='はだかだから、かくれてる')),
  ('9 食べたであるな', dict(t=28.0, hide=True, glow=1.0, mood='ikari', eve_kw=dict(expr='odoroki'), adamo_kw=dict(expr='odoroki', **A1),
                         gtext=[('……あの実を、', 0.09), ('食べたであるな？', 0.15)])),
  ('10 イヴルが／へびが', dict(t=31.5, glow=1.0, mood='ikari', eve_kw=dict(expr='akire', **POINT_E), adamo_kw=dict(expr='konwaku', **POINT_A),
                            atext='イヴルが', etext='へびが')),
  ('11 やば', dict(t=34.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='odoroki'),
                  adamo_kw=dict(expr='odoroki', **A1), gtext=[('へび？ そんなの、', 0.09), ('つくってないのである……やば', 0.15)], gsize=0.06)),
  ('12 はずかしい', dict(t=36.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.9, eve_kw=dict(expr='odoroki'), cover=True, ebx=0.93,
                       adamo_kw=dict(expr='futsu', **A1), etext='……あっちのほうが、はずかしい')),
  ('13 みるな', dict(t=38.5, glow=1.0, mood='ikari', mech='mech_1_shuno', emerge=0.08, active=0.8, eve_kw=dict(expr='akire'),
                    adamo_kw=dict(expr='futsu', **A1), gtext=[('み、みるなである！', 0.12)])),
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
