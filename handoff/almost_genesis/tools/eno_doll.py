"""セッツの子エノ（N-01）を、全身の絵から部品に分けて動かす（eno_doll.py と同じ形）。
  切る：python eno_doll.py 部品フォルダ  → 部品フォルダ/eno_*.png と eno.json、確認 assets/eno_doll_check_v1.png
  使う：from eno_doll import Eno; d = Eno(部品フォルダ); img, (足もとx, 足もとy) = d.draw(...)
座標は parts/eno_fullbody.png（563x1233）の上で。画面の左の腕＝L、画面の右の腕＝R
"""
import os, sys, json, math
import numpy as np
from PIL import Image
PIV = dict(shoulder_L=(128, 652), elbow_L=(100, 752), shoulder_R=(435, 652), elbow_R=(465, 752),
           hip_L=(212, 905), knee_L=(205, 1040), hip_R=(362, 905), knee_R=(370, 1040))
HEAD = (287, 360, 240)                                                 # 顔のまる（中心x, y, 半径）
def _cut(a, m):
    b = a.copy(); b[..., 3] = (b[..., 3] * m).astype(np.uint8); return b
def cut(parts):
    src = np.array(Image.open(os.path.join(parts, 'eno_fullbody.png')).convert('RGBA'))
    H, W = src.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    m = {}
    m['upper_L'] = (xx < 140) & (yy >= 652) & (yy < 752); m['lower_L'] = (xx < 140) & (yy >= 752) & (yy < 1010)
    m['upper_R'] = (xx > 425) & (yy >= 652) & (yy < 752); m['lower_R'] = (xx > 425) & (yy >= 752) & (yy < 1010)
    m['thigh_L'] = (xx < 287) & (xx >= 140) & (yy >= 915) & (yy < 1040); m['shin_L'] = (xx < 287) & (xx >= 100) & (yy >= 1040)
    m['thigh_R'] = (xx >= 287) & (xx <= 425) & (yy >= 915) & (yy < 1040); m['shin_R'] = (xx >= 287) & (xx < 480) & (yy >= 1040)
    arm = m['upper_L'] | m['lower_L'] | m['upper_R'] | m['lower_R']; leg = m['thigh_L'] | m['shin_L'] | m['thigh_R'] | m['shin_R']
    m['thigh_L'] &= ~arm; m['thigh_R'] &= ~arm; m['shin_L'] &= ~arm; m['shin_R'] &= ~arm
    m['body'] = ~(arm | leg)
    from scipy import ndimage
    for k, v in m.items():
        v = v & (src[..., 3] > 0)
        if k != 'body':                                                     # 切り口のはしに残る小さなかけら（つるの葉）を消す
            l, n = ndimage.label(v); sz = ndimage.sum(v, l, range(1, n + 1)); v = np.isin(l, [i + 1 for i, z in enumerate(sz) if z >= 600])
        Image.fromarray(_cut(src, v)).save(os.path.join(parts, f'eno_{k}.png'))
    json.dump(dict(PIV=PIV, HEAD=HEAD, size=[W, H]), open(os.path.join(parts, 'eno.json'), 'w'))

def _rot(img, ang, piv):
    """img（全身の大きさ）を piv のまわりに ang 度（反時計まわり）"""
    return img.rotate(ang, resample=Image.BICUBIC, center=piv)
def _pt(p, ang, piv):
    a = math.radians(-ang); x, y = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + x * math.cos(a) - y * math.sin(a), piv[1] + x * math.sin(a) + y * math.cos(a))

class Eno:
    def __init__(self, parts):
        self.P = {k: Image.open(os.path.join(parts, f'eno_{k}.png')).convert('RGBA') for k in
                  ('body', 'upper_L', 'lower_L', 'upper_R', 'lower_R', 'thigh_L', 'shin_L', 'thigh_R', 'shin_R')}
        self.W, self.H = self.P['body'].size; self.faces = {}
        import cv2                                                          # 顔をかえるときは、もとの目と口を消した頭を使う（消さないと目が二重になり、まゆげのように見える）
        a = np.array(self.P['body']); cx, cy, r = HEAD; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        m = ((a[..., :3].astype(int).sum(2) < 330) & ((xx - cx) ** 2 + (yy - cy) ** 2 < (r * 0.72) ** 2)).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((7, 7), np.uint8)); rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, 9, cv2.INPAINT_TELEA)
        b = a.copy(); b[..., :3] = rgb; self.P['body_clean'] = Image.fromarray(b)
        for f in ('futsu', 'warai', 'odoroki', 'kanashii', 'ikari', 'naki_warai'):
            fp = os.path.join(parts, f'settsu_face_{f}.png')
            if os.path.exists(fp): self.faces[f] = Image.open(fp).convert('RGBA')
    THIGH_BAR = (938, 1004); SHIN_BAR = (1076, 1100)                   # のばすのは棒のところだけ（丸い関節と靴はのばさない）
    @staticmethod
    def _stretch(a, band, n, shift=0):
        """a の band の行を n 行にのばし、下の行をずらす。全体を shift 行下げる"""
        y0, y1 = band; H, W = a.shape[:2]; E = n - (y1 - y0); o = np.zeros((H + E + shift, W, 4), np.uint8)
        o[shift:shift + y0] = a[:y0]; o[shift + y0:shift + y0 + n] = np.array(Image.fromarray(a[y0:y1]).resize((W, n), Image.BICUBIC)); o[shift + y0 + n:] = a[y1:]
        return o
    def _grown(self, side, grow):
        """grow 0〜1：成長。ももとすねの棒を下へのばす。(もも, すね, ひざのy, のびた長さ)"""
        kn = PIV['knee_' + side]; th = np.array(self.P['thigh_' + side]); sh = np.array(self.P['shin_' + side])
        if grow <= 0: return th, sh, kn[1], 0
        t0, t1 = self.THIGH_BAR; s0, s1 = self.SHIN_BAR
        nt = int((t1 - t0) * (1 + 1.2 * grow)); ns = int((s1 - s0) * (1 + 3.0 * grow)); et = nt - (t1 - t0); es = ns - (s1 - s0)
        th2 = self._stretch(th, (t0, t1), nt); th2 = np.concatenate([th2, np.zeros((es, th2.shape[1], 4), np.uint8)])
        sh2 = self._stretch(sh, (s0, s1), ns, shift=et)
        return th2, sh2, kn[1] + et, et + es
    def draw(self, arm_L=(0, 0), arm_R=(0, 0), leg_L=(0, 0), leg_R=(0, 0), sit=0.0, face=None, head=0.0, pad=400, grow=0.0):
        """arm_*：(肩, ひじ) の角度。正＝反時計まわり（画面の左の腕は、負で外へ上がる）
        leg_*：(またの角度, ひざの角度)。sit 0〜1：すわる（ももが短くなり、体が下がる。すねと足はそのまま）
        戻り値：(絵, 足もとの点)。絵は pad だけまわりを広げてある"""
        W, H = self.W, self.H; CW, CH = W + 2 * pad, H + 2 * pad
        P = lambda q: (q[0] + pad, q[1] + pad)
        def big(img, dy=0):
            c = Image.new('RGBA', (CW, CH)); c.alpha_composite(img, (pad, pad + dy)); return c
        d = (PIV['knee_L'][1] - PIV['hip_L'][1]) * 0.8 * sit                 # 体が下がる量
        C = Image.new('RGBA', (CW, CH)); ext = [0]
        def leg(side, ang, knee):
            hip = PIV['hip_' + side]; th, shg, ky, E = self._grown(side, grow); kn = (PIV['knee_' + side][0], ky); ext[0] = E
            if sit > 0:                                                       # ももをひざのほうへちぢめる
                y0, y1 = hip[1], kn[1]; nh = max(1, int((y1 - y0) - d))
                band = np.array(Image.fromarray(th[y0:y1]).resize((W, nh), Image.BICUBIC)); th[:] = 0; th[y1 - nh:y1] = band
            hp = P((hip[0], hip[1] + d)); kp = P(kn)
            th2 = big(Image.fromarray(th)).rotate(ang, resample=Image.BICUBIC, center=hp)
            kn2 = _pt(kp, ang, hp) if sit == 0 else kp
            sh2 = big(Image.fromarray(shg))
            if sit == 0: sh2 = sh2.rotate(ang, resample=Image.BICUBIC, center=hp)
            sh2 = sh2.rotate(knee, resample=Image.BICUBIC, center=kn2)
            C.alpha_composite(sh2); C.alpha_composite(th2)
        leg('L', *leg_L); leg('R', *leg_R)
        top = Image.new('RGBA', (W, H)); chg = bool(face) and face != 'futsu' and face in self.faces   # 「ふつう」はもとの絵の顔のまま
        top.alpha_composite(self.P['body_clean' if chg else 'body'])
        if chg:
            cx, cy, r = HEAD; f = self.faces[face]; f = f.resize((int(2 * r * 1.02), int(2 * r * 1.02 * f.height / f.width)), Image.LANCZOS)
            from PIL import ImageDraw
            hm = Image.new('L', (W, H)); ImageDraw.Draw(hm).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
            fl = Image.new('RGBA', (W, H)); fl.paste(f, (int(cx - f.width / 2), int(cy - f.height / 2)))
            fa = np.array(fl); fa[..., 3] = np.minimum(fa[..., 3], np.array(hm)); top.alpha_composite(Image.fromarray(fa))
        U = big(top, int(d))
        if head:
            cut_y = int(HEAD[1] + HEAD[2] + 8 + pad + d); a = np.array(U); hd = a.copy(); hd[cut_y:] = 0; a[:cut_y] = 0
            U = Image.fromarray(a); U.alpha_composite(Image.fromarray(hd).rotate(head, resample=Image.BICUBIC, center=(HEAD[0] + pad, cut_y)))
        for side, (sa, ea) in (('L', arm_L), ('R', arm_R)):
            sp, ep = P(PIV['shoulder_' + side]), P(PIV['elbow_' + side]); sp = (sp[0], sp[1] + d); ep = (ep[0], ep[1] + d)
            up = big(self.P['upper_' + side], int(d)).rotate(sa, resample=Image.BICUBIC, center=sp); ep2 = _pt(ep, sa, sp)
            lo = big(self.P['lower_' + side], int(d)).rotate(sa, resample=Image.BICUBIC, center=sp).rotate(ea, resample=Image.BICUBIC, center=ep2)
            U.alpha_composite(lo); U.alpha_composite(up)
        C.alpha_composite(U)
        return C, (pad + W / 2, pad + H + ext[0])

if __name__ == '__main__':
    parts = sys.argv[1]; cut(parts); d = Eno(parts)
    if len(sys.argv) > 2 and sys.argv[2] == '--grow':                  # 成長のためし
        S = 0.5; gs = (0, 0.25, 0.5, 0.75, 1.0); sh = Image.new('RGBA', (int(900 * len(gs) * S), int(2033 * S)), (60, 50, 70, 255))
        for i, g in enumerate(gs):
            im, ft = d.draw(grow=g); im = im.resize((int(im.width * S), int(im.height * S))); sh.alpha_composite(im, (int((i * 900 - 230) * S), int((1700 - ft[1]) * S)))
        here = os.path.dirname(os.path.abspath(__file__)); sh.convert('RGB').save(os.path.join(here, '..', 'assets', 'eno_grow_check_v1.png')); print('ok'); sys.exit()
    poses = [dict(), dict(face='warai', arm_R=(70, 20), arm_L=(-10, 0)), dict(face='futsu', sit=1.0, leg_L=(-8, 8), leg_R=(8, -8), arm_L=(-15, 10), arm_R=(15, -10)),
             dict(face='kanashii', head=10, arm_L=(-30, -40), arm_R=(30, 40))]
    S = 0.5; sh = Image.new('RGBA', (int(1363 * len(poses) * S), int(2033 * S)), (60, 50, 70, 255))
    for i, p in enumerate(poses):
        im, ft = d.draw(**p); im = im.resize((int(im.width * S), int(im.height * S))); sh.alpha_composite(im, (int(i * 1363 * S), 0))
    here = os.path.dirname(os.path.abspath(__file__)); sh.convert('RGB').save(os.path.join(here, '..', 'assets', 'eno_doll_check_v1.png')); print('ok')
