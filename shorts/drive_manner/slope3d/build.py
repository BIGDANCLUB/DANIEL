"""Generate a standalone road and separate, vehicle-local inserts."""
import argparse
from geometry import *
from roadbed import road
from junction import junction
from neighborhood_set import surrounds

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('part', choices=['slope', 'inserts', 'all'], default='all', nargs='?')
    parser.add_argument('--draft', action='store_true', help='Skip ambient occlusion baking')
    args = parser.parse_args()
    if args.part != 'inserts':
        palette()
        road()
        junction()
        surrounds()
        save_asset('slope', 0 if args.draft else 32, dict(
            grade=GRADE, blend=EASE, lane=LANE, rail=RAIL, stopLine=STOP,
            crosswalk=[-4.85,-1.73], crossStreet=[0,8], signalHeads=['Downhill','FromLeft','FromRight']))
    if args.part != 'slope':
        from cabin_parts import inserts
        inserts(args.draft)
