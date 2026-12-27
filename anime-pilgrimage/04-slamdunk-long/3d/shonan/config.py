"""Region 1: Shonan. The first film's map (same origin) plus the coast to Sakanoshita and the park at Hiratsuka."""
ORIGIN = (35.3100, 139.4900)
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(138.45, 34.85, 139.95, 35.65), pz=11, dem=[('dem', 10)], step=220, prio=0),
    dict(name='ring', bbox=(139.27, 35.18, 139.70, 35.58), pz=14, dem=[('dem', 13)], step=45, prio=1),
    dict(name='mid', bbox=(139.420, 35.285, 139.565, 35.408), pz=16, dem=[('dem', 14)], step=14, prio=2),
    dict(name='midh', bbox=(139.318, 35.318, 139.372, 35.362), pz=16, dem=[('dem', 14)], step=14, prio=2),
    dict(name='strip', bbox=(139.456, 35.2945, 139.513, 35.3225), pz=18, dem=FINE, step=5, prio=3),
    dict(name='strip2', bbox=(139.513, 35.2990, 139.5485, 35.3165), pz=18, dem=FINE, step=5, prio=3),
    dict(name='akiba', bbox=(139.4375, 35.3835, 139.4510, 35.3945), pz=18, dem=FINE, step=4, prio=3),
    dict(name='hira', bbox=(139.3300, 35.3340, 139.3530, 35.3500), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['strip', 'strip2', 'akiba', 'hira']
RAIL_BBOX = (139.44, 35.29, 139.56, 35.345)
RAIL_CODES = {'40202000036': 'enoden', '40202000045': 'odakyu', '40202000159': 'monorail'}
SITES = [dict(key='gym', lat=35.38919, lon=139.44427, en='Akibadai Gymnasium', ja='秋葉台文化体育館')]
MODELLED = [dict(key='gym', lat=35.38919, lon=139.44427), dict(key='hira1', lat=35.34162, lon=139.33889), dict(key='hira2', lat=35.34148, lon=139.33815), dict(key='hira3', lat=35.34128, lon=139.33930)]
SURVEY = {'koshi': ['09MD5231'], 'saka': ['09MD5331', '09MD5332'], 'hira': ['09MC4824', '09MC4822']}      # 'cross' and 'gym' are taken over from the first film
# inside the survey tiles, local metres; the gymnasium at Hiratsuka straddles the edge of the survey and is modelled by hand
SURVEY_RECT = {'cross': (232, -742, 2208, 742), 'gym': (-4800, -9760, -3832, -8272), 'koshi': (-768, 13, 216, 749), 'saka': (3228, -2, 5206, 736), 'hira': (-13690, -4448, -12792, -2958)}
CHECK = {'cross': (1098, 360), 'gym': (-4157, -8784), 'koshi': (-100, 350), 'saka': (3900, 500), 'hira': (-13300, -3500)}
