import face,detail,hair,atlas,inspect_form
from mesh import *
face.sculpt([])
detail.ears()
hair.make_hair()
finish()
atlas.layout()
print(len(PARTS),sum(len(f)==4 for m in PARTS for f in m.f),min(min(m.p[:,1]) for m in PARTS))
inspect_form.geometry()
