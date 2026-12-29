"""Local face orientation, UV, skin, connected parts, and posed clearance."""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from sheets import PARTS,make,length,unit
from build import HERE,OUT,BI,BONES,POS,read_glb,weights,seated,world
def inverted(m):
    p=m.p
    x,y,z,w=(p.reshape(-1,3)[m.faces()]).transpose(1,0,2)
    def check(q):
        out=np.einsum('ij,ij->i',unit(q),m.n.reshape(-1,3))
        return out.reshape(p.shape[0]-1,p.shape[1])
    k=m.nu
    u=unit(np.cross(y-x,z-x))
    v=unit(np.cross(z-x,w-x))
    n=-m.n[:-1].reshape(-1,3)
    cos=(n*unit(u+v)).sum(1).reshape(-1,p.shape[1])
    return cos[:,:k],(u*v).sum(1).reshape(-1,p.shape[1])[:,:k]
def main():
    make()
    for m in PARTS.values():
        a,b=inverted(m)
        if a.min()<0. or b.min() < 0.:
            print(m.name,'N',np.round(a.min(),2),np.where(a.min(1)<0)[0], 'triangle flip',np.where(b.min(1)<0)[0],len(a))
if __name__=='__main__':main()
