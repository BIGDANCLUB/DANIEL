"""Region 1 of "Your Name in Real Life": Yotsuya and Shinanomachi, Tokyo. Shared tools in ../../../3d with FILM=<this folder>."""
ORIGIN = (35.6854, 139.7225)
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(136.85, 35.15, 140.15, 36.65), pz=11, dem=[('dem', 10)], step=420, prio=0),
    dict(name='ring', bbox=(139.62, 35.60, 139.83, 35.77), pz=14, dem=[('dem', 13)], step=50, prio=1),
    dict(name='mid', bbox=(139.695, 35.662, 139.750, 35.707), pz=16, dem=FINE, step=14, prio=2),
    dict(name='near', bbox=(139.7090, 35.6720, 139.7360, 35.6970), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['near']
RAIL_BBOX = (139.709, 35.676, 139.736, 35.690)
RAIL_CODES = {}
SITES = []
MODELLED = []
PHOTO_SUN = (143, 50)                      # fitted to the shadows in the survey colours (two places agree)
SURVEY_RECT = {'suga': (-366, -96, 430, 200), 'shina': (-366, 200, 30, 802)}
CHECK = {'suga': (80, 60), 'shina': (-220, 640)}
WATER_LEVEL = {'suga': -20, 'shina': -20}
RAIL_CODES = {'40201000121': 'chuo'}
DEHAZE = 0.92
