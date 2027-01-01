"""40話目の背景：屋根とかべにおおわれたまち（31話目の絵）を、夜で、人も光もなしで書き出す。ep40_render.py がよぶ
使い方: python ep40_bg.py 部品フォルダ 出力ファイル [--scale 0.5]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep31_render.py'), encoding='utf-8').read()
_dst = sys.argv[2]; sys.argv[2] = os.path.dirname(_dst) or '.'
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
STONES[0] = NST; HELD26[0] = None; WALL[0] = 4.5; SNAKE30[0] = None; DOLLS31[:] = []; ROOF31[0] = 1.0; DOLL_IN[0] = True
compose31({}, evening=1.0, night=1.0, dark=0.7, log=0.0, cursor=False).convert('RGB').save(_dst); print('bg ok')
