"""23話目「はたけへ」の絵（昼の畑、アベルンが消える回）。22話目の ep22_render.py（17〜22話目の畑・泥人形・兄弟・羊・黒いカインコ）を使う。
使い方: python ep23_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  昼の畑（首のない泥人形）→ 羊をつれたアベルン「……カインコ？」→「……はたけ、いこう」→「カブ、またつくろうよ。ぼくも、てつだう」
  → メェ → ノイズ → 影絵（白い背景、キャラだけ）→ ゆっくりアップ → ログ → ノイズ → アベルンがいない → not found
  殺される見せ方は 2026-12-21 まろさんOK の「死の見せ方テスト 影絵 v3」（shadow_test.py）と同じ。
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep22_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])

def crop_zoom(im, z, cx, cy):
    if z <= 1.001: return im
    w, h = FW / z, FH / z; x0 = min(max(FW * cx - w / 2, 0), FW - w); y0 = min(max(FH * cy - h / 2, 0), FH - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((FW, FH), Image.LANCZOS)
def black(L):
    a = np.array(L); a[..., :3] = (18, 10, 8); return Image.fromarray(a)
LOGCOL = {'SYSTEM': (255, 214, 90), 'Kainko': (150, 210, 255)}
def log23(im, t, lines, rows=3, type_on=True):
    """ゲームのワールドチャットみたいなログ（左下）。新しい行が下、最新の行は1文字ずつ"""
    shown = [l for l in lines if t >= l[0]]
    if not shown: return im
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.66); h = lh * rows + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, 120))
    for i, (t0, who, msg) in enumerate(reversed(shown[-rows:])):
        y = y1 - int(lh * 0.35) - lh * i
        n = int(len(msg) * lin(t, t0, t0 + 0.35)) + 1 if (i == 0 and type_on) else len(msg)
        tag = f'[{who}] '; d.text((x0 + lh * 0.3, y), tag, font=f, fill=LOGCOL.get(who, (255, 214, 90)) + (255,), anchor='ls')
        d.text((x0 + lh * 0.3 + d.textlength(tag, font=f), y), msg[:n], font=f, fill=(240, 240, 240, 255), anchor='ls')
    return Image.alpha_composite(im.convert('RGBA'), L)

# ---- 葛藤：黒がゆれる（2026-12-22 まろさん「葛藤を表現したい」→「黒がゆれる」）
# dark=(うすい黒の量, 足もとからのぼる黒の高さ 0〜1)。アベルンがやさしいと黒が引き、また足もとから黒がのぼってくる
_DK2 = {}
def dark_rise(base, rise):
    q = (round(base * 40) / 40, round(rise * 40) / 40)
    if q not in _DK2:
        a = np.array(_K0.convert('RGBA')).astype(np.float32); H = a.shape[0]
        al = a[..., 3] > 10; rows = np.where(al.any(1))[0]; y0, y1 = (rows[0], rows[-1]) if len(rows) else (0, H)
        yy = (y1 - np.arange(H)) / max(1, y1 - y0)                          # 足もと 0 → 頭 1
        edge = 0.08; m = np.clip((q[1] - yy) / edge + 0.5, 0, 1); m = m * m * (3 - 2 * m)
        wob = 0.5 + 0.5 * np.sin(np.arange(a.shape[1]) * 0.05)[None, :] * 0   # (横のゆらぎは動画で)
        d = (q[0] + (1 - q[0]) * m)[:, None] + wob * 0
        ink = np.array([12, 10, 14], np.float32)
        a[..., :3] = a[..., :3] * (1 - d[..., None]) + ink * d[..., None]
        _DK2[q] = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return _DK2[q]
def kain_img(dark):
    return dark_rise(*dark) if isinstance(dark, tuple) else dark_kid(dark)

DOLL23 = dict(x=0.74, feet=0.935)
HEAD_OFF = dict(mode='off', x=0.80, y=0.96, rot=-100)                  # 22話目で落ちた首（地面のまま）
def setup23(kids, sheep=None, mee=None):
    DOLL16.update(DOLL23); set16(HEAD_OFF, 0.0, False); NECK17[0] = 0.0
    KIDS.clear(); KIDS.update(kids); BURST[0] = None; SHEEP17.clear(); SHEEP17.update(sheep or {}); TURNIP18[0] = None
    FIELD[0] = 1.0; SPROUTS[:] = [(x, 1.0) for x in (0.30, 0.56, 0.64)]; DIRT[:] = []; MEE[0] = mee; DOLL_ON[0] = True; EATEN17[0] = None
def compose23(kids, sheep=None, mee=None, ktext=None, btext=None, shadow=False, zoom=1.0, zc=(0.55, 0.82), log=(), t=1.0, dark=0.45, type_on=False):
    setup23(kids, sheep, mee)
    set14(D=dict(doll=None), NI=0.0, MO=0.0)
    KID_IMG['K'] = kain_img(dark)                                       # カインコの黒さ（2026-12-22 まろさん「最初はくろくなくてもいいかも うす黒くして」）
    if shadow:                                                          # 影絵：白い背景に、キャラだけ黒い影
        compose17(zoom=Z17, t=t, glow=0.0, mood='heijou')               # KID_LAST などをそろえるため
        im = Image.new('RGBA', (FW, FH), (250, 248, 244, 255)); L = Image.new('RGBA', im.size)
        for who in ('B', 'K'):
            if who in KIDS: put_kid(L, who, **KIDS[who])
        im.alpha_composite(black(L))
    else:
        im = compose17(zoom=Z17, t=t, glow=0.0, mood='heijou')
    KID_IMG['K'] = _K0
    if ktext: kid_balloon(im, 'K', ktext)
    if btext: kid_balloon(im, 'B', btext)
    im = crop_zoom(im, zoom, *zc)
    return log23(im, t, list(log), type_on=type_on)

# ---- 23話目の静止画 ----
K23 = dict(x=0.30, feet=0.975); B23 = dict(x=0.62, feet=0.965)
K23c = dict(x=0.33, feet=0.975); B23c = dict(x=0.56, feet=0.965)        # 畑のまんなか（二人がよる）
SH23 = dict(x=0.90, feet=0.985, flip=False)                            # 羊（右、左向き）
LOG23 = [(0.0, 'Kainko', '> Aberun'), (0.0, 'SYSTEM', 'Aberun : Delete')]
BEATS23 = [
  ('1 昼の畑', dict(dark=(0.40, 0.0), kids=dict(K=dict(K23, rot=-4), B=dict(x=1.02, feet=0.965, rot=4)), sheep=dict(SH23, x=1.12))),
  ('2 カインコ？', dict(dark=(0.40, 0.35), kids=dict(K=dict(K23, rot=-4), B=dict(B23, rot=8)), sheep=SH23, btext='……カインコ？')),
  ('3 はたけ、いこう', dict(dark=(0.40, 0.75), kids=dict(K=dict(K23, rot=6), B=dict(B23, rot=2)), sheep=SH23, ktext='……はたけ、いこう')),
  ('4 黒が引く', dict(dark=(0.12, 0.0), kids=dict(K=K23c, B=dict(B23c, rot=-4)), sheep=SH23, btext='カブ、またつくろうよ')),
  ('5 また黒がのぼる', dict(dark=(0.12, 0.55), btext='ぼくも、てつだう', kids=dict(K=dict(K23c, rot=-2), B=B23c), sheep=SH23, mee=(0.90, 0.81))),
  ('6 影絵', dict(dark=1.0, kids=dict(K=dict(K23c, x=0.36, rot=-16), B=dict(B23c, x=0.56, rot=-70, feet=0.99)), shadow=True, zoom=1.35, zc=(0.46, 0.78), log=LOG23)),
  ('7 いない', dict(dark=1.0, kids=dict(K=dict(K23c, rot=-6)), sheep=dict(SH23, x=0.84), log=LOG23 + [(0.0, 'SYSTEM', 'Aberun : not found')])),
  ('8 ひとり', dict(dark=1.0, kids=dict(K=dict(K23c, x=0.34, rot=-6)), sheep=dict(SH23, x=0.84))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, g) in enumerate(BEATS23):
        if sel is not None and k not in sel: continue
        im = compose23(**g).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 4; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep23_sheet.png')); print('ok')
