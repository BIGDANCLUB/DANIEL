"""Local animation in original 1920 x 1080 painting coordinates, before lettering."""
from functools import lru_cache
from math import sin, cos, exp
import cv2
import numpy as np

import art

W, H = art.W, art.H
# Evaluate smooth displacement fields at quarter resolution. Pixel centres
# match cv2.resize so zero displacement means an exact copy.
Y, X = np.mgrid[1.5:H:4, 1.5:W:4].astype('f')
GRID = np.indices((H, W), dtype='f')[::-1].transpose(1, 2, 0).copy()


def ramp(a, b, x):
    q = np.clip((x-a)/(b-a), 0, 1)
    return q*q*(3-2*q)


def spot(x, y, w, h, core=.15):
    return ramp(1, core, np.hypot((X-x)/w, (Y-y)/h))


def refract(src, dx, dy):
    shift = cv2.resize(cv2.merge((dx, dy)), (W, H), interpolation=cv2.INTER_CUBIC)
    return cv2.remap(src, GRID-shift, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def brighten(pic, light):
    # Screen blend. Ink and paint keep their texture under the reflected light.
    gain = cv2.resize(light, (W, H))
    return cv2.add(pic, cv2.multiply(255-pic, cv2.merge([gain]*3), dtype=cv2.CV_8U))


def ripples(t, x, y):
    # Two crossed wave trains. Long crests advance towards the beach.
    a = .061*y + .012*x + 3.35*t + .65*np.sin(.022*x+1.4*t)
    b = .121*y - .026*x + 4.3*t
    c = .034*y + .008*x + 2.2*t
    dx = 5*np.sin(c) + 2.7*np.sin(a) - 1.3*np.sin(b)
    dy = 3.3*np.cos(a) + 1.7*np.cos(b) + 2*np.cos(c)
    light = .13*ramp(.62, 1, np.cos(a)) + .077*ramp(.65, 1, np.cos(b))
    return dx, dy, light


@lru_cache(8)
def sunspots(seed, count, bounds):
    # Distribute reflections once per shot. Each brightens and subsides
    # continuously. Do not resample noise on each frame.
    rng = np.random.default_rng(seed)
    x, y, w, h = bounds
    return rng.uniform([x, y, 0, 2.7, .55], [x+w, y+h, 6.28, 5.8, 1.35], (count, 5)).T


def glitter(t, seed, count, bounds, size=1):
    x, y, phase, rate, scale = sunspots(seed, count, bounds)
    a = phase + t*rate
    strength = ramp(.24, 1, np.sin(a))
    x = x + 7*size*np.sin(phase+t*1.7)
    y = y + 4*size*np.cos(phase+t*2.1)
    # Evaluate a small soft reflection at subpixel centres. A rounded
    # pixel address for a point this small would cause visible judder.
    keep = strength > .03
    x, y = (x[keep]-1.5)/4, (y[keep]-1.5)/4
    k = strength[keep, None, None]
    w = (scale[keep, None, None]*size)**.6 * (.7+.48*k)
    i = x.astype(int)[:, None, None] + np.arange(-5, 6)[None, None, :]
    j = y.astype(int)[:, None, None] + np.arange(-3, 4)[None, :, None]
    a, b = (i-x[:, None, None])/w, (j-y[:, None, None])/w
    points = np.zeros_like(X)
    value = k*np.exp(-.34*a*a - 2.35*(b+.12*a)**2)
    np.maximum.at(points, (j.clip(0, H//4-1), i.clip(0, W//4-1)), value)
    return points


@lru_cache(16)
def region(vertices, blur):
    mask = np.zeros_like(X)
    poly = np.round((np.array(vertices)-1.5)*4).astype('i')
    cv2.fillPoly(mask, [poly], 1, shift=4)
    out = cv2.GaussianBlur(mask, (0, 0), blur/4)
    out.setflags(write=False)  # Reused across frames.
    return out


def island(src, t):
    shore = np.interp(X, [0, 320, 730, 1090, 1330, 1530, 1540, 1710, 1720, 1920],
                      [758, 738, 703, 672, 668, 670, 650, 644, 618, 616]).astype('f')
    depth = Y-shore
    flowers = region(((-30, 869), (82, 870), (133, 938), (212, 956),
                      (308, 1006), (427, 1012), (452, 1100), (-30, 1100)), 12)
    water = ramp(-6, 26, depth)*(1-flowers)
    dx, dy, shine = ripples(t, X, Y+.08*X)
    foam = 7*np.sin(2.13*t+X*.009) + 3.8*np.sin(3.6*t-X*.017)
    swash = ramp(-35, -4, depth)*ramp(42, 0, depth)*ramp(1250, 1050, X)
    dx *= water
    dy = dy*water + swash*foam
    # Advect the cloud bank, keeping the tree line and jetty fixed.
    dx += (t-3)*8 * ramp(360+.04*X, 230+.045*X, Y)*ramp(635, 825, X)*ramp(1920, 1690, X)
    # Stems move least. The tips respond later and flutter at a higher frequency.
    wind = 8*sin(2.32*t)+3*sin(4.9*t)
    tips = spot(523, 20, 230, 185) + spot(248, 250, 200, 123)
    dx += tips*(wind*.6 + 3*np.sin(5*t+X*.035))
    dy += tips*(wind + 3*np.sin(4*t-X*.023))
    dx += ramp(0, 78, X)*flowers*(wind+2*np.sin(5*t+Y*.03))
    dy += ramp(1080, 1020, Y)*flowers*3*sin(2.32*t+.8)
    pic = refract(src, dx, dy)
    shine += .95*glitter(t, 2, 525, (26, 675, 1880, 400), 1.18)
    return brighten(pic, water*shine + .24*swash*ramp(-.5, 1, foam/10))


@lru_cache(12)
def bead(name, vertices):
    # Keep the original ink, shadow and specular highlight together. Move
    # their difference from the local skin, so they don't carry a skin patch.
    p = np.array(vertices, np.int32)
    x, y, w, h = cv2.boundingRect(p)
    x, y, w, h = x-10, y-10, w+20, h+20
    roi = art.picture(name)[y:y+h, x:x+w]
    mask = cv2.fillPoly(np.zeros((h, w), 'uint8'), [p-(x,y)], 255)
    skin = cv2.inpaint(roi, mask, 4, cv2.INPAINT_NS)
    return x, y, skin, roi.astype('f')-skin


def drip(pic, name, vertices, dx, dy, scale=1):
    x, y, skin, delta = bead(name, vertices)
    h, w = delta.shape[:2]
    pic[y:y+h, x:x+w] = skin
    u, v = int(dx)-7, int(dy)-7
    mat = np.array([[scale, 0, dx-u+(1-scale)*w/2], [0, scale, dy-v+(1-scale)*h/2]])
    d = cv2.warpAffine(delta, mat, (w+14, h+14))
    patch = pic[y+v:y+v+h+14, x+u:x+u+w+14]
    cv2.add(patch, d, patch, dtype=cv2.CV_8U)


def glint(pic, x, y, strength, radius):
    if strength <= 0:
        return
    r = radius
    v, u = np.mgrid[-r:r, -r:r].astype('f')/r
    a, b = u+.27*v, v-.27*u
    light = (.44*np.exp(-6*(a*a+b*b)) + np.exp(-5*a*a-550*b*b)
             + np.exp(-5*b*b-550*a*a))*strength
    roi = pic[y-r:y+r, x-r:x+r]
    cv2.add(roi, light[:, :, None]*np.array([240, 227, 192], 'f'), roi, dtype=cv2.CV_8U)


def pulse(t, centre, half):
    return art.ease(1-abs(t-centre)/half)


def shock(src, t, reply):
    pic = src.copy()
    name = 'A03_notebook_closeup'
    # Stagger the two beads. A brief pause precedes the faster slide.
    a = .24*art.ease(t/1.5) + .76*art.ease((t-1.6)/1.1)
    b = .25*art.ease(t/1.2) + .75*art.ease((t-(2 if reply else 3.1))/1.4)
    drip(pic, name, ((659,534),(666,538),(660,573),(664,595),(653,613),
                     (640,609),(637,588)), 8*a, 82*a, 1+.09*a)
    drip(pic, name, ((655,433),(669,427),(664,454),(671,475),(662,489),
                     (650,487),(646,470)), -10*b, (76 if reply else 104)*b, 1+.14*b)
    # A narrow reflection travels along the glasses without moving the eyes.
    lenses = spot(863, 321, 128, 87, .75)+spot(1161, 395, 109, 80, .68)
    beat = 1.1 if reply else 2.78
    line = X+.43*Y - (790+470*(t-beat+.48))
    light = lenses*(.19*ramp(62, 0, abs(line)) + .09*ramp(21, 0, abs(line-84)))
    light += .09*spot(1720, 610, 500, 450)*(.6+.4*sin(t*2))
    pic = brighten(pic, light)
    glint(pic, 974, 292, pulse(t, beat+.18, .36), 32)
    # Keep the face completely still, including the jaw. Let the hands
    # and notebook drop a little as the cost sinks in.
    u = max(0, t-beat)
    fall = 17*art.ease(u/.23)-7*art.ease((u-.25)/.68)
    shake = sin(28*u)*exp(-2.2*u)*6
    hands = ramp(880, 1000, Y+.12*(X-900)) + .8*spot(1650, 953, 384, 222)
    hands = np.minimum(hands, 1)
    return refract(pic, hands*(shake+2*sin(t*4)),
                   hands*(fall + 3*sin(2.3*t)) + spot(178, 670, 321, 320)*4*sin(2.5*t))


def waiting(src, t):
    # The ferry is tied up. Allow it to heave and roll about the waterline.
    boat = region(((1305,491),(1420,475),(1452,406),(1519,397),(1538,325),
                   (1577,330),(1600,421),(1650,424),(1682,347),(1706,418),
                   (1847,451),(1857,578),(1345,578)), 6)
    sea = region(((1163,535),(1312,535),(1344,561),(1236,569),(1210,577),(1163,577)), 3)
    sea = sea + region(((1010,536),(1085,536),(1085,579),(1018,571)), 4)
    plant = spot(136, 158, 198, 146)*ramp(296, 220, Y)
    dx = plant*(6*sin(t*2.2)+2*np.sin(.046*Y+t*4.3))
    dy = plant*(9*sin(t*2.1+.74)+3*np.cos(X*.025+t*4.3))
    # The seated passenger overlaps the stern.
    edge = np.interp(Y, [405,455,494,519,537,562,600],
                     [1811,1849,1841,1827,1799,1774,1754]).astype('f')
    boat = boat * ramp(0, 12, edge-X)
    dy += boat*(3.8*sin(2.35*t)+.011*(X-1545)*sin(t*1.77))
    dy += sea*1.6*np.sin(.084*X+t*4.2)
    dx += spot(1674, 220, 470, 149)*ramp(1920, 1780, X)*(t-5)*7
    pic = src.copy()
    drip(pic, 'A02_notebook_freeze', ((736,337),(743,335),(744,348),(734,352)),
         8*art.ease((t-4.8)/1.7), 29*art.ease((t-4.8)/1.7), 1.27)
    light = sea*(.14+.13*np.sin(.09*X+.16*Y+4*t))
    light += .16*spot(1395, 194, 670, 414)*(.52+.48*sin(1.24*t))
    glass = spot(778, 235, 41, 29)+spot(858, 234, 33, 30)
    light += glass*.34*ramp(33, 0, abs(X+.47*Y-788-205*(t-5.8)))
    return brighten(refract(pic, dx, dy), light)


@lru_cache(1)
def plan_layers():
    # This right-hand page is filmed at 146–153%. Only lift marks from
    # the supplied drawing. No typesetting or redrawing the notebook.
    page = art.picture('A04_plan_page')[:630, 700:1400]
    y, x = np.indices(page.shape[:2], dtype='f')
    timing = np.zeros_like(x)
    def reveal(points, clock):
        m = cv2.fillPoly(np.zeros_like(x), [np.array(points)], 1)
        timing[m > 0] = clock[m > 0]
    # Roof, walls, then the vegetation to the right.
    reveal([(367,593),(375,548),(385,506),(421,463),(434,443),(536,434),
            (564,420),(589,337),(674,355),(699,448),(684,509),(631,570),(477,614),(435,628)],
           .39 + .0041*(x-375) + .0046*(y-428) + .043*np.sin(y*.22))
    # Coastline and fields.
    reveal([(140,459),(157,391),(197,375),(209,357),(246,322),(208,294),
            (224,246),(300,218),(348,189),(408,209),(491,165),(515,225),
            (431,335),(395,352),(369,351),(393,388),(416,423),(385,464),(316,464),
            (304,437),(211,464)], 3.05 + .0042*(x-150)+.001*(455-y)+.052*np.sin(.19*y))
    # The existing dashed line runs from the sketched port round to the arrow.
    reveal([(421,385),(422,355),(499,318),(540,276),(554,202),(533,173),
            (461,169),(469,108),(548,126),(590,176),(591,276),(547,338),(464,382)],
           8.62 + 1.00*(np.arctan2(245-y, x-432)+1.53))
    # Sample empty squares farther down this very page. Match the angle
    # of the grid so that the strokes emerge from paper, not a blurred halo.
    u = np.round(((x-264)*25 - (y-723)*8)/698)
    v = np.round(((x-264)*6 + (y-723)*26)/698)
    blank = art.picture('A04_plan_page')[(y+6*u-25*v).astype(int),
                                          (700+x-26*u-8*v).astype(int)]
    mask = cv2.GaussianBlur((timing > 0).astype('f'), (0, 0), 4)[:, :, None]
    blank = np.round(blank*mask + page*(1-mask)).astype('uint8')
    timing = cv2.dilate(timing, np.ones((7, 7), 'uint8'))
    return blank, timing


@lru_cache(1)
def leaves():
    # Project a soft shadow from the actual seaside branch onto the desk.
    rgb = art.picture('A01_island_sea')[:310, :665].astype('f')
    a = ramp(-20, 40, rgb[:, :, 1]-rgb[:, :, 2])
    a *= ramp(310, 268, np.arange(310, dtype='f')[:, None])
    return cv2.GaussianBlur(cv2.resize(a, (315, 148)), (0, 0), 4)


def desk(src, t):
    pic = src.copy()
    blank, timing = plan_layers()
    page = pic[:630, 700:1400]
    a = ramp(-.07, .07, timing-max(.08, t))[:, :, None]
    page[:] = np.round(page*(1-a)+blank*a)
    # The light through the leaves shifts as the eye travels down the page.
    mat = np.array([[-1, -.24, 545-16*t+18*sin(t*1.6)], [-.08, 1, -26+16*sin(t*1.8)]])
    shade = cv2.warpAffine(leaves(), mat, (W//4, H//4))
    shade = cv2.resize(shade, (W, H))
    cv2.multiply(pic, cv2.merge([1-.14*shade, 1-.14*shade, 1-.115*shade]), pic, dtype=cv2.CV_8U)
    display = region(((1551,116),(1799,181),(1782,247),(1534,181)), 2)
    pen = region(((1059,694),(1165,652),(1580,576),(1623,579),(1627,605),
                  (1588,629),(1177,698)), 3)
    light = display*(.12*pulse(t, 6.1, 1.1)+.42*ramp(86, 0, abs(X+.2*Y-1380-362*(t-5.5))))
    light += pen*.45*ramp(61, 0, abs(X+.35*Y-1180-454*(t-6.6)))
    pic = brighten(pic, light)
    glint(pic, 1334, 620, pulse(t, 7.42, .39), 41)
    return pic


def writing(src, t):
    # Two groups of strokes, a pause, then a last check of the total.
    phase = 13.3*t
    run = pulse(t, 1.04, 1.02)+pulse(t, 2.94, 1.3)
    tx = 19*art.ease((t-.2)/1.5)-20*art.ease((t-1.7)/.53)+18*art.ease((t-2.2)/1.66)
    tx += run*6*sin(phase)-13*art.ease((t-4.12)/.55)
    ty = run*(5*sin(phase*.94+1)+3*sin(phase*1.81))-13*pulse(t, 1.97, .35)
    ty -= 14*art.ease((t-4.14)/.72)
    tilt = .036*run*sin(.85*phase)+.053*art.ease((t-4.12)/.64)
    hand = region(((430,850),(578,787),(649,678),(596,576),(664,544),
                   (847,780),(831,877),(549,911),(451,942)), 24)
    # Pen and fingers move together, pivoting at the nib. The elbow stays put.
    hand = hand * ramp(356, 615, X)
    dx = hand*(tx-(Y-863)*tilt)
    dy = hand*(ty+(X-786)*tilt)
    plant = spot(74, 98, 179, 215)
    dx += plant*8*sin(t*2.8)
    dy += plant*10*sin(t*2.8+.65)
    sea = region(((1154,463),(1345,458),(1342,473),(1288,521),(1264,547),
                  (1211,539),(1167,490)), 5)
    sea = sea + region(((1448,457),(1570,445),(1555,534),(1475,539)), 5)
    dx += sea*3*np.sin(Y*.11+t*3.1)
    dy += sea*2*np.sin(X*.084+Y*.15+t*3.6)
    pic = refract(src, dx, dy)
    return brighten(pic, sea*glitter(t, 7, 165, (1150, 449, 435, 91)))


@lru_cache(1)
def fingers():
    # Trace the bottle and the gripping fingers, including the hole between
    # the fingers. Only a narrow rim of background can be uncovered.
    src = art.picture('A06_wife_closeup')
    x, y = 200, 420
    roi = src[y:, x:720]
    outline = [(232,1080),(266,1029),(298,986),(272,946),(273,927),(300,879),
               (313,750),(321,732),(397,682),(421,675),(490,660),(484,596),
               (490,582),(508,572),(506,558),(500,556),(501,540),(513,536),
               (508,503),(583,497),(591,498),(591,531),(602,536),(601,551),
               (595,554),(595,566),(611,575),(620,591),(634,697),(652,700),
               (666,714),(666,737),(640,823),(639,870),(642,919),(656,971),
               (662,1010),(660,1056),(673,1080)]
    gap = [(437,842),(439,829),(489,804),(506,795),(555,787),(560,807),
           (548,863),(469,826),(454,827)]
    mask = np.zeros(roi.shape[:2], 'uint8')
    cv2.fillPoly(mask, [np.array(outline)-(x,y), np.array(gap)-(x,y)], 255)
    mask = cv2.dilate(mask, np.ones((7, 7), 'uint8'))
    # Extend background colour underneath the hand. Only 24 pixels along
    # the contour can become visible, even at the top of the lift.
    rim = mask - cv2.erode(mask, np.ones((55, 55), 'uint8'))
    back = cv2.inpaint(roi, rim, 4, cv2.INPAINT_NS)
    # Continue the window mullion across the small gap between fingers.
    back[333:428, 242:360] = roi[386:387, 242:360]
    back[333:428, 242:284] = roi[390:391, 284:285]
    alpha = cv2.GaussianBlur(mask.astype('f')/255, (9, 9), 1.45)
    return roi, alpha, back


def lift(pic, t):
    src, alpha, back = fingers()
    # Rigid rotation about the wrist keeps cork, glass and fingers aligned.
    angle = 2.32*art.ease((t-.18)/1.5)-1.65*art.ease((t-2.9)/1.95)
    dy = -12*art.ease((t-.15)/1.42)+7*art.ease((t-2.98)/1.75)+1.9*sin(t*2.75)
    mat = cv2.getRotationMatrix2D((280, 640), angle, 1)
    mat[1, 2] += dy
    bottle = src.copy()
    glint(bottle, 396, 167, pulse(t, 1.53, .55), 50)
    glint(bottle, 320, 181, pulse(t, 3.67, .46), 31)
    v, u = np.mgrid[148:275, 300:417].astype('f')
    sparkle = .47*ramp(18, 0, abs(u+.24*v-303-123*(t-.65)))
    glass = bottle[148:275, 300:417]
    cv2.add(glass, (255-glass)*sparkle[:, :, None], glass, dtype=cv2.CV_8U)
    # Blend to an anchored wrist at the very bottom of the painting.
    v, u = np.indices(alpha.shape, dtype='f')
    lock = ramp(658, 536, v)
    inv = cv2.invertAffineTransform(mat).astype('f')
    mx = u + lock*((inv[0, 0]-1)*u+inv[0, 1]*v+inv[0, 2])
    my = v + lock*(inv[1, 0]*u+(inv[1, 1]-1)*v+inv[1, 2])
    fg = cv2.remap(bottle, mx, my, cv2.INTER_LINEAR)
    a = cv2.remap(alpha, mx, my, cv2.INTER_LINEAR)[:, :, None]
    roi = pic[420:, 200:720]
    bg = np.where(alpha[:, :, None] > .05, back, roi)
    bg[333:428, 242:360] = back[333:428, 242:360]
    roi[:] = np.round(fg*a + bg*(1-a))


def wife(src, t, close):
    dx, dy = np.zeros_like(X), np.zeros_like(Y)
    if close:
        sea = spot(186, 757, 109, 164)+spot(1800, 691, 216, 192)
    else:
        sea = region(((1429,456),(1670,452),(1684,521),(1668,570),(1545,577),
                      (1512,490),(1436,480)), 5)
        sea = sea + region(((847,443),(983,490),(973,550),(929,591),(896,496)), 5)
    if not close:
        # Tiny recoil of the book follows the cut from Shigeru's calculations.
        dy += spot(508, 771, 379, 244, .54)*(14*pulse(t, .8, .5)+4*sin(3.1*t))
        dx += sea*3*np.cos(Y*.116+t*3.3)
        dy += sea*2*np.sin(Y*.19+.06*X+t*3.9)
    pic = refract(src, dx, dy)
    ribbon(pic, t, close)
    if close:
        lift(pic, t)
        light = sea*glitter(t, 8, 270, (70, 556, 1830, 340), 2.45)
    else:
        glint(pic, 1054, 493, pulse(t, 2.77, .58), 34)
        light = sea*glitter(t, 8, 290, (840, 440, 870, 140))
        drip(pic, 'A05_wife_smiles', ((536,351),(543,350),(551,371),(544,383),(534,375)),
             14*art.ease((t-.68)/1.52), 47*art.ease((t-.68)/1.52))
    return brighten(pic, light)


@lru_cache(2)
def ribbon_layers(close):
    # Mask only the free end. Recover the narrow strip of sea / wharf behind
    # it from the same rows, so neither the dock nor her shoulder bends.
    if close:
        src = art.picture('A06_wife_closeup')
        x, y, w, h, offset = 1300, 450, 340, 365, 209
        edge = [(1364,493),(1391,495),(1415,501),(1444,515),(1472,536),
                (1498,558),(1522,585),(1544,618),(1563,657),(1581,700),
                (1587,724),(1586,750),(1582,771),(1576,782),(1573,781),
                (1574,756),(1569,738),(1559,724),(1545,711),(1524,700),
                (1474,699),(1440,694),(1402,682),(1395,657)]
    else:
        src = art.picture('A05_wife_smiles')
        x, y, w, h, offset = 1280, 330, 174, 180, 158
        edge = [(1311,372),(1334,370),(1357,375),(1379,385),(1394,400),
                (1411,423),(1424,452),(1425,472),(1422,485),(1419,484),
                (1418,472),(1414,465),(1404,457),(1394,453),(1362,451),
                (1347,448),(1333,440),(1326,431)]
    alpha = np.zeros((h, w), 'uint8')
    cv2.fillPoly(alpha, [np.array(edge)-(x,y)], 255, lineType=cv2.LINE_AA)
    alpha = cv2.GaussianBlur(alpha.astype('f')/255, (5,5), .86)
    roi = src[y:y+h, x:x+w]
    patch = src[y:y+h, x+offset:x+w+offset]
    # Pad the ink outline by a few pixels on the vacated side.
    radius = 17 if close else 8
    cover = cv2.dilate(alpha, np.ones((2*radius, 2*radius), 'uint8'))
    cover = cv2.GaussianBlur(cover, (0, 0), radius*.52)
    # Keep the far end of the ribbon clear of the coral-coloured blouse.
    cover = np.maximum(cover, cv2.dilate(alpha, np.ones((5, 5), 'uint8')))
    limit = 360 if close else 160
    cover *= ramp(limit, limit-6, np.arange(h, dtype='f')[:, None])
    cover = cover[:, :, None]
    back = patch*cover+roi*(1-cover)
    return x, y, roi, back, alpha


def ribbon(pic, t, close):
    x, y, fg, back, mask = ribbon_layers(close)
    h, w = mask.shape
    v, u = np.indices(mask.shape, dtype='f')
    scale = 1 if close else .51
    flex = ramp(104*scale, 278*scale, u)
    phase = t*3.23 - u*.006/scale
    dx = flex*scale*(12*np.sin(phase)+4*np.sin(phase*1.86))
    dy = flex*scale*(-17+20*np.cos(phase)+6*np.sin(phase*1.76))
    a = cv2.remap(mask, u-dx, v-dy, cv2.INTER_LINEAR)[:, :, None]
    color = cv2.remap(fg, u-dx, v-dy, cv2.INTER_LINEAR)
    moving = a*color + (1-a)*back
    mix = ramp(107*scale, 145*scale, u)[:, :, None]
    roi = pic[y:y+h, x:x+w]
    roi[:] = np.round(mix*moving+(1-mix)*roi)
