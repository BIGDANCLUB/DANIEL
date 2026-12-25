"""Region 3: Lake Matsubara, Koumi, Nagano. Heights of trees and buildings are estimates."""
ORIGIN = (36.0520, 138.4570)
FINE = [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)]
PATCHES = [
    dict(name='far', bbox=(136.85, 35.15, 140.15, 36.65), pz=11, dem=[('dem', 10)], step=420, prio=0),
    dict(name='ring', bbox=(138.32, 35.94, 138.56, 36.13), pz=14, dem=[('dem', 13)], step=36, prio=1),
    dict(name='mid', bbox=(138.425, 36.028, 138.489, 36.078), pz=16, dem=FINE, step=11, prio=2),
    dict(name='near', bbox=(138.4460, 36.0420, 138.4690, 36.0610), pz=18, dem=FINE, step=5, prio=3),
]
BUILDING_AREAS = ['near']
RAIL_BBOX = (138.45, 36.04, 138.49, 36.07)
RAIL_CODES = {}
SITES = []
MODELLED = []
SURVEY_RECT = {'none': (1e7, 1e7, 1e7 + 1, 1e7 + 1)}
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from tone import even


def flatten(p, M, mpp): return even(M, mpp, (.170, .140, .085), 300, .86) if p['name'] == 'ring' else M
