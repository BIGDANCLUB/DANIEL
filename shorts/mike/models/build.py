"""Build clean appendable Blender collections."""
from studio import *
import face,hair,rig,mike,emily,expression,rescue
def make(n):
    reset()
    w=Actor(n)
    face.features(w)
    if n=="mike":
        import physique
        physique.apply(w)
    if w.main:
        (mike if n=='mike' else emily).outfit(w)
    else:
        import npc
        npc.outfit(w)
    face.details(w)
    hair.make(w,True)
    if n=='mike':rescue.damage(w)
    rig.rig(w)
    if w.main:expression.actions(w)
    if n=='mike':rescue.controls(w)
    if n=='mike':
        import correction
        correction.overhead(w.rig)
        physique.corrective(w)
    rig.export(w)
if __name__=='__main__':
    for n in sys.argv[1:] or HEIGHT:make(n)
