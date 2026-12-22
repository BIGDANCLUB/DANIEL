from face import *
for name in sys.argv[1:] or ['mike','emily']:
    reset()
    w=Actor(name)
    features(w)
    skin(w)
    details(w)
    if (Path(__file__).parent/'hair.py').exists():
        import hair
        hair.make(w)
    cam=studio()
    for k,r in enumerate((0,34,90)):
        portrait(w,cam,k)
        cam.data.lens*=1.46
        cam.data.shift_x*=1.46
        cam.data.shift_y=(w.cams[k,1]-414)/1254*1.46
        render(TMP/f'{name}{r}.jpg',560,560,5)
