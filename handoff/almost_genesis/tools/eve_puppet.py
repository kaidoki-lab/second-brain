"""イヴルの人形（部品を関節でつないで、表情と前髪をのせる）。adamo_puppet.py と同じ形で使う。
  from eve_puppet import eve
  im, anchors = eve(parts_dir, expr='futsu', armR=(-6,4,0), armL=(-6,4,0), hand='hand_open', handL=None,
                    legR=(0,0,0), legL=(0,0,0), tilt=0)
  anchors：'mouth'（口の位置）、'top'（頭の花の先）、'feet'（足の裏）、'cx'（体の中心のx）
数値は HANDOFF の「測った数値」と tools/eve_rig_test.py（全身図 1086x1448 の座標、胴体0.57倍、頭0.68倍、腕0.6倍、
脚0.72倍で太ももとすねは横だけ0.45倍、足0.5倍。子の部品は親の後ろ）。表情は頭の座標で中心(442,465)・半径155。
前髪：ふだん・わるだくみ・うっとりは下ろした前髪、驚き・怒り・あきれは上げた前髪（tools/eve_face_test.py と同じ）。
"""
import os, math
from PIL import Image

J = {0: ((133, 55), (131, 386)), 1: ((60, 30), (62, 292)), 2: ((117, 161), None), 3: ((98, 173), None), 4: ((73, 164), None),
     5: ((130, 25), (129, 423)), 6: ((60, 25), (69, 416)), 7: ((138, 237), None)}
FILES = ['arm_upper', 'arm_fore', 'hand_open', 'hand_fist', 'hand_point', 'leg_thigh', 'leg_shin', 'foot']
HAND = {'hand_open': 2, 'hand_fist': 3, 'hand_point': 4}
S, HS, K, KL, FK, LSX = 0.57, 0.68, 0.6, 0.72, 0.5, 0.45
TJ = {'shL': (62, 195), 'shR': (456, 195), 'hipL': (128, 665), 'hipR': (387, 665)}
FACE_C, FACE_R = (442, 465), 155
BANG_DOWN = ('futsu', 'warudakumi', 'uttori')
O = 200
COAT_W, COAT_SHY = 245, 265 / 1159   # コートのはば（この絵の座標）と、肩の高さ（コートの絵の高さに対する割合）
_cache = {}

def _load(parts):
    if parts in _cache: return _cache[parts]
    P = [Image.open(os.path.join(parts, f'eve_R_{n}.png')).convert('RGBA') for n in FILES]
    head = Image.open(os.path.join(parts, 'eve_head.png')).convert('RGBA')
    tor = Image.open(os.path.join(parts, 'eve_torso.png')).convert('RGBA')
    BD = Image.open(os.path.join(parts, 'eve_bang_down.png')).convert('RGBA'); BU = Image.open(os.path.join(parts, 'eve_bang_up.png')).convert('RGBA')
    F = {f[9:-4]: Image.open(os.path.join(parts, f)).convert('RGBA') for f in os.listdir(parts) if f.startswith('eve_face_')}
    _cache[parts] = (P, head, tor, BD, BU, F); return _cache[parts]

def _face_head(parts, expr):
    P, head, tor, BD, BU, F = _load(parts)
    c = head.copy()
    if expr in F:
        f = F[expr]; k = FACE_R / (f.width / 2); f = f.resize((int(f.width * k), int(f.height * k)), Image.LANCZOS)
        c.alpha_composite(f, (int(FACE_C[0] - f.width / 2), int(FACE_C[1] - f.height / 2)))
    if expr in BANG_DOWN:
        b = BD.resize((int(BD.width * .85), int(BD.height * .85)), Image.LANCZOS); c.alpha_composite(b, (int(400 - 218 * .85), int(300 - 6 * .85)))
    else:
        b = BU.resize((int(BU.width * .8), int(BU.height * .8)), Image.LANCZOS); c.alpha_composite(b, (int(315 - 262 * .8), int(285 - 4 * .8)))
    return c

def eve(parts, expr='futsu', armR=(-6, 4, 0), armL=(-6, 4, 0), hand='hand_open', handL=None,
        legR=(0, 0, 0), legL=(0, 0, 0), tilt=0, coat=None, front=False):
    """coat：8話目のコート（透過PNGの Image）。胴体の上、頭の下に重ねる
    front：腕を頭の前に描く（12話目、自分の手で顔をかくす。2026-12-16 まろさん「もともとある2本の手」）"""
    P, head, tor, BD, BU, F = _load(parts)
    def rend(i, m, k):
        im = P[i]; (tx, ty), b = J[i]
        sx = LSX if i in (5, 6) else 1.0
        if m: im = im.transpose(Image.FLIP_LEFT_RIGHT); tx = im.width - tx; b = (im.width - b[0], b[1]) if b else None
        im = im.resize((max(1, int(im.width * k * sx)), max(1, int(im.height * k))))
        return im, (tx * k * sx, ty * k), (b[0] * k * sx, b[1] * k) if b else None
    def chain(ids, piv, angs, m, k):
        out = []; t = 0
        for i, a in zip(ids, angs):
            t += a; im, (tx, ty), b = rend(i, m, FK if i == 7 else k)
            D = int(2 * math.hypot(*im.size)) + 4; big = Image.new('RGBA', (D, D)); big.paste(im, (int(D / 2 - tx), int(D / 2 - ty)))
            big = big.rotate(t, resample=Image.BICUBIC, center=(D / 2, D / 2)); out.append((big, (int(piv[0] - D / 2), int(piv[1] - D / 2))))
            if b:
                r = math.radians(-t); vx, vy = b[0] - tx, b[1] - ty
                piv = (piv[0] + vx * math.cos(r) - vy * math.sin(r), piv[1] + vx * math.sin(r) + vy * math.cos(r))
        return out[::-1]   # 子は親の後ろ
    W, H = 1086, 1448; can = Image.new('RGBA', (W + 2 * O, H + 2 * O))
    tx = 533 - 258 * S + O; ty = 430 - 200 * S + O
    T = tor.resize((int(tor.width * S), int(tor.height * S)), Image.LANCZOS)
    J2 = lambda k: (tx + TJ[k][0] * S, ty + TJ[k][1] * S)
    h1, h2 = HAND[hand], HAND[handL or hand]
    for big, p in chain([5, 6, 7], J2('hipL'), legR, False, KL) + chain([5, 6, 7], J2('hipR'), [-a for a in legL], True, KL): can.alpha_composite(big, p)
    for big, p in chain([0, 1, h1], J2('shL'), armR, False, K) + chain([0, 1, h2], J2('shR'), [-a for a in armL], True, K): can.alpha_composite(big, p)
    can.alpha_composite(T, (int(tx), int(ty)))
    if coat is not None:   # 8話目「ふく」：コートの肩（絵の上から COAT_SHY の高さ）を、イヴルの肩の高さにそろえる（2026-12-14 まろさん「右で、かたのいちあわせて」）
        cw = int(COAT_W); cc = coat.resize((cw, int(coat.height * cw / coat.width)), Image.LANCZOS)
        can.alpha_composite(cc, (int(tx + 258 * S - cw / 2), int(J2('shL')[1] - cc.height * COAT_SHY)))
        # 腕のつけ根はコートの上に（2026-12-14 まろさん「腕の付け根をコートの上にしてほしい」）：腕をもう一度、コートの上に描く
        for big, p in chain([0, 1, h1], J2('shL'), armR, False, K) + chain([0, 1, h2], J2('shR'), [-a for a in armL], True, K): can.alpha_composite(big, p)
    hd = _face_head(parts, expr); Hd = hd.resize((int(hd.width * HS), int(hd.height * HS)), Image.LANCZOS)
    nx, ny = tx + 258 * S, ty + 8 * S + 12
    D = int(2 * math.hypot(*Hd.size)); big = Image.new('RGBA', (D, D)); big.paste(Hd, (int(D / 2 - 440 * HS), int(D / 2 - 575 * HS)))
    big = big.rotate(tilt, resample=Image.BICUBIC, center=(D / 2, D / 2)); can.alpha_composite(big, (int(nx - D / 2), int(ny - D / 2)))
    if front:
        for big, p in chain([0, 1, h1], J2('shL'), armR, False, K) + chain([0, 1, h2], J2('shR'), [-a for a in armL], True, K): can.alpha_composite(big, p)
    def hand_at(piv, angs, m, hi):
        """手の真ん中の位置（12話目以降：手に物を持たせるのに使う）"""
        t = 0
        for i, a in zip([0, 1], angs[:2]):
            t += a; im, (tx, ty), b = rend(i, m, K); r = math.radians(-t); vx, vy = b[0] - tx, b[1] - ty
            piv = (piv[0] + vx * math.cos(r) - vy * math.sin(r), piv[1] + vx * math.sin(r) + vy * math.cos(r))
        t += angs[2]; im, (tx, ty), _ = rend(hi, m, K); r = math.radians(-t); vx, vy = im.width / 2 - tx, im.height / 2 - ty
        return (piv[0] + vx * math.cos(r) - vy * math.sin(r), piv[1] + vx * math.sin(r) + vy * math.cos(r))
    hR = hand_at(J2('shL'), armR, False, h1); hL = hand_at(J2('shR'), [-a for a in armL], True, h2)
    bb = can.getbbox()
    mouth = (nx + (FACE_C[0] - 440) * HS, ny + (FACE_C[1] + FACE_R * 0.45 - 575) * HS)
    return can, {'mouth': mouth, 'top': bb[1], 'feet': bb[3], 'cx': nx, 'handR': hR, 'handL': hL}
