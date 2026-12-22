"""Passengers. Lighter fitted suits derived from the same pattern."""
from tailor import *
from mike import boots

def glasses(w):
    rim=mat('Tortoiseshell','292321',.31)
    x,y,z=w.eye
    for s in [-1,1]:
        a=np.linspace(0,2*pi,37)
        c=np.array([x*s,y-2,z-.06])
        def sq(p):return np.sign(p)*abs(p)**.68
        p=c+np.stack([sq(np.sin(a))*2.77,np.cos(a)*.12,sq(np.cos(a))*1.84],1)
        tube('Glasses',p,.154,rim)
        tube('Temple',spline([c+[2.63*s,0,.77],[7.21*s,y+1,z+.31],[7.69*s,y+6,z],[7.3*s,y+10,z-1.47]],16),.13,rim)
    tube('Bridge',[[x-2.67,y-2,z+.59],[0,y-2.24,z+.73],[2.67-x,y-2,z+.59]],.146,rim)
def suit(w,front,coat):
    shirt=mat('Cotton','dbe3e6')
    tie=mat('Loose blue silk','285083',.47)
    lapel=mat('Lapel','454a52' if not w.fem else '15523b',.57)
    z=joint(w.v,'Neck')[2]-5
    def panel(c,m,base):
        if c[0][2]==-37:c=[(0,.09,-27.4),(0,2.88,-24),(.1,1.47,-4)]
        t=np.linspace(0,len(c)-1,42)
        c=np.array([np.interp(t,np.arange(len(c)),q) for q in np.array(c).T]).T
        u,v=np.meshgrid(np.linspace(-1,1,12),np.linspace(0,1,len(c)))
        a,b,h=np.array(c).T
        p=front(a[:,None]+u*b[:,None],z+h[:,None],off=base+.15)
        solid(grid('Tailoring',p,m,False,bind=w.near(p)),.13)
    panel([(0,.18,-29),(0,3,-19),(0,5,-9),(0,7,2)],shirt,.42)
    for side in [-1,1]:
        panel([(side*.3,.33,-31),(side*3,1.77,-21),(side*6.68,3.12,-9),(side*8.7,2.14,-7),(side*7.35,2.01,2.2)],lapel,.71)
        panel([(side*2.84,.14,-5.67),(side*4.27,1.61,-2.42),(side*4.2,2.12,2.1)],shirt,.82)
    if not w.fem:
        panel([(0,.15,-37),(0,3.26,-33),(.12,1.12,-5)],tie,1.03)
        p=front(0,z-4,off=1.12)
        ball('Loose knot',p,[1.86,1.2,2.18],tie,'Spine2')
    for i in (33,39,45):
        p=front(0,z-i,off=.19)
        ball('Button',p,[.82,.44,.82],lapel,'Spine1')
def briefcase(w):
    hide=mat('Leather','633c2a',.43,bump=.24)
    brass=mat('Clasps','ba995d',.4,.61)
    k='RightHand'
    x,y,z=joint(w.v,k,'tail')
    c=np.array([x-.95,y,z-21])
    rounded('Briefcase',c,[9,36,24],hide,k,1.61)
    rounded('Flap',c+[-4.59,0,5],[1.07,35.33,12],hide,k,.73)
    for a in [-12,12]:
        rounded('Brass',c+[-5.2,a,-1],[.82,3.3,4.1],brass,k,.41)
    tube('Handle',spline([c+[0,-8,11],c+[0,-6,18],c+[0,0,18],c+[0,6,18],c+[0,8,11]],20),.84,hide,k)

def outfit(w):
    tint={'npc_man':'626771','npc_woman':'216b4d','npc_a':'9f5940','npc_b':'294959'}[w.name]
    jacket=textile('Outerwear',tint)
    pants=textile('Slacks','3d414a' if w.name=='npc_man' else '262732')
    front,_=foundation(w,jacket,pants)
    boots(w,mat('Shoes','2c2727',.45),None)
    if w.name in ['npc_man','npc_woman']:suit(w,front,jacket)
    if w.name in ['npc_man','npc_woman']:
        h=joint(w.v,'Hips')[2]
        length=22 if w.fem else 13
        sizes=([0,-3,h-length,23,15],[0,-3,h-5,21.2,15.44],[0,-3,h+1,19.77,14.6],[0,-3.8,h+10,17,12.42])
        bottom=rings(sizes)
        solid(grid('Coat skirts',bottom,jacket,sub=1,bind='Hips'),.22)
        for z in [h-3,h+2]:
            ball('Button',[0,-18.1,z],[.76,.43,.76],mat('Horn','222126'),'Hips')
    if w.name=='npc_man':
        glasses(w)
        briefcase(w)
