from scene import *
from expression import presets
def props(r,action):
    metal=mat('Bar','484c56',.47,.68)
    oak=mat('Wood','825032',.48)
    if action=='hang':
        a=r.matrix_world@r.pose.bones['LeftHandMiddle1'].head
        tube('Bar',[[-95,a.y*100,a.z*100],[95,a.y*100,a.z*100]],2.04,metal,None,20)
    if action=='sit':
        h=(r.matrix_world@r.pose.bones['LeftUpLeg'].head).z-.108
        rounded('Seat',[0,-.06,h-.025],[.58,.48,.05],oak,None,.013)
        for x in (-.22,.22):
            for y in (-.24,.13):
                rounded('Leg',[x,y,h/2-.03],[.047,.047,h-.04],metal,None,.006)
    if action=='pushup':
        for side in ['Left','Right']:
            a=r.matrix_world@r.pose.bones[side+'Hand'].head
            rounded('Load',[a.x,a.y-.04,(a.z-.067)*.5],[.22,.31,a.z-.067],metal,None,.011)

def poses(test=False):
    modes=['stand','walk','run','sit','squat','crawl','hang','pushup','hug']
    reset();cam=studio();floor()
    r=load('mike')
    items=[]
    for a in modes:
        if a=='hug':
            e=load('emily')
            embrace(r,e)
            ground(e)
            expression(e,CloseEyes=1,Smile=.04);expression(r,CloseEyes=1,Smile=.25)
        else:pose(r,a)
        ground(r,.32 if a=='hang' else .002)
        old=set(bpy.context.scene.objects)
        props(r,a)
        z,span,az,y={'stand':(.97,2.19,15,-.04),'walk':(.95,2.2,42,-.04),'run':(.8,2.06,58,-.02),
            'sit':(.75,1.78,43,-.18),'squat':(.66,1.52,47,-.29),'crawl':(.45,2.07,55,-.07),
            'hang':(1.32,2.96,22,-.05),'pushup':(.43,2.18,63,.035),'hug':(.97,2.09,4,0)}[a]
        view(cam,z,span,az,y,pitch=7 if a in ['crawl','pushup','squat'] else 2)
        path=TMP/f'motion_{a}.jpg'
        render(path,360 if test else 650,360 if test else 650,2 if test else 3)
        items.append((path,a.upper()))
        for o in set(bpy.context.scene.objects)-old:bpy.data.objects.remove(o,do_unlink=True)
    tile(items,3,TMP/'posegrid.jpg' if test else OUT/'poses.jpg',360 if test else 650,360 if test else 650)
def joy_steps():
    reset();r=load('emily');cam=studio()
    result=[]
    for amount,angle in [(.33,0),(.67,0),(1,0),(1,27)]:
        path=TMP/'emilyJoyTears.jpg'
        if amount!=1 or angle:
            expression(r,JoyTears=amount)
            view(cam,1.589,.293,angle,y=-.085)
            path=TMP/f'joy_{amount}_{angle}.jpg'
            render(path,496,496,4)
        tag=f'JoyTears  {amount:.2f}'+(f'   {angle}°' if angle else '')
        result.append((path,tag))
    return result

def looks():
    from checks import render_looks
    items=[]
    for n in ['mike','emily']:
        render_looks(n)
        for a in presets:items.append((TMP/f'{n}{a}.jpg',a))
    tile(items+joy_steps(),4,OUT/'expressions.jpg',496,496)
if __name__=='__main__':
    for m in sys.argv[1:]:
        if m=='looks':looks()
        if m in ['poses','test']:poses(m=='test')
        if m=='cast':cast(True)
