"""Mesh checks with Blender's exact triangle BVH. Distances in millimetres."""
from rig import *
import sys
if (ROOT/'.work/b51').exists():sys.path.insert(0,str(ROOT/'.work/b51'))
import bpy
from mathutils.bvhtree import BVHTree
from build import model
class Tree:
    def __init__(self,p,mode):
        self.p=p
        self.q=posed(p,mode)
        self.f=p.faces()
        self.b=BVHTree.FromPolygons(self.q,self.f,all_triangles=True)
    def contact(self,other=None):
        if other is None:other=self
        hits=self.b.overlap(other.b)
        if other is self:
            hits=[(i,j) for i,j in hits if i<j and not set(self.f[i])&set(self.f[j])]
        return np.asarray(hits,dtype=int).reshape(-1,2)
    def check(self,p2=None):
        if p2 is None:p2=self
        hits=self.contact(p2)
        if len(hits):
            ai,bi=[np.unique(o.f[h]) for o,h in zip((self,p2),hits.T)]
            print(self.p.tile,p2.p.tile if p2 is not self else 'SELF',len(hits),ai.min(),ai.max(),bi.min(),bi.max(),'at',np.round(self.q[ai].min(0)),np.round(self.q[ai].max(0)))
        return len(hits)
if __name__=='__main__':
    model()
    for m in (sys.argv[1:] or ['T','rest','raise','bend','chair','drive']):
        print('--',m)
        a,l,k,t,j=[Tree(next(p for p in parts if p.tile.startswith(q)),m) for q in ['arm','leg','Bodice','Skirt / press','Skirt / inner']]
        for p in [a,l,k,t,j]:p.check()
        for x,y in [(a,k),(a,t),(l,t),(l,j),(t,j)]:x.check(y)
        for p in parts:
            if p.tile.startswith('nail') and p.name.startswith('L'):a.check(Tree(p,m))
            if p.tile.startswith(('Turned','Vamp')) and p.name.startswith('L'):l.check(Tree(p,m))
        if m=='drive':
            for obj in [a,l,k,t,j]:
                print('rim clearance',obj.p.tile, torus(obj.q).min())
                if obj is a:
                    for subdivision in [4,12]:
                        tri=a.q[a.f]
                        print('sampled min',min(torus(np.einsum('nce,c->ne',tri,np.array([i,f,subdivision-i-f])/subdivision)).min() for i in range(subdivision+1) for f in range(subdivision-i+1)))
