"""21話目「ヘビの理由」の絵（夕方の川のほとり＋思い出は「古いログの再生」）。20話目の ep20_render.py と、2話目の ep02_render.py を使う。
使い方: python ep21_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
  岸に寝ころぶヘビ「……ひもじゃないってば」→ アダモ「なんで、ゴッドンをこまらせるの？」→「……先にいたのは、ぼくなのにさ」
  → 再生（2話目の世界）「みな、アダモにおじぎするのである」「やだね」「でていくのである」[SYSTEM] Hebi : Ban
  → 今「……それだけ」→ アダモ「……ぼく、おじぎしようか？」→「……いらないよ」
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep20_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
import glob as _g
MONO = (_g.glob('/usr/share/fonts/**/DejaVuSansMono.ttf', recursive=True) + [FONT])[0]

# ---- 2話目の世界（別の名前の箱で読みこむ：同じ名前の関数が多いので）
G2 = {'__file__': os.path.join(HERE, 'ep02_render.py'), '__name__': 'ep02'}
_s2 = open(os.path.join(HERE, 'ep02_render.py'), encoding='utf-8').read()
exec(_s2[:_s2.rindex("\nif __name__ == '__main__':")], G2)

# ---- 今：岸に寝ころぶヘビ（ふたりの手前、足もとの高さ）
LIE21 = [None]                          # dict(x=頭のx, expr, head_rot, away=そっぽ) または None
def put_lie(im, t=0.0):
    k = LIE21[0]
    if not k: return None
    y = 0.885; hx = k['x']; dirx = -1 if k.get('away') else 1          # away：頭を右に向ける（そっぽ）
    xy = [(hx + dirx * 0.07 * i, y + 0.006 * math.sin(t * 2 + i)) for i in range(9)]
    L = Image.new('RGBA', (FW * 3, FH))
    r = put_snake(L, head=xy[0], pts=[((x + 1) * FW, yy * FH) for x, yy in xy], expr=k.get('expr', 'futsu'), head_rot=k.get('head_rot', 0.0))
    im.alpha_composite(graded(L.crop((FW, 0, FW * 2, FH))))
    (mx, my), top = r
    return ((mx - FW, my), top)

def say(im, text, m):
    """ヘビのフキダシ"""
    if not m: return
    (mx, my), top = m
    balloon(im, text, (min(max(mx, FW * 0.25), FW * 0.75), my), max(top, FH * 0.22), size=min(0.06, 0.80 / max(1, len(text))))

# ---- 再生（古いログ）：2話目の世界を、色うすく、走査線、左上に REPLAY
def replay_look(im, t=0.0, n=0, red=0.0):
    a = np.array(im.convert('RGB')).astype(np.float32)
    g = a.mean(2, keepdims=True); a = a * 0.45 + g * 0.55; a = a * np.array([0.95, 1.0, 1.04]) + 6
    if red > 0: a = a * (1 - 0.35 * red) + np.array([230, 70, 60]) * 0.35 * red             # 怒りの赤
    a[::6] *= 0.80                                                          # 走査線
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(out)
    f = ImageFont.truetype(MONO, int(FW * 0.038))
    if int(t * 2) % 2 == 0: d.ellipse((FW * 0.05, FH * 0.035, FW * 0.05 + FW * 0.03, FH * 0.035 + FW * 0.03), fill=(220, 60, 60, 255))
    d.text((FW * 0.095, FH * 0.035 + FW * 0.015), 'REPLAY', font=f, fill=(240, 240, 240, 255), anchor='lm')
    d.text((FW * 0.95, FH * 0.035 + FW * 0.015), f'LOG 0000{n:02d}', font=f, fill=(240, 240, 240, 200), anchor='rm')
    return out
def snake_small(im, x, expr='futsu', head_rot=0.0, gone=0.0):
    """再生の中の小さなヘビ（アダモの左、地面の上）。gone：画面の外へ飛ばされる（0〜1）"""
    y = 0.80 - 0.9 * gone * gone; x = x - 0.8 * gone
    xy = [(x - 0.045 * i, y + 0.008 * math.sin(i)) for i in range(7)]
    L = Image.new('RGBA', (FW * 3, FH * 2)); k0 = globals()['SNAKE_K']; globals()['SNAKE_K'] = k0 * 0.62   # 小さく（生まれたばかりのアダモより小さい）
    try: r = put_snake(L, head=xy[0], pts=[((p + 1) * FW, (q + 1) * FH) for p, q in xy], expr=expr, head_rot=head_rot - 360 * gone)
    finally: globals()['SNAKE_K'] = k0
    im.alpha_composite(L.crop((FW, FH, FW * 2, FH * 2)))
    (mx, my), top = r
    return ((mx - FW, my - FH), top - FH)
def compose_replay(t=0.0, mood='tokui', gtext=None, gsize=0.07, snake=dict(), stext=None, log=None, n=7):
    im = G2['compose'](t, mood, sky=1, land=1, grass=7, adamo_kw=dict(expr='futsu'), gtext=gtext, gsize=gsize)
    m = snake_small(im, **dict(dict(x=0.27), **snake))
    if stext: say(im, stext, m)
    im = replay_look(im, t, n, red=1.0 if mood == 'ikari' else 0.0)
    if log: im = draw_log(im, t, log, 999, rows=1)
    return im
def draw_log(im, t, lines, t_out, rows=3):
    shown = [l for l in lines if t >= l[0]]
    if not shown: return im
    f = ImageFont.truetype(MONO, int(FW * 0.030)); lh = int(FW * 0.044)
    x0, y1 = int(FW * 0.04), int(FH * 0.975); w = int(FW * 0.66); h = lh * rows + int(lh * 0.5)
    L = Image.new('RGBA', im.size); d = ImageDraw.Draw(L)
    d.rectangle((x0, y1 - h, x0 + w, y1), fill=(20, 20, 24, 120))
    for i, (t0, who, msg) in enumerate(reversed(shown[-rows:])):
        y = y1 - int(lh * 0.35) - lh * i
        tag = f'[{who}] '; d.text((x0 + lh * 0.3, y), tag, font=f, fill=(255, 214, 90, 255), anchor='ls')
        d.text((x0 + lh * 0.3 + d.textlength(tag, font=f), y), msg, font=f, fill=(240, 240, 240, 255), anchor='ls')
    return Image.alpha_composite(im.convert('RGBA'), L)

def compose21(lie=None, stext=None, **kw):
    LIE21[0] = lie
    im = compose20(**kw)
    m = put_lie(im, kw.get('t', 0.0))
    if stext: say(im, stext, m)
    return im

# ---- 21話目の静止画 ----
AL = dict(dx=0.0)                                                      # アダモ（左）
EOUT = dict(dx=3.0)
def G21(**k): return dict(zoom=Z20, t=1.0, glow=0.0, mood='heijou', eve_kw=E('futsu', **EOUT), **k)
LIE = dict(x=0.66, expr='futsu')
BEATS21 = [
  ('1 あ、ひも', 'now', dict(atext='……あ、ひも', adamo_kw=A('futsu', **AL), lie=dict(LIE, expr='futsu'))),
  ('2 ひもじゃない', 'now', dict(stext='……ひもじゃないってば', adamo_kw=A('futsu', **AL), lie=dict(LIE, expr='akire', head_rot=-14))),
  ('3 なんで？', 'now', dict(atext='なんで、ゴッドンをこまらせるの？', adamo_kw=A('konwaku', rot=10, **AL), lie=dict(LIE, expr='akire'))),
  ('4 先にいたのは', 'now', dict(stext='……先にいたのは、ぼくなのにさ', adamo_kw=A('konwaku', rot=10, **AL), lie=dict(LIE, expr='futsu', head_rot=18))),
  ('5 おじぎする', 'replay', dict(mood='tokui', gtext=[('みな、アダモに', 0.30), ('おじぎするのである', 0.37)])),
  ('6 やだね', 'replay', dict(mood='tokui', snake=dict(expr='akire', head_rot=-20), stext='やだね')),
  ('7 でていく', 'replay', dict(mood='ikari', gtext=[('でていくのである', 0.33)], snake=dict(expr='odoroki', gone=0.22), log=[(0.0, 'SYSTEM', 'Hebi : Ban')])),
  ('8 それだけ', 'now', dict(stext='……それだけ', adamo_kw=A('futsu', **AL), lie=dict(LIE, expr='futsu'))),
  ('9 おじぎしようか？', 'now', dict(atext='……ぼく、おじぎしようか？', adamo_kw=A('futsu', rot=22, **AL), lie=dict(LIE, expr='futsu'))),
  ('10 いらないよ', 'now', dict(stext='……いらないよ', adamo_kw=A('futsu', rot=22, **AL), lie=dict(LIE, expr='odoroki'))),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, where, kw) in enumerate(BEATS21):
        if sel is not None and k not in sel: continue
        set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(x=1.5); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
        KIDS.clear(); BURST[0] = None; TURNIP18[0] = None; SHEEP18.clear(); BEAM19[0] = None; SPARK19[0] = None
        im = (compose21(**G21(**kw)) if where == 'now' else compose_replay(**kw)).convert('RGB')
        im.save(os.path.join(OUT, f'beat_{k:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 5; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep21_sheet.png')); print('ok')
