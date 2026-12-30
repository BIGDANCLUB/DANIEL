"""Shape and topology checks in rest, at authored weights and through transitions."""
from mesh import *
import face,hair,detail,export,atlas
from collections import Counter
from itertools import combinations,product
from expression import KEYS,VOWELS,LOOK,BLINK
import json

def morph(m,values):
    value=m.p.copy()
    for key,w in values.items():
        if key in m.shapes:value+=w*(m.shapes[key]-m.p)
    return value

def winding(skin,p):
    for name,loop in skin.topology.items():
        # Stop at the rolled edge. The inner faces turn back into the socket.
        q=p[np.asarray(loop[:RIM+1]),:2]
        a=q[:-1]
        b=q[1:]
        c=np.roll(b,-1,axis=1)
        d=np.roll(a,-1,axis=1)
        det=lambda u,v:u[...,0]*v[...,1]-u[...,1]*v[...,0]
        areas=np.stack([det(b-a,c-a),det(c-a,d-a)],axis=-1)*name[1]
        assert np.all(areas<0),(name,np.max(areas),np.argwhere(areas>=0)[:4])
        n=len(loop[-1])//2
        assert (q[-1,1:n,1]<q[-1,:n:-1,1]).all(),name

def geometry():
    for m in PARTS:
        tri,_=export.flatten([m])
        cnt=Counter(tuple(sorted(e)) for q in m.f for e in zip(q,q[1:]+q[:1]))
        openedges=sum(n==1 for n in cnt.values())
        assert max(cnt.values())<=2,m.name
        if openedges:
            assert m.name in ('Face','Mouth','Neck','Crown lining','Forehead lining') or m.name.startswith(('Iris.','White.','Dew.','Spark.')),m.name
        for k,p in [('rest',m.p),*m.shapes.items()]:
            a,b,c=(p-p.mean(0))[tri].transpose(1,0,2)
            if not openedges:assert np.sum(np.cross(a,b)*c)<0,(m.name,k)
            area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
            assert np.min(area)>1.e-10,(m.name,k,area.min())
        if m.mat.startswith('Hair'):continue
        # Discontinuous seams may reverse orientation, each island must be regular.
        uvtri=np.array([t for v in m.charts for t in ([v[:3],v[[0,2,3]]] if len(v)==4 else [v])])
        a,b,c=uvtri.transpose(1,0,2)
        det=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
        assert np.all(abs(det)>1.e-13),m.name
        if m.name.startswith('Ear.'):
            rear=a[:,0]>.644
            assert np.all(det[rear]*det[rear][0]>0) and np.all(det[~rear]*det[~rear][0]>0)
        elif m.name!='Face' and not m.name.startswith('Sapphire'):
            assert np.all(det*det[0]>0),m.name

def behind_surface(probes,faces):
    """Barycentrically sample actual morphed skin, allowing gaps at open lips."""
    lo=faces.min(1)
    hi=faces.max(1)
    margin=1.e6
    for k in range(0,len(probes),128):
        sample=probes[k:k+128]
        x,y,z=sample[:,None,:].transpose(2,0,1)
        i,j=np.nonzero((x>=lo[:,0])&(y>=lo[:,1])&(x<=hi[:,0])&(y<=hi[:,1]))
        if not len(i):continue
        a,b,c=faces[j].transpose(1,0,2)
        d=sample[i]-a
        b-=a
        c-=a
        det=lambda b,c:b[:,0]*c[:,1]-b[:,1]*c[:,0]
        denom=det(b,c)
        u=det(d,c)/denom
        v=det(b,d)/denom
        inside=(u>=0)&(v>=0)&(u+v<=1)
        if inside.any():
            margin=min(margin,float(np.min((b[:,2]*u+c[:,2]*v-d[:,2])[inside])))
    return margin

def spoken_smiles():
    for key,s,v in product(VOWELS,(.25,.5,.75,1.),(.25,.5,.75,1.)):
        yield {'smile':s,key:v}

def inside(skin):
    tri,_=export.flatten([skin])
    ids=np.ravel(skin.topology['mouth',1][:RIM+1])
    test=tri[np.isin(tri,ids).all(1)]
    worst=1.e6
    poses=[{},*({k:1.} for k in face.MOUTH),*spoken_smiles()]
    for pose in poses:
        q=morph(skin,pose)[test]
        for mat in ('Teeth','Tongue'):
            points=np.concatenate([morph(m,pose) for m in PARTS if m.mat==mat])
            gap=behind_surface(points,q)
            worst=min(worst,gap)
            assert gap>0,(pose,mat,gap)
        lip=morph(skin,pose)[skin.topology['mouth',1][-1]]
        pouch=morph(next(m for m in PARTS if m.name=='Mouth'),pose)
        assert np.allclose(lip,pouch[:len(lip)])
        sections=pouch[:-1].reshape(7,len(lip),3)
        # The lining recedes at each station and stays open inside even when
        # the lip aperture is very narrow. This also holds for linear blends.
        assert np.diff(sections[:,:,2],axis=0).max()<0,pose
        n=len(lip)//2
        assert (sections[:,1:n,1]<sections[:,:n:-1,1]).all(),pose
    return worst

def section(m,x,key=None):
    """Minimum and maximum y of the stroke at a given frontal x coordinate."""
    edges=np.array([e for f in m.f for e in zip(f,f[1:]+f[:1])])
    a,b=m.shapes.get(key,m.p)[edges].transpose(1,0,2)
    active=((a[:,0]-x)*(b[:,0]-x)<=0.)&(a[:,0]!=b[:,0])
    a,b=a[active],b[active]
    y=a[:,1]+(x-a[:,0])*(b[:,1]-a[:,1])/(b[:,0]-a[:,0])
    return float(y.min()),float(y.max())

def lower_edge(parts, pose=None):
    if not SOFT:
        return section(parts['Lower.L'],face.PUPIL_X,pose)[0]
    # In B there is no painted lower outline under the iris. Sample the
    # visible rim of the actual morphed skin at the fixation point.
    skin=parts['Face']
    rim=skin.topology['eye',1][RIM]
    ids=[rim[0],*rim[:len(rim)//2-1:-1]]
    x,y,_=skin.shapes.get(pose,skin.p)[ids].T
    return float(np.interp(face.PUPIL_X,x,y))

def eye_clearance():
    parts={m.name:m for m in PARTS}
    hi=section(parts['Upper.L'],face.PUPIL_X)
    height=lower_edge(parts)-hi[1]
    width=np.ptp(parts['Iris.L'].p[:,0])
    shine=np.ptp(parts['Dew.L'].p[:,0])
    assert (.06<shine/width<.10) if SOFT else (.273<shine/width<.282)
    stats=dict(opening_at_pupil_px=round(height,3),iris_width_px=round(float(width),3),
               primary_highlight_fraction=round(float(shine/width),3))
    if not SOFT:
        assert 23.5<height<24.5
        return stats

    skin=parts['Face']
    rim=skin.p[skin.topology['eye',1][RIM]]
    inside,outside=rim[[0,len(rim)//2],0]
    upper=parts['Upper.L']
    start,end=upper.p[:,0].min(),upper.p[:,0].max()
    # Section through the axis of the iris and a dense sample of the band.
    # Width is the projected black stroke, excluding the pointed tufts.
    ink=np.array([section(upper,x) for x in np.linspace(inside,outside,181)])
    thick=np.max(ink[:,1]-ink[:,0])
    apex=np.argmin(ink[:,1])/(len(ink)-1)
    iris=parts['Iris.L'].p
    tall=np.ptp(iris[:,1])
    brow=parts['Brow.L']
    b=max(section(brow,x)[1]-section(brow,x)[0] for x in np.linspace(29,91,121))
    mm=1000*S
    # Measure each of the five lower strokes along its curved centre line,
    # excluding the two pole vertices inserted between the rolled sections.
    lengths=[]
    for j in range(len(face.eye_detail.DOWN)):
        m=parts['Lower lash.L.%02d'%j]
        section_centres=np.delete(m.p,sorted(m.poles),axis=0).reshape(-1,4,3).mean(1)
        lengths.append(round(float(np.linalg.norm(np.diff(section_centres,axis=0),axis=1).sum()*mm),4))
    stats['lower_lash_mm']=lengths
    assert len(lengths)==5 and min(lengths)>=1. and max(lengths)<=2.,lengths
    # Face width at eye level is distinct from the hair-to-hair visible span.
    face_width=2*face.profile(face.PUPIL_Y)[0]
    marked=[m.p for m in PARTS if m.mat in ('Lash','LidLine')
            and m.name!='Nose' and m.p[:,0].min()>0]
    stats.update({k:round(float(v),4) for k,v in dict(
        opening_width_px=outside-inside,midpoint_x_px=.5*(outside+inside),
        width_relative_to_F8=(outside-inside)/61,height_relative_to_F8=height/25.436,
        band_max_px=thick,band_to_opening=thick/height,apex_from_nose=apex,
        nasal_tip_mm=(inside-start)*mm,outer_tip_mm=(end-outside)*mm,
        iris_height_px=tall,iris_aspect=tall/width,
        iris_width_relative_to_F8=width/33.54,iris_height_relative_to_F8=tall/31.99,
        iris_under_ink_fraction=(hi[1]-hi[0])/tall,
        iris_behind_upper_lid_fraction=(hi[1]-iris[:,1].min())/tall,
        iris_below_lower_lid_mm=(iris[:,1].max()-lower_edge(parts))*mm,
        brow_mm=b*mm,face_width_px=face_width,
        ink_to_face_width=(end-start)/face_width,
        ink_height_to_face_width=np.ptp(np.concatenate(marked)[:,1])/face_width,
        aperture_to_face_width=(outside-inside)/face_width,
        aperture_height_to_face_width=height/face_width).items()})
    assert abs(height-25.436*1.08)<.23 and abs(outside-inside-61*.92)<.12,stats
    assert .18<=thick/height<=.22 and .36<=apex<.5,stats
    assert 2.<=(inside-start)*mm<=3. and 4.<=(end-outside)*mm<=6.,stats
    assert 1.25-1e-5<=tall/width<=1.35 and .12<=(hi[1]-hi[0])/tall<=.18,stats
    assert 1.8<=b*mm<=2.2 and abs(.5*(inside+outside)-56.5)<.03,stats
    return stats

def smile_metrics(skin):
    """Measure final control points in millimetres, including the jaw transform."""
    mm=1000*S
    parts={m.name:m for m in PARTS}
    lip=skin.topology['mouth',1][RIM]
    corners=lip[::len(lip)//2]
    rest=skin.p[corners]
    smile=skin.shapes['smile'][corners]
    width=np.ptp(smile[:,0])/np.ptp(rest[:,0])
    rise=(rest[:,1]-smile[:,1])*mm
    rest_rise=(face.GUIDE[1]-rest[:,1])*mm
    assert abs(width-1.12)<.002 and np.allclose(rise,2.2,atol=.01)
    assert np.allclose(rest_rise,.6,atol=.01)
    upper=parts['Upper.L']
    def lift(m,i):
        return (section(m,face.PUPIL_X)[i]-section(m,face.PUPIL_X,'smile')[i])*mm
    lower_lift=(lower_edge(parts)-lower_edge(parts,'smile'))*mm
    assert 1<=lower_lift<=1.5 and lift(upper,1)>=0
    for name in ('Iris','Dew','Spark'):
        for side in ('L','R'):
            assert 'smile' not in parts[name+'.'+side].shapes

    # Test the front ridge of each four-sided eyelid crease. At full blink
    # the line can disappear behind the skin even when the seam closes.
    tri,_=export.flatten([skin])
    clearance=1.e6
    for side,label in [(-1,'R'),(1,'L')]:
        rings=skin.topology['eye',side]
        region=tri[np.isin(tri,np.ravel(rings[:RIM+1])).all(1)]
        lid=rings[RIM]
        n=len(lid)//2
        for s,b in product((.25,.5,.75,1.),(0.,.5,.8,.9,.95,1.)):
            pose={'smile':s,'blink':b}
            p=morph(skin,pose)
            if b==1.:
                a=p[lid[1:n]]
                c=p[lid[:n:-1]]
                assert np.linalg.norm(c-a,axis=1).max()*mm<.08
            patch=p[region]
            ridge=morph(parts['Fold.'+label],pose)[1:-2:4]
            for point in ridge:
                clearance=min(clearance,-behind_surface(point[None],patch)*mm)
    assert clearance>0,clearance
    return dict(rest_corner_lift_mm=round(float(rest_rise.mean()),3),
                width_change_percent=round(float(100*(width-1)),2),
                corner_lift_mm=round(float(rise.mean()),3),
                lower_lid_lift_mm=round(lower_lift,3),
                upper_lash_lift_mm=round(lift(upper,1),3),
                fold_clearance_mm=round(clearance,3))

def verify():
    reset()
    skin=face.sculpt()
    detail.ears()
    hair.make_hair()
    finish()
    hair.seated()
    atlas.layout()
    geometry()
    trials=[{}]+[{k:f} for k in KEYS for f in (.25,.5,.75,1.)]
    trials.extend([{k:.85,'blink':v} for k in VOWELS+LOOK for v in (.4,.85,1.)])
    trials.extend([{k:1.-v,k2:v} for k,k2 in combinations(KEYS,2) for v in (.08,.20,.35,.50,.65,.8,.92)])
    # Independent weights, including smile = vowel = blink = 1.
    smiles=[{'smile':s} for s in (.25,.5,.75,1.)]
    closures=[{k:v} for k,v in product(BLINK,(.35,.70,.9,1.))]
    trials.extend(spoken_smiles())
    trials.extend(pose|blink for pose,blink in product([*smiles,*spoken_smiles()],closures))
    for values in trials:
        try:winding(skin,morph(skin,values))
        except AssertionError as e:raise AssertionError((values,e)) from e
    worst=inside(skin)
    offsets=[(z-face.skin_depth(x,y))*1000*S for m in PARTS if m.name.startswith(('Fringe blade.','Fringe rim.','Fly.'))
             for x,y,z in m.p if 109<=y<=220]
    print(len(trials),'poses. Oral clearance',round(worst,4),'px. Forehead range',min(offsets),max(offsets),'mm')
    assert 3<=min(offsets) and max(offsets)<=12
    assert worst>=0
    lip=skin.topology['mouth',1][RIM]
    centres=[lip[len(lip)//4],lip[len(lip)*3//4]]
    record=dict(poses=len(trials),loops_per_aperture=RIM+RETURN,visible_loops=RIM,
                eye_vertices_per_ring=len(skin.topology['eye',1][RIM]),mouth_vertices_per_ring=len(lip),
                oral_minimum_px=round(worst,3),eye=eye_clearance(),
                smile=smile_metrics(skin),spoken_smiles=len(list(spoken_smiles())),
                fringe_depth_mm=[round(min(offsets),3),round(max(offsets),3)],
                centre_gap_px={k:round(float(np.ptp(p[centres,1])),3)
                                for k,p in skin.shapes.items() if k in face.MOUTH})
    report('deformation').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':verify()
