"""Region 2 of the Shibuya guide: Sendai, Miyagi (station, Jozenji-dori, the castle hill, Izumi-Chuo). Heights of buildings and trees are estimates."""
ORIGIN = (38.2601, 140.8820)               # the west side of Sendai Station
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(140.20, 37.90, 141.60, 38.65), pz=11, dem=[('dem', 10)], step=240, prio=0),
    dict(name='ring', bbox=(140.79, 38.20, 140.96, 38.35), pz=14, dem=[('dem', 13)], step=45, prio=1),
    dict(name='mid', bbox=(140.840, 38.240, 140.900, 38.280), pz=16, dem=FINE, step=14, prio=2),
    dict(name='izumi', bbox=(140.8680, 38.3140, 140.8930, 38.3330), pz=17, dem=FINE, step=6, prio=3),
    dict(name='near', bbox=(140.8500, 38.2480, 140.8880, 38.2715), pz=17, dem=FINE, step=6, prio=3),
]
BUILDING_AREAS = ['mid', 'izumi']
RAIL_BBOX = (140.84, 38.24, 140.90, 38.335)
RAIL_CODES = {}
SITES = []
MODELLED = []
SURVEY_RECT = {'none': (1e7, 1e7, 1e7 + 1, 1e7 + 1)}
GLOW = ['mid', 'izumi']                    # street lights cover both parts of the city
BUSY = [[-60, 20, 200, .9], [-520, -160, 260, .8], [-1050, -640, 300, .7], [-900, -900, 220, .75], [-120, -7020, 180, .8]]   # x, z, radius, strength: the station, the arcades, Jozenji Avenue, Kokubuncho, Izumi-Chuo
TALL = [[-250, 0, 420, 95], [-900, -120, 520, 75], [-1000, -800, 480, 62], [500, 100, 300, 60], [-100, -7000, 260, 42]]      # guessed heights: x, z, radius, metres at the middle
