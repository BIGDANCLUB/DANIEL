"""Shared geometry + cached tile access (GSI tiles)."""
import math, os, sys, io, time, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')      # map tiles are shared between films
FILM = os.path.abspath(os.environ.get('FILM', HERE))   # folder with the film's config.py, build/ and cache/lidar/
sys.path.insert(0, FILM)
import config
LAT0, LON0 = getattr(config, 'ORIGIN', (35.3100, 139.4900))          # scene origin
C = 40075016.686
K = C * math.cos(math.radians(LAT0))    # metres per unit of normalised mercator, at the origin

def norm(lat, lon):
    x = (lon + 180.0) / 360.0
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2
    return x, y
NX0, NY0 = norm(LAT0, LON0)

def to_local(lat, lon):
    """-> (x east, z south) in metres"""
    x, y = norm(lat, lon)
    return (x - NX0) * K, (y - NY0) * K

def local_to_norm(x, z):
    return x / K + NX0, z / K + NY0

URLS = {
    'photo': 'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg',
    'dem5a': 'https://cyberjapandata.gsi.go.jp/xyz/dem5a_png/{z}/{x}/{y}.png',
    'dem5b': 'https://cyberjapandata.gsi.go.jp/xyz/dem5b_png/{z}/{x}/{y}.png',
    'dem5c': 'https://cyberjapandata.gsi.go.jp/xyz/dem5c_png/{z}/{x}/{y}.png',
    'dem':   'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png',
    'bvmap': 'https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/{z}/{x}/{y}.pbf',
}
_stats = {'net': 0, 'bytes': 0}

def tile_bytes(layer, z, x, y):
    """Cached fetch. Returns bytes or None (tile does not exist)."""
    ext = URLS[layer].rsplit('.', 1)[1]
    p = os.path.join(CACHE, layer, str(z), str(x), f'{y}.{ext}')
    if os.path.exists(p):
        return open(p, 'rb').read()
    if os.path.exists(p + '.404'):
        return None
    os.makedirs(os.path.dirname(p), exist_ok=True)
    url = URLS[layer].format(z=z, x=x, y=y)
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'map-video-builder/0.1'})
            with urllib.request.urlopen(req, timeout=40) as r:
                b = r.read()
            with open(p + '.tmp%d' % threading.get_ident(), 'wb') as f:
                f.write(b)
            os.replace(p + '.tmp%d' % threading.get_ident(), p)
            _stats['net'] += 1; _stats['bytes'] += len(b)
            return b
        except urllib.error.HTTPError as e:
            if e.code == 404:
                open(p + '.404', 'w').close()
                return None
            time.sleep(1.5 * (attempt + 1))
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError('fetch failed ' + url)

def prefetch(layer, z, xs, ys, workers=6):
    jobs = [(layer, z, x, y) for x in xs for y in ys]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda a: tile_bytes(*a), jobs))

def photo_tile(z, x, y, depth=0):
    """RGB 256x256 array, falling back to parent zooms when missing. None if nothing."""
    b = tile_bytes('photo', z, x, y)
    if b:
        try:
            return np.asarray(Image.open(io.BytesIO(b)).convert('RGB'))
        except Exception:
            pass
    if depth >= 4 or z <= 9:
        return None
    par = photo_tile(z - 1, x // 2, y // 2, depth + 1)
    if par is None:
        return None
    ox, oy = (x % 2) * 128, (y % 2) * 128
    sub = Image.fromarray(par[oy:oy + 128, ox:ox + 128]).resize((256, 256), Image.BICUBIC)
    return np.asarray(sub)

def dem_tile(layer, z, x, y):
    """float32 256x256, NaN where no data. None if tile missing."""
    b = tile_bytes(layer, z, x, y)
    if not b:
        return None
    a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24).astype(np.float32) * 0.01
    h[v == 2 ** 23] = np.nan
    return h

def px_bounds(bbox, z):
    """bbox=(lon0,lat0,lon1,lat1) -> integer global pixel bounds (x0,y0,x1,y1) at zoom z"""
    lon0, lat0, lon1, lat1 = bbox
    n = 256 * 2 ** z
    xa, ya = norm(lat1, lon0)   # NW
    xb, yb = norm(lat0, lon1)   # SE
    return int(math.floor(xa * n)), int(math.floor(ya * n)), int(math.ceil(xb * n)), int(math.ceil(yb * n))

def px_to_local(px, py, z):
    n = 256 * 2 ** z
    return (px / n - NX0) * K, (py / n - NY0) * K
