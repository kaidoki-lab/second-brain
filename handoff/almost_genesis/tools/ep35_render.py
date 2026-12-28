"""35話目「いえ」の絵（岩かげ → 家）。29話目の ep29_render.py（アダモ、イブル、セッツ）を使う
使い方: python ep35_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  岩かげの背くらべのきず（セッツが大きくなった）→ 雨もり「……つめたい」→ アダモの枝の家「いえ、つくる！」がたおれる
  → セッツが石をつむ → イブルが花、家ができる「……いえ！」→ 夜、家の中（まろさんの絵）で3人「……あったかいね」、セッツが新しいきず
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep29_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
KID_H['Z'] = 0.32                                                       # セッツはぐんと大きく（29話 0.24 → 35話 0.32）
HOUSE35 = Image.open(os.path.join(PARTS, 'prop_house.png')).convert('RGBA')        # P-04（2026-12-27）
HOUSE_IN = Image.open(os.path.join(PARTS, 'bg_house_inside.png')).convert('RGB')   # 家の中（まろさんの絵、2026-12-27）
WALL35 = Image.open(os.path.join(PARTS, 'prop_cave_wall.png')).convert('RGBA')   # P-04b 岩かげの口をふさぐ石のかべ（2026-12-28）
STONE35 = HOUSE35.crop((150, 640, 330, 800))                                # はこぶ石（家の絵の石を1つ）
ZW = (1.4, 0.52, 0.80)                                                  # 引いた画（岩かげの外）
ZK = ZW[0] / ZR14[0]                                                    # 引いた画では、セッツも小さく

def put_house(im, x=0.80, feet=0.96, w=0.66, build=1.0, flowers=True):
    """build 0〜1：下からつみあがる"""
    if build <= 0: return
    k = FW * w / HOUSE35.width; h = int(HOUSE35.height * k); img = HOUSE35.resize((int(FW * w), h), Image.LANCZOS)
    a = np.array(img)
    if not flowers: a[int(h * 0.40):int(h * 0.56), int(img.width * 0.27):int(img.width * 0.55), 3] = 0   # 花の場所は、まだ何もない（あとでイブルがかざる）
    if build < 1:
        cut = int(h * (1 - build)); a[:cut, :, 3] = 0
    im.alpha_composite(Image.fromarray(a), (int(FW * x - img.width / 2), int(FH * feet - h)))
RIM35 = [(0, 1430), (40, 1372), (100, 1290), (160, 1216), (260, 1152), (340, 1124), (440, 1112), (600, 1110), (760, 1140), (860, 1142), (950, 1126)]   # 岩かげのくぼみの口の上のふち（ZW の画面の px、cave_wide_ref から）
LIP35, WALL_X1 = 1696, 950                                             # くぼみの口の下（岩の下のふち）、かべの右はし
def put_wall35(im, build=1.0, flowers=True, **_):
    """岩かげを使った家：P-04b の石のかべを、くぼみの口の形にぴったり合わせてはめる（まろさん「岩影にぴったりにできない？」）。
    かべの絵を縦に1列ずつのばして、かべの上のふちを岩の口のふちに、下を岩の下のふちに合わせる。build は下からつみあがる"""
    if build <= 0: return
    W = WALL_X1; k = W / WALL35.width; h = int(WALL35.height * k); a = np.array(WALL35.resize((W, h), Image.LANCZOS)).astype(np.float32)
    if not flowers: a[int(h * 0.25):int(h * 0.49), int(W * 0.18):int(W * 0.53), 3] = 0   # 花はあとでイブルがかざる
    al = a[..., 3] > 128; tw = np.array([np.argmax(al[:, u]) if al[:, u].any() else h - 1 for u in range(W)])
    bw = np.array([h - 1 - np.argmax(al[::-1, u]) if al[:, u].any() else h - 1 for u in range(W)])
    xs = np.arange(W); top = np.interp(xs, [p[0] for p in RIM35], [p[1] for p in RIM35]) + 8   # 岩のふちの線は見せる
    y0 = int(top.min()); H = LIP35 - y0; yy = np.arange(y0, LIP35)[:, None]
    t = (yy - top[None, :]) / (LIP35 - top[None, :])                    # 0＝岩のふち、1＝下
    src = np.clip(tw[None, :] + t * (bw - tw)[None, :], 0, h - 1).astype(int)
    out = a[src, xs[None, :]]; out[..., 3] *= (t >= 0)
    if build < 1: out[..., 3] *= (yy >= LIP35 - build * (LIP35 - top[None, :]))
    im.alpha_composite(Image.fromarray(out.clip(0, 255).astype(np.uint8)), (0, y0))
def put_cave_house(im, x=0.50, feet=0.95, w=0.92, build=1.0, flowers=True):
    """岩かげを使った家：岩のくぼみの口に、家の絵の石のかべ（入り口と窓）だけをはめる（屋根は岩）"""
    if build <= 0: return
    wall = HOUSE35.crop((0, int(HOUSE35.height * 0.50), HOUSE35.width, HOUSE35.height)).resize((HOUSE35.width, int(HOUSE35.height * 0.50 * 1.6)), Image.LANCZOS)
    k = FW * w / wall.width; h = int(wall.height * k); img = wall.resize((int(FW * w), h), Image.LANCZOS); a = np.array(img)
    if not flowers: a[:int(h * 0.27), int(img.width * 0.27):int(img.width * 0.55), 3] = 0
    if build < 1: a[:int(h * (1 - build)), :, 3] = 0
    ox, oy = int(FW * x - img.width / 2), int(FH * feet - h)
    yy, xx = np.mgrid[0:h, 0:img.width]; ex, ey, rx, ry = ARCH                 # 岩のくぼみの口の形（だ円）にきりぬく
    inside = (((xx + ox) / FW - ex) / rx) ** 2 + (((yy + oy) / FH - ey) / ry) ** 2 < 1
    a[..., 3] = (a[..., 3] * inside).astype(np.uint8)
    im.alpha_composite(Image.fromarray(a), (ox, oy))
ARCH = (0.56, 0.97, 0.50, 0.40)                                         # くぼみの口（画面の割合：まん中 x, y、半径 x, y）
def put_stone(im, x, y, w=0.12, rot=0.0):
    k = FW * w / STONE35.width; s = STONE35.resize((int(STONE35.width * k), int(STONE35.height * k)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(s, (int(FW * x - s.width / 2), int(FH * y - s.height / 2)))
def put_marks(im, x, feet, hs, new=None):
    """背くらべのきず（岩に刻んだ短い線）。hs：背の高さ（画面の割合）"""
    d = ImageDraw.Draw(im)
    for h in hs:
        y = FH * (feet - h); d.line((FW * (x - 0.035), y, FW * (x + 0.035), y + 2), fill=(70, 40, 30, 230), width=max(2, int(FW * 0.006)))
    if new is not None:
        y = FH * (feet - new); d.line((FW * (x - 0.04), y, FW * (x + 0.04), y + 2), fill=(250, 235, 200, 255), width=max(3, int(FW * 0.008)))
def put_sticks(im, x, feet, fall=0.0):
    """アダモの枝の家（3本の枝を立てる）。fall 0〜1：ばさっとたおれる"""
    d = ImageDraw.Draw(im); L = FH * 0.20
    for i, a0 in enumerate((-22, 0, 22)):
        a = math.radians(a0 + (70 + 15 * i) * fall * (1 if i != 1 else -1)); bx = FW * (x + (i - 1) * 0.07 * (1 - fall) + (i - 1) * 0.10 * fall)
        by = FH * feet; tx = bx + L * math.sin(a) * (1 if i == 1 else 0.6); ty = by - L * math.cos(a)
        d.line((bx, by, tx, ty), fill=(110, 70, 40, 255), width=int(FW * 0.012))
def put_rain(im, t=0.0, a=1.0, box=None):
    if a <= 0: return
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L); rng = np.random.default_rng(int(t * 24) % 50)
    for _ in range(140):
        x, y = rng.random() * FW, rng.random() * FH
        if box and box[0] < x / FW < box[2] and box[1] < y / FH < box[3]: continue
        d.line((x, y, x - FW * 0.006, y + FH * 0.03), fill=(210, 225, 245, int(170 * a)), width=3)
    im.alpha_composite(L)
def put_drop(im, x, y, r=0.02):
    d = ImageDraw.Draw(im); R = FW * r
    d.ellipse((FW * x - R * 0.7, FH * y - R, FW * x + R * 0.7, FH * y + R), fill=(190, 225, 250, 235), outline=(90, 130, 170, 255), width=2)

def chars_only(g):
    """アダモとイブル（とセッツ）だけをぬき出す：キャラありとキャラなしの画の差"""
    full = compose29(**g).convert('RGBA'); keep = list(LAST)
    g2 = dict(g, kids={}, eve_kw=dict(g['eve_kw'], dx=3.0), adamo_kw=dict(g['adamo_kw'], dx=3.0)); g2.pop('etext', None); g2.pop('atext', None)
    empty = compose29(**g2).convert('RGBA'); LAST[:] = keep
    dif = np.abs(np.asarray(full, int)[..., :3] - np.asarray(empty, int)[..., :3]).sum(-1) > 26
    m = Image.fromarray((dif * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(3))
    return full, m, empty
def compose_inside(g, night=1.0, marks=None, t=1.0):
    """家の中：キャラを家の中の絵に重ねる。夜は暗く、まんなかにあたたかい光"""
    full, m, _ = chars_only(g)
    bg = np.array(HOUSE_IN).astype(np.float32)
    if night > 0:
        bg = bg * (1 - 0.55 * night) + np.array([20, 22, 40]) * 0.55 * night
        yy, xx = np.mgrid[0:FH, 0:FW]; w = np.exp(-(((xx - FW * 0.5) / (FW * 0.45)) ** 2 + ((yy - FH * 0.78) / (FH * 0.25)) ** 2)) * night
        bg = bg + w[..., None] * np.array([90, 55, 20])
        wx, wy = FW * 0.785, FH * 0.45                                  # 窓の外は夜（青く）
        wm = (np.hypot(xx - wx, (yy - wy) * 0.8) < FW * 0.05) & (bg.mean(2) > 150)
        bg[wm] = [40, 55, 95]
    out = Image.fromarray(bg.clip(0, 255).astype(np.uint8)).convert('RGBA')
    if marks: put_marks(out, *marks)
    out.paste(full, (0, 0), m)
    return out

def compose35(scene='cave', house=None, sticks=None, stone=None, marks=None, rain=0.0, drop=None, t=1.0, **g):
    if scene == 'inside': return compose_inside(g, marks=marks, t=t)
    if house:                                                           # 家はキャラのうしろ（キャラだけぬいて、家の上に重ねる）
        house = dict(house); cave = house.pop('cave', False); wall = house.pop('wall', True)   # 岩かげを使う家（P-04b）がふつう（まろさん「岩かげを使う家」）
        full, m, im = chars_only(g); (put_cave_house if cave else put_wall35 if wall else put_house)(im, **house); im.paste(full, (0, 0), m)
    else: im = compose29(**g).convert('RGBA')
    if marks: put_marks(im, *marks)
    if sticks: put_sticks(im, *sticks)
    if stone: put_stone(im, *stone)
    if drop: put_drop(im, *drop)
    put_rain(im, t, rain, box=(0.0, 0.40, 1.0, 1.0) if scene == 'cave' else None)
    return im

# ---- 35話目の静止画 ----（背くらべのきずは、まろさん「背比べいらないや」でやめた。put_marks はのこす）
G35 = dict(t=1.0, glow=0.0, mood='heijou')
HS = [0.15, 0.175, 0.208, 0.23, 0.24, 0.27, 0.30]                      # これまでの背（27話より前は小さく）
Z35 = dict(x=0.74, feet=0.975)
MK = (0.86, 0.975, HS)
ZW35 = dict(x=0.22, feet=0.975, k=ZK)
SIT = dict(**SIT_E)
BEATS35 = [
  ('1 おおきくなった', dict(kids=dict(Z=dict(Z35, pose=dict(head=-6))), zoom=ZR14, eve_kw=E('futsu', **SIT), adamo_kw=A('futsu'), **G35)),
  ('2 つめたい', dict(kids=dict(Z=Z35), rain=1.0, drop=(0.27, 0.66), zoom=ZR14, eve_kw=E('futsu', **SIT), adamo_kw=A('konwaku'), atext='……つめたい', **G35)),
  ('3 いえ、つくる！', dict(scene='out', kids=dict(Z=ZW35), sticks=(0.80, 0.95), zoom=ZW, eve_kw=E('futsu', dx=0.0), adamo_kw=A('oowarai', dx=-0.06), atext='いえ、つくる！', **G35)),
  ('3b ばさっ', dict(scene='out', kids=dict(Z=ZW35), sticks=(0.80, 0.95, 1.0), zoom=ZW, eve_kw=E('odoroki', dx=0.0), adamo_kw=A('odoroki', dx=-0.06), **G35)),
  ('4 セッツがつむ', dict(scene='out', kids=dict(Z=dict(ZW35, x=0.66, pose=dict(armL=150, armR=150))), stone=(0.66, 0.70, 0.14), house=dict(build=0.45, flowers=False), zoom=ZW, eve_kw=E('odoroki'), adamo_kw=A('odoroki', dx=-0.06), **G35)),
  ('5 いえ！', dict(scene='out', kids=dict(Z=dict(ZW35, x=0.14)), house=dict(build=1.0), zoom=ZW, eve_kw=E('uttori'), adamo_kw=A('oowarai', dx=0.24), atext='……いえ！', **G35)),
  ('6 あったかいね', dict(scene='inside', kids=dict(Z=dict(Z35, x=0.76, pose=dict(face='warai', head=-6))), zoom=ZR14, eve_kw=E('uttori', **SIT), adamo_kw=A('futsu', **SIT), etext='……あったかいね', **G35)),
]

REF = '--ref' in sys.argv                                              # 依頼用：キャラなしの引いた画
if __name__ == '__main__' and REF:
    os.makedirs(OUT, exist_ok=True); set14(D=DOLLHEAD, NI=0.0, MO=1.0)
    compose29(kids={}, zoom=ZW, eve_kw=E('futsu', dx=3.0), adamo_kw=A('futsu', dx=3.0), **G35).convert('RGB').save(os.path.join(OUT, 'cave_ref.png')); print('ok'); sys.exit()
CMP = '--cmp' in sys.argv                                              # 家の大きさ・形をくらべる
if __name__ == '__main__' and CMP:
    os.makedirs(OUT, exist_ok=True); g5 = dict(BEATS35[5][1], adamo_kw=A('oowarai', dx=-0.04)); outs = []
    for name, hs in (('A 今', dict(build=1.0)), ('B 大きく', dict(build=1.0, x=0.74, w=0.92, feet=0.97)), ('C 岩かげを使う', dict(build=1.0, cave=True, x=0.58, w=1.02, feet=0.95))):
        set14(D=DOLLHEAD, NI=0.0, MO=1.0); outs.append((name, compose35(**dict(g5, house=hs)).convert('RGB')))
    tw, th = FW // 3, FH // 3; sheet = Image.new('RGB', (3 * tw + 40, th + 50), (40, 40, 46)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(FONT, 22)
    for k, (name, im) in enumerate(outs): x = 10 + k * (tw + 10); d.text((x, 8), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, 40))
    sheet.save(os.path.join(OUT, 'ep35_house_cmp.png')); print('ok'); sys.exit()
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS35):
        if sel is not None and k not in sel: continue
        set14(D=DOLLHEAD, NI=0.0, MO=1.0)
        im = compose35(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep35_sheet.png')); print('ok')
