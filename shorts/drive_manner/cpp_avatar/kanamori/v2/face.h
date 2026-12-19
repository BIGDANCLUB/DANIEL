#pragma once
#include "../src/face.h"

namespace atelier::v2 {
// Keep the square jaw and hairline. A common surface under the moving
// drawings prevents the irises cutting through the lids in three-quarter view.
V surface(double x, double y) {
    V p = facePoint(x, y);
    double a = abs(x);
    double orbit = smooth(101, 111, y) * smooth(142, 133, y) * smooth(4, 10, a) * smooth(46, 37, a);
    // Nearly affine across the full pupil travel: gaze and surprise add.
    double z = 62.1 - .526 * (a - 22) + .044 * (y - 120) - .0014 * sq(y - 120) - 5.8 * smooth(33.5, 42., a);
    p.z = mix(p.z, z, orbit);
    // The brow crosses the orbital rim between sad and surprised. Make
    // depth change linearly over its travel at each x, so the interpolated
    // stroke stays outside the forehead at half weight as well.
    static const Curve upper{{0, 73.9},  {10, 72.6}, {18, 70.5}, {26, 66.6},
                             {35, 60.1}, {41, 53.9}, {45, 48.7}};
    static const Curve lower{{0, 77.9},  {4, 76.4},  {7, 72.1},  {10, 67.9}, {22, 61.59},
                             {33, 55.8}, {38, 50.2}, {41, 48.8}, {45, 46.5}};
    double plane = mix(upper(a), lower(a), (y - 89) / 22.);
    double amount = smooth(81, 88, y) * smooth(115, 111, y) * smooth(45, 40, a);
    p.z = mix(p.z, plane, amount);
    p.z -= 2.84 * bell(y, 138, 6.7) * bell(a, 0, 6.2);
    // Reduce the double bump of the lips in profile while leaving room
    // for real teeth and a recessed tongue. Both meet the v1 head at y=184.
    double f = smooth(146, 154, y) * smooth(185, 176, y) * smooth(35, 18, a);
    p.z = mix(p.z, 86.6 - .022 * sq(x) - .087 * (y - 161), .77 * f);
    return p;
}
V pigment(double x, double y) {
    double a = abs(x), edge = a / max(1., head.w(y));
    V c = mix(rgb(0xf9c9ac), rgb(0xfcd0b4), bell(y, 131, 54));
    c = mix(c, rgb(0xe5997e), .56 * smooth(.86, .995, edge));
    c = mix(c, rgb(0xe2896b), .31 * bell(a, 31.8, 11.3) * bell(y, 139, 6.3));
    c = mix(c, rgb(0xd28269), .32 * bell(a, 22, 14.8) * bell(y, 114.8, 6.3));
    c = mix(c, rgb(0xc16851), .21 * bell(a, 7.9, 4.4) * bell(y, 114, 9.4));
    c = mix(c, rgb(0xac5a45), .17 * bell(a, 17, 12) * bell(y, 130 + .078 * a, 1.5));
    c = mix(c, rgb(0xffe6cc), .76 * bell(a, 32, 2.35) * bell(y, 138.5, .49));
    // A small cast shadow follows the original widow's peak.
    double hairline = 83.1 + 3.3 * bell(x, 1, 6.7) + 11 * smooth(27., 48., a);
    c = mix(c, rgb(0xcd7960), .50 * smooth(hairline + 2.2, hairline - 2.4, y));
    double shine = sq((x + 2.35 - .19 * (137.3 - y)) / 1.29) + sq((y - 137.3) / 2.51);
    c = mix(c, rgb(0xffefda), .8 * smooth(1.38, .07, shine));
    c = mix(c, rgb(0xffe4c6), .77 * bell(x, .26, .59) * bell(y, 138.5, .52));
    c = mix(c, rgb(0xda8065), .36 * bell(x, .31, 7.3) * bell(y, 144.6, 2.53));
    c = mix(c, rgb(0xc16b56), .49 * smooth(1.15, .71, sq(x / 4.73) + sq((y - 145.48 + .075 * a) / 1.21)));
    // The lower lip sheet and chin share these UVs. Its small shadow
    // and tapering hairs compress with speech without a seam at y=184.
    double strand = x + sgn(x) * (.09 * (y - 196) + .008 * sq(y - 196));
    double fibre = noise(1.31 * strand) + .44 * noise(2.36 * strand);
    double root = 192.7 + 3.2 * smooth(10, 22, a) - 6.3 * bell(x, 1, 3.33) + 5.2 * (fibre - .71);
    double chin = smooth(root - .45, root + .64, y) * smooth(25, 15.8, a);
    double tuft = bell(strand, 1.11, 1.46 + .71 * fibre) * smooth(175.82 + 1.37 * fibre, 179.18, y);
    double shadow = bell(x, 1.53, 6.12) * bell(y, 175.53 - .042 * x, .94);
    c = mix(c, rgb(0x834239), .87 * shadow);
    c = mix(c, rgb(0xffe5d4), .78 * bell(x, -2.33, 3.65) * bell(y, 170.15 - .19 * x, .527));
    V beard = mix(rgb(0x382628), rgb(0x21181d), smooth(191, 207, y));
    beard += V{18, 17, 16} * (fibre - .37 + .18 * sin(8.1 * strand));
    c = mix(c, beard, max(chin, tuft * (.53 + .43 * noise(4 * x + .065 * y))));
    return c;
}
int jawGuide;
void face() {
    part("01 / Face and jaw");
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++)
            map.set(i, j, pigment((i + .5) * 120 / map.w - 60, 41 + (j + .5) * 172 / map.h));
    complexion = paint("Kanamori | skin and goatee", map);
    // The 64 x 24 opening is filled by the two lip and two corner sheets.
    auto level = [](double v) {
        static Curve ys{{0, 46},   {12, 92},  {22, 110}, {41, 135},
                        {52, 148}, {76, 184}, {86, 197}, {96, 207.3}};
        double k = v * 96;
        return k >= 52 && k <= 76 ? 148 + 1.5 * (k - 52) : ys(k);
    };
    Line pen(.666, 0x5e322e);
    grid(
        complexion, 96, 96,
        [&](double u, double v) {
            double y = level(v), w = head.w(y), b = min(w * .831, 34.), t = 2 * u - 1;
            double q = abs(t) * 48;
            double x = q <= 32 ? b * q / 32 : mix(b, w, sin((q - 32) * pi / 32));
            return faceUV(surface(sgn(t) * x, y));
        },
        1, pen);
    for (auto& [mat, m] : parts.back().primitives) {
        size_t n = 0;
        for (int j = 0; j < 96; j++)
            for (int i = 0; i < 96; i++) {
                if (j >= 52 && j < 76 && i >= 16 && i < 80)
                    continue;
                for (int k = 0; k < 6; k++)
                    m.idx[n++] = m.idx[6 * (96 * j + i) + k];
            }
        m.idx.resize(n);
    }
    grid(
        skin, 20, 96,
        [&](double u, double v) {
            double a = (.5 + u) * pi, y = level(v), cz = skullCenter(y);
            V p{head.w(y) * sin(a), y, cz + (cz - head.b(y)) * cos(a)};
            V c = mix(rgb(0xecaf8c), rgb(0xca856d), smooth(0, -.63, cos(a)));
            c = mix(c, rgb(0x342328), smooth(186, 202, y + cos(a) * 7) * smooth(31, 17, abs(p.x)));
            return Pt(p, c);
        },
        1, pen);
    for (auto& v : parts.back().primitives.at(ink).pts) {
        double fade = bell(v.bind.x, 0, 10.2) * bell(v.bind.y, 136, 9.1);
        v.p = mix(v.p, v.bind, .64 * fade);
        v.c = mix(v.c, rgb(0xb6664a), .76 * fade);
    }
    // Restrict the screen-width pass to an inset guide under the jaw.
    jawGuide = paint("Kanamori | jaw outline");
    grid(jawGuide, 46, 18, [](double u, double v) {
        double a = pi * (u - .5), y = 207.3 - 56 * sq(1 - v);
        auto p = surface(sin(a) * head.w(y), y);
        p.z -= pow(cos(a), 1.5) * (.43 + 11 * smooth(193, 178, y));
        return Pt(p, rgb(0x653531));
    });
    for (auto& v : parts.back().primitives.at(jawGuide).pts)
        v.p -= v.n * .36;
    part("02 / Nose and cheek creases");
    for (int s : {-1, 1}) {
        auto line = [&](vector<V> pts, unsigned color, double w) {
            wire(
                [&](double u) {
                    V p = spline(pts, u);
                    return surface(s * p.x, p.y) + Z * .29;
                },
                rgb(color), w, 20, .998);
        };
        line({{2.88, 144.49}, {4.9, 143.52}, {6.67, 143.41}, {8.52, 144.01}}, 0x63342b, .61);
        line({{9.59, 138.65}, {11.51, 140.52}, {11.94, 142.44}, {11.14, 143.74}}, 0x925039, .36);
        line({{3.02, 131.74}, {3.34, 133.6}, {3.46, 135.31}}, 0xa05942, .28);
    }
}
// Transfer normals only after the geometric hull is built. MToon does not
// read COLOR_0. Raw GLTFLoader uses it for the fixed daylight cel shadow.
V transferred(V p) {
    double q = clamp(p.x / 54., -.999, .999), v = clamp((p.y - 116.) / 92., -.999, .999);
    return unit({.75 * q, .33 * v, sqrt(max(.065, 1. - q * q - v * v)) + .41});
}
void transferNormals() {
    const V day = unit({.71, -1.107, -.71});
    for (auto& part : parts) {
        auto it = part.primitives.find(complexion);
        if (it == part.primitives.end())
            continue;
        for (auto& pt : it->second.pts) {
            pt.n = transferred(pt.p);
            double shadow = smooth(-.711, -.742, dot(pt.n, day));
            pt.c = mix(white, rgb(0xeedfde), shadow * smooth(121, 143, pt.p.y));
        }
    }
}
} // namespace atelier::v2
