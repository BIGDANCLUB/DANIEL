"""Continuous tooling corrections over adjacent panels and seals."""
import numpy as np
from mesh import unit

def final_form(c,groups):
    # Crown the high corners of the roof, round the ends of the sill and taper
    # the rear quarters. Evaluate the inverse-transpose of this displacement
    # so contiguous panels share a tangent across their boundary.
    def pos(p):
        x,y,z=p.T
        s=np.sign(x)
        u=abs(x)
        def ease(t):
            t=np.clip(t,0,1)
            return (3-2*t)*t*t
        v=c.v
        top=ease((y-c.H+.309)/.271)
        front=ease((z-c.a1+.489)/.647)
        aft=ease((c.d1+.426-z)/.567)
        end=ease((abs(z)-c.F+.628)/.675)
        belt=ease((y-.716)/.544)
        # Subtle plan-view contraction at front and rear, strongest on the kei.
        waist=ease((u-c.W+.484)/.487)
        base=ease((.359-y)/.216)
        dx=-(.019 if v else .041)*end*waist
        dx-=(.028 if v else .031)*top*waist*(front+aft)
        dx-=(.018 if v else .036)*base*end*waist
        # Gentle tumblehome at the D pillar and a soft sweep above the door pulls.
        dx-=.021*ease((c.d1+.26-z)/.409)*belt*waist
        dx-=.0065*ease((abs(z)-.473)/1.691)*waist
        dx+=.005*np.sin((z+.11)*2.1)*waist*ease((y-.46)/.572)*(1-belt)
        dy=-(.044 if v else .065)*top*(.74+.26*waist)*(front+aft)
        dy-=(.023 if v else .048)*top*ease((u-c.W+.318)/.203)
        dy+=base*end*(.012 if v else .033)*waist
        dz=-(.059 if v else .079)*top*front*ease((z-c.a1+.099)/.237)
        dz+=(.042 if v else .044)*top*aft
        dz+=.022*belt*ease((c.d1+.266-z)/.32)
        # Round the front corners of the hood at the transition to the shoulder.
        if not v:
            dz-=.024*ease((z-1.311)/.28)*ease((u-.532)/.231)*ease((y-.809)/.156)
        return np.stack([x+s*dx,y+dy,z+dz],axis=1)
    for k,(p,n,f,uv) in groups.items():
        part,m=k
        if part not in ['Frame','Nose','LightOptics','Liftgate','Cabin','Door_L','Door_R'] and not part.startswith(('Backlight','Screen','Pane_')): continue
        if m in ('Plate',):continue
        if part=='Cabin' and m not in ['Trim','Liner']:continue
        basis=np.eye(3)*.0003
        q=pos(p)
        a,b,d=[(pos(p+e)-pos(p-e))/.0006 for e in basis]
        new_n=unit(n[:,0:1]*np.cross(b,d)+n[:,1:2]*np.cross(d,a)+n[:,2:3]*np.cross(a,b))
        groups[k]=(q,new_n.astype('f'),f,uv)

def clear_wells(c,groups):
    # Subtract the volume swept out by the rolling and steering assemblies from
    # the interior. Sutherland-Hodgman clipping with interpolated surface normals.
    for axle in (c.fw,c.rw):
        inner=c.track-((.273 if c.v else .205) if axle==c.fw else c.tire*.5+.018)
        ytop=c.R*2+.017
        fore,aft=axle+c.R+.017,axle-c.R-.017
        for s in [-1,1]:
            planes=[(2,1,-aft),(2,-1,fore),(0,s,-inner),(1,-1,ytop)]
            for key,(p,n,f,uv) in list(groups.items()):
                part,m=key
                if part not in ['Cabin','Cockpit','Frame']:continue
                if part=='Frame' and m!='Well':continue
                candidates=np.ones(len(f),bool)
                inside=np.ones(len(p),bool)
                for a,b,d in planes:
                    hit=p[:,a]*b+d>0
                    inside&=hit
                    candidates&=hit[f].any(axis=1)
                if not candidates.any():continue
                change=candidates&~(inside[f].all(1))
                extra=[]
                faces=[]
                channels=np.column_stack([p,n] if uv is None else [p,n,uv])
                for poly in channels[f[change]]:
                    a=list(poly)
                    for ax,k,d in planes:
                        if not a:break
                        remain,cut=[],[]
                        for i,v in enumerate(a):
                            u=a[i-1]
                            fa,fb=u[ax]*k+d,v[ax]*k+d
                            if (fa>0)!=(fb>0):
                                q=u+(v-u)*(fa/(fa-fb))
                                remain.append(q)
                                cut.append(q)
                            (cut if fb>0 else remain).append(v)
                        if len(remain)>=3:
                            j=len(p)+len(extra)
                            for l in range(1,len(remain)-1):faces.append([j,j+l,j+l+1])
                            extra+=remain
                        a=cut
                f=f[~candidates]
                if extra:
                    full=np.vstack([channels,extra])
                    f=np.vstack([f,faces])
                else:full=channels
                if not len(f):
                    del groups[key]
                    continue
                a,b,d=full[f,:3].transpose(1,0,2)
                f=f[(np.cross(b-a,d-a)**2).sum(1)>1.e-24]
                used,f1=np.unique(f.ravel(),return_inverse=True)
                full=full[used]
                nn=unit(full[:,3:6])
                nn[np.linalg.norm(nn,axis=1)<.95]=[0,1,0]
                groups[key]=(full[:,:3].astype('f'),nn.astype('f'),f1.reshape(-1,3),None if uv is None else full[:,6:].astype('f'))
