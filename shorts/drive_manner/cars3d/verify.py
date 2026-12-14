"""Independent checks on the exported buffers and wheel swept volumes."""
from pathlib import Path
import struct,math,sys,json
import numpy as np
from mesh import rot,X,Y,Z
def read(name):
    data=Path('out',name+'.glb').read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    buf=memoryview(data)[28+n:]
    def arr(i):
        ac=doc['accessors'][i]
        v=doc['bufferViews'][ac['bufferView']]
        return np.frombuffer(buf[v['byteOffset']:v['byteOffset']+v['byteLength']],dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']]).reshape(ac['count'],-1)
    parts={}
    def walk(i,offset):
        nd=doc['nodes'][i]
        offset=offset+nd.get('translation',[0]*3)
        if 'mesh' in nd:
            for p in doc['meshes'][nd['mesh']]['primitives']:
                a=p['attributes']
                m=doc['materials'][p['material']]['name']
                pos=arr(a['POSITION'])
                normal=arr(a['NORMAL'])
                assert np.isfinite(pos).all()
                assert np.allclose(np.linalg.norm(normal,axis=1),1,atol=1e-4)
                if 'rotation' in nd:pos=pos*[-1,1,-1]
                parts[nd['name'],m]=(pos+offset,arr(p['indices']).reshape(-1,3))
        for child in nd.get('children',[]):walk(child,offset)
    for i in doc['scenes'][0]['nodes']:walk(i,np.zeros(3))
    return doc,parts
def test(name,verbose=False):
    doc,parts=read(name)
    spec=json.loads(Path('out/seats.json').read_bytes())['cars'][name]
    p=np.concatenate([v[0] for v in parts.values()])
    assert sum(len(f) for p,f in parts.values())==spec['mesh']['triangles']
    result={'world_bounds_m':[p.min(0).round(6).tolist(),p.max(0).round(6).tolist()]}
    print(name,result)
    assert -.0003<=p.min(0)[1]<.0001
    names={node['name'] for node in doc['nodes']}
    assert set(['Car','Door_R','Door_L','SteeringWheel']+spec['wheels']['steer_nodes']+spec['wheels']['spin_nodes'])<=names
    byname={nd['name']:nd for nd in doc['nodes']}
    assert np.allclose(byname['Door_R']['translation'],spec['driver_door']['pivot'])
    assert np.allclose(byname['SteeringWheel']['translation'],spec['steering_center'])
    assert spec['mesh']['bytes']==Path('out',name+'.glb').stat().st_size
    assert len(spec['seats'])==(6 if name=='van' else 4)
    assert byname['Car']['extras']=={k:v for k,v in spec.items() if k!='mesh'}
    assert not any('uri' in item for item in doc['images']+doc['buffers'])
    axle=spec['wheels']['centers']
    angles=[-25,-15,0,15,25]
    r=spec['wheels']['radius']
    wid=.121 if name=='van' else .084
    hits={}
    # Sample triangles near each axle, including interior points on long triangles.
    for (part,m),(p,f) in parts.items():
        if part.startswith(('Wheel','Axle','Steer')):continue
        for label in ['FR','FL','RR','RL']:
            o=np.array(axle[label])
            pos=p-o
            bounds=np.array([.3,r,r+.04])
            a=pos[f]
            k=((a.min(1)<bounds)&(a.max(1)>-bounds)).all(1)
            a=a[k]
            if not len(a):continue
            pts=[a.reshape(-1,3)]
            for n in [1,3,7,15,31]:
                a=a[np.ptp(a,1).max(1)>.042*n]
                if not len(a):break
                t=np.arange(1,n+1)/(n+1)
                pts.extend([(a[:,i,None,:]*(1-t)[None,:,None]+a[:,(i+1)%3,None,:]*t[None,:,None]).reshape(-1,3) for i in [0,1,2]])
                pts.append(a.mean(1))
            pts=np.concatenate(pts)
            for angle in (angles if label.startswith('F') else [0]):
                A=rot(Y,math.radians(angle))
                x,y,z=(pts@A).T
                rad=(y*y+z*z)**.5
                clearance=np.maximum(abs(x)-wid*np.minimum(1,.82+(r-rad)*5),rad-r)
                if clearance.min()<-.001:
                    if verbose:
                        h=(round(-clearance.min()*1000),angle,(pts[clearance.argmin()]+o).round(3).tolist())
                        key=(label,part,m)
                        hits[key]=max(h,hits.get(key,h))
                    else:hits[label,part,m]=True
    if verbose:
        for k,h in hits.items():print(*k,h)
    result['wheel_clearance_test']={'wheels':list(axle),'front_angles_deg':angles,'approximate_intrusions':len(hits)}
    print(len(hits),'intrusions')
    assert not hits, 'Possible wheel/body interference'
    return result
if __name__=='__main__':
    names=sys.argv[1:] or ['van','kei_mint','kei_yellow']
    results={name:test(name,True) for name in names}
    if not sys.argv[1:]:Path('out/geometry_checks.json').write_text(json.dumps(results,indent=2)+'\n')
