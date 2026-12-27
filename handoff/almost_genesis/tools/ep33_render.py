"""33話目「かたち」の絵（屋根の下のまちの中）。32話目の ep32_render.py を使う
使い方: python ep33_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  朝、カインコがまちの泥人形を1体はこぶ → 泥・カブ・葉・歯車をこねこむ、人形が大きくなる
  → イブルの思い出（古いログの再生）「……こう、だったかな」→ 女性の形の人形（M-01）「……できた」
  → 人形に「……おはよう」返事はない → 夜、カインコはよりかかってねむる、ヘビ「……いい、かたちだね」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep32_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

MOTHER = Image.open(os.path.join(PARTS, 'mother_fullbody.png')).convert('RGBA')   # M-01（まろさんOK 2026-12-27）。回ごとに大きくなる
MOTHER_H = 0.32                                                         # 33話：カインコの胸くらい（カインコ 0.44）
GEAR = MOTHER.crop((180, 370, 296, 486))                                # 胸の歯車（こねこむ部品に使う）
TURNIP = Image.open(os.path.join(PARTS, 'prop_turnip.png')).convert('RGBA')
LEAF = Image.open(os.path.join(PARTS, 'prop_leaf.png')).convert('RGBA')
EVE = Image.open(os.path.join(PARTS, '..', 'assets', 'eve_fullbody_v1.png')).convert('RGBA')
_MEM33 = [None]
def mem33():
    """イブルの思い出：イブルの顔のあたりを大きく"""
    if _MEM33[0] is None:
        bg = Image.new('RGBA', (FW, FH), (226, 214, 190, 255)); k = FW * 1.05 / EVE.width
        e = EVE.resize((int(EVE.width * k), int(EVE.height * k)), Image.LANCZOS)
        bg.alpha_composite(e, (int(FW / 2 - e.width / 2), int(FH * 0.08)))
        _MEM33[0] = bg.convert('RGB')
    return _MEM33[0]
def put_memory33(im, a=1.0, t=0.0):
    if a <= 0: return im
    m = replay_look(mem33(), t=t, n=19).convert('RGBA')
    al = np.array(m); al[..., 3] = int(255 * a); return Image.alpha_composite(im, Image.fromarray(al))

def fit(img, h):
    k = FH * h / img.height; return img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)
def put_mother(im, x=0.60, feet=0.95, grow=1.0, rot=0.0, a=1.0):
    """grow 0：まちの泥人形の大きさ → 1：M-01（MOTHER_H）。とちゅうは2枚をまぜる"""
    h = 0.12 + (MOTHER_H - 0.12) * grow
    layers = []
    if grow < 1: layers.append((fit(MUD, h * 0.9), 1 - grow))
    if grow > 0: layers.append((fit(MOTHER, h), min(1.0, grow * 1.4)))
    for img, al in layers:
        if rot: img = img.rotate(rot, expand=True, resample=Image.BICUBIC)
        p = np.array(img); p[..., 3] = (p[..., 3] * al * a).astype(np.uint8)
        im.alpha_composite(Image.fromarray(p), (int(FW * x - img.width / 2), int(FH * feet - img.height)))
def put_bits(im, bits):
    """こねこむもの：(絵の名前, x, y, 大きさ, 回転)"""
    for name, x, y, w, r in bits:
        src = dict(turnip=TURNIP, leaf=LEAF, gear=GEAR)[name]; k = FW * w / src.width
        img = src.resize((int(src.width * k), int(src.height * k)), Image.LANCZOS).rotate(r, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * y - img.height / 2)))

_HUG = {}
def hug_imgs(pose):
    """抱きしめ：カインコ全身と、腕だけ（同じ大きさに切る）。人形をあいだにはさむ"""
    k = repr(sorted(pose.items()))
    if k not in _HUG:
        full = doll2(PARTS, raw=True, **pose); arms = doll2(PARTS, raw=True, order='arms', **pose); b = full.getbbox()
        _HUG[k] = (full.crop(b), arms.crop(b))
    return _HUG[k]
def compose33(kids, sheep=None, ktext=None, stext=None, night=0.0, mother=None, carry=None, bits=(), mem=0.0, t=1.0, hug=None):
    setup23(kids, sheep, None)
    FIELD[0] = 0.0; SPROUTS[:] = []; DOLL_ON[0] = False
    set14(D=dict(doll=None), NI=0.0, MO=0.0); ROCK_ON[0] = False
    globals()['SHEEP'] = sheep_old(0.6)
    im = put_inside(None, night)
    sk = {k: v for k, v in SHEEP17.items() if k not in ('back', 'front', 'far', 'out')}
    DOLL_IN[0] = False; put_dolls(im)
    if SHEEP17: put_sheep(im, **sk)
    if hug:                                                             # 6 夜、人形を抱いてねむる（まろさん「カインコ抱きしめられない？」「6 夜に抱いてねむる」）
        full, arms = hug_imgs(POSE32[0])
        hug = dict(hug); front = hug.pop('front', False)                  # front：人形を腕の前に（34話、胸の歯車を見せる）
        KID_IMG['K'] = full; put_kid(im, 'K', **KIDS['K'])
        if not front: put_mother(im, **hug)
        KID_IMG['K'] = arms; put_kid(im, 'K', **KIDS['K'])
        if front: put_mother(im, **hug)
    else:
        if mother: put_mother(im, **mother)
        KID_IMG['K'] = kain_img(0)
        if 'K' in KIDS: put_kid(im, 'K', **KIDS['K'])
    KID_IMG['K'] = _K0
    if carry: put_mother(im, **carry)                                    # 手に持った人形はカインコの前
    put_bits(im, bits)
    put_snake30(im)
    globals()['SHEEP'] = _SH0
    name_tag(im, 1.0)
    if ktext:
        (m, top) = KID_LAST['K']; KID_LAST['K'] = (m, top - FH * 0.02); kid_balloon(im, 'K', ktext)
    if stext and SNAKE_LAST[0]:
        (mx, my), top = SNAKE_LAST[0]; balloon(im, stext, (min(max(mx, FW * 0.30), FW * 0.70), my), FH * 0.38, size=min(0.06, 0.80 / len(stext)))
    im = put_memory33(im, mem, t)
    return im

# ---- 33話目の静止画 ----
K33 = dict(x=0.30, feet=0.95)
MO = dict(x=0.66, feet=0.95)
SH_L1 = dict(x=0.13, feet=0.82, flip=False, k=0.78, rot=3)            # 人形の場所をあけて、羊は画面の左の奥を歩く
SH_L2 = dict(x=0.20, feet=0.80, flip=True, k=0.75, rot=-3)
SIT33 = dict(SIT_SH, x=0.88)
REACH = dict(armR=55, elbowR=40, handR='open', armL=8, elbowL=30)      # 画面の右の人形へ手をのばす
HUG = dict(face='kanashii', head=6, armL=18, elbowL=100, armR=8, elbowR=80)   # 両腕で人形をかかえる
HANG33 = dict(pts=[(x - 0.02, y) for x, y in HANG['pts']], expr='warudakumi', tongue=0.5)
BITS = [('turnip', 0.76, 0.78, 0.10, -20), ('leaf', 0.56, 0.74, 0.10, 30), ('gear', 0.70, 0.70, 0.07, 15)]
BEATS33 = [
  ('1 はこぶ', dict(kids=dict(K=dict(K33, x=0.40)), pose=dict(HOLD, face='futsu'), sheep=SH_WALK1, dolls=D_WORK, carry=dict(x=0.42, feet=0.80, grow=0.0))),
  ('2 こねる', dict(kids=dict(K=K33), pose=dict(REACH, face='futsu'), sheep=SH_L2, dolls=D_PASS, mother=dict(MO, grow=0.35), bits=BITS)),
  ('2b 大きく', dict(kids=dict(K=K33), pose=dict(REACH, face='futsu', armR=70, elbowR=30), sheep=SH_L2, dolls=D_PASS, mother=dict(MO, grow=0.75))),
  ('3 こうだったかな', dict(kids=dict(K=K33), pose=dict(REACH, face='kanashii', armR=80, elbowR=60), sheep=SH_L2, dolls=D_PASS, mother=dict(MO, grow=0.95), mem=0.5, ktext='……こう、だったかな')),
  ('4 できた', dict(kids=dict(K=K33), pose=dict(face='warai'), sheep=SH_L1, dolls=D_WORK, mother=dict(MO, grow=1.0), ktext='……できた')),
  ('5 おはよう', dict(kids=dict(K=dict(K33, x=0.36)), pose=dict(face='futsu', armR=30, elbowR=50), sheep=SH_L1, dolls=D_PASS, mother=dict(MO, grow=1.0), ktext='……おはよう')),
  ('6 いいかたち', dict(kids=dict(K=dict(K33, x=0.48, rot=-4)), pose=HUG, sheep=SIT33, dolls=D_NIGHT, night=1.0, hug=dict(x=0.53, feet=0.99, grow=1.0, rot=8), snake=HANG33, stext='……いい、かたちだね')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS33):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; SNAKE30[0] = g.pop('snake', None)
        DOLLS31[:] = g.pop('dolls', []); ROOF31[0] = 1.0; POSE32[0] = g.pop('pose', {})
        im = compose33(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep33_sheet.png')); print('ok')
