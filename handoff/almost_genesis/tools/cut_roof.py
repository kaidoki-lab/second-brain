"""31話目：枝と泥の屋根（P-03、assets/roof_v1.png）を切り抜く → parts/prop_roof.png
白い背景をぬく（ふちとつながった白と、枝のすきまの白）。ふちは少しぼかす
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
a = np.array(Image.open('assets/roof_v1.png').convert('RGB')).astype(int)
wh = (a.min(-1) > 225) & ((a.max(-1) - a.min(-1)) < 30)
lab, n = nd.label(wh); edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
sz = nd.sum(wh, lab, range(1, n + 1))
bg = np.isin(lab, list(edge)) | np.isin(lab, [i + 1 for i in range(n) if sz[i] > 30])     # ふちの白、すきまの白
fg = ~bg; lab2, n2 = nd.label(fg); s2 = nd.sum(fg, lab2, range(1, n2 + 1)); fg = lab2 == (np.argmax(s2) + 1)
al = np.array(Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
im = Image.fromarray(np.dstack([a, al]).astype(np.uint8)); im = im.crop(im.getbbox()); im.save('parts/prop_roof.png'); print(im.size)
