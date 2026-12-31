"""The survey photo of the scramble is full of daytime people and cars. Wipes them out around the crossing (large median, then fine asphalt grain);
the zebra stripes are drawn by web/places.js.   FILM=<shibuya folder> python3 crossing_ground.py   (keeps the original as *.orig.jpg)"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../3d')
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import geo
p = geo.FILM + '/build/sv_core_0_0.jpg'; k = p.replace('.jpg', '.orig.jpg')
if not os.path.exists(k): shutil.copy(p, k)
R = json.load(open(geo.FILM + '/build/survey_core.json'))['rect']; im = Image.open(k).convert('RGB'); W, H = im.size; m = (R[2] - R[0]) / W
r = 110; a, b = int((-r - R[0]) / m), int((-r - R[1]) / m); n = int(2 * r / m); q = im.crop((a, b, a + n, b + n)); v = np.asarray(q).astype(np.float32)
s = np.asarray(q.resize((n // 2, n // 2), Image.BOX)); s = np.stack([ndimage.median_filter(s[..., c], 13) for c in range(3)], -1); s = np.asarray(Image.fromarray(s).resize((n, n), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
g = s.mean(2, keepdims=True); s = g + (s - g) * .45; s = np.clip(s, 70, 150)                                        # paving and asphalt, little colour
rng = np.random.default_rng(3).normal(0, 1, (n, n)); s = s + (rng * 3.5 + ndimage.gaussian_filter(rng, 5) * 34)[..., None]
y, x = np.mgrid[0:n, 0:n]; d = np.hypot(x - n / 2, y - n / 2) * m; w = np.clip((96 - d) / 22, 0, 1)[..., None]
im.paste(Image.fromarray(np.clip(v * (1 - w) + s * w, 0, 255).astype(np.uint8)), (a, b)); im.save(p, quality=93, subsampling=0); print('ground cleaned within', 96, 'm')
