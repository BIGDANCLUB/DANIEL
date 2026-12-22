"""Scene definition for: Slam Dunk in Real Life (Shonan)."""
# bbox = (lon_w, lat_s, lon_e, lat_n)
PATCHES = [
    # name, bbox, photo zoom, dem sources [(layer, zoom)...] first valid wins, mesh step (m), priority
    dict(name='far',   bbox=(138.45, 34.85, 139.95, 35.65),   pz=11, dem=[('dem', 10)], step=220, prio=0),
    dict(name='ring',  bbox=(139.27, 35.18, 139.70, 35.58),   pz=14, dem=[('dem', 13)], step=45,  prio=1),
    dict(name='mid',   bbox=(139.420, 35.285, 139.530, 35.408), pz=16, dem=[('dem', 14)], step=14, prio=2),
    dict(name='strip', bbox=(139.456, 35.2945, 139.513, 35.3225), pz=18,
         dem=[('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)], step=5, prio=3),
    dict(name='akiba', bbox=(139.4375, 35.3835, 139.4510, 35.3945), pz=18,
         dem=[('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)], step=4, prio=3),
]
BUILDING_AREAS = ['strip', 'akiba']      # patches that get 3D buildings (GSI footprints, estimated heights)
RAIL_BBOX = (139.44, 35.29, 139.56, 35.345)
RAIL_CODES = {'40202000036': 'enoden', '40202000045': 'odakyu', '40202000159': 'monorail'}

SITES = [
    # key, lat, lon, English, Japanese
    dict(key='station', lat=35.30672, lon=139.50055, en='Kamakura-Koko-Mae Sta.', ja='鎌倉高校前駅'),
    dict(key='school',  lat=35.30863, lon=139.50349, en='Kamakura High School', ja='県立鎌倉高校'),
    dict(key='gym',     lat=35.38919, lon=139.44427, en='Akibadai Gymnasium', ja='秋葉台文化体育館'),
    dict(key='beach',   lat=35.31420, lon=139.47050, en='Kugenuma Beach', ja='鵠沼海岸'),
    dict(key='enoshima', lat=35.30031, lon=139.47998, en='Enoshima', ja='江の島'),
    dict(key='fuji',    lat=35.3606, lon=138.7274, en='Mt. Fuji', ja='富士山'),
    dict(key='fujisawa', lat=35.33889, lon=139.48722, en='Fujisawa', ja='藤沢'),
    dict(key='kamakura', lat=35.31903, lon=139.55042, en='Kamakura', ja='鎌倉'),
]

# GSI footprints replaced by hand-made models (web/models/): any footprint containing one of these points is skipped
MODELLED = [dict(key='gym', lat=35.38919, lon=139.44427)]
