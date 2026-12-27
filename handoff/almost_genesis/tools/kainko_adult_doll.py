"""大人のカインコ（32話から）を部品から組む。parts/kainko2_*.png（tools/cut_kainko_adult.py で部品シート v2 から切る）
doll2(parts, face='futsu', armL=0, armR=0, handL='open', handR='open', head=0) → RGBA（足が下のはし）
  位置はシートの全身図（parts/kainko2_fullbody.png）に合わせてある。座標は全身図のあるシートのピクセル（左上が 0,0）
  armL / armR：腕の角度（0 で全身図と同じ、+ で外へ上げる）。armL は画面の左の腕。head：体ごと少しかたむける
"""
import os, math
from PIL import Image
_C = {}
def _p(parts, n):
    k = (parts, n)
    if k not in _C: _C[k] = Image.open(os.path.join(parts, f'kainko2_{n}.png')).convert('RGBA')
    return _C[k]
def _sc(im, k): return im if k == 1 else im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
W, H = 560, 1000
PORT = (265, 330); FACE_K = 1.27; HAND_K = 1.28
LEG_SX, ARM_SX = 1.45, 1.4                                              # 足と腕は、全身図より細く描かれているので横にふとらせる
LEG = {'l': (117, 612), 'r': (262, 612)}; FOOT = {'l': (78, 848), 'r': (267, 848)}
ARM = {'l': ((72, 12), (72, 392)), 'r': ((93, 12), (455, 392))}         # (部品の肩の点, 全身図の肩の点)
HAND = {'l': (66, 660), 'r': (462, 660)}
SHO = {'l': (22, 221), 'r': (350, 218)}
BODY = (90, 54)
def doll2(parts, face='futsu', armL=0.0, armR=0.0, handL='open', handR='open', head=0.0, pad=260):
    c = Image.new('RGBA', (W + pad * 2, H + pad)); O = (pad, pad)
    at = lambda im, x, y: c.alpha_composite(im, (int(O[0] + x), int(O[1] + y)))
    def wide(im, k): return im.resize((int(im.width * k), im.height), Image.LANCZOS)
    for s in 'lr':
        lg = _p(parts, 'leg_' + s); lw = wide(lg, LEG_SX); at(lw, LEG[s][0] + lg.width / 2 - lw.width / 2, LEG[s][1])
    for s in 'lr': at(_p(parts, 'foot_' + s), *FOOT[s])
    for s, ang, hand in (('l', armL, handL), ('r', armR, handR)):
        a0 = _p(parts, 'arm_' + s); a = wide(a0, ARM_SX); hd = _sc(_p(parts, f'hand_{s}_{hand}'), HAND_K)
        (ax, ay), (tx, ty) = ARM[s]; ax *= ARM_SX; hx, hy = HAND[s]
        R = 700; L = Image.new('RGBA', (R * 2, R * 2))                    # 肩の点がまん中
        L.alpha_composite(a, (int(R - ax), int(R - ay)))
        L.alpha_composite(hd, (int(R + hx - tx - hd.width / 2), int(R + hy - ty - hd.height / 2)))
        r = ang if s == 'r' else -ang
        if r: L = L.rotate(r, resample=Image.BICUBIC, center=(R, R))
        c.alpha_composite(L, (int(O[0] + tx - R), int(O[1] + ty - R)))
    at(_p(parts, 'body'), *BODY)
    f = _sc(_p(parts, 'face_' + face), FACE_K); at(f, PORT[0] - f.width / 2, PORT[1] - f.height / 2)
    for s in 'lr': at(_p(parts, 'shoulder_' + s), *SHO[s])
    if head: c = c.rotate(head, resample=Image.BICUBIC, center=(O[0] + W / 2, O[1] + H))
    return c.crop(c.getbbox())
