"""Build clean appendable Blender collections."""
from studio import *
import face,hair,rig,mike,emily,expression,rescue,physique,oral
def make(n):
    reset()
    w=Actor(n)
    face.features(w)
    if n=="mike":
        physique.apply(w)
    if w.main:
        (mike if n=='mike' else emily).outfit(w)
    else:
        import npc
        npc.outfit(w)
    if w.main:physique.relief_maps(w)
    face.details(w)
    hair.make(w,True)
    if n=='mike':rescue.damage(w)
    if n=='emily':emily.tear(w)
    rig.rig(w)
    if n=='emily':emily.tear_control(w)
    if w.main:expression.actions(w)
    if n=='emily':
        oral.lid_colour(w)
        emily.wet_eyes(w)
    if n=='mike':rescue.controls(w)
    if n=='mike':
        import correction
        correction.overhead(w.rig)
        physique.corrective(w)
    from articulation import upgrade
    upgrade(w.rig)
    rig.export(w)
if __name__=='__main__':
    for n in sys.argv[1:] or HEIGHT:make(n)
