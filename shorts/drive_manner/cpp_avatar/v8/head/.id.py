from mesh import *
import hair, sys, export
hair.make_hair();finish()
a,b=np.deg2rad([float(x) for x in sys.argv[1:3]])
all_f=[]
for m in PARTS:
 tri,_=export.flatten([m])
 p=m.p-[0,209,0]
 arr=p@np.array([[cos(a),sin(a)*sin(b),sin(a)*cos(b)],[0,cos(b),-sin(b)],[-sin(a),cos(a)*sin(b),cos(a)*cos(b)]])
 arr[:,:2]=arr[:,:2]*817/432+817/2
 all_f.append((m.name,arr[tri]))
for click in sys.argv[3:]:
 x,y=map(float,click.split(','))
 sel=[]
 for m,P in all_f:
    if x<P[:,:,0].min() or x>P[:,:,0].max() or y<P[:,:,1].min() or y>P[:,:,1].max():continue
    t,p,q=P.transpose(1,0,2)
    p=p-t;q=q-t
    r=[x,y]-t[:,:2]
    D=p[:,0]*q[:,1]-p[:,1]*q[:,0]
    D[D==0]=1.e-10
    u=(r[:,0]*q[:,1]-r[:,1]*q[:,0])/D
    v=(p[:,0]*r[:,1]-p[:,1]*r[:,0])/D
    ok=(u>=0)&(v>=0)&(u+v<=1)
    if ok.any():sel.append((round(float((t[:,2]+u*p[:,2]+v*q[:,2])[ok].max()),1),m))
 print(click,*sorted(sel,reverse=True)[:5])
