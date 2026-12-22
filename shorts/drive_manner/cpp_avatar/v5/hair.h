#pragma once
#include "fringe.h"
#include "../v3/wardrobe.h"

namespace atelier::v5 {
// Each lock's original UV bends around the scalp. Interrupt the highlight
// with tapered gaps in brush space rather than painting a stripe in world Y.
void highlights() {
    Bitmap atlas(variants * 256, 1024);
    for (int j = 0; j < atlas.h; j++)
        for (int i = 0; i < atlas.w; i++) {
            double v = (j + .5) / atlas.h, y = v < .58 ? v / .0058 : 100 + (v - .58) / .00121;
            int k = (i / 128) % variants;
            double u = sat(((i % 128 + .5) / 128. - .013) / .974);
            double ridge = sin(pi * u), e = min(u, 1 - u);
            double strand = u + ridge * (.032 * sin(.036 * y + 1.63 * k) + .012 * sin(.072 * y + k));
            double a = strand + 1.764 * k;
            double grain = .91 * sin(9.5 * a) + .75 * cos(31 * a) + .41 * sin(121 * a) + .61 * sin(88 * a);
            double shine = 1.82 * bell(y, 49, 21) + 1.0 * bell(y, 210, 108) - 3.92 * smooth(320, 405, y);
            V c = rgb(0x221f2a) + V{1, 1, 1} * (grain + shine + 5.74 * ridge - 5.23 * sq(1 - ridge));
            c = mix(c, rgb(0x110d18), .95 * bell(e, 0, .028 + .061 * smooth(37, 7, y)));
            c += V{6, 4, 7} * bell(u, .128, .041) * bell(y, 74, 61);
            // A broad satin reflection, then a broken band and a few sharp
            // slivers through it. The dark stroke underneath splits broad tips.
            double t = .88 * u + 1.37 * k;
            double z = zig(t * 2.62 + .13) + .51 * zig(t * 5.6) + .24 * zig(t * 13.71);
            double center = 48.82 + 1.39 * sin(t * 3.71) + 1.39 * z;
            double w = 3.21 + 2.11 * zig(t * 2.04) + 1.71 * zig(t * 4.03) + 1.48 * zig(t * 8.2) +
                       .71 * zig(16.54 * t);
            double band = smooth(w + .27, w - .24, abs(y - center)) * smooth(.021, .34, ridge);
            double sheen = bell(y, center, 8.9) * (.63 + .33 * zig(t * 3.65));
            double glint = bell(y, center - 1.34, 5.79) * pow(sat(.52 * zig(t * 11.2) + .51), 4.);
            double power = (.72 + .19 * cos(3.37 * k) + .16 * zig(t * 6.46)) * smooth(.0, .11, e);
            c += V{48, 42, 81} * ((.75 * band + .39 * sheen + .62 * glint) * power);
            c += V{25, 19, 31} * bell(y, 300 + 13 * zig(t * 1.64), 44) * bell(strand, .62, .138);
            c *= 1. - .27 * bell(strand, .72 - .13 * sin(k * 1.99), .009) * bell(y, 312, 105);
            c *= 1. - .19 * bell(strand, .24 + .089 * cos(k * 2.34), .011) * bell(y, 84, 62);
            c *= 1. - .39 * smooth(281 + 31 * sin(3 * t), 401, y) * sq(1 - ridge);
            c *= 1. + .094 * cos(3.51 * k) * smooth(239., 354., y);
            // A second, dimmer band on the loose lengths. The fine streaks
            // at the tips warm towards copper as the bundle becomes thinner.
            c += V{24, 20, 36} * bell(y, 256 + 12 * sin(4.56 * t) + 6 * z, 18.) * (.42 + .31 * zig(3.3 * t)) *
                 ridge;
            double tip = smooth(285. + 22 * sin(3 * t), 424., y);
            c += V{84, 45, 29} * sq(tip) * (.5 + .26 * zig(4 * t) + .23 * cos(2.17 * k));
            c += V{69, 31, 13} * tip * bell(e, .083, .039) * (.48 + .34 * sin(2 * k));
            c += V{33, 17, 12} * (.71 + .39 * cos(k * 1.3)) * bell(y, 94, 15) * ridge;
            c += V{25, 14, 10} * bell(strand, .318 + .13 * sin(k * 1.71), .014) * bell(y, 61., 55.);
            // Individual brush hairs carry a little backlight through
            // the parting, breaking the wide highlight into narrow arcs.
            double glimmer = bell(y, 18. + 5.4 * zig(t * .72), 10.1);
            c += V{38, 22, 16} * glimmer * (.41 + .29 * sin(k * 2.31) + .21 * zig(t * 8.4));
            c += V{17, 13, 18} * bell(y, 31. + 1.3 * z, 2.1) * ridge * (.46 + .26 * zig(5.4 * t));
            c += V{14, 10, 15} * bell(y, 192. + 8 * sin(3 * t), 61.) *
                 bell(strand, .41 + .2 * cos(1.5 * k), .063);
            if (i >= atlas.w / 2) {
                // Key-side locks catch an irregular edge of sunlight.
                // The comb's sharp inner edge fades into a broad penumbra.
                double rake = y - 28. - 9. * cos(3.1 * k) - 19. * (u - .5);
                double sail = 7.8 + 3.8 * zig(2.4 * t) + 5.3 * zig(5.2 * t) + 1.8 * zig(12.7 * t);
                double warm = bell(rake, 0, 17.) * (.35 + .37 * ridge) +
                              .55 * smooth(sail + .6, sail - .6, abs(rake - z));
                double split = bell(e, .074, .037) + .41 * bell(e, .153, .014);
                double p = .63 + .27 * cos(k * 4.72) + .18 * zig(8.23 * t);
                c += V{232, 167, 124} * (warm * p * ridge + split * (.48 * bell(y, 41., 36.) + .095));
                c += V{111, 69, 45} * bell(y, 14, 8) * pow(ridge, 2.4);
                c += V{37, 21, 15} * bell(y, 105, 38) * ridge * (.54 + .38 * zig(t * 3.7));
                c += V{36, 19, 13} * tip * ridge;
            }
            atlas.set(i, j, c);
        }
    locks = paint("Minase | raven satin", atlas);
}
// Loose layers behind the ears run across the join of the side and back
// falls. Each follows the slope of the skull and opens out at the nape.
void nape() {
    for (int s : {-1, 1}) {
        const double lean = 2.2 * s;
        lock(6,
             {{36, 42, -48, .11},
              {42, 62, -54, 2.6},
              {43.8, 92, -59.12, 5.75},
              {43.75, 116, -59.22, 6.6},
              {41.14, 144, -57.44, 7.2},
              {41.92, 185, -58.94, 6.9},
              {40.16 + lean, 252, -67.2, 5.4},
              {35.11 + lean, 312, -76.5, 2.88},
              {31, 376 + 3 * lean, -78.24, .01}},
             .98, s, .34, .97);
        lock(9,
             {{48, 49, -37, .08},
              {49.74, 71, -47.9, 4.77},
              {51.3, 104, -51.66, 6.48},
              {50.31, 137, -51.78, 7.08},
              {49.52, 162, -50.74, 7.7},
              {48.49 + lean, 217, -53.73, 8.4},
              {48.82 + lean, 280, -59.99, 7.4},
              {45.22 + lean, 332, -67.74, 5.93},
              {40.14 + lean, 376, -68.91, 3.3},
              {29.71 + lean, 399 + 1.9 * lean, -60.33, .02}},
             1.07, s, .37, .86);
        lock(4,
             {{50., 62., -39., .02},
              {54.49, 93.35, -46.75, 3.9},
              {56.78, 120.26, -46.9, 5.07},
              {55.87, 169.21, -46.77, 5.89},
              {56.6, 210.58, -47.38, 5.8},
              {59.4 + lean, 274, -51.04, 4.6},
              {60.39 + lean, 333, -57.27, 3.9},
              {53.9, 367, -58.12, 2.38},
              {45.15 + lean, 386 + 2 * lean, -49.24, .02}},
             1.04, s, .43, .72);
        lock(13,
             {{44.1, 77.1, -54.9, .04},
              {46.6, 109.59, -57.81, .64},
              {46.91, 140.2, -57.81, .96},
              {44.34 + lean, 194, -58.92, .79},
              {41.84 + lean, 242, -65.01, .61},
              {35.14 + lean, 319.47, -75.38, .21},
              {32.63, 347, -78.4, .02}},
             1.25, s, .33, 1.05);
    }
}
// The tips separate from the main fall. They use the same weights as
// the nape and follow the back in the seated and walking clips.
void endsOfHair() {
    for (int s : {-1, 1}) {
        for (int i = 0; i < 6; i++) {
            double r = i * .178, a = 8. + 8.9 * i, q = s * sin(2.9 * i + .4 * s);
            double end = 428. - 18 * r + 8.7 * q;
            double z = -98. + r * r * 26.;
            lock(i + (s == 1 ? 4 : 8),
                 {{a, 230, z + 14, .03},
                  {a + 3 * q, 283, z + 4, 1.16},
                  {a + 3.27 * q, 331, z - 2, 1.62},
                  {a + 5 * q, 371, z - 1, 1.39},
                  {.91 * a + 6 * q, end - 12, z + 7, .78},
                  {.53 * a + 10 * q, end, z + 21, .012}},
                 1.12, s, .38, -1.06);
        }
        lock(11,
             {{56.1, 117, -31, .018},
              {62.6, 181, -41, .92},
              {67.8, 246, -46, 1.28},
              {79., 305, -53, 1.57},
              {84., 354, -54, .91},
              {76., 390, -49, .37},
              {58., 404, -43, .02}},
             1.05, s, .64);
        lock(8,
             {{54., 74., 18., .02},
              {64., 97., -6., .51},
              {68.7, 141., -25., .56},
              {66.3, 181., -37., .49},
              {69.1, 233., -44., .52},
              {80.3, 277., -51., .43},
              {87.1, 333., -59., .26},
              {84.5, 366., -61., .018}},
             1.04, s, .4);
        lock(7,
             {{58.4, 199., -55., .04},
              {66.3, 280., -78., 1.36},
              {73.9, 328., -85., 1.19},
              {74.3, 373., -79., .83},
              {64.8, 399., -61., .44},
              {46.63, 413., -48., .019}},
             1.19, s, .47, -.59);
    }
}
V grooming(V p, bool centre) {
    double y = p.y;
    if (p.z > 0 && y > 139) {
        // Follow the chest near the tips of the face-framing locks.
        double t = smooth(165., 223., y) * smooth(8., 26., p.z);
        p.x -= sgn(p.x) * 2.17 * t;
        p.z -= 3.19 * t;
        // Round off the last few millimetres over the curved ribbing.
        // A smooth lower bound keeps each tip visible without a kink.
        if (y > 192 && abs(p.x) < bodice.w(y)) {
            double u = .5 + asin(p.x / bodice.w(y)) / pi;
            double surface = knitPoint(u, y, 1).z + 1.78;
            double gap = p.z - surface;
            p.z = surface + .5 * (gap + sqrt(gap * gap + 3.06));
        }
        return p;
    }
    p = coiffure(p);
    // Reduce the pinching below the ears. Avoid a tied or braided
    // silhouette, allowing independent straight strands to fall freely.
    if (p.z < 0) {
        double tuck = smooth(98., 119., y) * smooth(285., 203., y);
        double dropWidth = 50.13 + .013 * (y - 103.) - .54 * bell(y, 150., 37.);
        double follow = centre ? smooth(-47., -56., p.z) : 0.;
        p.x *= 1. + .062 * bell(y, 153., 49.) * smooth(-11., -45., p.z) * (1. - follow) +
               (dropWidth / fallWidth(y) - 1.) * follow * tuck;
        // Very broad bends down the lengths. Keep the gradient small
        // where locks turn under, so the tips remain smooth even in profile.
        double t = smooth(202., 406., y), x = p.x, z = p.z;
        p.x += t * (3.86 * sin(.065 * x + .018 * z + .014 * y) + 1.82 * sin(.063 * z + .006 * y));
        p.z += t * (1.57 * sin(.109 * x + .053 * z) - 4.31 * bell(x, 0, 63));
        p.y += t * (3.3 * sin(.069 * x - .051 * z) + 2.67 * sin(.024 * x + .057 * z) + 5.7);
        p.z += smooth(-81., -44., z) * smooth(-7., -22., z) * bell(y, 212, 68.) * 12.2;
        p.y -= t * 11.31 * smooth(36, 71, abs(x));
    }
    return p;
}
// A sweep is one connected triangle grid. Keep all its vertices in the
// same atlas tile so there is no interpolation through neighbouring locks.
void assignLight(Mesh &m) {
    for (size_t i = 0; i < m.idx.size();) {
        unsigned start = m.idx[i], last = start;
        do {
            last = max({last, m.idx[i], m.idx[i + 1], m.idx[i + 2]});
            i += 3;
        } while (i < m.idx.size() && m.idx[i] <= last);
        double extent = -1000;
        for (unsigned j = start; j <= last; j++) {
            V p = m.pts[j].p;
            if (p.y < 80. || p.y > 211.)
                extent = max(extent, p.x);
        }
        for (unsigned j = start; j <= last; j++)
            m.pts[j].u = (m.pts[j].u + (extent > 40.7 ? 1. : 0.)) * .5;
    }
}
// The existing seatDrape weight is 1 in Drive and 0 when standing.
// Leave the long front locks on top of the webbing. Guide the fall
// over the nape, away from the upper anchor on the right shoulder.
V onShoulder(V p) {
    double right = smooth(-8., -39., p.x);
    if (p.z > 0.)
        return V{2.48, -1.2, 21.2} * (right * smooth(158., 222., p.y) * smooth(10., 33., p.z));
    double tucked = smooth(103., 151., p.y) * smooth(254., 182., p.y);
    return V{21.6, 0., -10.6} * (right * tucked * smooth(-1., -18., p.z));
}
void seatedLocks(Part &section) {
    int id = stoi(section.name);
    Morph m{"seatDrape", {}};
    for (auto &[mat, mesh] : section.primitives) {
        for (size_t i = 0; i < mesh.pts.size(); i++) {
            V d = onShoulder(mesh.pts[i].bind);
            if (len(d) > .00001)
                m.offsets[mat][i] = d;
            // In the shared rig the height of the bind sample controls
            // the blend from head to HairNape. Start earlier at the back
            // to prevent a 100 degree head turn twisting hair into the strap.
            // Only the weight lookup moves. The rest positions are intact.
            V &b = mesh.pts[i].bind;
            b.y += 51.4 * smooth(99., 162., b.y) * smooth(271., 176., b.y) * smooth(5., -9., b.z);
        }
    }
    expressions[id].push_back(move(m));
}
void hairAndInk() {
    highlights();
    backHair();
    // Only the original grids of part 05 use the width profile in v3.
    // The extra layers have their own guide curves at the nape.
    map<int, size_t> baseLengths;
    for (auto &[mat, mesh] : parts.back().primitives)
        baseLengths[mat] = mesh.pts.size();
    nape();
    endsOfHair();
    for (int s : {-1, 1})
        grid(
            hair, 12, 24,
            [&](double u, double v) {
                double y = 115 + v * 170;
                V p = mix(fallPoint(.65, y), sidePoint(.74, y), u);
                p.z += 5. + 9 * sin(pi * u);
                p.x *= s;
                return Pt(p, shadowHair * (.84 + .14 * sin(pi * u)));
            },
            -s);
    atelier::fringe();
    // Keep the v3 temple fan and cheek wisps in part 06. Replace
    // just part 07 with a centre parting, then add longer cheek locks.
    if (parts.back().name != "07 / Fringe")
        throw runtime_error("Unexpected hair layout");
    parts.pop_back();
    longLocks();
    for (int s : {-1, 1}) {
        // Behind the earlobe the fine inner fall rests on the back of
        // the shoulder, hiding the old open wedge below the nape.
        lock(3,
             {{42., 129., -14., .02},
              {39., 156., -17., 5.4},
              {39.7, 184., -25.7, 8.4},
              {41., 204., -36., 9.4},
              {47., 252., -46., 6.7},
              {52., 302., -46., .03}},
             .72, s, .31, -1.12);
        lock(7,
             {{44., 140., -18., .06},
              {39.2, 165., -15., .93},
              {37., 187., -19., 1.28},
              {34.4, 199., -23.95, .77},
              {29.21, 202.3, -25.64, .027}},
             1.09, s, .43, -.77);
        double d = 5.1 * s;
        lock(12,
             {{58., 156., -37., .08},
              {63., 198., -43., 1.5},
              {65. + d, 250., -52., 2.6},
              {73. + d, 296., -59., 3.6},
              {85. + d, 339., -61., 2.8},
              {85. + d, 371., -54., 1.34},
              {71. + d, 397. + d, -43., .012}},
             1.12, s, .36, -.3);
        lock(14,
             {{45., 153., -55., .02},
              {55., 202., -73., 1.5},
              {63., 246., -87., 1.4},
              {66.5, 293., -94., 1.36},
              {69. + d, 331., -96., .88},
              {63. + d, 368., -91., .47},
              {53. + d, 390. + d, -78., .011}},
             1.08, s, .52, -1.13);
        lock(1,
             {{37., 205., -77., .06},
              {52., 271., -88., 1.4},
              {71., 328., -81., 1.62},
              {82. + d, 369., -63., .89},
              {80. + d, 390., -47., .47},
              {67. + d, 403., -35., .019}},
             1.04, s, .44, -.28);
    }
    // Sparse filaments in front of the ears and over the crown.
    for (int s : {-1, 1}) {
        lock(4,
             {{45., 57., 28., .025},
              {56., 74., 19., .42},
              {57.6, 87., 4.45, .35},
              {53., 94., -12., .28},
              {51., 108., -23., .17},
              {50.8, 125., -27., .014}},
             1.27, s, .32);
        lock(5,
             {{9., 13., 17., .019},
              {23., 12.64, 17., .21},
              {41., 25., 18., .29},
              {52., 40., 16., .32},
              {63., 61., 8., .26},
              {67., 91., -13., .16},
              {63., 119., -24., .014}},
             1.1, s, .47);
        lock(12,
             {{42., 95., 37., .022},
              {40.52, 109., 35., .39},
              {37.9, 123., 36., .34},
              {34.4, 129.48, 37.4, .24},
              {28.17, 133.34, 40.4, .021}},
             1.19, s, .26);
        lock(2,
             {{38.9, 75.6, 51.2, .048},
              {39.8, 98.1, 42.72, .63},
              {39.3, 112.4, 36.55, .51},
              {36.7, 119.4, 36.88, .34},
              {31.77, 124.32, 40.62, .021}},
             1.1, s, .33);
    }
    for (int s : {-1, 1}) {
        lock(12,
             {{44.5, 53, 37, .02},
              {52.83, 74.37, 28.42, .64},
              {54.25, 88.31, 15.7, .84},
              {52.24, 95.04, 9.3, .72},
              {51.44, 102.87, 5.52, .37},
              {47.8, 115.41, 3.12, .02}},
             1.09, s, .33);
        lock(4,
             {{48.21, 48.12, 28.47, .02},
              {54.87, 67.39, 21.61, .62},
              {56.11, 82.4, 13.42, .8},
              {55.07, 91.37, 7.71, .78},
              {54.03, 97.06, .62, .46},
              {51.68, 102.55, -6.09, .03}},
             1.12, s, .31);
        lock(2,
             {{50.73, 76., 27.54, .11},
              {52.31, 92.53, 17.11, .67},
              {51.89, 101.33, 11.43, .76},
              {49.81, 109.37, 6.1, .52},
              {47.02, 115.15, 3.01, .16},
              {44.8, 119.5, 2.67, .02}},
             .89, s, .35);
    }
    partedFringe();
    Brush brush(locks);
    part("07.5 / Hair detail");
    for (int s : {-1, 1}) {
        brush.strokeOn({{0, 19, 34}, {9, 20, 42}, {22, 29, 51}, {32, 45, 56}, {39, 67, 51}, {40, 85, 46}}, s,
                       .205, 0x1c111e);
        brush.strokeOn(
            {{1.76, 14, 20}, {12, 13.1, 17}, {28, 17, 9}, {47., 33., 1.3}, {60., 56., -8}, {62, 81., -15}}, s,
            .265, 0x191318);
        brush.strokeOn({{1.2, 10.4, -8}, {14, 12, -16}, {28, 22, -43}, {31, 48, -60}, {33, 86, -66}}, s, .22,
                       0x1c1421);
        brush.strokeOn(
            {{.2, 10.6, -7}, {14, 11.2, -11}, {34, 21.2, -15.4}, {51, 43.3, -31.6}, {58, 79.1, -37.8}}, s,
            .241, 0x17121b);
        brush.strokeOn({{2, 11, -3}, {9, 11.7, 1}, {21, 14., -2.3}, {32., 18., -3.4}, {47., 34., -6.2}}, s,
                       .167, 0xb87c69);
        brush.strokeOn({{.2, 17.2, 29}, {7, 17.6, 36}, {15, 21, 43}, {26, 29.1, 46}}, s, .147, 0x120f16);
    }
    for (auto &part : parts) {
        int id = stoi(part.name);
        if (id < 4 || id > 7)
            continue;
        if (part.primitives.count(locks))
            assignLight(part.primitives.at(locks));
        for (auto &[mat, mesh] : part.primitives) {
            const size_t baseCount = id == 5 ? baseLengths[mat] : 0;
            for (size_t j = 0; j < mesh.pts.size(); ++j) {
                auto &v = mesh.pts[j];
                V a = unit(cross(v.n, abs(v.n.z) > .72 ? Y : Z)), b = cross(v.n, a);
                // Reserve the widest strokes for the outside silhouette. Do not
                // put an equally heavy outline on every lock above the eyes.
                if (mat == ink) {
                    double outer = smooth(39., 58., abs(v.p.x));
                    outer = max(outer, smooth(32, 12, v.p.y));
                    outer = max(outer, smooth(-34, -67, v.p.z));
                    double width = mix(.195, .48, outer) * (1. - .49 * smooth(320, 408, v.p.y));
                    // Match the v4 crown exactly including its outline.
                    width = mix(width, .93, smooth(21., 12., v.bind.y));
                    v.p = v.bind - v.n * width;
                    v.c = rgb(0x231520);
                }
                auto shape = [&](V p) { return grooming(p, j < baseCount); };
                V p = shape(v.p);
                v.n = unit(cross(shape(v.p + a * .001) - p, shape(v.p + b * .001) - p));
                if (mat == locks) {
                    // The main rim belongs to the silhouette of the whole
                    // hairstyle. Individual flyaways retain more local curvature.
                    V cap = unit({p.x, min(0., p.y - 88.) * .69, (p.z + 7.) * .82});
                    double front = smooth(13., 45., p.z);
                    double ray = (.68 - .23 * front) * smooth(131., 61., p.y);
                    if (dot(v.n, cap) > -.31)
                        v.n = unit(mix(v.n, cap, ray));
                    if (p.y > 90 && p.z < 0 && v.n.z > 0)
                        v.n = unit(v.n + Z * (.53 * smooth(90., 134., p.y)));
                    double edge = smooth(42., 66., abs(p.x));
                    double amber = edge * (.22 + .42 * smooth(118., 32., p.y)) + .34 * smooth(31., 9., p.y);
                    v.c = mul(v.c, V{1, 1, 1} + V{1.68, .88, .32} * amber);
                }
                if (mat == hair) {
                    double end = smooth(276., 427., p.y);
                    v.c = mix(v.c, rgb(0x714639), .49 * end);
                }
                if (mat == ends && id == 6) {
                    // Bring the short strokes on the temple fan back under its
                    // surface before they turn around the ear.
                    double fade = smooth(41., 53., abs(p.x)) * smooth(29., 14., p.z);
                    p.x -= sgn(p.x) * .41 * fade;
                    v.c = mix(v.c, rgb(0x462f2c), .9 * fade);
                }
                if (mat == ends && id == 4 && p.y < 120.) {
                    double fine = .56 + .2 * sin(4.3 * p.z + .86 * p.y) + .24 * sin(p.z * 1.29 + .8 * p.y);
                    double fade = smooth(88., 108., p.y) * smooth(-11., 8., p.z);
                    v.c = mix(v.c, rgb(0x623833), (.38 + .5 * fine) * fade);
                }
                v.p = p;
                v.bind = shape(v.bind);
            }
        }
        if (id >= 4 && id <= 6)
            seatedLocks(part);
    }
}
} // namespace atelier::v5
