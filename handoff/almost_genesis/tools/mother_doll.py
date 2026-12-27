"""女性の形の人形（M-01）に、M-02 の頭をすげかえる。mother(parts, face='closed'|'futsu'|'warai'|'odoroki'|'hana', head=角度)"""
import os
import numpy as np
from PIL import Image
_C = {}
NECK_Y = 288                     # M-01 の切り抜きで、首の棒が始まる高さ（これより上の頭を消す）
FACE_C = (240, 195); FACE_W = 200   # M-01 の顔のまん中と、はば
H_FACE_C = (240, 245); H_FACE_W = 225   # M-02 の頭の絵での顔のまん中と、はば
GEAR_C = (238, 428)              # 胸の歯車のまん中（M-01 の切り抜き）
def mother(parts, face='closed', head=0.0, glow=0.0):
    k = (face, round(head, 1), round(glow, 2))
    if k in _C: return _C[k]
    body = Image.open(os.path.join(parts, 'mother_fullbody.png')).convert('RGBA')
    if face == 'closed' and not head and not glow: _C[k] = body; return body
    if face == 'closed':
        hd = body.crop((0, 0, body.width, NECK_Y + 10)); s = 1.0; hc = FACE_C
    else:
        hd = Image.open(os.path.join(parts, f'mother_head_{face}.png')).convert('RGBA'); s = FACE_W / H_FACE_W; hc = (H_FACE_C[0] * s, H_FACE_C[1] * s)
        hd = hd.resize((int(hd.width * s), int(hd.height * s)), Image.LANCZOS)
    pad = 120; c = Image.new('RGBA', (body.width + 2 * pad, body.height + pad))
    b = np.array(body); b[:NECK_Y, :, 3] = 0; c.alpha_composite(Image.fromarray(b), (pad, pad))
    if head:                                                            # 首のつけねを中心にかたむける
        pv = (hc[0], hd.height * 0.92) if face != 'closed' else (FACE_C[0], NECK_Y)
        big = Image.new('RGBA', (hd.width * 3, hd.height * 3)); big.alpha_composite(hd, (hd.width, hd.height))
        big = big.rotate(head, center=(hd.width + pv[0], hd.height + pv[1]), resample=Image.BICUBIC)
        c.alpha_composite(big, (int(pad + FACE_C[0] - hc[0] - hd.width), int(pad + FACE_C[1] - hc[1] - hd.height)))
    else:
        c.alpha_composite(hd, (int(pad + FACE_C[0] - hc[0]), int(pad + FACE_C[1] - hc[1])))
    if glow > 0:                                                        # 歯車の中の光（心臓のように）
        yy, xx = np.mgrid[0:c.height, 0:c.width]; cx, cy = pad + GEAR_C[0], pad + GEAR_C[1]
        d = np.hypot(xx - cx, yy - cy); a = np.exp(-(d / 70.0) ** 2) * glow; a2 = np.exp(-(d / 22.0) ** 2) * glow
        arr = np.array(c).astype(np.float32); col = np.array([255, 226, 140])
        arr[..., :3] = arr[..., :3] * (1 - a[..., None] * 0.8) + col * a[..., None] * 0.8
        arr[..., :3] = arr[..., :3] * (1 - a2[..., None]) + 255 * a2[..., None]
        arr[..., 3] = np.maximum(arr[..., 3], (a * 200))
        c = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    c = c.crop(c.getbbox()); _C[k] = c; return c
