"""26話目「ぼくのまち」の絵（東の荒れ地、夕方〜夜）。24話目の ep24_render.py（黒いカインコ・羊・名前の札・夕方と夜の色）を使う。
使い方: python ep26_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  夕方の荒れ地をカインコ（札つき）と羊が歩いてくる → 石をひろう → 石をつむ（空が暗くなる）→「……ここ、ぼくのまち」
  → 羊が囲いに入る「メェ」→ 夜、よりそって座る（黒がひいて元の色にもどる）→ 暗がりに赤い目
  畑・泥人形・岩かげは出さない。石の囲いは P-02（石30こに分けてある。parts/stone_ring_labels.png）
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep24_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

# ---- 石の囲い：石を1こずつ出す。奥の石はキャラのうしろ、手前の石はキャラの前（座ると足がかくれる）
RING = Image.open(os.path.join(PARTS, 'prop_stone_ring.png')).convert('RGBA')
RLAB = np.array(Image.open(os.path.join(PARTS, 'stone_ring_labels.png')))
NST = int(RLAB.max())
_cy = [np.where(RLAB == i)[0].mean() for i in range(1, NST + 1)]
_cx = [np.where(RLAB == i)[1].mean() for i in range(1, NST + 1)]
RMID = RLAB.shape[0] * 0.50
FRONT = [i + 1 for i in range(NST) if _cy[i] > RMID]                    # 手前の石（入り口の両がわ）
ORDER = sorted(range(1, NST + 1), key=lambda i: -_cy[i - 1])             # つむ順：手前の下から奥へ（入り口の両はしから）
RING26 = dict(x=0.50, feet=0.985, w=0.86)                               # 囲いの真ん中のx、下のはしの高さ、はば（画面の割合）
STONES = [0.0]                                                          # 0〜NST：いくつ石があるか（小数は最後の石がおりてくる途中）
_RC = {}
def ring_layer(which):
    n = STONES[0]; key = (which, round(n * 8) / 8)
    if key in _RC: return _RC[key]
    a = np.array(RING).copy(); keep = np.zeros(RLAB.shape, np.float32); drop = 0
    for j, i in enumerate(ORDER):
        if j >= math.ceil(n): break
        if (i in FRONT) != (which == 'front'): continue
        u = min(1.0, n - j); keep[RLAB == i] = 1.0 if u >= 1 else u
    a[..., 3] = (a[..., 3] * keep).astype(np.uint8)
    w = FW * RING26['w']; h = RING.height * w / RING.width
    L = Image.fromarray(a).resize((int(w), int(h)), Image.LANCZOS)
    _RC[key] = L; return L
def put_ring(im, which):
    if STONES[0] <= 0: return
    L = ring_layer(which); w, h = L.size
    im.alpha_composite(L, (int(FW * RING26['x'] - w / 2), int(FH * RING26['feet'] - h)))
HELD26 = [None]                                                         # (x, y)：カインコが持っている石（手元）
def put_held(im):
    if not HELD26[0]: return
    i = ORDER[min(int(STONES[0]), NST - 1)]; ys, xs = np.where(RLAB == i)
    c = RING.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); m = (RLAB[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == i)
    a = np.array(c); a[..., 3] = (a[..., 3] * m).astype(np.uint8); s = FW * RING26['w'] / RING.width
    c = Image.fromarray(a).resize((max(2, int(c.width * s)), max(2, int(c.height * s))), Image.LANCZOS)
    x, y = HELD26[0]; im.alpha_composite(c, (int(FW * x - c.width / 2), int(FH * y - c.height / 2)))

# ---- 赤い目（ヘビの使い。正体は見せない。2026-12-24 まろさん「26話は赤い目だけ」）
# 2026-12-24 まろさん「ヘビのめのだしかたがへたくそ」→ ヘビらしい目に描きなおす：つり上がったアーモンド形、赤く光る、たての細いひとみ。
# まぶたが上下からひらく。まわりを少し暗くして「暗がり」に見せる。look：ひとみの向き（-1 左〜1 右）
def put_eyes(im, g, x=0.83, y=0.60, look=-0.6):
    if g <= 0.01: return
    S = 4; r = int(FW * 0.16); L = Image.new('RGBA', (r * 2 * S, r * S)); d = ImageDraw.Draw(L)
    cw, ch = r * 2 * S, r * S
    shade = Image.new('L', im.size, 0); ds = ImageDraw.Draw(shade)                   # 暗がり
    ds.ellipse((FW * x - r * 1.1, FH * y - r * 0.55, FW * x + r * 1.1, FH * y + r * 0.55), fill=int(120 * min(1, g * 2)))
    shade = shade.filter(ImageFilter.GaussianBlur(r * 0.35)); dk = Image.new('RGBA', im.size, (8, 6, 14, 255)); dk.putalpha(shade); im.alpha_composite(dk)
    for side in (-1, 1):
        ex = cw / 2 + side * cw * 0.20; ey = ch / 2; w = cw * 0.15; h = ch * 0.15 * g
        tilt = -side * 0.30                                                            # 外がわがつり上がる
        pts = []
        for k in range(40):                                                            # アーモンド形
            q = 2 * math.pi * k / 40; px = w * math.cos(q); py = h * math.sin(q) * (1 - 0.25 * math.cos(q) * side)
            pts.append((ex + px * math.cos(tilt) - py * math.sin(tilt), ey + px * math.sin(tilt) + py * math.cos(tilt)))
        d.polygon(pts, fill=(255, 60, 35, 255))
        d.polygon([(ex + (a - ex) * 0.7, ey + (b - ey) * 0.7) for a, b in pts], fill=(255, 150, 70, 255))   # 中が明るい
        px = ex + look * w * 0.35; pw = w * 0.13; ph = h * 0.95                        # たての細いひとみ
        d.ellipse((px - pw, ey - ph, px + pw, ey + ph), fill=(20, 4, 6, 255))
    L = L.resize((cw // S, ch // S), Image.LANCZOS)
    P = Image.new('RGBA', im.size); P.alpha_composite(L, (int(FW * x - cw / S / 2), int(FH * y - ch / S / 2)))
    G = P.filter(ImageFilter.GaussianBlur(FW * 0.018)); ga = np.array(G.getchannel('A')).astype(np.float32) * 1.8
    G.putalpha(Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8))); im.alpha_composite(G); im.alpha_composite(P)

# ---- 場所：東の荒れ地（なにもない）。夕方の色 → 夜の色
BG26 = Image.open(os.path.join(PARTS, 'bg_wasteland.png')).convert('RGB')
_BGC = {}
def _bg26():
    if FW not in _BGC: _BGC[FW] = BG26.resize((FW, FH), Image.LANCZOS).convert('RGBA')
    return _BGC[FW]
HORIZON26 = 0.37                                                        # 地平線の高さ（画面の割合）
def sunset(im, e):
    """空を夕やけの色に（上はうすむらさき、地平線の近くはだいだい）。地面は少しあたたかく"""
    a = np.array(im.convert('RGB')).astype(np.float32); H = a.shape[0]
    yy = np.linspace(0, 1, H)[:, None, None]; sky = np.clip((HORIZON26 + 0.03 - yy) / 0.06 + 0.5, 0, 1)
    top = np.array([150, 120, 170], np.float32); low = np.array([250, 170, 110], np.float32)
    u = np.clip(yy / HORIZON26, 0, 1); col = top * (1 - u) + low * u
    lum = a.mean(2, keepdims=True) / 255
    skyc = col * (0.75 + 0.35 * lum)
    a = a * (1 - sky * e * 0.85) + skyc * sky * e * 0.85
    a = a * (1 - (1 - sky) * e * 0.25) + a * np.array([1.05, 0.88, 0.80]) * (1 - sky) * e * 0.25
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); return out
def compose26(kids, sheep=None, mee=None, ktext=None, evening=0.7, night=0.0, dark=1.0, tag=1.0, eyes=0.0, t=1.0):
    setup23(kids, sheep, mee)
    FIELD[0] = 0.0; SPROUTS[:] = []; DOLL_ON[0] = False
    set14(D=dict(doll=None), NI=0.0, MO=0.0); ROCK_ON[0] = False
    KID_IMG['K'] = kain_img(dark)
    bg = _bg26().copy()              # 荒れ地の背景 R-03（2026-12-24 まろさん「荒れ地の背景つくろうか」）
    if evening > 0: bg = sunset(bg, evening)
    sk = {k: v for k, v in SHEEP17.items() if k not in ('back', 'front', 'far')}
    if SHEEP17.get('far'): put_sheep(bg, **sk)                          # 囲いの向こう（奥の石よりうしろ）
    put_ring(bg, 'back')
    if SHEEP17 and not SHEEP17.get('front') and not SHEEP17.get('far'): put_sheep(bg, **sk)
    if 'K' in KIDS: put_kid(bg, 'K', **KIDS['K'])
    if SHEEP17 and SHEEP17.get('front'): put_sheep(bg, **sk)            # よりそう：羊はカインコの手前
    put_held(bg); put_ring(bg, 'front'); put_mee(bg)
    KID_IMG['K'] = _K0
    im = bg
    if night > 0:
        n0 = NIGHT[0]; NIGHT[0] = NIGHT22 * night; im = graded(im); NIGHT[0] = n0
    im = im.convert('RGBA'); name_tag(im, tag); put_eyes(im, eyes)
    if ktext:                                                           # フキダシは札より上に
        (m, top) = KID_LAST['K']; KID_LAST['K'] = (m, top - FH * 0.06); kid_balloon(im, 'K', ktext)
    return im

# ---- 26話目の静止画 ----
K26 = dict(x=0.46, feet=0.93); SH26 = dict(x=0.74, feet=0.95, flip=False)
SIT_K = dict(x=0.37, feet=0.955, sy=0.86, rot=-8)                       # 座る（手前の石で足がかくれる）、羊のほうへ少しかたむく
SIT_S = dict(x=0.53, feet=0.95, flip=False, sy=0.85, front=True)                  # 羊も座る（カインコのとなり）
BEATS26 = [
  ('1 あるいてくる', dict(kids=dict(K=dict(K26, x=0.62, rot=-4)), sheep=dict(SH26, x=0.86), evening=0.5)),
  ('2 石をひろう', dict(kids=dict(K=dict(K26, rot=14)), sheep=SH26, evening=0.6, stones=0, held=(0.46, 0.90))),
  ('3 つむ', dict(kids=dict(K=dict(K26, x=0.36, rot=10)), sheep=dict(SH26, x=0.88), evening=0.8, stones=NST * 0.5, held=(0.32, 0.86))),
  ('4 ぼくのまち', dict(kids=dict(K=dict(K26, x=0.42)), sheep=dict(SH26, x=0.94), evening=1.0, night=0.2, stones=NST, ktext='……ここ、ぼくのまち')),
  ('5 メェ', dict(kids=dict(K=dict(K26, x=0.38, rot=4)), sheep=dict(SH26, x=0.63, feet=0.925), evening=1.0, night=0.3, stones=NST, mee=(0.70, 0.80))),
  ('6 よりそう', dict(kids=dict(K=SIT_K), sheep=SIT_S, evening=1.0, night=0.9, stones=NST, dark=0.0)),
  ('7 赤い目', dict(kids=dict(K=SIT_K), sheep=SIT_S, evening=1.0, night=1.0, stones=NST, dark=0.0, eyes=1.0)),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS26):
        if sel is not None and k not in sel: continue
        g = dict(g); STONES[0] = g.pop('stones', 0); HELD26[0] = g.pop('held', None)
        im = compose26(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep26_sheet.png')); print('ok')
