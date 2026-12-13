import bpy,os,math
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("models/minase.blend"))
sc=bpy.context.scene
b=bpy.data.objects
for frame in (1,7,13,19,25,37,49,55,61,67,73,85,97):
 sc.frame_set(frame)
 dg=bpy.context.evaluated_depsgraph_get()
 def tree(n):
  return BVHTree.FromObject(b[n],dg)
 skirt=tree('Knife pleats')
 print(frame,'skirt vs leg',*[len(skirt.overlap(tree("Leg"+side))) for side in (".L",".R")],end=' ')
 print('neck vs collar',len(tree("Mock neck").overlap(tree("Neck"))),end=' ')
 print('arms vs hair',end=' ')
 locks=[(o.name,tree(o.name)) for o in bpy.data.collections["Hair"].objects if any(q in o.name for q in ('Long lock','Behind ear','Outer wisp'))]
 for side in (".L",".R"):
  arm=tree("Shoulder to palm"+side)
  print([n for n,l in locks if arm.overlap(l)], end=' ')
 print()
