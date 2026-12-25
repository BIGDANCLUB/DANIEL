"""Fades the outer rim of each photo patch into the photo of the patch around it, so that no rectangle shows from high up. Works on the built textures; keeps the originals in build/unblended/.
  python3 blend_edges.py hida koumi"""
import sys, json, os, shutil
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None


def look(a, sat, con, gain):                                     # the shader's grade, so that patches with different grades still meet
    l = (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]; return np.maximum(l + (a - l) * sat, 0) * gain


for r in sys.argv[1:]:
    B = f'{r}/build/'; sc = json.load(open(B + 'scene.json'))['patches']; os.makedirs(B + 'unblended', exist_ok=True)
    def load(c):
        k = B + 'unblended/' + c['tex']
        t = B + c['tex']; mark = k + '.done'                      # a texture that is newer than our own last write was rebuilt: take it as the new original
        if not os.path.exists(mark) or os.path.getmtime(t) > os.path.getmtime(mark) + .5: shutil.copy(t, k)
        return Image.open(k).convert('RGB')
    def sample(p, rect, W, H):                                   # the patch p over a rectangle
        o = Image.new('RGB', (W, H)); 
        for c in p['chunks']:
            q = c['rect']; im = Image.open(B + c['tex']).convert('RGB'); sx, sz = im.width / (q[2] - q[0]), im.height / (q[3] - q[1])
            x0, x1, z0, z1 = max(q[0], rect[0]), min(q[2], rect[2]), max(q[1], rect[1]), min(q[3], rect[3])
            if x1 <= x0 or z1 <= z0: continue
            t = im.resize((max(1, round((x1 - x0) / (rect[2] - rect[0]) * W)), max(1, round((z1 - z0) / (rect[3] - rect[1]) * H))), Image.BICUBIC, box=((x0 - q[0]) * sx, (z0 - q[1]) * sz, (x1 - q[0]) * sx, (z1 - q[1]) * sz)); o.paste(t, (round((x0 - rect[0]) / (rect[2] - rect[0]) * W), round((z0 - rect[1]) / (rect[3] - rect[1]) * H)))
        return (np.asarray(o).astype(np.float32) / 255) ** 2.2
    for name, outer, rim in (('ring', 'far', .30), ('mid', 'ring', .22), ('near', 'mid', .36)):
        p = sc[name]; R = p['rect']; w = min(R[2] - R[0], R[3] - R[1]) * rim
        for c in p['chunks']:
            im = load(c); W, H = im.size; a = (np.asarray(im).astype(np.float32) / 255) ** 2.2; q = c['rect']; o = sample(sc[outer], q, W, H)
            if outer == 'far': o = look(o, .72, 1, 1.45 / 1.05) * .92
            X = np.linspace(q[0], q[2], W, dtype=np.float32); Z = np.linspace(q[1], q[3], H, dtype=np.float32); d = np.minimum(np.minimum(X - R[0], R[2] - X)[None], np.minimum(Z - R[1], R[3] - Z)[:, None]); k = np.clip(d / w, 0, 1); k = (k * k * (3 - 2 * k))[..., None]
            Image.fromarray((np.clip(a * k + o * (1 - k), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(B + c['tex'], quality=90); open(B + 'unblended/' + c['tex'] + '.done', 'w').close()
        print(r, name, 'rim', round(w), 'm')
