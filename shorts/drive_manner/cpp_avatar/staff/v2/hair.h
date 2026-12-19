#pragma once
#include "../src/hair.h"

namespace atelier::v2 {
// The v1 strand UV already bends around the temples. Keep the highlight
// on that arc, with the three widths of reflection used on Minase v4.
void highlights() {
    Bitmap atlas(variants * 128, 1024);
    for (int j = 0; j < atlas.h; j++)
        for (int i = 0; i < atlas.w; i++) {
            double y = (j + .5) * 192. / atlas.h;
            int k = i / 128;
            double u = sat(((i % 128 + .5) / 128. - .013) / .974);
            double ridge = sin(pi * u), e = min(u, 1 - u);
            double strand = u + ridge * (.032 * sin(.036 * y + 1.63 * k) + .012 * sin(.072 * y + k));
            double a = strand + 1.764 * k;
            double grain = .91 * sin(9.5 * a) + .75 * cos(31 * a) + .41 * sin(121 * a) + .61 * sin(88 * a);
            double sheen = 3.7 * bell(y, 48, 28) - 4.22 * smooth(105, 165, y);
            V c = rgb(0x343037) + V{1, 1, 1} * (grain + sheen + 2.75 * ridge - 5.23 * sq(1 - ridge));
            c = mix(c, rgb(0x15121d), .95 * bell(e, 0, .028 + .053 * smooth(41, 16, y)));
            c += V{8, 7, 9} * bell(u, .128, .041) * bell(y, 77, 62);
            double t = .88 * strand + 1.37 * k;
            double z = zig(t * 2.62 + .13) + .51 * zig(t * 5.6) + .24 * zig(t * 13.71);
            double center = 66.6 + 1.39 * sin(t * 3.71) + 1.42 * z;
            double w = 3.36 + 2.57 * zig(t * 2.04) + 1.71 * zig(t * 4.03) + 1.48 * zig(t * 8.2) +
                       .71 * zig(16.54 * t);
            double band = smooth(w + .27, w - .24, abs(y - center)) * smooth(.021, .34, ridge);
            double satin = bell(y, center, 9.2) * (.63 + .33 * zig(t * 3.65));
            double glint = bell(y, center - 1.34, 5.79) * pow(sat(.52 * zig(t * 11.2) + .51), 4.);
            double power = (.75 + .19 * cos(3.37 * k) + .16 * zig(t * 6.46)) * smooth(.0, .11, e);
            c += V{49, 47, 54} * ((.75 * band + .39 * satin + .62 * glint) * power);
            c += V{23, 21, 25} * bell(y, 37 + 3 * z, 4.2) * bell(strand, .66, .137);
            c *= 1. - .21 * bell(strand, .24 + .089 * cos(k * 2.34), .011) * bell(y, 84, 62);
            c *= 1. - .24 * bell(strand, .72 - .13 * sin(k * 1.99), .009) * bell(y, 121, 56);
            atlas.set(i, j, c);
        }
    locks = paint("Haakari | black satin", atlas);
}

V groom(V p) {
    // Lift just the points of the fringe. Leave the off-centre part,
    // cowlick, crown height and short nape where they were.
    double f = smooth(75, 119, p.y) * smooth(28, 52, p.z);
    double a = abs(p.x);
    p.x += sgn(p.x) * f * (1.57 * bell(a, 37, 7.) - 1.41 * bell(a, 13, 6.));
    p.y -= f * (1.94 + 2.76 * bell(a, 31, 8.));
    // Turn the tip at the part into a short descending hook.
    p.y += 4.16 * smooth(-55., -73., p.x) * bell(p.y, 59, 10.) * smooth(13, 25, p.z);
    return p;
}
void hairAndInk() {
    highlights();
    lining();
    rear();
    fringe();
    // The finest tips turn in towards the face next to the ears.
    for (int s : {-1, 1}) {
        double a = s;
        bundle({{48 * a, 78, 48},
                {49 * a, 98, 44},
                {45 * a, 119, 40},
                {39 * a, 132, 39},
                {33 * a, 138 + 1.9 * s, 40}},
               1.46, 1.13);
        bundle({{42 * a, 44, 47}, {55 * a, 56, 41}, {66 * a, 77, 30}, {69 * a, 93, 17}, {65 * a, 108, 8}},
               .94, .85);
        bundle({{39 * a, 116, -37},
                {44 * a, 130, -32},
                {41 * a, 143, -29},
                {36 * a, 153, -26},
                {32 * a, 163., -21}},
               2.69, 1.52);
        bundle({{40 * a, 123, -39},
                {43 * a, 138, -35},
                {39 * a, 148, -32},
                {32 * a, 158, -28},
                {30 * a, 164. + s, -26}},
               1.86, .98);
    }
    bundle({{-7, 54, 74}, {-14, 76, 79}, {-14, 96, 77}, {-10, 111, 74}, {-3, 124, 70}}, 1.64, 1.26);
    bundle({{-19, 63, 73}, {-20, 79, 77}, {-19, 97, 75}, {-16, 111, 72}, {-8, 125, 69}}, 1.65, 1.18);
    // Fine, offset points in front of the denser temple locks.
    for (int s : {-1, 1}) {
        double a = s;
        bundle({{43 * a, 68, 55},
                {47 * a, 88, 49},
                {45 * a, 111, 42},
                {41 * a, 125, 40},
                {35 * a, 136 + 1.8 * s, 38}},
               1.38, .94);
        bundle({{51 * a, 69, 45},
                {53 * a, 92, 41},
                {50 * a, 117, 37},
                {45 * a, 130, 31},
                {38 * a, 141 - 1.1 * s, 26}},
               2.38, 1.42);
        bundle({{49 * a, 89, 36},
                {50 * a, 103, 32},
                {48 * a, 119, 28},
                {44 * a, 132, 26},
                {40 * a, 139. + s, 24}},
               1.23, 1.09);
    }
    for (auto& part : parts) {
        int id = stoi(part.name);
        for (auto& [mat, mesh] : part.primitives)
            for (auto& pt : mesh.pts) {
                if (mat == ink) {
                    double outer =
                        max({smooth(42, 60, abs(pt.p.x)), smooth(42, 19, pt.p.y), smooth(-38, -67, pt.p.z)});
                    double w = mix(.425, .93, outer) * (id == 7 ? .66 : 1.);
                    pt.p = pt.bind - pt.n * w;
                    pt.c = rgb(0x16131c);
                }
                V a = unit(cross(pt.n, abs(pt.n.z) > .72 ? Y : Z)), b = cross(pt.n, a);
                V p = groom(pt.p);
                pt.n = unit(cross(groom(pt.p + a * .001) - p, groom(pt.p + b * .001) - p));
                pt.p = p;
                pt.bind = groom(pt.bind);
            }
    }
}
} // namespace atelier::v2
