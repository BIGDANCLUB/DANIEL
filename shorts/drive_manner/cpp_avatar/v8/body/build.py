"""Minase body, Blender 5.1. All outputs stay in this directory."""
import sys
sys.dont_write_bytecode=True
from mesh import *
from limbs import arm,leg
from clothes import knit
from belt import belt
from skirt import skirt,carry_lap
from boots import boot
from export import make_glb

def model():
    parts.clear()
    for side in (0,1):
        arm(side);leg(side);boot(side)
    knit();skirt();carry_lap();belt()
    from cloth_uv import unwrap
    unwrap(parts)
    from rig import pose_keys
    pose_keys()
    for p in parts:
        assert len(set(v for f in p.f for v in f))==len(p.p),p.name
    print('Part count',len(parts),'quads',sum(sum(len(f)==4 for f in p.f) for p in parts))
    for category in sorted({p.group for p in parts}):
        pp=[p for p in parts if p.group==category]
        print(category,len(pp),sum(len(p.f) for p in pp))
if __name__=='__main__':
    full='--fast' not in sys.argv and '--trial' not in sys.argv
    if full:from blender_file import write_blend
    model()
    from rig import settings
    (ROOT/".work").mkdir(exist_ok=True)
    (OUT/'pose_params.json').write_text(json.dumps(settings(),indent=2)+'\n')
    import surface
    if '--trial' in sys.argv:
        surface.D=ROOT/'.work/trial'
        surface.D.mkdir(exist_ok=True)
    tex=surface.paint("--fast" not in sys.argv)
    dest=ROOT/".work" if "--trial" in sys.argv else ROOT
    make_glb(dest/"body.glb",tex)
    if full:write_blend(tex)
