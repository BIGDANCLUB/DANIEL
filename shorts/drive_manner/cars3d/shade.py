"""Bake ambient visibility in the closed pose. Do not bake direct light or the sky."""
from pathlib import Path
import subprocess,ctypes as ct
import numpy as np
import os
def ambient(scene,groups):
    path=Path('.cache/shade.so').resolve()
    path.parent.mkdir(exist_ok=True)
    if not path.is_file() or Path('shade.cpp').stat().st_mtime>path.stat().st_mtime:
        subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fopenmp','-fPIC','-shared','shade.cpp','-o',str(path)],check=True)
    lib=ct.CDLL(str(path))
    spans={}
    P,N,F=[],[],[]
    i=0
    def add(p,n,f):
        nonlocal i
        P.append(p)
        N.append(n)
        F.append(f+i)
        i+=len(p)
    for k,(p,n,f,_) in groups.items():
        if scene.mats[k[1]].get('alphaMode'):continue
        spans[k]=slice(i,i+len(p))
        add(p,n,f)
    # Include the three instances of the rotating meshes as occluders.
    for name,src in scene.reuse.items():
        for (part,m),(p,n,f,u) in groups.items():
            if part!=src:continue
            sign=[-1,1,-1] if name in scene.turn else [1,1,1]
            add((p-scene.origins[src])*sign+scene.origins[name],n*sign,f)
    p,n,f=[np.ascontiguousarray(np.concatenate(x),dtype) for x,dtype in [(P,'f'),(N,'f'),(F,'i')]]
    out=np.zeros((len(p),2),'f')
    rays=int(os.environ.get('AO_RAYS',256))
    print('ambient visibility',i,'vertices',rays,'directions',flush=True)
    lib.bake.restype=None
    lib.bake(len(p),len(f),*[ct.c_void_p(x.ctypes.data) for x in [p,n,f,out]],rays)
    # Thin sheets share both faces. Select the brighter side, leaving the reverse usable.
    light=(out.max(axis=1)*4/rays).clip(0,1)
    a,b,c=f.T
    j=np.r_[a,b,b,c,c,a]
    l=np.r_[b,a,c,b,a,c]
    weights=1./(.008+np.linalg.norm(p[j]-p[l],axis=1))
    totals=np.bincount(j,weights,minlength=len(p))
    for _ in range(3):
        filtered=np.bincount(j,weights*light[l],minlength=len(p))/np.maximum(totals,1.e-5)
        light=.54*light+.46*filtered
    result={}
    for key,index in spans.items():
        part,m=key
        value=light[index]
        if part in ['Cockpit','SteeringWheel','Cabin'] or m in ['Hide','Fabric','Liner','Trim','Thread','Fascia']:
            x=.21+.76*value
            if m in ['Tick','Indicator','LCD']:x=.66+.34*value
        elif m in ['Chrome','Machine','Mirror','Shadow chrome','Crystal']:
            x=.34+.66*value
        elif m in ['Body','Roof']:
            x=.34+.66*value**.8
        else:x=.17+.83*value
        result[key]=x
    return result
