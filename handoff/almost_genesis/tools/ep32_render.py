"""32話目「さびしさ」の絵（屋根の下のまちの中）。31話目の ep31_render.py を使う。カインコはこの回から大人（tools/kainko_adult_doll.py）
使い方: python ep32_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  泥人形3体が石をはこぶ → 大人のカインコ「……おはよう」、人形は通りすぎる → 夜、年をとった羊のとなり「……ねえ」
  → 泥で小さな顔をつくる、古いログの再生（18話：カブをわたすとイブルがわらった）→ 泥の顔がくずれる
  → 屋根のすきまからヘビ「さびしいの？」→ ヘビ「じゃあ、つくれば？ ……きみの、すきなかたちで」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep31_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
sys.path.insert(0, HERE)
from kainko_adult_doll import doll2
KID_H['K'] = 0.44                                                       # 大人のカインコ（子どものとき 0.32）
POSE32 = [dict()]                                                       # doll2 の引数（face, armL, elbowL, handL ...）
_KA = {}
def kain_img(dark):
    k = repr(sorted(POSE32[0].items()))
    if k not in _KA: _KA[k] = doll2(PARTS, **POSE32[0])
    return _KA[k]
MEM = Image.open(os.path.join(HERE, '..', 'assets', 'memory_src', 'ep18_hug.png')).convert('RGB')

OLD = [0.0]                                                             # 羊の年（0〜1：毛が白っぽく、少しやせる）
_SH0 = SHEEP
def sheep_old(u):
    a = np.array(_SH0).astype(np.float32); g = a[..., :3].mean(-1, keepdims=True)
    a[..., :3] = a[..., :3] * (1 - 0.7 * u) + (g * 0.35 + 165) * 0.7 * u
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

BG_IN = Image.open(os.path.join(PARTS, 'bg_town_inside.png')).convert('RGB')     # R-04 屋根の下のまち（2026-12-27）
_BGI = {}
def put_inside(bg=None, night=0.0):
    """屋根の下のまち（R-04 の絵）。夜は暗く、青っぽく。さしこむ光は絵の中にある"""
    k = (FW, round(night, 2))
    if k not in _BGI:
        a = np.array(BG_IN.resize((FW, FH), Image.LANCZOS)).astype(np.float32)
        if night > 0:
            g = a.mean(2, keepdims=True); a = a * (1 - 0.5 * night) + g * 0.5 * night
            a = a * (1 - 0.72 * night) + np.array([10, 12, 24]) * 0.72 * night
        _BGI[k] = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    return _BGI[k].copy()
SHAFTS = ((0.22, 0.6), (0.47, 1.0), (0.78, 0.7))                        # すきまの光（x、強さ）
def put_shafts(im, a=1.0):
    if a <= 0: return
    L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L)
    for x, s in SHAFTS:
        d.polygon([(FW * (x - 0.012), FH * 0.10), (FW * (x + 0.012), FH * 0.10), (FW * (x + 0.10), FH * 0.97), (FW * (x - 0.02), FH * 0.97)], fill=int(70 * s))
        d.ellipse((FW * (x - 0.03), FH * 0.95, FW * (x + 0.11), FH * 0.99), fill=int(90 * s))
    L = L.filter(ImageFilter.GaussianBlur(FW * 0.012)); al = (np.asarray(L).astype(float) * a).astype(np.uint8)
    W = Image.new('RGBA', im.size, (255, 236, 190, 255)); W.putalpha(Image.fromarray(al)); im.alpha_composite(W)

_FACE = None
def mud_face(u=1.0, crumble=0.0):
    """手の中の小さな泥の顔（人形の頭を切った絵）。u：こねて形になる、crumble：くずれて下へ落ちる"""
    global _FACE
    if _FACE is None: _FACE = MUD.crop((0, 0, MUD.width, int(MUD.height * 0.42)))
    src = _FACE.copy()
    if u < 1:                                                           # こねている途中：目の光はなく、ぼんやり
        src = src.filter(ImageFilter.GaussianBlur(int(30 * (1 - u))))
    return src
def put_face(im, x, y, w, u=1.0, crumble=0.0):
    if w <= 0: return
    src = mud_face(u); k = FW * w / src.width; img = src.resize((int(src.width * k), int(src.height * k)), Image.LANCZOS)
    if crumble <= 0: im.alpha_composite(img, (int(FW * x - img.width / 2), int(FH * y - img.height / 2))); return
    rng = np.random.default_rng(5); n = 5; cw = img.width // n; ch = img.height // 3
    for i in range(n):
        for j in range(3):
            p = img.crop((i * cw, j * ch, (i + 1) * cw, (j + 1) * ch))
            dx = (i - n / 2) * 4 * crumble; dy = FH * 0.10 * crumble ** 1.6 * (0.3 + 0.4 * j + 0.6 * rng.random())
            p = p.rotate(rng.uniform(-60, 60) * crumble, expand=True)
            al = np.array(p); al[..., 3] = (al[..., 3] * max(0, 1 - crumble * 0.3)).astype(np.uint8)
            im.alpha_composite(Image.fromarray(al), (int(FW * x - img.width / 2 + i * cw + dx), int(FH * y - img.height / 2 + j * ch + dy)))

def put_memory(im, a=1.0, t=0.0):
    """古いログの再生（18話）を、画面の上にうすくかさねる"""
    if a <= 0: return im
    m = replay_look(MEM.resize((FW, FH), Image.LANCZOS), t=t, n=18).convert('RGBA')
    al = np.array(m); al[..., 3] = int(255 * a); return Image.alpha_composite(im, Image.fromarray(al))

def compose32(kids, sheep=None, ktext=None, stext=None, night=0.0, shafts=1.0, face=None, mem=0.0, old=0.6, tag=1.0, t=1.0):
    setup23(kids, sheep, None)
    FIELD[0] = 0.0; SPROUTS[:] = []; DOLL_ON[0] = False
    set14(D=dict(doll=None), NI=0.0, MO=0.0); ROCK_ON[0] = False
    globals()['SHEEP'] = sheep_old(old)
    im = put_inside(_bg26(), night)
    sk = {k: v for k, v in SHEEP17.items() if k not in ('back', 'front', 'far', 'out')}
    DOLL_IN[0] = False; put_dolls(im)
    if SHEEP17: put_sheep(im, **sk)
    KID_IMG['K'] = kain_img(0)
    if 'K' in KIDS: put_kid(im, 'K', **KIDS['K'])
    KID_IMG['K'] = _K0
    if face: put_face(im, *face)
    put_snake30(im)
    globals()['SHEEP'] = _SH0
    name_tag(im, tag)
    if ktext:
        (m, top) = KID_LAST['K']; KID_LAST['K'] = (m, top - FH * 0.02); kid_balloon(im, 'K', ktext)
    if stext and SNAKE_LAST[0]:
        (mx, my), top = SNAKE_LAST[0]; balloon(im, stext, (min(max(mx, FW * 0.30), FW * 0.70), my), FH * 0.38, size=min(0.06, 0.80 / len(stext)))
    im = put_memory(im, mem, t)
    return im

# ---- 32話目の静止画 ----
K32 = dict(x=0.40, feet=0.95)
SH32 = dict(x=0.74, feet=0.95, flip=False, k=0.95)
SH_WALK1 = dict(x=0.64, feet=0.80, flip=True, k=0.75, rot=-3)          # 昼は羊がまちの中をぶらぶら歩きまわる（まろさん「羊をもっとぶらぶらうごかしてほしい」「昼だけ歩きまわる」）
SH_WALK2 = dict(x=0.84, feet=0.86, flip=False, k=0.85, rot=4)
SIT_SH = dict(x=0.66, feet=0.955, flip=False, k=0.95, rot=0, sy=0.80)                  # ねている羊
DL = lambda x, feet=0.97, **k: dict(dict(x=x, feet=feet, h=0.12), **k)
# 泥人形は数をふやして、まちの中を歩きまわる（まろさん「泥人形も数をふやして歩き回らせて」）。奥ほど小さく
D_WORK = [DL(0.80, rot=4), DL(0.14, feet=0.975, h=0.115, rot=-4), DL(0.60, feet=0.99, h=0.125, rot=3),
          DL(0.62, feet=0.69, h=0.072, rot=-3), DL(0.92, feet=0.71, h=0.075, rot=4), DL(0.06, feet=0.73, h=0.078, rot=-4), DL(0.76, feet=0.80, h=0.09, rot=3)]
D_PASS = [DL(0.60, rot=6), DL(0.88, feet=0.975, h=0.115, rot=4), DL(0.14, feet=0.985, h=0.115, rot=-3),
          DL(0.66, feet=0.69, h=0.072, rot=4), DL(0.92, feet=0.71, h=0.075, rot=-3), DL(0.74, feet=0.80, h=0.088, rot=4), DL(0.07, feet=0.76, h=0.082, rot=-4)]
D_NIGHT = [DL(0.14, feet=0.975, h=0.115, rot=-3), DL(0.86, feet=0.985, h=0.115, rot=4),
           DL(0.68, feet=0.69, h=0.072, rot=4), DL(0.92, feet=0.72, h=0.077, rot=-3), DL(0.08, feet=0.74, h=0.08, rot=3), DL(0.80, feet=0.80, h=0.088, rot=-4)]   # 夜も止まらずに歩く
HOLD = dict(armL=10, elbowL=95, armR=10, elbowR=95)                     # 両手を体の前に
HANG = dict(pts=SN(0.68, 0.50, [(0.685, 0.54), (0.715, 0.555), (0.74, 0.52), (0.745, 0.45), (0.74, 0.35), (0.73, 0.23), (0.72, 0.10), (0.71, -0.04)]), expr='futsu')   # 14話目と同じ、天井からぶらさがる形
HANG2 = dict(HANG, expr='warudakumi', tongue=0.6)
BEATS32 = [
  ('1 屋根の下', dict(kids=dict(K=dict(K32, x=0.30)), pose=dict(), sheep=SH_WALK1, dolls=D_WORK)),
  ('2 おはよう', dict(kids=dict(K=dict(K32, x=0.36)), pose=dict(face='warai', armR=60, elbowR=60, handR='open'), sheep=SH_WALK2, dolls=D_PASS, ktext='……おはよう')),
  ('3 ねえ', dict(kids=dict(K=dict(K32, x=0.42)), pose=dict(face='kanashii', armL=5, elbowL=40, armR=5, elbowR=40), sheep=SIT_SH, dolls=D_NIGHT, night=1.0, ktext='……ねえ')),
  ('4 泥の顔', dict(kids=dict(K=dict(K32, x=0.42)), pose=dict(HOLD, face='futsu'), sheep=SIT_SH, dolls=D_NIGHT, night=1.0, face=(0.425, 0.705, 0.11))),
  ('4b 再生', dict(kids=dict(K=dict(K32, x=0.42)), pose=dict(HOLD, face='futsu'), sheep=SIT_SH, dolls=D_NIGHT, night=1.0, face=(0.425, 0.705, 0.11), mem=0.55)),
  ('5 くずれる', dict(kids=dict(K=dict(K32, x=0.42)), pose=dict(HOLD, face='kanashii', handL='open', handR='open'), sheep=SIT_SH, dolls=D_NIGHT, night=1.0, face=(0.425, 0.705, 0.11, 1.0, 0.7))),
  ('6 さびしいの？', dict(kids=dict(K=dict(K32, x=0.42)), pose=dict(face='odoroki'), sheep=SIT_SH, dolls=D_NIGHT, night=1.0, snake=HANG, stext='さびしいの？')),
  ('7 すきなかたち', dict(kids=dict(K=dict(K32, x=0.42)), pose=dict(face='kanashii'), sheep=SIT_SH, dolls=D_NIGHT, night=1.0, snake=HANG2, stext='……きみの、すきなかたちで')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS32):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = NST; HELD26[0] = None; WALL[0] = 0.0; SNAKE30[0] = g.pop('snake', None)
        DOLLS31[:] = g.pop('dolls', []); ROOF31[0] = 1.0; POSE32[0] = g.pop('pose', {})
        im = compose32(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep32_sheet.png')); print('ok')
