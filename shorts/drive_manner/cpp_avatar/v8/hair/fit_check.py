"""Profile clearances and inner-iris visibility with the assembled v8n face."""
import sys, json
import numpy as np
from audit import read, PARTS, make, world, weights, HERE, MERGED, OUT, at_height, transform, length, unit
from motion_test import animate
from review_views import VIEWS

def surface(parts):
    from mathutils.bvhtree import BVHTree
    v,f=[],[]
    offset=0
    for p,idx in parts:
        v.append(p)
        f.append(idx+offset)
        offset+=len(p)
    return BVHTree.FromPolygons(np.vstack(v).tolist(),np.vstack(f).tolist(),all_triangles=True)

def actor():
    doc,get=read(MERGED)
    parts={}
    for mesh in doc['meshes']:
        name=mesh['name']
        if name in ('Iris','Lash','LidLine','Brow','Face','EyeWhite') or 'Neck' in name or 'Bodice' in name:
            prim=mesh['primitives'][0]
            p,j,w=[get(prim['attributes'][k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
            parts[name]=(transform(p,j,w,0,True)*1000,get(prim['indices']).reshape(-1,3))
    return parts

def cameras(parts,keys):
    # Count only inner-half iris vertices already visible through the eyelid.
    # A hair-free ray starts at the iris itself and ends at the studio camera.
    skin=surface([parts[n] for n in ('Face','EyeWhite','Lash','LidLine')])
    iris=parts['Iris'][0].astype(float)
    rays={}
    for key in keys:
        yaw,pitch,target,field,_,x=VIEWS[key]
        a,b=np.deg2rad([yaw,pitch])
        d=field*.5/np.tan(np.deg2rad(8))
        cam=1000*np.array([x+d*np.sin(a)*np.cos(b),target+d*np.sin(b),d*np.cos(a)*np.cos(b)])
        for side,s in [('L',-1),('R',1)]:
            half=iris[iris[:,0]*s>0]
            half=half[half[:,0]*s<=abs(half[:,0].mean())]
            rays[key+'.'+side]=[(p,cam-p) for p in half if skin.ray_cast(p,cam-p)[0] is None]
    return rays

def visibility(parts,full=True,step=.15):
    from mathutils.bvhtree import BVHTree
    keys=['bang_front','bang_minus32','bang_plus32','minus40','plus40','bang_high','m3_14','m6_20']
    rays=cameras(parts,keys)
    out={k:dict(samples=len(q),max_hidden=0) for k,q in rays.items()}
    v,uv,f=[],[],[]
    start=0
    for m in PARTS.values():
        if not m.name.startswith(('Shoulder.','Bangs.','Trace.','Temple.','Foundation')):continue
        p=world(m.p.reshape(-1,3))
        v.append(p)
        uv.append(m.uv.reshape(-1,2))
        f.append(start+m.faces()[:,[0,1,2,0,2,3]].reshape(-1,3))
        start+=len(p)
    p,u,idx=np.vstack(v),np.vstack(uv),np.vstack(f).tolist()
    j,w=weights(p)
    times=[None,*np.arange(0,14,step)] if full else [None,0,1.2,2.4,4.5,7.2,10.35,13.05]
    for t in times:
        q=p*1000 if t is None else animate(p,u,j,w,t,0,0)
        b=BVHTree.FromPolygons(q.tolist(),idx,all_triangles=True)
        for key,lines in rays.items():
            hits=sum(b.ray_cast(x,d)[0] is not None for x,d in lines)
            if hits>out[key]['max_hidden']:
                out[key].update(max_hidden=hits,time_s=t)
    return dict(frames=len(times),step_s=step if full else None,inner_iris=out)

def clearance(parts):
    face=surface([parts['Face']])
    bodice=surface([p for name,p in parts.items() if 'Bodice' in name or 'Neck' in name])
    features={k:surface([parts[k]]) for k in ('Brow','Lash','LidLine')}
    ranges={}
    for m in PARTS.values():
        p=world(m.p.reshape(-1,3))*1000
        p=np.vstack([p,p[m.faces()[:,[0,2]]].mean(1)])
        h=1657-p[:,1]
        def measure(key,tree,q):
            if len(q):ranges.setdefault(key,[]).extend(tree.find_nearest(x)[3] for x in q)
        if m.name.startswith(('Bangs.','Trace.')):
            measure('forehead',face,p[h>=80])
        if m.name.startswith(('Bangs.','Trace.','Shoulder.')):
            for key,tree in features.items():measure(key,tree,p[(h>=110)&(h<=180)])
        if m.name.startswith('Shoulder.'):
            measure('cheek',face,p[(h>=155)&(h<=215)])
            measure('chest',bodice,p[h>=310])
            measure('ends',bodice,world(m.p[-1])*1000)
    return {k:np.round([min(q),max(q)],2).tolist() for k,q in ranges.items()}

def side_motion():
    # Compare ordered centres at the same height through a full sway cycle.
    data={}
    for side in ('Left','Right'):
        pieces=[PARTS['Shoulder.'+side+str(i)] for i in range(4)]+[PARTS['Shoulder.Fine.'+side]]
        v=[world(m.p[:,[0,m.nu]].reshape(-1,3)) for m in pieces]
        uv=np.vstack([m.uv[:,[0,m.nu]].reshape(-1,2) for m in pieces])
        p=np.vstack(v)
        j,w=weights(p)
        idx=np.cumsum(list(map(len,v)))[:-1]
        order,gap=[],[]
        for t in np.arange(0,14,.15):
            q=animate(p,uv,j,w,t,1.,0)
            q[:,1]=1657-q[:,1]
            groups=[a.reshape(-1,2,3) for a in np.split(q,idx)]
            for i,(a,b) in enumerate(zip(groups,groups[1:])):
                h=np.arange(163,min(a[-1,0,1],b[-1,0,1]),1.)
                ai,ao,bi,bo=[at_height(x,h) for x in (a[:,0],a[:,1],b[:,0],b[:,1])]
                if i==3:gap.extend(length((bi+bo)*.5-ao))
                else:
                    d=unit(ao-ai+bo-bi)
                    order.append(((bi+bo-ai-ao)*.5*d).sum(1).min())
        data[side]=dict(min_pitch_mm=round(float(min(order)),2),
                        companion_mm=np.round([min(gap),max(gap)],2).tolist())
    return data

def main():
    for path in (HERE/'.bpy51',HERE/'../body/.work/b51'):
        if (path/'bpy/5.1').is_dir():
            sys.path.insert(0,str(path))
            break
    import bpy
    make()
    parts=actor()
    short='--sample' in sys.argv
    data=visibility(parts,not short,.025 if '--dense' in sys.argv else .15)
    data['rest_mm']=clearance(parts)
    data['sway']=side_motion()
    print(data)
    if not short:(OUT/'fit.json').write_text(json.dumps(data,indent=2)+'\n')
    assert all(q['samples'] and not q['max_hidden'] for q in data['inner_iris'].values())
    for side in data['sway'].values():
        assert side['min_pitch_mm']>0
        assert all(2<=gap<=5 for gap in side['companion_mm'])
    for name,lo,hi in [('forehead',6,14),('chest',3,12),('ends',3,12)]:
        assert all(lo<=d<=hi for d in data['rest_mm'][name])

if __name__=='__main__':main()
