"""セッツの声サンプル（4つ）。A〜D を順に、同じセリフで。
使い方: python settsu_voice_samples.py 出力フォルダ  → settsu_voice.wav、セッツの絵と A〜D の文字を出す mp4
"""
import os, sys, io, wave, subprocess, numpy as np
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
from PIL import Image, ImageDraw, ImageFont
CAND = [('A', 108, '東北きりたん'), ('B', 89, 'Voidoll'), ('C', 67, '栗田まろん'), ('D', 46, '小夜/SAYO')]
TEXT = ['……おぼえた', '……これ、ぜんぶ、おぼえておく']
def rd(b):
    w = wave.open(io.BytesIO(b)); return np.frombuffer(w.readframes(w.getnframes()), np.int16), w.getframerate()
os.makedirs(OUT, exist_ok=True)
parts = []; marks = []; sr = 24000; t = 0.0
for lab, spk, name in CAND:
    marks.append((t, lab, name))
    for tx in TEXT:
        v, sr = rd(say(tx, spk, 1.0 * 1.0, -0.02, 0.8)); parts += [v, np.zeros(int(sr * 0.5), np.int16)]; t += len(v) / sr + 0.5
    parts.append(np.zeros(int(sr * 0.6), np.int16)); t += 0.6
wav = os.path.join(OUT, 'settsu_voice.wav')
with wave.open(wav, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(parts).tobytes())
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
img = Image.open(os.path.join(HERE, '..', 'parts', 'settsu_fullbody.png')).convert('RGBA')
for i, (t0, lab, name) in enumerate(marks):
    c = Image.new('RGBA', (540, 960), (235, 225, 210, 255)); s = img.resize((int(img.width * 600 / img.height), 600))
    c.alpha_composite(s, ((540 - s.width) // 2, 300)); d = ImageDraw.Draw(c)
    d.text((270, 120), f'{lab}', font=ImageFont.truetype(FONT, 120), fill=(60, 40, 30), anchor='mm')
    d.text((270, 230), name, font=ImageFont.truetype(FONT, 40), fill=(60, 40, 30), anchor='mm')
    c.convert('RGB').save(os.path.join(OUT, f'card{i}.png'))
lst = os.path.join(OUT, 'cards.txt')
with open(lst, 'w') as f:
    for i, (t0, lab, name) in enumerate(marks):
        t1 = marks[i + 1][0] if i + 1 < len(marks) else t
        f.write(f"file 'card{i}.png'\nduration {t1 - t0:.3f}\n")
    f.write(f"file 'card{len(marks) - 1}.png'\n")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '24',
                '-c:a', 'aac', '-shortest', os.path.join(OUT, 'settsu_voice.mp4')], check=True)
print('ok', t)
