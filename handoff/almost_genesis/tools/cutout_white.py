"""白背景の小道具の絵を、透過PNGに切り抜く（外側からつながった白だけを抜く。中の白は残す）。
使い方: python cutout_white.py 入力.png 出力.png [しきい値 235]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, dst = sys.argv[1], sys.argv[2]
th = int(sys.argv[3]) if len(sys.argv) > 3 else 235
im = Image.open(src).convert('RGB'); a = np.array(im).astype(np.int16)
white = (a.min(2) >= th) & ((a.max(2) - a.min(2)) < 25)
lab, _ = ndimage.label(white)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
alpha = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert('RGBA'); out.putalpha(alpha)
out = out.crop(out.getbbox()); out.save(dst); print(dst, out.size)
