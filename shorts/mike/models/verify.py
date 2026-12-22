from gallery import *
for n in sys.argv[1:]:
    reset()
    rig=load(n)
    cam=studio()
    for angle in (0,149,50):
        view(cam,HEIGHT[n]/200,HEIGHT[n]/100+.2,angle)
        render(TMP/f'{n}ok{angle}.jpg',552,800,3)
    for test in ['stand','walk','run','sit','squat','crawl','hang','pushup','hug']:
        pose(rig,test)
        ground(rig)
        print(n,test,round(rig.location.z,4),flush=True)
