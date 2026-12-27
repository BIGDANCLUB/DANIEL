"""Distance from the shore for the whole Shonan coast -> build/shore.png + shore.json (one map for the sea shader).
  cd ../../3d; FILM=../04-slamdunk-long/3d/shonan python3 ../04-slamdunk-long/3d/shore.py"""
import sys, os, json
sys.path.insert(0, os.getcwd())
import numpy as np
from PIL import Image
from scipy import ndimage
import geo, build_scene as bs
d = bs.Dem((139.4560, 35.2930, 139.5490, 35.3225), [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]); mpp = geo.K / (256 * 2 ** d.z)
q = ndimage.gaussian_filter(ndimage.distance_transform_edt(d.sea) * mpp, 1.2); Image.fromarray(np.clip(q / 400 * 255, 0, 255).astype(np.uint8)).save(bs.OUT + '/shore.png')
a, c = geo.px_to_local(d.ox, d.oy, d.z), geo.px_to_local(d.ox + q.shape[1], d.oy + q.shape[0], d.z); json.dump(dict(rect=[*a, *c], max=400), open(bs.OUT + '/shore.json', 'w')); print(q.shape, a, c)
