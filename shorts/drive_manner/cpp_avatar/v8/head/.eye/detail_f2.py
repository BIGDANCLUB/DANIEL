"""Line work of B. Same rolled sections, seam indices and UV islands as F1."""
from math import cos, hypot, pi, sin
from mesh import RIM, ga, mix, sat, smooth, Curve
from expression import CHEEKS, closed, eyebrow, eyelid, state_of


# Offsets from the registered drawing. Keep the opening at the pupil and the
# width of the eye. Carry the outer canthus down 0.98 mm on both rims.
UPPER = Curve([(0,0),(.20,.89),(.32,.68),(.432,0),(.545,-1.03),
               (.635,-1.36),(.755,-.88),(.86,.29),(1.,1.44)])
LOWER = Curve([(0,0),(.25,-.18),(.432,0),(.55,-.04),(.76,-.56),
               (.88,.18),(1.,1.44)])


def offset(u, top, pose):
    if closed(pose):
        return 1.44*smooth((u-.61)/.39)
    return (UPPER if top else LOWER)(u)[0]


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
    (.832, (16.7, .51, 4.25, 1.36)),
    (.869, (11.7, 3.42, 2.62, 1.64)),
    (.924, (9.08, 1.07, 1.77, .96)),
    (.776, (9.25, 5.19, 2.56, 1.29)),
    (.712, (5.26, 3.43, 1.78, 1.02), (8.2, 5.09, 1.66, 1.14)),
    (.653, (5.2, 6.30, 2.13, 1.07)),
    (.601, (4.12, 2.50, 1.47, .61)),
    (.520, (2.31, 5.61, 1.80, .67), (3.86, 2.82, 1.32, .69)),
    (.431, (1.06, 2.84, 1.52, .47)),
    (.356, (-.23, 4.68, 1.73, .46), (1.07, 2.47, 1.12, .51)),
    (.252, (-1.42, 3.87, 1.45, .59)),
    (.164, (-2.42, 2.35, 1.13, .33)),
]

# Four middle and seven lateral strokes. Gaps between clusters leave the inner
# two thirds of the lower lid unlined.
DOWN = [
    (.354, (-1.14, 1.84, .79, .23)),
    (.389, (-.65, 2.66, 1.11, .31)),
    (.488, (-.32, 3.03, 1.18, .27), (.84, 1.78, .83, .19)),
    (.599, (.62, 2.65, 1.09, .20), (1.83, 2.30, .83, .23)),
    (.698, (1.27, 3.10, 1.20, .29)),
    (.737, (1.78, 2.18, .96, .21)),
    (.822, (2.16, 2.15, 1.02, .31), (2.73, 1.38, .89, .16)),
    (.895, (3.05, .82, .84, .19)),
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
        w *= 1.-(.94 if shut else .35)*smooth((u-.853)/.147)
        if shut:
            w *= .86
        if warm:
            w *= 1.-.05*sin(pi*u)
        overhang = (1.31 if not shut else 1.54)*sin(pi*u)**.82+.38*u**3
        return y+overhang-w, w

    def upper(u):
        top, w = band(u)
        return 26.+61*u, top+.5*w, 0., w, 2.24
    stroke('Upper.'+side,'Lash',s,upper,64,8,.74,line=.28)

    def fold_at(u):
        a = lid(u, True)
        crest = 4.55+3.01*sin(pi*u)**.74+.61*u
        if relaxed:
            crest *= .81
        if shut:
            crest = 5.65+1.57*sin(pi*u)
        return a-crest

    def second(t):
        u = .606+.343*t
        return 26.+61*u, fold_at(u)-.51-1.96*sin(t*pi*.83), 0., .019+.47*sin(pi*t)**.82, 1.35

    # Reuse the long lower outline island for the short temple crease.
    stroke('Fold short.'+side,'LidLine',s,second,46,4,.18,line=.16)

    def corner(v):
        u = 2./3+v/3
        taper = v**5
        width = .022+.39*sin(v*pi*.69)+1.94*taper
        if shut:
            width *= .29
        return 26.+61*u+.13*width, lid(u,False)-.66*taper, width*.87, width*.71, 2.26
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
            u = root+(.013 if not flip else -.013)*paired
            reach, rise, width, curl = tips[-1 if not flip else 0]
            if up:
                if shut:
                    reach *= .83
                    rise *= .19
                    curl *= .32
                    width *= .78
                elif relaxed:
                    reach *= .92
                    rise *= .72
                    curl *= .88
                top, w = band(u)
                def center(a):
                    b = u+(reach*a-.49*curl*sin(pi*a))/61
                    h, _ = band(b)
                    start = min(w*.52, width*.63)
                    y = h + start*(1.-a) - rise*a + curl*sin(pi*a)
                    y -= .57*(h-top)*a
                    if wing:
                        # Run with the lower contour of the band up to the
                        # canthus, then turn gently upward towards the temple.
                        k = sat((b-1.)/(u+reach/61-1.))
                        y = lid(sat(b),True)-(.39 if shut else .41)*band(b)[1]
                        y += (.21 if shut else .13)*a-(.98 if shut else 1.54)*k**2
                    return 26.+61*b, y
                z = 2.49+.84*sin(pi*t*.66)
            else:
                if shut:
                    reach *= .62
                    rise *= .39
                    width *= .66
                def center(a):
                    x = 26.+61*u+reach*a-curl*sin(pi*a)
                    y = lid(u,False)+(.14 if not shut else -.36)+rise*a-.13*sin(pi*a)
                    return x,y
                z = 2.02+.49*t
            # Normal to the projected hair. A full-width root remains visible
            # even for a near-vertical flick. Both caps retain a finite radius.
            x,y = center(t)
            ax,ay = center(max(0.,t-.004))
            bx,by = center(min(1.,t+.004))
            dx,dy = bx-ax,by-ay
            scale = (.024+width*(1.-t**(1.63 if wing else 1.))**1.23)/max(1.e-7,hypot(dx,dy))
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
        return 26.+61*u,lid(u,False)+.76,0.,.04+.24*sin(pi*t),1.87
    stroke('Tear film.'+side,'EyeWhite',s,tear,13,4,.09,line=.12)
