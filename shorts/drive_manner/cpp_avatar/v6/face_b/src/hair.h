#pragma once
#include "fringe.h"
#include "../../../v3/wardrobe.h"

namespace atelier::v5 {
// Each lock's original UV bends around the scalp. Interrupt the highlight
// with tapered gaps in brush space rather than painting a stripe in world Y.
int highlights() {
    Bitmap atlas(variants * 128, 1024), fringe(atlas.w, atlas.h);
    for (int j = 0; j < atlas.h; j++)
        for (int i = 0; i < atlas.w; i++) {
            double v = (j + .5) / atlas.h, y = v < .58 ? v / .0058 : 100 + (v - .58) / .00121;
            int k = i / 128;
            double u = sat(((i % 128 + .5) / 128. - .013) / .974);
            double ridge = sin(pi * u), e = min(u, 1 - u);
            double strand = u + ridge * (.032 * sin(.036 * y + 1.63 * k) + .012 * sin(.072 * y + k));
            double a = strand + 1.764 * k;
            double grain = .91 * sin(9.5 * a) + .75 * cos(31 * a) + .41 * sin(121 * a) + .61 * sin(88 * a);
            double shine = 1.82 * bell(y, 49, 21) + 1.0 * bell(y, 210, 108) - 3.92 * smooth(320, 405, y);
            V c = rgb(0x1a1923) + V{1, 1, 1} * (grain + shine + 4.35 * ridge - 4.41 * sq(1 - ridge));
            c = mix(c, rgb(0x100f17), .82 * bell(e, 0, .028 + .061 * smooth(37, 7, y)));
            c += V{5, 5, 9} * bell(u, .128, .041) * bell(y, 74, 61);
            // A broad satin reflection, then a broken band and a few sharp
            // slivers through it. The dark stroke underneath splits broad tips.
            double t = .88 * u + 1.37 * k;
            double z = zig(t * 2.62 + .13) + .51 * zig(t * 5.6) + .24 * zig(t * 13.71);
            double center = 48.82 + 1.39 * sin(t * 3.71) + 1.39 * z;
            double w = 3.21 + 2.11 * zig(t * 2.04) + 1.71 * zig(t * 4.03) + 1.48 * zig(t * 8.2) +
                       .71 * zig(16.54 * t);
            double band = smooth(w + .78, w - .78, abs(y - center)) * smooth(.021, .34, ridge);
            double sheen = bell(y, center, 8.9) * (.63 + .33 * zig(t * 3.65));
            double glint = bell(y, center - 1.34, 5.79) * pow(sat(.52 * zig(t * 11.2) + .51), 4.);
            double power = (.75 + .107 * cos(3.37 * k) + .131 * zig(t * 6.46)) * smooth(.0, .11, e);
            c += V{41, 37, 66} * ((.70 * band + .55 * sheen + .44 * glint) * power);
            // Low-contrast secondary reflections travel across several bundles.
            c += V{19, 17, 25} * bell(y, 304 + 16 * zig(t * 1.64), 41) * bell(strand, .62, .138);
            c *= 1. - .23 * bell(strand, .72 - .13 * sin(k * 1.99), .009) * bell(y, 312, 105);
            c *= 1. - .18 * bell(strand, .24 + .089 * cos(k * 2.34), .011) * bell(y, 84, 62);
            c *= 1. - .24 * smooth(281 + 31 * sin(3 * t), 401, y) * sq(1 - ridge);
            c *= 1. + .093 * cos(3.51 * k) * smooth(239., 354., y);
            c += V{17, 15, 27} * bell(y, 254 + 12 * sin(4.56 * t) + 6 * z, 24.) * (.42 + .31 * zig(3.3 * t)) *
                 ridge;
            double tip = smooth(366. + 13 * sin(3 * t), 421., y);
            c += V{31, 30, 44} * tip * bell(e, .085, .034) * (.61 + .26 * sin(2 * k));
            c += V{11, 10, 12} * (.71 + .39 * cos(k * 1.3)) * bell(y, 94, 18) * ridge;
            c += V{12, 11, 19} * bell(strand, .318 + .13 * sin(k * 1.71), .014) * bell(y, 61., 55.);
            double glimmer = bell(y, 18. + 5.4 * zig(t * .72), 10.1);
            c += V{16, 14, 19} * glimmer * (.41 + .29 * sin(k * 2.31) + .21 * zig(t * 8.4));
            c += V{12, 10, 19} * bell(y, 31. + 1.3 * z, 2.1) * ridge * (.46 + .26 * zig(5.4 * t));
            c += V{14, 14, 19} * bell(y, 192. + 8 * sin(3 * t), 61.) *
                 bell(strand, .41 + .2 * cos(1.5 * k), .063);
            fringe.set(i, j, c);
            // A broken, off-centre ridge on the opaque locks. Keep the
            // transparent fringe and the reflection across the crown intact.
            double crest = .47 + .19 * sin(k * 2.73 + .012 * y);
            double lobe = bell(strand, crest, .198 + .065 * cos(4.61 * k));
            double relief = lobe * (.91 + .26 * sin(.032 * y + 2.37 * k)) +
                            .22 * ridge - .34 * sq(1. - ridge);
            c += V{6.1, 5.9, 8.4} * relief * smooth(53., 79., y) * smooth(378., 275., y);
            atlas.set(i, j, c);
        }
    locks = paint("Minase | raven satin", atlas);
    return sheerFringe(fringe);
}
// A continuous cross-section around the back of the skull. The lengths
// share this arc with the side hair all the way down to the shoulders.
V fall(double t, double y) {
    static const Curve width{{9, .24},    {12, 20.1},  {21, 36.3},   {31, 45.4},   {45, 53.7},
                             {60, 58.2},  {84, 60.3},  {109, 58.9},  {146, 54.6},  {187, 57.8},
                             {227, 64.3}, {262, 68.3}, {304, 71.65}, {359, 66.42}, {414, 57.3}};
    static const Curve front{{9, -7.5},    {43, -5.9},   {69, -5.6}, {87, -9.7}, {106, -19.7}, {119, -19.6},
                             {147, -15.2}, {181, -21.8}, {215, -31}, {249, -38}, {337, -33},   {424, -41}};
    double a = 1.545 * t, z = mix(front(y), skullZ(y), cos(a));
    double x = width(y) * sin(a);
    // A little movement through the entire fall, then the ends sweep
    // over to one side as in the wind on the balcony.
    double flow = smooth(82., 302., y);
    x += flow * (3.8 * sin(.021 * y + 2.7 * t) - 3.4 * cos(.022 * y - 2.1 * t));
    x += 4.1 * flow * sin(.032 * y + 2.1 * t + .47);
    x += 16.7 * smooth(307., 426., y) - 4.8 * bell(y, 294., 51.);
    z -= 3.45 * bell(y, 263., 60.) * abs(t);
    z += 3.4 * flow * sin(4.2 * t - .019 * y);
    return {x, y, z};
}
void lining() {
    part("04 / Hair underlayer");
    ell(hair, {0, 14.35, -7.45}, {16.1, 5.18, 19.4}, rgb(0x252333), 26, 9);
    grid(hair, 38, 17, [](double u, double v) {
        double a = (u - .5) * pi, y = 9.03 + (38 + 52 * pow(sin(a), 6)) * v * v;
        V p = crown(a, y);
        p.y += .38 * smooth(34, 9, y);
        p.x *= 1. - .11 * smooth(43., 89., y);
        p.z -= smooth(18, 55, y) * (4.42 + 5.61 * cos(a));
        return Pt(p, mix(rgb(0x292834), shadowHair, v));
    });
    // The inner surface faces the neck. Its outer hem splits into
    // short pointed locks under the longer, more translucent tips.
    auto inside = [](double t, double y) {
        V p = fall(t, y);
        double a = 1.545 * t;
        double depth = smooth(11., 89., y) * (3.1 + 13.6 * smooth(77., 164., y));
        p.x -= sin(a) * depth * .74;
        p.z += cos(a) * depth;
        p.y += .6 * smooth(26., 9., y);
        return Pt(p, rgb(0x1d1b23) * (.98 + .13 * sin(24 * t + y * .019)));
    };
    grid(ends, 31, 38, [&](double u, double v) { return inside(u * 2. - 1., lengthY(v * .758)); });
    for (int k = 0; k < 9; k++) {
        grid(ends, 5, 13, [&](double u, double v) {
            // Keep the inner locks overlapped down to the top of the belt.
            // Split them below the ribbing and follow the longer outer tips.
            double end = 386. + 12.46 * sin(4.6 * k);
            double y = mix(263., end, v), split = smooth(359., end, y);
            double t = (k - 4 + (u - .5) * 1.32 * (1. - .997 * split)) / 4.5;
            Pt p = inside(t, y);
            double wind = 8.6 - t * 18. - 14.4 * smooth(-.24, -.86, t);
            p.p.x += wind * smooth(293., 382., y) + 7.3 * cos(k * 4.) * split;
            p.p.z += 5.6 * pow(v, 3.);
            p.c *= .88 + .32 * sin(pi * u);
            return p;
        });
    }
    for (int s : {-1, 1}) {
        // Return the outer edge behind the ear and into the nape.
        grid(
            ends, 12, 30,
            [&](double u, double v) {
                double y = 58. + 227. * v,
                       z = -5.1 - 8.9 * smooth(101., 134., y) - 10.6 * smooth(137., 184., y);
                V a = fall(.862, y);
                V b{40.8 - 7.4 * smooth(91., 156., y), y, z};
                V p = mix(a, b, u);
                p.x += 4.2 * sin(pi * u);
                p.x *= s;
                return Pt(p, shadowHair * (.72 + .17 * sin(u * pi)));
            },
            s);
        // Round the hairline over the helix. The wisps in front are
        // independent, so turning the head never opens a hole in the cap.
        grid(
            ends, 24, 12,
            [&](double u, double v) {
                static const Curve arch{{-38, 148},  {-27, 135},  {-20, 109.7}, {-15, 102.4}, {-11, 102.1},
                                        {-4, 104.5}, {2, 105.61}, {7, 106.3},   {15, 101},    {24, 88}};
                double z = mix(-38., 24., u), y = mix(59., arch(z), v);
                double x = 52.12 - .0063 * sq(z + 3.) - 4.91 * smooth(86., 117., y);
                return Pt({s * x, y, z}, mix(rgb(0x242432), rgb(0x171622), v));
            },
            s);
    }
}
// A guide is specified in terms of arc position, half width, end height,
// sideward drift and distance from the back of the head. The two skins
// join along each edge and actually narrow in both dimensions at the tip.
void backLock(int id, double center, double radius, double start, double end, double drift, double layer) {
    double phase = id * 2.39 + 13.2 * center;
    auto surface = [&](double u, double v, bool inside) {
        double y = start < 10. ? lengthY(v) + (end - 414.) * smooth(.655, 1., v) : mix(start, end, v);
        double down = smooth(24., 150., y);
        double head = start < 10. ? smooth(9.1, 36., y) : smooth(0., .23, v);
        double length = 103. + 34. * cos(phase + 1.31);
        double taper = sat(1. - (end - y) / length);
        double width = (start < 10. ? 1. : head) * (1. - .995 * pow(taper, 1.63 + .35 * cos(phase))) + .003;
        double driftT = smooth(start, end, y);
        double mid = center + down * (.057 * sin(3.3 * center + .017 * y) + .029 * sin(phase + .018 * y));
        mid += drift * driftT;
        mid += (.064 * sin(phase - .036 * y) + .047 * cos(phase + .023 * y)) * smooth(142., 329., y);
        double t = mid + radius * width * (u * 2 - 1);
        V p = fall(t, y);
        double turn = pow(taper, 2.49);
        p.x += turn * (18.3 * sin(phase) - 24.9 * mid + 12.2);
        p.z += turn * (10.3 + 10.4 * cos(phase));
        V n{sin(1.545 * t), 0, -cos(1.545 * t)};
        double h = sin(pi * u), height = h * (1.63 + .68 * cos(phase));
        double separation = layer * (1. + .48 * sin(.024 * y + phase));
        double amplitude = layer > 0 ? smooth(0., .25, v) : 1.;
        p += n * (head *
                  (separation * amplitude + height * width - (inside ? h * width * (5. + 8. * down) : 0.)));
        double band = y - 3.12 + 10.2 * sq(p.x / 67.) + 1.46 * cos(phase);
        V c = inside ? shadowHair * (.67 + .22 * h) : white * (.95 + .05 * cos(phase));
        return Pt(p, c, hairU(id, u), hairV(band));
    };
    int segments = start < 10. ? 50 : 32;
    grid(locks, 7, segments, [&](double u, double v) { return surface(u, v, false); }, -1, {.33, 0x151420});
    grid(hair, 4, segments, [&](double u, double v) { return surface(u, v, true); });
}
void lengths() {
    part("05 / Hair lengths");
    const double seams[] = {-1., -.91, -.739, -.613, -.49, -.265, -.19, -.034,
                            .18, .284, .43,   .59,   .665, .84,   .93,  1.};
    const double end[] = {342., 383., 361., 404., 393., 374., 416., 427.,
                          395., 373., 407., 389., 363., 378., 336.};
    for (int i = 0; i < 15; i++)
        backLock(i, (seams[i] + seams[i + 1]) / 2., (seams[i + 1] - seams[i]) * .74 + .012, 9.013, end[i],
                 .028 * sin(i * 2.97), 0.);
    // Overlapping diagonal sweeps break up the vertical part lines.
    backLock(12, -.58, .131, 40, 378, .31, 3.45);
    backLock(3, -.21, .085, 63, 405, .14, 4.78);
    backLock(2, .25, .117, 49, 381, -.23, 4.95);
    backLock(10, .79, .119, 60, 393, -.32, 4.25);
    backLock(7, -.81, .078, 65, 354, -.043, 2.73);
    backLock(4, .98, .091, 60, 364, -.029, 2.84);
    // Narrow flyaways break off the two largest sweeps at the waist.
    backLock(6, -.45, .037, 139, 413, .068, 7.7);
    backLock(11, .33, .023, 87, 387, -.102, 6.8);
    // The two loose sections separate at different heights and cross
    // back over the longer locks. Avoid mirror symmetry at the shoulder.
    lock(5,
         {{47., 138., -28., .015},
          {51., 169., -40., 2.73},
          {57., 212., -54., 4.8},
          {68., 252., -64., 6.7},
          {80., 292., -68., 5.41},
          {81.6, 323., -64., 4.32},
          {75., 346., -56., 2.85},
          {57., 367., -49., 1.27},
          {48., 382., -47., .031}},
         1.16, 1, .36, -.81);
    lock(9,
         {{47., 151., -39., .02},
          {53., 191., -58., 2.87},
          {63.4, 226., -66., 4.72},
          {74., 273., -66., 6.59},
          {80., 310., -64., 4.13},
          {77., 342., -62., 2.81},
          {62., 372., -56., 1.72},
          {29., 393., -52., .016}},
         1.05, -1, .46, -.78);
    lock(11,
         {{49., 154., -38., .018},
          {61., 211., -58., .43},
          {80., 254., -63., .84},
          {89., 284., -59., 1.26},
          {89.7, 312., -53., .87},
          {80., 331., -51., .45},
          {56., 351., -54., .014}},
         1.34, 1, .39, -.62);
    lock(1,
         {{48., 143., -28., .031},
          {51., 184., -47., .64},
          {69., 249., -68., 1.17},
          {83., 304., -75., .93},
          {86., 339., -71., .79},
          {83., 361., -67., .49},
          {67., 380., -64., .013}},
         1.17, -1, .53, -.82);
    for (int s : {-1, 1}) {
        lock(8,
             {{48, 89, -17, .04},
              {56.8, 124, -24, .37},
              {57.1, 169, -28, .34},
              {62., 210, -39, .42},
              {69., 254, -46, .41},
              {68., 286, -54, .02}},
             1.08, s, .35);
    }
}
// Layered sections tangent to the helix. Across the ear the hair runs
// backwards almost horizontally. Keep the width in the side view here,
// so a lock does not flip when its guide bends from vertical to horizontal.
void earSweep(int s, int tile, const vector<Fibre> &path) {
    grid(
        locks, 9, 36,
        [&](double u, double v) {
            Fibre f = spline(path, v);
            V d = spline(path, v + .0001).p - spline(path, v - .0001).p;
            V w = unit({0., d.z, -d.y});
            double r = max(.017, f.r);
            V p = f.p + w * (r * (2. * u - 1.));
            p.x += .16 * r * sin(pi * u) - .006 * (sq(p.z + 3.) - sq(f.p.z + 3.));
            p.x *= s;
            return Pt(p, white, hairU(tile, u), hairV(p.y - .9 + 1.6 * u));
        },
        s);
}
// The broad temple locks leave the parting, turn above the lobe and
// continue down the back. No cap edge or blunt ends sit on the ear.
void temples() {
    part("06 / Hair frame");
    for (int s : {-1, 1}) {
        lock(5,
             {{.5, 10.06, -5.1, .2},
              {12, 10.98, -3.3, 5},
              {27, 17.36, -1, 9},
              {43, 30.36, -2.3, 12},
              {55.2, 49.71, -8, 13},
              {59.2, 74, -19, 12.1},
              {58.4, 96, -29.5, 9.6},
              {56.3, 124, -33.5, 9.1},
              {52.6, 165, -37.8, 6.3},
              {50.6, 211, -41, .02}},
             1, s, .25);
        lock(10,
             {{.45, 10.32, 1.1, .1},
              {10.4, 11.24, 8., 5},
              {29, 18.76, 11.6, 9.32},
              {46, 32, 10, 13},
              {55.56, 55., 4.8, 13.1},
              {58.5, 73., -4.7, 13.6},
              {58.3, 92.8, -17.4, 12.3},
              {57.2, 117.1, -24.7, 9.2},
              {54.7, 146.5, -28.5, 6.3},
              {51.2, 184, -34., 3.81},
              {48.6, 218, -42, .02}},
             1.034, s, .25);
        lock(13,
             {{.24, 11.07, 7.23, .14},
              {13, 13.98, 18.2, 6.52},
              {28.8, 21.92, 24.95, 10.26},
              {44.8, 36., 25.6, 12.6},
              {53.4, 55.7, 20.2, 13.3},
              {55.34, 73.1, 11.4, 12.3},
              {55.28, 86.3, -2.5, 11.91},
              {54.89, 98.1, -16.9, 9.6},
              {54.2, 116., -22.5, 6.7},
              {51.4, 145.4, -23.4, 4.5},
              {48.2, 186., -31.5, .03}},
             1., s, .27);
        lock(3,
             {{.2, 12.61, 15, .2},
              {13.4, 15.6, 25.3, 5.56},
              {29, 24.53, 34.7, 9.26},
              {42.9, 41.06, 37.86, 11.66},
              {49.91, 61.1, 33.5, 12.7},
              {52.11, 77.8, 24.1, 11.21},
              {52.7, 89., 11.6, 10.4},
              {52.15, 95.2, .71, 8.4},
              {51.47, 98.1, -12.2, 5.74},
              {51.1, 106., -23.71, 3.28},
              {50.9, 127., -27.1, .02}},
             .966, s, .32);
        earSweep(s, 2,
                 {{47., 56.3, 34., .07},
                  {51.5, 71.7, 28., 7.63},
                  {54.5, 84.6, 16.2, 10.85},
                  {55.5, 91.38, 4., 10.8},
                  {56.11, 93.6, -9.4, 9.82},
                  {56.74, 100.24, -21.43, 7.85},
                  {56.91, 115.3, -26.21, 5.43},
                  {54.2, 141., -31.84, 2.8},
                  {51.8, 169.3, -33.8, .04}});
        earSweep(s, 10,
                 {{42., 60., 36., .02},
                  {47., 77.2, 29., 6.97},
                  {50.4, 92., 19.17, 9.15},
                  {52.5, 99.15, 9.4, 8.16},
                  {54.62, 100.2, -.8, 6.16},
                  {55., 98.3, -10.2, 5.54},
                  {55.57, 102., -18., 3.48},
                  {55.81, 113.67, -26., .03}});
        earSweep(s, 4,
                 {{45., 70., 29., .03},
                  {48.62, 88.5, 24., 5.41},
                  {49.7, 101., 16., 6.86},
                  {50.2, 105.85, 8.28, 5.37},
                  {51.54, 105.98, .1, 2.37},
                  {52.9, 103.91, -4.7, .91},
                  {53.6, 103.1, -8.5, .016}});
        // A few fine hairs emerge from the tuck and follow the long locks.
        lock(6,
             {{45.71, 63.4, 35.24, .031},
              {48.27, 82.2, 25.7, 2.3},
              {48.1, 101., 21.4, 2.87},
              {47.21, 117., 20.9, 1.22},
              {44., 130.42, 22.9, .41},
              {39.86, 139.91, 27.3, .014}},
             .91, s, .27);
        lock(10,
             {{44., 78.52, 32., .04},
              {48.9, 93., 21.83, 1.37},
              {50.3, 105.7, 15.61, .81},
              {49.6, 113., 13.9, .34},
              {47.4, 120.6, 16.91, .014}},
             1.13, s, .22);
        // Faint wisps above the helix blend the dark roots into the skin.
        earSweep(s, 3,
                 {{48., 92., 21., .02},
                  {49.4, 101., 18., 2.63},
                  {49.2, 109.17, 12.9, 3.12},
                  {49.17, 110., 7.6, 1.52},
                  {49.91, 109.1, 3.71, .83},
                  {50.28, 107.7, .56, .01}});
        earSweep(s, 9,
                 {{47.5, 95., 20., .01},
                  {48., 106., 16.7, .64},
                  {48.11, 111.7, 12., .88},
                  {48.56, 112.4, 8.72, .42},
                  {48.96, 111.6, 5.24, .04}});
        // A thin pair rising away from the crown, then disappearing into
        // the longer hair. Kept close to the head in three-quarter views.
        lock(5,
             {{9., 13., 17., .019},
              {23., 12.64, 17., .21},
              {41., 25., 18., .29},
              {52., 40., 16., .32},
              {60.9, 61., 8., .24},
              {63., 91., -11., .21},
              {59., 120., -25., .014}},
             1.15, s, .47);
        lock(4,
             {{7., 15., 22., .02},
              {24., 17., 31., .14},
              {42., 31., 38., .25},
              {52., 56., 36., .29},
              {52.5, 84., 23., .19},
              {48.2, 114., 15., .017}},
             1.35, s, .33);
    }
}
V grooming(V p) {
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
    // Crown shaping matches the original root height. Apply the same
    // continuous bend to the outer lock, its inner surface and the ink.
    double t = bell(y, 33., 23.6), forward = smooth(-46, 47, p.z);
    p.x *= 1. - .076 * t - .023 * bell(y, 67., 32.) - .021 * smooth(36., 60., abs(p.x)) * bell(y, 95., 78.);
    p.x -= mix(-.52, 2.84, forward) * t + .32 * forward * bell(y, 89, 37);
    p.z -= (5.12 * bell(y, 22, 18.44) + 1.77 * bell(y, 40.9, 13.7)) * smooth(-9, 27, p.z);
    p.z += 1.73 * bell(abs(p.x), 38., 10.) * bell(y, 71., 21.) * smooth(22., 43., p.z);
    if (y > 146.) {
        double front = -9.7 - 28 * smooth(146, 190, y) - 9.41 * smooth(190, 218, y) +
                       5.8 * smooth(291, 352, y) - 8.9 * smooth(363, 407, y);
        double gap = p.z - front;
        p.z -= smooth(146., 198., y) * .5 * (gap + sqrt(gap * gap + 31.4));
    }
    p.y += 1.18 * bell(p.x + .34, 0, 3.82) * bell(y, 10, 5.28);
    return p;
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
    int sheer = highlights();
    lining();
    lengths();
    temples();
    longLocks();
    partedFringe(sheer);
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
        brush.strokeOn({{4., 10.9, 8.},
                        {12., 12.6, 9.5},
                        {22., 16.1, 10.4},
                        {33., 23.6, 11.9},
                        {44., 32.8, 11.7},
                        {51., 44.6, 9.4}},
                       s, .132, 0x756275);
        brush.strokeOn({{3., 12.1, -17.},
                        {9., 13.2, -21.},
                        {18., 17.7, -26.},
                        {27., 26., -34.9},
                        {34., 35.4, -41.3},
                        {36., 48.8, -46.3}},
                       s, .148, 0x5f5062);
        brush.strokeOn({{2, 11, -3}, {9, 11.7, 1}, {21, 14., -2.3}, {32., 18., -3.4}, {47., 34., -6.2}}, s,
                       .167, 0x544e6e);
        brush.strokeOn({{.2, 17.2, 29}, {7, 17.6, 36}, {15, 21, 43}, {26, 29.1, 46}}, s, .147, 0x120f16);
    }
    for (auto &part : parts) {
        int id = stoi(part.name);
        if (id < 4 || id > 7)
            continue;
        for (auto &[mat, mesh] : part.primitives) {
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
                    // The inverted shells produce a hairline at the silhouette.
                    // Keep the interior seams dark, even above the temples.
                    double edge = .72 * smooth(49., 61., abs(v.p.x)) + .56 * smooth(42., 14., v.p.y);
                    double outside = edge * smooth(222., 95., v.p.y);
                    v.c = mix(rgb(0x16141e), rgb(0xe9bba0), sat(outside) * .91);
                }
                auto shape = grooming;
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
                }
                if (mat == hair || mat == ends) {
                    // Match the untextured inner shells and fine strokes
                    // to the deep blue of the outer, textured surfaces.
                    v.c = mul(v.c, V{.79, .82, .95});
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
