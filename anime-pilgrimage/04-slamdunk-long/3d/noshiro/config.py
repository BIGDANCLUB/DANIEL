"""Region 3: Noshiro, Akita. Heights of buildings and trees are estimates."""
ORIGIN = (40.2100, 140.0215)
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(139.30, 39.70, 140.90, 40.70), pz=11, dem=[('dem', 10)], step=240, prio=0),
    dict(name='ring', bbox=(139.93, 40.12, 140.16, 40.30), pz=14, dem=[('dem', 13)], step=45, prio=1),
    dict(name='mid', bbox=(139.982, 40.180, 140.064, 40.238), pz=16, dem=[('dem', 14)], step=14, prio=2),
    dict(name='near', bbox=(140.0080, 40.2000, 140.0350, 40.2180), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['near']
RAIL_BBOX = (140.00, 40.19, 140.05, 40.22)
RAIL_CODES = {}
SITES = []
MODELLED = [dict(key='gym', lat=40.21122, lon=140.02047)]
SURVEY_RECT = {'none': (1e7, 1e7, 1e7 + 1, 1e7 + 1)}
