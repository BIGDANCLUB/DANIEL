"""B only. Pigment on the existing circular iris and rolled lash UVs."""
from math import ceil, sqrt
import numpy as np
from PIL import Image
from mesh import PARTS


def ease(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)


def tint(rgb, color, amount):
    c = np.array(list(bytes.fromhex(color)), dtype='f')
    rgb += (c-rgb)*np.clip(amount, 0., 1.)[..., None]


def iris(u, v, rgb):
    # Mirrored UVs. Keep the rim lights bilateral, the directional pair is geometry.
    x, y = 2.*u-1., 2.*v-1.
    # Keep the pigment at the opening while the top continues under the lid.
    y0 = y
    y = y*(1.+.09*(1.-y*y)*ease(-y*6.5))
    r = np.hypot(x, y0)
    X = abs(x)
    def pool(cx, cy, w, h):
        return np.exp(-(((X-cx)/w)**2+((y-cy)/h)**2))

    def facet(points, color, strength, blur=.025):
        # Convex, feathered cuts. The normals of adjacent faces need not be radial.
        d = np.full_like(x, 4.)
        for (a, b), (c, f) in zip(points, points[1:]+points[:1]):
            d = np.minimum(d, ((c-a)*(y-b)-(f-b)*(x-a))/np.hypot(c-a, f-b))
        tint(rgb, color, strength*.94*ease(.5+d/(blur+.024)))

    rgb[:] = (23, 22, 45)
    tint(rgb, '393250', ease((y+.72)*2.3))
    tint(rgb, '685c74', ease((y+.28-.10*x*x)*3.5))
    tint(rgb, 'a595a0', ease((y+.045-.12*x*x)*2.08))
    tint(rgb, 'e8bdbb', ease((y-.31+.08*x*x)*1.72))
    # A bowed, deep blue-violet shadow beneath the upper lid.
    tint(rgb, '18142a', .89*ease((-.065-y+.081*x*x)*7.4))
    tint(rgb, '8179a2', .44*pool(.38,-.43+.10*X,.38,.129))
    tint(rgb, 'bdb8dd', .49*pool(.29,-.365+.08*X,.113,.09))
    tint(rgb, 'ada3d8', .29*pool(.68,-.299,.114,.073))
    tint(rgb, 'ccc1e6', .47*pool(.204,-.37,.097,.081))
    tint(rgb, '796a92', .17*pool(.395,-.32-.11*X,.367,.039))

    # Stagger the cuts on the two sides of the pupil. Large planes survive
    # mipmapping in a face shot, thin planes break up their borders in close-up.
    facet([(-.27,-.03),(-.92,.18),(-.96,-.14)], '2d2742', .46)
    facet([(-.24,.04),(-.67,.56),(-.90,.23)], 'b1a0b7', .44)
    facet([(-.20,.09),(-.55,.68),(-.66,.57)], '625372', .44)
    facet([(-.27,.19),(-.38,.69),(-.58,.74)], 'd6b9c7', .46)
    facet([(-.14,.11),(-.16,.69),(-.39,.63)], '978296', .44)
    facet([(.08,.09),(.50,.69),(.03,.77)], '786287', .42)
    facet([(.19,.13),(.68,.53),(.47,.76)], 'e4c5cb', .43)
    facet([(.21,.035),(.88,.38),(.67,.61)], '6d607f', .38)
    facet([(.28,.07),(.91,.12),(.85,.37)], 'c6bac9', .42)
    facet([(.22,-.045),(.92,-.13),(.91,.09)], '39314f', .52)
    facet([(-.80,.10),(-.32,.075),(-.66,.265)], '453454', .26)
    facet([(-.60,.50),(-.33,.33),(-.26,.62)], 'efd1cf', .44)
    facet([(.31,.18),(.74,.44),(.53,.43)], 'edd3cc', .39)
    facet([(.45,.73),(.54,.43),(.67,.55)], '65485d', .37)
    tint(rgb, '302a49', .46*pool(.62,-.025,.37,.14))
    tint(rgb, '232037', .29*pool(.41,-.168-.105*X**2,.39,.057))
    tint(rgb, 'ad878f', .32*pool(.52,.49,.48,.36))
    tint(rgb, 'ead5d9', .31*pool(.62,.45,.14,.18))
    # A light peach reflection with a cut upper edge inside the visible aperture.
    tint(rgb, 'efceca', .48*pool(.0,.685,.39,.30))
    facet([(-.46,.68),(-.29,.47),(.03,.36),(.30,.45),(.45,.70),
           (.27,.94),(-.25,.94)], 'e7bebd', .64, .075)
    tint(rgb, 'f3d8cd', .18*pool(.09,.704,.33,.24))
    tint(rgb, 'ffe4d6', .15*pool(.29,.76,.071,.051))
    tint(rgb, 'b57887', .21*pool(.50,.66,.059,.105))

    tint(rgb, '422d41', (.093+.60*ease((r-.75)*3.4))*ease((r-.45)*2.6))
    tint(rgb, 'edc3bb', .66*ease((y-.58)*2.7)*pool(.0,.87,.44,.2))
    # The dark outline narrows and fades out in the light at six o'clock.
    low = ease((y-.18)*1.34)
    tint(rgb, '231426', ease((r-.842-.054*low)*14.0))
    tint(rgb, '100e1e', ease((r-.916-.04*low)*22.))
    tint(rgb, 'e4bebe', ease((y-.805)*5.7)*ease((.433-X)*4.51))

    # Slim, hard pupil with a warmer reflected core and a single white pin light.
    q = np.hypot(x/.184, (y+.040)/.32)
    tint(rgb, '2a1d3b', .63*np.exp(-((q-1.)/.205)**2))
    tint(rgb, '100c1c', 1.-ease((q-.90)/.12))
    tint(rgb, '412334', .66*pool(.0,.081,.143,.193))
    tint(rgb, '7d5669', .41*pool(.0,.123,.064,.073))
    tint(rgb, 'd2b8ed', .34*pool(0,-.213,.093,.11))
    tint(rgb, 'ffffff', 1.-ease((np.hypot(x,y+.216)-.032)/.026))
    # Short horizontal strokes touch the limbal ring on either side.
    d = np.hypot(np.maximum(0., abs(X-.895)-.067),
                 (y-.275+.118*(X-.864))*1.04)
    tint(rgb, 'fff2f5', .45*np.exp(-(d/.107)**2))
    tint(rgb, 'ffffff', 1.-ease((d-.046)/.036))


def lash(u, v, rgb, name):
    # t is circumference. t=0 is the upper edge, .25 the front, .5 the lower.
    x = np.clip(((u-.017)/.966-.03125)/.9375, 0., 1.)
    edge = .5-.5*np.cos(2*np.pi*(v-.017)/.966)
    rgb[:] = (25, 15, 25)
    if name.startswith('Upper.'):
        tint(rgb, '090810', .91*np.exp(-((x-.48)/.36)**2))
        tint(rgb, '57424a', .53*np.exp(-((x-.47)/.21)**2-((edge-.42)/.30)**2))
        sheen = np.exp(-((x-.442)/.042)**2)+.6*np.exp(-((x-.556)/.063)**2)
        tint(rgb, 'ab9384', .39*sheen*np.exp(-((edge-.38)/.21)**2))
        fleck = np.exp(-((x-.472)/.014)**2)+.57*np.exp(-((x-.394)/.012)**2)
        tint(rgb, 'ebd0b1', .54*fleck*np.exp(-((edge-.36)/.24)**2))
        tint(rgb, 'a45847', .91*ease((.258-x)*4.18))
        tint(rgb, '58211e', .92*ease((x-.69)*4.35)*(.56+.44*edge))
        tint(rgb, '984130', .82*ease((x-.794)*6.1)*(.29+.71*edge))
    elif name.startswith('Lower edge.'):
        rgb[:] = (153, 71, 53)
        tint(rgb, '4c2024', .81*ease((x-.68)*3.4)*(1.-.63*edge))
        tint(rgb, 'dc8067', .73*ease((edge-.40)*1.82))
    else:
        if name.endswith(('.00','.01','.05','.06')):
            tint(rgb, '602220', (.33+.33*edge)*ease((x+.26)*1.58))
            tint(rgb, '793320', .44*edge*ease((x-.26)*1.81))
        else:
            tint(rgb, '52222a', .48*ease((x-.22)*1.30))


def texture(name, size):
    data = np.empty((size, size, 3), dtype='uint8')
    if name == 'Lash':
        names = [m.name for m in PARTS if m.mat == name]
        cols = ceil(sqrt(len(names)))
        rows = ceil(len(names)/cols)
    for start in range(0, size, 128):
        sl = data[start:start+128]
        u = (np.arange(size, dtype='f')+.5)/size
        v = (np.arange(start, start+len(sl), dtype='f')[:,None]+.5)/size
        u, v = np.broadcast_arrays(u, v)
        rgb = np.empty(sl.shape, dtype='f')
        if name == 'Iris':
            iris(u, v, rgb)
        else:
            rgb[:] = (25, 15, 25)
            for i, label in enumerate(names):
                row, col = divmod(i, cols)
                y = slice(max(0, round(row*size/rows)-start), max(0,round((row+1)*size/rows)-start))
                x = slice(round(col*size/cols), round((col+1)*size/cols))
                if len(rgb[y,x]):
                    lash(u[y,x]*cols-col, v[y,x]*rows-row, rgb[y,x], label)
        sl[:] = np.clip(rgb+.5, 0., 255.).astype('uint8')
    return Image.fromarray(data)


def feather(img,x,y,u,v):
    """Feather the medial edge over the two corresponding F1 UV islands."""
    if y.min()<260 and y.max()>237:
        from expression import eyelid
        # Distance to the F1 edge in the frontal chart, in original pixels.
        w=np.zeros_like(x)
        for t in np.linspace(0.,.324,82):
            a,b=eyelid(float(t),False)
            d=np.square(x-a)+np.square(y-b)
            influence=(1.-ease((t-.078)/.246))*np.exp(-d/(2.48**2))
            w=np.maximum(w,influence)
        img *= 1.-w[...,None]*np.array([.133,.043,.014],dtype='f')
    if v.min()<.76 and v.max()>.736:
        # Lining of both lids, stopping before the lip chart.
        a=(u-.032)/.928
        t=.5-.5*np.cos(a*2.*np.pi)
        inner=((v>=.737)&(v<=.759))*(1.-ease((t-.092)/.234))
        tint(img,'dfc5b9',.91*inner)
