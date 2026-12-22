from tailor import *
import mike,emily,hair
for name in sys.argv[1:] or ['mike','emily']:
    reset();w=Actor(name)
    face.features(w)
    (mike if name=='mike' else emily).outfit(w)
    face.details(w);hair.make(w,True)
    bpy.data.objects['Hair'].hide_render=True
    bpy.data.objects['Hair.preview'].hide_render=False
    cam=studio()
    for a in [0,180,55]:
        view(cam,HEIGHT[name]/200,HEIGHT[name]/100+.18,a)
        render(TMP/f'{name}cloth{a}.jpg',574,900,3)
