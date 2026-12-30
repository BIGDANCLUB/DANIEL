"""Line work of B. Same rolled sections, seam indices and UV islands as F1."""
from math import cos, hypot, pi, sin
from mesh import RIM, mix, sat, smooth, Curve
from expression import CHEEKS, closed, eyebrow, eyelid, state_of


# Offsets from the registered drawing. Keep the opening at the pupil and the
# width of the eye. Carry the canthus down 0.23 mm on both rims.
CANTHUS_DROP = .34
UPPER = Curve([(0,0),(.20,.89),(.32,.68),(.432,0),(.545,-1.03),
               (.635,-1.36),(.755,-.81),(.883,.22),(1.,CANTHUS_DROP)])
LOWER = Curve([(0,0),(.25,-.18),(.432,0),(.55,-.04),(.76,-.49),
               (.88,.15),(1.,CANTHUS_DROP)])


def offset(u, top, pose):
    if closed(pose):
        return CANTHUS_DROP*smooth((u-.61)/.39)
    return (UPPER if top else LOWER)(u)[0]


def seat(m, state):
    # Depth is additive in a GLB. A lowered eye and an upward gaze move in
    # opposite directions on a curved socket. Leave clearance for their sum
    # after orbital_plane, where z is in the same units for all three layers.
    if m.mat=='Iris':
        m.p[:,2] -= {'relaxed':2.46, 'lookUp':.68, 'lookLeft':.55, 'lookRight':.55}.get(state,0.)
    if m.name.startswith('White.'):
        m.p[:,2] -= 5.69 if state=='relaxed' else 2.10


def conform(skin, state, depth):
    """Work after fairing and UV registration. Do not refit the face chart."""
    for side in (-1, 1):
        pose = state_of(state, side)
        rings = skin.topology['eye',side]
        for j in range(len(rings[0])):
            t = j/len(rings[0])
            dy = offset(.5-.5*cos(2*pi*t), t<=.5, pose)
            for k in range(6, len(rings)):
                i = rings[k][j]
                x,y,z = skin.p[i]
                yy = y+dy*smooth((k-5)/(RIM-7))
                skin.p[i] = x,yy,z+(depth(x,yy)-depth(x,y))


# Each stroke is either one brush from its root or two strokes joined underneath
# the band. Parameters per tip are reach, lift above the band, root width, curl.
# From the temple to the inner corner. Paired tips differ in height and fan angle.
UP = [
    (.819, (18.28, .51, 4.00, 1.36)),
    (.857, (13.12, 4.36, 2.72, 2.07)),
    (.927, (10.57, 1.70, 1.57, 1.15)),
    (.775, (10.43, 4.21, 2.76, 1.56)),
    (.710, (5.23, 3.33, 1.68, .73), (8.61, 5.43, 1.97, 1.78)),
    (.637, (5.19, 6.26, 2.26, 1.15)),
    (.594, (4.70, 2.12, 1.66, .60)),
    (.511, (2.35, 5.20, 1.93, .75), (3.87, 2.03, 1.05, .44)),
    (.442, (.92, 2.07, 1.41, .32)),
    (.345, (-.97, 4.31, 1.73, .63), (1.07, 1.76, 1.16, .32)),
    (.234, (-2.33, 3.42, 1.77, .63)),
    (.151, (-2.85, 1.99, 1.14, .30)),
]

# Four middle and seven lateral strokes. Gaps between clusters leave the inner
# two thirds of the lower lid unlined.
DOWN = [
    (.331, (-1.82, 1.26, .65, .08)),
    (.380, (-1.05, 2.31, .93, .12)),
    (.477, (-.47, 2.64, 1.09, .09), (.44, 1.36, .63, .06)),
    (.572, (.68, 2.73, 1.24, .15), (1.67, 1.76, .87, .12)),
    (.666, (1.77, 2.70, 1.19, .16)),
    (.709, (1.97, 1.57, .93, .18)),
    (.805, (2.37, 1.94, 1.15, .17), (2.35, 1.20, .72, .11)),
    (.858, (2.62, .90, .73, .12)),
]


def draw(stroke, s, side, pose):
    shut = closed(pose)
    warm = pose in CHEEKS
    relaxed = pose=='relaxed'

    def lid(u, top):
        return eyelid(u, top, pose)[1]+offset(u, top, pose)

    def band(u):
        u = sat(u)
        y = lid(u, True)
        w = .061+5.98*sin(pi*u*.668)**.90*(.88+.12*smooth((u-.3)/.21))
        w += .42*sin(pi*sat(u/.76))**2
        if shut:
            w *= .86*(1.-.89*smooth((u-.658)/.342))
        else:
            w *= 1.-.35*smooth((u-.853)/.147)
        if warm:
            w *= 1.-.05*sin(pi*u)
        overhang = (1.287 if not shut else 1.54)*sin(pi*u)**.82+.38*u**3*(1.-smooth((u-.83)/.17))
        return y+overhang-w, w

    def upper(u):
        top, w = band(u)
        # Slip the last sections under the long outer flick. A full-height cap
        # here would make a vertical step in both the pigment and the silhouette.
        end = 0. if shut else smooth((u-.875)/.125)
        return 26.+61*u, top+.5*w+.78*end, 0., w*(1.-.73*end), 2.24-.81*end
    stroke('Upper.'+side,'Lash',s,upper,64,8,.74,line=.28)

    def fold_at(u):
        a = lid(u, True)
        crest = 3.78+3.69*sin(pi*u)**.74+1.75*u
        if relaxed:
            crest *= .81
        if shut:
            crest = 5.65+1.57*sin(pi*u)
        return a-crest

    def second(t):
        u = .674+.273*t
        return 26.+61*u, fold_at(u)-.69-1.63*sin(t*pi*.78), 0., .019+.47*sin(pi*t)**.82, 1.35

    # Reuse the long lower outline island for the short temple crease.
    stroke('Fold short.'+side,'LidLine',s,second,46,4,.18,line=.16)

    def corner(v):
        u = 2./3+v/3
        taper = v**5
        width = .017+.31*sin(v*pi*.71)+2.27*taper
        if shut:
            width *= .29
        return 26.+61*u+.077*width, lid(u,False)-.88*taper, width*.96, width*.75, 2.24
    stroke('Lower edge.'+side,'Lash',s,corner,24,6,.25,line=.14)

    def fold(t):
        u = .052+.904*t
        return 26.+61*u,fold_at(u),0.,.024+.79*sin(pi*t)**.67,1.47
    stroke('Fold.'+side,'LidLine',s,fold,41,4,.22,line=.15)

    def brow(u):
        x,y,w = eyebrow(u,pose,s)
        return x,y,0.,w,1.39
    stroke('Brow.'+side,'Brow',s,brow,46,6,.27,line=.19)
    for j in range(3):
        def arc(u):
            t = .018*j+(.68+.095*j)*u
            x,y,w = eyebrow(t,pose,s)
            return x-.52*(1-u),y+(.49-j*.49)*w-.23*(1-u),0.,.021+.29*sin(pi*u)**.88,1.55
        stroke('Brow stroke.%s.%d'%(side,j),'Brow',s,arc,15,4,.10,line=.12)

    def tuft(config, n, up, wing=False):
        root, *tips = config
        paired = len(tips)==2
        def at(f):
            # For a pair, reserve the central quad for the join between the roots.
            flip = paired and f<.5
            t = max(0.,(abs(2*f-1)*n-1)/(n-1)) if paired else f
            gap = .013 if up else .012
            u = root+(gap if not flip else -gap)*paired
            reach, rise, width, curl = tips[-1 if not flip else 0]
            if up:
                if shut:
                    reach *= .88
                    rise *= .30
                    curl *= .24
                    width *= .78
                elif relaxed:
                    reach *= .92
                    rise *= .72
                    curl *= .88
                top, w = band(u)
                def center(a):
                    # A cubic extension follows the band tangent smoothly over
                    # the canthus. Its tip turns back up beyond the skin seam.
                    if wing:
                        def path(q):
                            h, thick = band(q)
                            return h+.585*thick
                        tangent = (path(u+.002)-path(u-.002))/.244
                        end = lid(1.,True)-(.77 if shut else .53)
                        y = mix(path(u), end, smooth(a))
                        y += a*(1.-a)*reach*((1.-a)*tangent+(.27 if shut else .43)*a)
                        return 26.+61*u+reach*a, y
                    sweep = mix(-.79,.49,smooth((u-.32)/.50))*curl
                    b = u+(reach*a+sweep*sin(pi*a))/61.
                    h, _ = band(b)
                    start = min(w*.49, width*.54)
                    y = h+start*(1.-a)-rise*a+curl*sin(pi*a)
                    y -= .60*(h-top)*a
                    return 26.+61*b, y
                z = 2.09+(.92 if wing else 2.44)*t**1.68
            else:
                if shut:
                    reach *= .62
                    rise *= .39
                    width *= .66
                def center(a):
                    x = 26.+61*u+reach*a-1.61*curl*sin(pi*a)
                    y = lid(u,False)+(.18 if not shut else -.62)+1.14*rise*a-.105*sin(pi*a)
                    return x,y
                # The connecting edge of each pair sits within the rolled rim.
                z = 1.06+1.06*smooth(t/.34)+.62*t
            # Normal to the projected hair. A full-width root remains visible
            # even for a near-vertical flick. Both caps retain a finite radius.
            x,y = center(t)
            ax,ay = center(max(0.,t-.004))
            bx,by = center(min(1.,t+.004))
            dx,dy = bx-ax,by-ay
            shape = 1.63 if wing else 1. if up else 1.23
            scale = (.024+width*(1.-t**shape)**1.23)/max(1.e-7,hypot(dx,dy))
            if flip:
                scale *= -1.
            return x,y,-dy*scale,dx*scale,z
        return at

    # Preserve the order within Lash and LidLine, including the shorter sections
    # previously used by the lower rim, so all UVs and quad indices stay fixed.
    for j,config in enumerate(UP):
        n,k = (23,6) if j<2 else (13,6) if j<7 else (7,4)
        stroke('Silk lash.%s.%02d'%(side,j),'Lash',s,tuft(config,n,True,j==0),n,k,.29 if j<7 else .15,line=.10)
    for j,config in enumerate(DOWN):
        stroke('Lower lash.%s.%02d'%(side,j),'LidLine',s,tuft(config,7,False),7,4,.15,line=.12)

    def tear(t):
        u = .046+.37*t
        return 26.+61*u,lid(u,False)-.16,0.,.026+.145*sin(pi*t),-.32
    stroke('Tear film.'+side,'EyeWhite',s,tear,13,4,.09,line=.12)


def anchor_lights(parts):
    """Follow the exact drawn triangles, including their tilt at grazing angles.

    The UVs and in-plane coordinates of both disks are independent of the iris
    tessellation. Recover depth by barycentric interpolation at every pose.
    The same weights remain valid as gaze and expression deltas are added.
    """
    import numpy as np
    for side in ('.L','.R'):
        iris = next(m for m in parts if m.name=='Iris'+side)
        triangles = [f[:3] for f in iris.f]+[(f[0],f[2],f[3]) for f in iris.f if len(f)==4]
        tri = iris.p[triangles]
        lo,hi = tri.min(1),tri.max(1)
        for m in parts:
            if m.mat!='EyeShine' or not m.name.endswith(side):
                continue
            p = m.p
            select = (lo[:,:2]<=p[:,:2].max(0)) & (hi[:,:2]>=p[:,:2].min(0))
            a,b,c = tri[select.all(1)].transpose(1,0,2)
            b,c = b-a,c-a
            d = p[:,None,:]-a
            def det(u,v):
                return u[...,0]*v[...,1]-u[...,1]*v[...,0]
            area = det(b,c)
            u,v = det(d,c)/area,det(b,d)/area
            inside = (u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.+1.e-8)
            assert inside.any(1).all(), m.name
            z = a[:,2]+b[:,2]*u+c[:,2]*v
            p[:,2] = z[np.arange(len(p)),inside.argmax(1)]+.13
