"""Scene definition for: Evangelion in Real Life (Hakone). Used by the shared tools in ../../3d with FILM=<this folder>."""
ORIGIN = (35.2400, 139.0300)
# name, bbox (lon_w, lat_s, lon_e, lat_n), photo zoom, dem sources (first valid wins), mesh step (m), priority
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far',   bbox=(138.45, 34.85, 139.75, 35.65), pz=11, dem=[('dem', 10)], step=220, prio=0),
    dict(name='ring',  bbox=(138.88, 35.10, 139.20, 35.36), pz=14, dem=[('dem', 13)], step=36, prio=1),
    dict(name='mid',   bbox=(138.965, 35.190, 139.075, 35.300), pz=16, dem=FINE, step=10, prio=2),
    dict(name='yuval', bbox=(139.080, 35.215, 139.122, 35.247), pz=17, dem=FINE, step=6, prio=2),
    dict(name='plain', bbox=(138.990, 35.228, 139.028, 35.276), pz=17, dem=FINE, step=6, prio=3),
]
BUILDING_AREAS = []                       # buildings come from the survey and from PLATEAU
RAIL_BBOX = (138.985, 35.22, 139.125, 35.262)
RAIL_CODES = {'40202000261': 'tozan', '40206800093': 'ropeway'}
SITES = [
    dict(key='yumoto', lat=35.2333, lon=139.1037, en='Hakone-Yumoto Station', ja='箱根湯本駅'),
    dict(key='owakudani', lat=35.24186, lon=139.02081, en='Owakudani', ja='大涌谷'),
    dict(key='togendai', lat=35.23786, lon=138.99458, en='Togendai', ja='桃源台'),
    dict(key='sengoku', lat=35.2640, lon=139.0120, en='Sengokuhara', ja='仙石原'),
    dict(key='futago', lat=35.20737, lon=139.0479, en='Mt. Futago', ja='下二子山'),
    dict(key='kintoki', lat=35.28973, lon=139.00482, en='Mt. Kintoki', ja='金時山'),
    dict(key='fuji', lat=35.3606, lon=138.7274, en='Mt. Fuji', ja='富士山'),
]
MODELLED = []
SURVEY = {'yumoto': ['09MC8314'], 'owaku': ['09MC7143'], 'togen': ['09MC8022'], 'sengo': ['09MC7112'], 'futago': ['09MC9211']}
TREE_MAX = 42                              # cedars in the caldera are taller than the suburb trees of film 1
PHOTO_SUN = (167, 33)                      # fitted to the shadows in the orthophotos: a late-autumn late morning
SURVEY_RECT = {'yumoto': (6116, 684, 7112, 1432), 'owaku': (-888, -768, 108, -18), 'togen': (-3878, 10, -2882, 758),
               'sengo': (-1904, -3016, -910, -2268), 'futago': (1140, 2978, 2136, 3728)}
CHECK = {'yumoto': (6700, 790), 'owaku': (-250, -600), 'togen': (-3150, 160), 'sengo': (-1600, -2800), 'futago': (1600, 3500)}
LEAF_MIN = -22                             # autumn leaves: brown and grey crowns count too
WATER_LEVEL = {'togen': 723.6}             # Lake Ashi
NATIONAL_PHOTO = ['owaku']                 # the survey photo of Owakudani is covered with steam
DEHAZE = 0.92
# where the camera comes close outside the survey tiles: name, (x0, z0, x1, z1), spacing of the trees in metres
FOREST = [('kintoki', (-3100, -5900, -1500, -4700), 5.5), ('valley', (-1500, -1100, 160, 420), 6.0), ('yumoto', (5300, 100, 7700, 2000), 5.6), ('front', (-900, -2900, 200, -1400), 5.6),
          ('plain', (-3700, -4700, -900, -1500), 8.5), ('futago', (1000, 3728, 2700, 4600), 5.0), ('futago_w', (400, 2300, 1140, 3728), 7.0), ('futago_e', (2136, 2700, 2700, 3728), 7.0)]
PATCHES.insert(1, dict(name='fuji', bbox=(138.58, 35.22, 138.885, 35.49), pz=13, dem=[('dem', 12)], step=60, prio=1))
MATCH = 45                                 # metres: scale above which the survey photo takes the tone of the national photo


def flatten(p, M, mpp):
    """Even out the patchwork of flights in the national photo (tone at the scale of 250 m drawn towards one forest tone)."""
    if p['name'] not in ('ring', 'mid', 'yuval', 'plain'): return M
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    k = max(1, int(round(25 / mpp))); H, W = M.shape[:2]; S = (np.asarray(Image.fromarray(M).resize((W // k, H // k), Image.BOX)).astype(np.float32) / 255) ** 2.2
    L = ndimage.gaussian_filter(S, (250 / (mpp * k),) * 2 + (0,)); T = np.array([0.090, 0.110, 0.055]); r = np.clip((T + .006) / (L + .006), .4, 2.2) ** .62; out = np.empty_like(M)
    for c in range(3): out[..., c] = np.clip(M[..., c].astype(np.float32) * np.asarray(Image.fromarray((r[..., c] ** (1 / 2.2)).astype(np.float32)).resize((W, H), Image.BILINEAR)), 0, 255)
    return out
