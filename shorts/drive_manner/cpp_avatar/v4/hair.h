#pragma once
#include "../v3/hair.h"

namespace atelier::v4 {
// Each lock's original UV bends around the scalp. Interrupt the highlight
// with tapered gaps in brush space rather than painting a stripe in world Y.
void highlights() {
    Bitmap atlas(variants * 128, 1024);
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
            V c = rgb(0x332f36) + V{1, 1, 1} * (grain + shine + 3.07 * ridge - 5.23 * sq(1 - ridge));
            c = mix(c, rgb(0x15121d), .95 * bell(e, 0, .028 + .061 * smooth(37, 7, y)));
            c += V{6, 4, 7} * bell(u, .128, .041) * bell(y, 74, 61);
            // A broad satin reflection, then a broken band and a few sharp
            // slivers through it. The dark stroke underneath splits broad tips.
            double t = .88 * u + 1.37 * k;
            double z = zig(t * 2.62 + .13) + .51 * zig(t * 5.6) + .24 * zig(t * 13.71);
            double center = 48.82 + 1.39 * sin(t * 3.71) + 1.18 * z;
            double w = 3.52 + 2.57 * zig(t * 2.04) + 1.71 * zig(t * 4.03) + 1.48 * zig(t * 8.2) +
                       .71 * zig(16.54 * t);
            double band = smooth(w + .27, w - .24, abs(y - center)) * smooth(.021, .34, ridge);
            double sheen = bell(y, center, 8.9) * (.63 + .33 * zig(t * 3.65));
            double glint = bell(y, center - 1.34, 5.79) * pow(sat(.52 * zig(t * 11.2) + .51), 4.);
            double power = (.72 + .19 * cos(3.37 * k) + .16 * zig(t * 6.46)) * smooth(.0, .11, e);
            c += V{48, 46, 54} * ((.75 * band + .39 * sheen + .62 * glint) * power);
            c += V{13, 11, 17} * bell(y, 344 + 13 * zig(t * 1.64), 44) * bell(strand, .62, .138);
            c *= 1. - .27 * bell(strand, .72 - .13 * sin(k * 1.99), .009) * bell(y, 312, 105);
            c *= 1. - .19 * bell(strand, .24 + .089 * cos(k * 2.34), .011) * bell(y, 84, 62);
            c *= 1. - .39 * smooth(281 + 31 * sin(3 * t), 401, y) * sq(1 - ridge);
            c *= 1. + .094 * cos(3.51 * k) * smooth(239., 354., y);
            atlas.set(i, j, c);
        }
    locks = paint("Minase | raven satin", atlas);
}
// Keep the original parting and soften the silhouette around the temple.
void stray() {
    for (int s : {1, -1}) {
        lock(s == 1 ? 6 : 11,
             {{43, 39, 32, .025},
              {56.8, 59, 12, .97},
              {64.1, 81, -11, .83},
              {68.9, 104.7, -30, .91},
              {69.4, 126.8, -36, .81},
              {65.7, 141.6, -40, .62},
              {58.85, 151.69, -41, .042}},
             1.12, s, .61, -.22);
        lock(5,
             {{18.2, 25, 43, .12},
              {30.5, 43, 50.6, 5.46},
              {33.47, 65, 48.7, 5.89},
              {35.48, 82.5, 43.14, 4.1},
              {36.07, 96.02, 36.62, 1.7},
              {37.21, 105.74, 31.57, .03}},
             .84, s, .39);
        lock(s == 1 ? 10 : 13,
             {{47.9, 70, 37, .04},
              {45.76, 92.43, 32, .85},
              {43.21, 112.7, 28.21, 1.27},
              {40.73, 124.48, 28.29, .91},
              {34.8, 132.53, 32.7, .038}},
             .989, s, .68, -.22);
    }
}
// Two offset, fine ends per side in the skinned lengths (part 05).
// The tips remain outside the underlayer when the head turns.
void tips() {
    for (int s : {-1, 1}) {
        lock(s == 1 ? 9 : 13,
             {{17.2, 256, -85, .03},
              {16.4, 307, -91.3, 1.16},
              {16.2, 347, -95.14, 2.05},
              {14.9, 375, -92.8, 2.33},
              {12.1, 394, -87, 1.61},
              {5.9, 407. + 1.81 * s, -75.5, .07}},
             1.25, s, .45, 1.57);
        lock(s == 1 ? 7 : 10,
             {{48.9, 268, -57.8, .05},
              {48.3, 315, -67.1, 1.27},
              {46.4, 352, -73, 2.31},
              {43.1, 376, -71.5, 2.22},
              {35.2, 393, -63.5, 1.31},
              {26.8, 402.1 - 2.1 * s, -58, .024}},
             1.17, s, .43, 1.97);
    }
}
V grooming(V p) {
    double a = abs(p.x), t = smooth(32., 54., p.z);
    // Clear a little space for the brow arches at the ends of the fringe.
    p.y -= 1.86 * t * bell(p.y, 98, 16.) * smooth(10., 21., a);
    p.x += sgn(p.x) * 1.48 * t * bell(a, 23., 8.) * bell(p.y, 93., 16.);
    // Fan the last few centimetres apart without changing the parting.
    double end = smooth(306., 405., p.y);
    p.x += end * (1.64 * sin(.172 * p.x + .045 * p.z) + .43 * sin(.217 * p.z));
    p.z += end * 1.6 * sin(.257 * p.x + .1 * p.z);
    return coiffure(p);
}
void hairAndInk() {
    highlights();
    backHair();
    tips();
    fringe();
    stray();
    applyInk(locks);
    for (auto& part : parts) {
        int id = stoi(part.name);
        if (id < 4 || id > 7)
            continue;
        for (auto& [mat, mesh] : part.primitives)
            for (auto& v : mesh.pts) {
                V a = unit(cross(v.n, abs(v.n.z) > .72 ? Y : Z)), b = cross(v.n, a);
                // Reserve the widest strokes for the outside silhouette. Do not
                // put an equally heavy outline on every lock above the eyes.
                if (mat == ink) {
                    double outer = smooth(39., 58., abs(v.p.x));
                    outer = max(outer, smooth(32, 12, v.p.y));
                    outer = max(outer, smooth(-34, -67, v.p.z));
                    double width = mix(.46, .93, outer) * (1. - .19 * smooth(335, 408, v.p.y));
                    v.p = v.bind - v.n * width;
                    v.c = rgb(0x16131c);
                }
                V p = grooming(v.p);
                v.n = unit(cross(grooming(v.p + a * .001) - p, grooming(v.p + b * .001) - p));
                v.p = p;
                v.bind = grooming(v.bind);
            }
    }
}
} // namespace atelier::v4
