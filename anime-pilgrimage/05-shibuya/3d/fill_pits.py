"""Underground openings leave holes in the survey ground: raise everything far below its surroundings. Decks and embankments of the expressway stand up as walls: cut them down to the street.  FILM=<folder> python3 fill_pits.py <area>…"""
import json, os, sys
import numpy as np
from scipy import ndimage
B = os.environ['FILM'] + '/build/'
for a in sys.argv[1:]:
    m = json.load(open(B + f'survey_{a}.json')); f = B + m['heights']; g = np.fromfile(f, np.float32).reshape(m['gh'], m['gw']); s = g[::3, ::3]
    ref = ndimage.percentile_filter(s, 45, size=31); ref = ndimage.zoom(ref, (g.shape[0] / s.shape[0], g.shape[1] / s.shape[1]), order=1); bad = ndimage.binary_dilation(g < ref - 5.0, iterations=3)
    low = ndimage.gaussian_filter(ndimage.grey_opening(s, size=(17, 17)), 3); low = ndimage.zoom(low, (g.shape[0] / s.shape[0], g.shape[1] / s.shape[1]), order=1); high = ndimage.binary_dilation(g > low + 3.2, iterations=3); sh = np.clip(ndimage.gaussian_filter(high.astype(np.float32), 2) * 2, 0, 1); g = g * (1 - sh) + np.minimum(g, low + .3) * sh
    soft = ndimage.gaussian_filter(bad.astype(np.float32), 2); soft = np.clip(soft * 2, 0, 1); o = g * (1 - soft) + ref * soft; o.astype(np.float32).tofile(f); print(a, 'filled', int(bad.sum()), 'm2, cut', int(high.sum()), 'm2, lowest', round(float(g.min()), 1), '->', round(float(o.min()), 1))
