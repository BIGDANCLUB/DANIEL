from mesh import *
import face,export
from collections import Counter

def winding(skin,verbose=False):
    for name,loop in skin.topology.items():
        v=np.array(loop)[:12]
        s=name[1]
        for state,p in [('rest',skin.p),*skin.shapes.items()]:
            q=p[v]
            a=q[:-1]
            b=q[1:]
            c=np.roll(b,-1,axis=1)
            d=np.roll(a,-1,axis=1)
            sides=np.stack([np.cross(b-a,c-a)[:,:,2],np.cross(c-a,d-a)[:,:,2]],-1)*s
            bad=np.argwhere(sides>=0)
            if len(bad) and (s>0 or verbose):
                print('fold',name,state,len(bad),'most',round(np.max(sides),3),bad[:2].tolist())
def geometry():
    for m in PARTS:
        tri,_=export.flatten([m])
        nm,pp=m.name,m.p
        cnt=Counter(tuple(sorted(e)) for q in m.f for e in zip(q,q[1:]+q[:1]))
        openedges=sum(n==1 for n in cnt.values())
        assert max(cnt.values())<=2,nm
        a,b,c=(world(pp)-world(pp).mean(0))[tri].transpose(1,0,2)
        if not openedges and np.sum(np.cross(a,b)*c)<=0:print('reverse',nm)
        amin=np.linalg.norm(np.cross(b-a,c-a),axis=1).min()
        if amin<1.e-15:print('degenerate',nm,amin)
        if openedges:print('boundary',nm,openedges)
def inside(skin):
    for st in ['','openSmile','grin','worried','delight','scream','aa','ih','happy']:
        print(st,end=' ')
        for m in PARTS:
            if m.mat not in ('MouthIn','Tongue','Teeth'):continue
            p=m.shapes.get(st,m.p)
            margin=min(face.surf(x,y)-z for x,y,z in p)
            if margin<1.:print(m.name,round(margin,2),end=' ')
        print()
if __name__=='__main__':
    skin=face.sculpt()
    import hair,detail
    detail.ears()
    hair.make_hair()
    finish()
    geometry()
    winding(skin)
    inside(skin)
