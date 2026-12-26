"""29話目：セッツの結晶の中にうつる思い出（まるい小さな絵）を作る。
使い方: python tools/make_memory_thumbs.py → parts/memory_sheep.png、memory_shirimochi.png、memory_kusu.png、memory_aberun.png
  28話目の静止画（assets/memory_src/ep28_beat*.png、1080x1920）から切る。アベルンは全身の絵（parts/aberun_fullbody.png）を、あたたかい色の上に
"""
from PIL import Image, ImageDraw, ImageFilter
R = 220
def circ(im, name, tint=(170, 240, 235)):
    im = im.convert('RGB').resize((R * 2, R * 2), Image.LANCZOS)
    g = Image.blend(im, Image.new('RGB', im.size, tint), 0.18)                  # 結晶の水色を少しのせる
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((6, 6, R * 2 - 6, R * 2 - 6), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(8)); out = g.convert('RGBA'); out.putalpha(m); out.save(f'parts/memory_{name}.png'); print(name)
def crop(p, cx, cy, r): return Image.open(p).crop((cx - r, cy - r, cx + r, cy + r))
circ(crop('assets/memory_src/ep28_beat1.png', 400, 1740, 190), 'sheep')
circ(crop('assets/memory_src/ep28_beat3b.png', 330, 1480, 210), 'shirimochi')
circ(crop('assets/memory_src/ep28_beat7.png', 650, 1080, 180), 'kusu')
bg = Image.new('RGB', (600, 600), (236, 196, 150)); ab = Image.open('parts/aberun_fullbody.png').convert('RGBA'); ab = ab.crop(ab.getbbox())
k = 560 / ab.height * 1.7; ab = ab.resize((int(ab.width * k), int(ab.height * k)), Image.LANCZOS); bg.paste(ab, ((600 - ab.width) // 2, 50), ab)
circ(bg, 'aberun')
