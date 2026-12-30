def projected_gap(points, triangles):
    """Distance along +Z to the visible part of a mesh at each sample xy."""
    # Bin points along x. Only a narrow run can lie inside a given triangle.
    order = np.argsort(points[:,0])
    xs = points[order,0]
    lo = triangles.min(axis=1)
    hi = triangles.max(axis=1)
    start = xs.searchsorted(lo[:,0]-1.e-8)
    stop = xs.searchsorted(hi[:,0]+1.e-8, side='right')
    count = stop-start
    faces = np.repeat(np.arange(len(count)),count)
    sample = order[np.arange(count.sum())+(stop-count.cumsum())[faces]]
    y = points[sample,1]
    valid = (lo[faces,1] <= y) & (y <= hi[faces,1])
    sample = sample[valid]
    a,b,c = triangles[faces[valid]].transpose((1,0,2))
    d = points[sample]-a
    b -= a
    c -= a
    def det(p,q):
        return p[:,0]*q[:,1]-p[:,1]*q[:,0]
    den = det(b,c)
    den[abs(den)<1.e-12] = np.nan
    u,v = det(d,c)/den,det(b,d)/den
    inside = (u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.+1.e-8)
    out = np.full(len(points), np.inf)
    np.minimum.at(out,sample[inside],(d[:,2]-u*b[:,2]-v*c[:,2])[inside])
    return out


def poses(data):
    doc,access = data
    mesh = {}
    tris = {}
    for m in doc['meshes']:
        name = m['name']
        if name not in EYE:continue
        p=m['primitives'][0]
        rest=access(p['attributes']['POSITION'])
        xyz=(rest-[0,Y0,0])/(S,-S,S)
        delta={k:access(v['POSITION'])/(S,-S,S) for k,v in zip(m['extras']['targetNames'],p['targets'])}
        mesh[name]=(xyz,delta)
        indices=access(p['indices']).reshape(-1,3)
        if name=='Face':
            x,y,z=xyz.T
            mask=(y>182)&(y<291)&(abs(x)<100)&(abs(x)>7)&(z>60)
            indices=indices[mask[indices].all(1)]
        tris[name]=indices

    def morph(name, pose):
        xyz,delta=mesh[name]
        p=xyz.copy()
        for k,w in pose.items():
            if k in delta:p+=w*delta[k]
        return p

    results={}
    def extreme(name,value,pose,maximum=False):
        if name not in results or (value>results[name][0] if maximum else value<results[name][0]):
            results[name]=(float(value),pose)

    expressions=[{},*({k:1.} for k in VOWELS+EMOTION+BLINK)]
    expressions.extend({'blink':b,'smile':s} for s in (0.,.5,1.) for b in (.25,.5,.75,.9,.98,1.))
    gazes=[{},*({k:1.} for k in LOOK)]
    combos=0
    for expression in expressions:
        lashes=morph('Lash',expression)
        line=morph('LidLine',expression)
        hair=np.concatenate([lashes,line[line[:,1]<275]])
        skin=morph('Face',expression)[tris['Face']]
        for gaze in gazes:
            pose=expression|gaze
            iris=morph('Iris',pose)[tris['Iris']]
            lights=morph('EyeShine',pose)
            gap=projected_gap(lights,iris)*S*1000
            extreme('glint_min_mm',gap.min(),pose)
            extreme('glint_max_mm',gap.max(),pose,True)
            extreme('left_and_right_ratio',np.mean(np.isfinite(gap)),pose)
            # Every point should be behind the skin if its xy is outside
            # the aperture. Only uncovered lights remain visible.
            cover=projected_gap(lights,skin)*S*1000
            extreme('behind_lid_min_mm',-np.max(cover[np.isfinite(cover)],initial=-1.e6),pose)
            shut=any(pose.get(k)==1. for k in ['blink','smilingEyes','closedSmile','delight'])
            if shut:
                extreme('closed_cover_mm',-np.minimum(cover,projected_gap(lights,lashes[tris['Lash']])*S*1000).max(),pose)
            extreme('lash_iris_mm',projected_gap(hair,iris).min()*S*1000,pose)
            combos+=1
    print(combos, results)
    return dict(poses=combos,checks=results)
