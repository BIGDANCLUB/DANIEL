"""Yotsuya only, after survey_build.py: lifts the measured roof colours to the level of the national photo around them, and
the street at the foot of the stairs lies in deep shade in the aerial photo. Evens it out to plain asphalt around the camera.
  python3 street.py   (keeps the originals as *.orig*)"""
import os, shutil, json, numpy as np
from PIL import Image
from scipy import ndimage
p = 'yotsuya/build/sv_suga_0_0.jpg'; k = p.replace('.jpg', '.orig.jpg')
if not os.path.exists(k): shutil.copy(p, k)
M = np.asarray(Image.open(k).convert('RGB')).astype(np.float32); R = json.load(open('yotsuya/build/survey_suga.json'))['rect']; H, W = M.shape[:2]; m = (R[2] - R[0]) / W
X = R[0] + (np.arange(W) + .5) * m; Z = R[1] + (np.arange(H) + .5) * m; d = np.minimum(np.hypot(X[None] - 88, Z[:, None] - 16), np.hypot(X[None] - 94, Z[:, None] - 4)); w = np.clip((30 - d) / 10, 0, 1)[..., None]
L = M.mean(2); low = ndimage.gaussian_filter(L, 1.2 / m); n = np.random.default_rng(3).normal(0, 1, (H, W)); g = np.clip(112 + (L - low) * .5 + n * 3 + ndimage.gaussian_filter(n, 6) * 60, 60, 190)[..., None] * np.array([1, .99, .965])
Image.fromarray(np.clip(M * (1 - w) + g * w, 0, 255).astype(np.uint8)).save(p, quality=92)
for a in ('suga', 'shina'):
    p = f'yotsuya/build/survey_{a}.json'; k = p + '.orig'
    if not os.path.exists(k): shutil.copy(p, k)
    d = json.load(open(k))
    for b in d['buildings']: b['roof'] = [int(max(20, min(238, (v - 15) * 1.30 * g))) for v, g in zip(b['roof'], (.97, 1, 1.05))]
    json.dump(d, open(p, 'w'))
