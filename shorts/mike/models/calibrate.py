from compare_faces import *
for n in ['mike','emily']:
    reset();w=Actor(n)
    features(w);skin(w);details(w);hair.make(w,True)
    bpy.data.objects['Hair'].hide_render=True
    bpy.data.objects['Hair.preview'].hide_render=False
    cam=studio()
    portrait(w,cam,0)
    cam.data.lens*=1254/930
    cam.data.shift_x*=1254/930
    cam.data.shift_y=(w.cams[0,1]-440)/930
    render(TMP/f'{n}_t.jpg',465,440,5)
