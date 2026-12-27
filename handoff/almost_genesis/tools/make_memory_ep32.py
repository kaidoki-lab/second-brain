"""32話の思い出（古いログの再生）用：18話「4 うん！」（イブルが小さいカインコをだきしめる）を、フキダシなしで描く → assets/memory_src/ep18_hug.png
使い方: python tools/make_memory_ep32.py parts /tmp/なにか（almost_genesis で）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'ep18_render.py'), encoding='utf-8').read()
exec(_src[:_src.rindex("\nif __name__ == '__main__':")])
set14(D=dict(doll=None), NI=0.0, MO=0.0); DOLL16.update(DOLL18); set16(dict(mode='on', rot=0.0), 0.0, False); NECK17[0] = 1.0
name, g, kids, tn, sheep, kw = BEATS18[3]
KIDS.clear(); KIDS.update({w: v for w, v in kids.items() if v['x'] < 1.2}); BURST[0] = None
TURNIP18[0] = tn; SHEEP18.clear(); SHEEP18.update(sheep)
im = compose18(**kw).convert('RGB'); im.save(os.path.join(HERE, '..', 'assets', 'memory_src', 'ep18_hug.png')); print('ok', im.size)
