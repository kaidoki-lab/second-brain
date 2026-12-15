"""9話目「ばつ」の静止画シートを作る（あとで動画にも使う）。
使い方: python ep09_render.py 部品フォルダ 出力フォルダ [--scale 0.5] [--only=1,2]
8話目の ep08_render.py（引きの画、カメラで寄る、コートを着たふたり、地面の葉っぱ）をそのまま使い、
蛇（5話目の put_snake、枝からおりてくる）を足す。ゴッドンと蛇が同じ画面に出るのは初めて。
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'ep08_render.py'), encoding='utf-8').read().split("\nif __name__ == '__main__':")[0])

SN = [None]                  # 蛇の口とてっぺん（ふたりの絵の座標）。フキダシ用
def props9(snake_kw=None, t=0.0, leaf=((0.80, 0.92), 80, 1.6)):
    """8話目の小道具（アダモのコート、地面の葉っぱ）＋ 蛇。蛇は木の枝からおりてくる（5話目と同じ枝と道すじ）"""
    base = props(coatA=True, leaf=leaf)
    def f(lay, ma, me):
        base(lay, ma, me); SN[0] = None
        if snake_kw is not None: SN[0] = put_snake(lay, t=t, **snake_kw)
    return f

def compose9(zoom=False, stext=None, snake_kw=None, t=0.0, wide=0.5, **kw):
    """compose8 に、蛇とそのフキダシを足したもの。zoom は True（8話目と同じ寄り）か (倍率, 中心x, 中心y)"""
    global ZOOM
    z0 = ZOOM
    if isinstance(zoom, tuple): ZOOM = zoom
    try:
        im = compose8(zoom=bool(zoom), t=t, wide=wide, extra=props9(snake_kw, t), **kw).convert('RGBA')
    finally:
        zz = ZOOM; ZOOM = z0
    if stext and SN[0]:
        (mx, my), top = SN[0]
        wu = min(1.0, (1.0 - wide) / 0.5); cx, cy = WIDE_C[0] * FW, WIDE_C[1] * FH; tx = FW * TREE_WIDE_DX * wu
        m = (((mx - cx) * wide + cx + tx, (my - cy) * wide + cy), (top - cy) * wide + cy)
        if zoom: _, T = zoom_to(Image.new('RGBA', (8, 8)), *zz); m = T(m)
        bs = min(0.06, 0.80 / max(1, len(stext)))
        balloon(im, stext, (min(max(m[0][0], FW * 0.25), FW * 0.75), m[0][1]), max(m[1], FH * 0.22), size=bs)
    return im

W5 = 0.5
CA = dict(coat=True, **A1)
ZS = (1.5, 0.58, 0.70)       # 蛇とふたりに寄る（蛇の頭が入るように、8話目より少し上で、少し引き）
S0 = dict(head=(0.45, 0.55))      # ふたりの間（イヴルの顔に重ならないように）
BEATS9 = [
  ('1 出てくるのである', dict(t=2.0, glow=1.2, mood='ikari', eve_kw=dict(expr='odoroki', **CE), adamo_kw=dict(expr='odoroki', **CA),
                      gtext=[('へび。', 0.09), ('出てくるのである', 0.15)])),
  ('2 やあ', dict(zoom=ZS, t=5.5, glow=1.0, mood='ikari', snake_kw=dict(head=(0.46, 0.48)), eve_kw=dict(expr='akire', **CE), adamo_kw=dict(expr='odoroki', **CA),
              stext='やあ。よんだかい？')),
  ('3 だれがつくった', dict(t=8.5, glow=1.0, mood='shiko', snake_kw=dict(**S0), eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='futsu', **CA),
                     gtext=[('おまえ、だれが', 0.09), ('つくったのである？', 0.15)], gsize=0.065)),
  ('4 さあね', dict(zoom=ZS, t=11.0, glow=1.0, mood='shiko', snake_kw=dict(**S0, head_rot=14, expr='warudakumi'), eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='futsu', **CA),
              stext='さあね')),
  ('5 ばつである', dict(t=14.5, glow=1.5, mood='ikari', mech='mech_4_kaiho', emerge=1.0, active=0.9, snake_kw=dict(**S0), eve_kw=dict(expr='odoroki', **CE), adamo_kw=dict(expr='odoroki', **CA),
                   gtext=[('ばつである。おまえは一生、', 0.09), ('はらばいで歩くのである', 0.15)], gsize=0.06)),
  ('6 足ないけど', dict(zoom=ZS, t=18.5, glow=1.2, mood='ikari', mech='mech_4_kaiho', emerge=1.0, active=0.8, snake_kw=dict(**S0, sway=1.4, expr='akire'),
                    eve_kw=dict(expr='futsu', **CE), adamo_kw=dict(expr='futsu', **CA), stext='もともと、足ないけど')),
  ('7 ちりを食べる', dict(t=22.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.7, snake_kw=dict(**S0, expr='akire'), eve_kw=dict(expr='akire', **CE), adamo_kw=dict(expr='futsu', **CA),
                     gtext=[('……では、', 0.09), ('ちりを食べるのである', 0.15)], gsize=0.065)),
  ('8 ちり、うまい？', dict(zoom=True, t=25.0, glow=1.0, mood='konwaku', mech='mech_4_kaiho', emerge=1.0, active=0.7, snake_kw=dict(**S0, expr='odoroki'), eve_kw=dict(expr='akire', **CE),
                       adamo_kw=dict(expr='hoshigaru', **CA), atext='ちり、うまい？')),
  ('9 アダモ！', dict(t=28.5, glow=1.6, mood='ikari', mech='mech_4_kaiho', emerge=1.0, active=1.0, snake_kw=dict(**S0), eve_kw=dict(expr='odoroki', **CE), adamo_kw=dict(expr='odoroki', **CA),
                 gtext=[('アダモ！ おまえは汗を流して、', 0.09), ('土をたがやすのである', 0.15)], gsize=0.055)),
  ('10 あせ、でない', dict(zoom=True, t=32.0, glow=1.2, mood='ikari', mech='mech_4_kaiho', emerge=1.0, active=0.8, snake_kw=dict(**S0), eve_kw=dict(expr='futsu', **CE),
                     adamo_kw=dict(expr='futsu', **CA), atext='あせ、でない')),
  ('11 あとで考える', dict(t=35.0, glow=0.9, mood='error', mech='mech_1_shuno', emerge=0.08, active=0.6, snake_kw=dict(**S0, expr='oowarai', sway=1.2), eve_kw=dict(expr='akire', **CE),
                     adamo_kw=dict(expr='futsu', **CA), gtext=[('……ばつは、', 0.09), ('あとで考えるのである', 0.15)], gsize=0.065)),
  ('12 なんにも知らない', dict(zoom=ZS, t=39.0, glow=0.9, mood='heijou', snake_kw=dict(head=(0.71, 0.49), expr='warudakumi', tongue=0.7), eve_kw=dict(expr='akire', **CE),
                         adamo_kw=dict(expr='futsu', **CA), stext='ね。なんにも知らないのさ')),
]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv if a.startswith('--only=')]
    sel = [int(x) for x in only[0][7:].split(',')] if only else None
    shots = []
    for k, (name, kw) in enumerate(BEATS9):
        if sel and k + 1 not in sel: continue
        im = compose9(**kw).convert('RGB'); im.save(os.path.join(OUT, f'beat_{k+1:02d}.png')); shots.append((name, im)); print(name, flush=True)
    cols = 6; tw, th = FW // 4, FH // 4; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 10, rows * (th + 40) + 10), (40, 40, 46))
    f = ImageFont.truetype(FONT, 22); d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(shots):
        x = 10 + (k % cols) * (tw + 10); y = 10 + (k // cols) * (th + 40)
        d.text((x, y), name, fill=(235, 235, 235), font=f); sheet.paste(im.resize((tw, th)), (x, y + 32))
    sheet.save(os.path.join(OUT, 'ep09_sheet.png')); print('ok')
