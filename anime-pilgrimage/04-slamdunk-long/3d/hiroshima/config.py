"""Region 2: Hiroshima - the Green Arena, the university gym in Gion and Yuki Onsen. Heights of buildings and trees are estimates."""
ORIGIN = (34.4200, 132.4000)
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(131.60, 33.90, 133.30, 35.00), pz=11, dem=[('dem', 10)], step=260, prio=0),
    dict(name='ring', bbox=(132.18, 34.33, 132.56, 34.54), pz=14, dem=[('dem', 13)], step=45, prio=1),
    dict(name='mid', bbox=(132.415, 34.378, 132.492, 34.470), pz=16, dem=[('dem', 14)], step=14, prio=2),
    dict(name='midy', bbox=(132.212, 34.453, 132.270, 34.496), pz=16, dem=[('dem', 14)], step=12, prio=2),
    dict(name='green', bbox=(132.4435, 34.3900, 132.4670, 34.4065), pz=18, dem=FINE, step=5, prio=3),
    dict(name='ishida', bbox=(132.4460, 34.4405, 132.4670, 34.4575), pz=18, dem=FINE, step=5, prio=3),
    dict(name='yuki', bbox=(132.2290, 34.4655, 132.2510, 34.4825), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['green', 'ishida', 'yuki']
RAIL_BBOX = (132.42, 34.38, 132.48, 34.42)
RAIL_CODES = {}
SITES = []
MODELLED = [dict(key='arena', lat=34.39944, lon=132.45507), dict(key='arena2', lat=34.39920, lon=132.45591), dict(key='ishida', lat=34.45107, lon=132.45594)]
SURVEY_RECT = {'none': (1e7, 1e7, 1e7 + 1, 1e7 + 1)}
