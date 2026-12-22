from gallery import *
def render_looks(name,fast=False,only=None):
    reset();w=load(name)
    cam=studio()
    actions=['Smile','Focus','Shout','Pain','Relief','CloseEyes','Blink','OpenMouth']
    if name=='emily':actions+=['JoyTears']
    for k,a in enumerate(actions):
        if only and a not in only: continue
        expression(w,**{a:1})
        if name=='mike':
            w['Rescue']=a in ('Shout','Pain')
            w.update_tag()
        view(cam,1.744 if name=='mike' else 1.589,.293,0 if k in [0,3,5,6,7,8] else 21,y=-.085)
        path=TMP/f'{name}{a}.jpg'
        render(path,288 if fast else 496,288 if fast else 496,3 if fast else 4)
def render_pose(name):
    reset();w=load('mike');cam=studio()
    pose(w,name)
    ground(w)
    view(cam,1,2.37,24,pitch=5)
    render(TMP/f'pose_{name}.jpg',440,496,3)
if __name__=='__main__':
    if 'quick' in sys.argv:
        for n in sys.argv[2:]:render_looks(n,True)
    else:
        for n in sys.argv[1:]:render_pose(n)
