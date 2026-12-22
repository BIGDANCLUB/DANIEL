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
    for r in (0,45,90):
        view(cam,w.eye[2]*.01-.012,.30,r,y=-.056)
        render(TMP/f'{name}{r}.jpg',480,480,5)
