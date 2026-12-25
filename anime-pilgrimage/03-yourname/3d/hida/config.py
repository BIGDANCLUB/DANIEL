"""Region 2: Hida-Furukawa, Gifu. No open survey can be reached from here: heights of buildings and trees are estimates."""
ORIGIN = (36.2380, 137.1870)
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(136.85, 35.15, 140.15, 36.65), pz=11, dem=[('dem', 10)], step=420, prio=0),
    dict(name='ring', bbox=(137.08, 36.15, 137.30, 36.33), pz=14, dem=[('dem', 13)], step=40, prio=1),
    dict(name='mid', bbox=(137.158, 36.214, 137.216, 36.262), pz=16, dem=FINE, step=12, prio=2),
    dict(name='near', bbox=(137.1770, 36.2300, 137.1990, 36.2460), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['near']
RAIL_BBOX = (137.170, 36.222, 137.205, 36.252)
RAIL_CODES = {}
SITES = []
MODELLED = []
SURVEY_RECT = {'none': (1e7, 1e7, 1e7 + 1, 1e7 + 1)}
RAIL_CODES = {'40201000110': 'takayama'}
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from tone import balance, balance_where_blue, even
BLACK, GAIN = (.012, .030, .052), (1.42, 1.22, 1.10)          # the photo of Hida is veiled in blue


def tone(M): return balance(M, BLACK, GAIN)


def flatten(p, M, mpp):
    if p['name'] == 'far': return M
    if p['name'] == 'near': return balance(M, (.010, .026, .042), (1.22, 1.15, 1.10))      # the town keeps its grey streets; blend_edges.py hides the seam
    return even(balance_where_blue(M, mpp, BLACK, GAIN), mpp, (.085, .105, .050), 250, .74)
