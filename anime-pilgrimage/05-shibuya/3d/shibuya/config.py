"""Region 1 of the Shibuya guide: Shibuya, Meiji-jingumae and Shinjuku, Tokyo. Shared tools in ../../../3d with FILM=<this folder>."""
ORIGIN = (35.6595, 139.7005)               # the middle of the scramble crossing
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(138.55, 35.10, 140.25, 36.10), pz=11, dem=[('dem', 10)], step=260, prio=0),
    dict(name='ring', bbox=(139.61, 35.60, 139.80, 35.74), pz=14, dem=[('dem', 13)], step=50, prio=1),
    dict(name='mid', bbox=(139.680, 35.645, 139.722, 35.700), pz=16, dem=FINE, step=14, prio=2),
    dict(name='near', bbox=(139.6920, 35.6530, 139.7110, 35.6720), pz=18, dem=FINE, step=5, prio=3),
    dict(name='shin', bbox=(139.6870, 35.6850, 139.7040, 35.6940), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['mid']
RAIL_BBOX = (139.688, 35.650, 139.712, 35.695)
RAIL_CODES = {}
SITES = []
MODELLED = []
GROUPS = {'shibuya': dict(tiles=['09LD2659', '09LD2668', '09LD2669', '09LD2750', '09LD2751', '09LD2760'], areas=['core', 'miya', 'doge']),
          'forest': dict(tiles=['09LD2721'], areas=['jingu']), 'mori': dict(tiles=['09LD1699'], areas=['mori']),
          'tocho': dict(tiles=['09LD1647'], areas=['tocho']), 'shin': dict(tiles=['09LD1649'], areas=['shin'])}
SURVEY_RECT = {'core': (-370, -268, 424, 332), 'miya': (428, -268, 824, 30), 'doge': (-770, 34, -374, 332), 'jingu': (427, -1172, 823, -874),
               'mori': (-373, -2074, 22, -1776), 'tocho': (-1175, -3578, -780, -3281), 'shin': (-375, -3579, 20, -3282)}
CHECK = {'core': (0, 0), 'miya': (600, -120), 'doge': (-570, 180), 'jingu': (620, -1020), 'mori': (-180, -1920), 'tocho': (-980, -3430), 'shin': (-180, -3430)}
WATER_LEVEL = {k: -20 for k in SURVEY_RECT}
TREE_MAX = 32
DEHAZE = 0.92
PHOTO_SUN = (154, 55)                      # fitted to the shadows in the survey colours
