"""Minase body, Blender 5.1. All outputs stay in this directory."""
import sys
sys.dont_write_bytecode=True
from mesh import *
from limbs import arm,leg
from clothes import knit,skirt,belt
from boots import boot
from export import make_glb

def model():
    parts.clear()
    for side in (0,1):
        arm(side);leg(side);boot(side)
    knit();skirt();belt()
    for p in parts:
        assert len(set(v for f in p.f for v in f))==len(p.p),p.name
    print('Part count',len(parts),'quads',sum(sum(len(f)==4 for f in p.f) for p in parts))
    for category in sorted({p.group for p in parts}):
        pp=[p for p in parts if p.group==category]
        print(category,len(pp),sum(len(p.f) for p in pp))
if __name__=='__main__':
    model()
    make_glb(ROOT/'body.glb')
