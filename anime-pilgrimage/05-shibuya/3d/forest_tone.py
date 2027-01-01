"""The close survey photo of the forest (tile 'mori') was taken in another season and light than the wide photo around it, so from far away,
where the 3D trees are left out, its outline showed as a dark square. Match its colours to the wide photo and blend its edges into it.
  python3 forest_tone.py   (last, after shrine.py; safe to run twice)   -> build/sv_mori_tone.jpg, chunk texture in build/survey_mori.json"""
import json, os
import numpy as np
from PIL import Image, ImageFilter
B = os.path.dirname(os.path.abspath(__file__)) + '/shibuya/build/'
s = json.load(open(B + 'survey_mori.json')); x0, z0, x1, z1 = s['rect']
c = json.load(open(B + 'scene.json'))['patches']['mid']['chunks'][0]; X0, Z0, X1, Z1 = c['rect']
im = Image.open(B + 'sv_mori_0_0.jpg').convert('RGB'); W, H = im.size
Image.MAX_IMAGE_PIXELS = None; mid = Image.open(B + c['tex']).convert('RGB'); mw, mh = mid.size
fx, fz = mw / (X1 - X0), mh / (Z1 - Z0)
ref = mid.transform((W, H), Image.AFFINE, ((x1 - x0) / W * fx, 0, (x0 - X0) * fx, 0, (z1 - z0) / H * fz, (z0 - Z0) * fz), Image.BICUBIC)
a, r = np.asarray(im).astype(float), np.asarray(ref).astype(float)
wood = lambda q: q.mean(2) < np.percentile(q.mean(2), 80)                       # trees only, not gravel and roofs
blur = np.asarray(im.filter(ImageFilter.GaussianBlur(4))).astype(float)         # same coarseness as the wide photo, so the spread compares
ma, sa, mr, sr = blur[wood(blur)].mean(0), blur[wood(blur)].std(0), r[wood(r)].mean(0), r[wood(r)].std(0)
k = np.clip(sr / sa, .6, 1.3); out = np.clip((a - ma) * k + mr, 0, 255)
u, v = np.meshgrid((np.arange(W) + .5) / W * (x1 - x0), (np.arange(H) + .5) / H * (z1 - z0)); e = np.minimum(np.minimum(u, x1 - x0 - u), np.minimum(v, z1 - z0 - v))
w = np.clip(e / 45, 0, 1); w = (w * w * (3 - 2 * w))[..., None]
Image.fromarray((out * w + r * (1 - w)).astype(np.uint8)).save(B + 'sv_mori_tone.jpg', quality=94)
s['chunks'][0]['tex'] = 'sv_mori_tone.jpg'; json.dump(s, open(B + 'survey_mori.json', 'w'))
print('wood mean', ma.round(), '->', mr.round(), 'spread x', k.round(2), 'mid px/m', round(fx, 2))
