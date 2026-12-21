#pragma once
#include "common.h"
#include "../../kanamori/src/hands.h"
namespace atelier::kirara {
struct Sleeves {
    // Build in bind pose. Lean the creases into the elbow and gather the
    // excess cloth just above the narrower rib, as in the elevation.
    Curve widths{{102, 31}, {134, 58}, {179, 61}, {254, 60}, {324, 65}, {382, 62}, {417, 70},
                 {443, 68}, {471, 60}, {501, 75}, {524, 84}, {547, 74}, {562, 55}, {569, 36}};
    double fold(double a, double x) const {
        double b = sin(a), z = cos(a);
        return -9.4 * bell(x, 390 - 37 * b, 12) * smooth(.35, .91, z) +
               7.3 * bell(x, 428 + 31 * b, 27) * smooth(-.4, .6, z) -
               13.2 * bell(x, 457 + 30. * b, 13.) * smooth(-.2, .91, z) -
               11.4 * bell(x, 493 - 36. * b, 11.) * smooth(.13, .87, z) -
               11. * bell(x, 535 + 12. * cos(3 * a), 10.) * smooth(-.12, .91, z) +
               5.7 * sin(3 * a + x * .028) * smooth(261, 448, x) +
               2.9 * cos(5 * a + x * .047) * smooth(445, 527, x);
    }
    V at(int s, double a, double x, bool cuff) const {
        double width = cuff ? 38 + 1.3 * cos((x - 565) * .139) : widths(x) + fold(a, x);
        double ample = cuff ? 0 : bell(x, 474, 87);
        double sag = cuff ? 0 : 8 * bell(x, 405, 164);
        return {s * x, armY - sin(a) * width + sag, armZ + cos(a) * width * (1.04 + .071 * ample) - 4 * ample};
    }
    int color() {
        Bitmap f(1024, 1024);
        for (int j = 0; j < 1024; j++)
            for (int i = 0; i < 1024; i++) {
                double x = 102 + 467 * (j + .5) / 1024., a = tau * (i + .5) / 1024.;
                double b = sin(a), z = cos(a);
                V c = mix(rose, rgb(0xe897b5), .65 * smooth(.21, -.91, b));
                c += V{4, 11, 8} * bell(b, .24, .51);
                auto shade = [&](double d, double w, double f) {
                    c = mix(c, petal, smooth(.84, -.63, abs(d) - max(-2., w)) * f);
                };
                if (z > 0) {
                    shade(x - 377 + 54 * b + 45 * b * b, 16 * (1 - sq((b - .424) / .51)), .95);
                    shade(x - 444 - 28 * b + 31 * b * b, 16 * (1 - sq((b + .27) / .68)), .98);
                    shade(x - 502 + 23 * b - 21 * sq(b), 11 * (1 - sq((b - .24) / .58)), .94);
                    shade(x - 540 - 12 * cos(3 * a), 11 * (1 - sq((b + .07) / .77)), .91);
                    shade(x - 301 + 194 * b, 42 * (1 - sq((b + .46) / .14)), .57);
                } else {
                    shade(x - 396 - 53 * b - 21 * sq(b), 12 * (1 - sq((b - .19) / .72)), .85);
                    shade(x - 475 + 37 * b + 21 * sq(b), 17 * (1 - sq((b + .15) / .71)), .98);
                    shade(x - 519 - 31 * b + 16 * sq(b), 9 * (1 - sq((b - .23) / .57)), .94);
                }
                f.set(i, j, c);
            }
        return paint("Balloon sleeves | folds", f);
    }
    void make() {
        part("11 / Balloon sleeves");
        int mat = color();
        for (int s : {-1, 1}) {
            grid(
                mat, 40, 53,
                [&](double u, double v) {
                    double x = 102 + 467 * v;
                    return Pt(at(s, u * tau, x, false), white, u, v);
                },
                s, outline, true);
            wire(
                [&](double u) {
                    double a = tau * u;
                    return at(s, a, 221 - 22 * sin(a), false) + V{0, -sin(a), cos(a)} * .37;
                },
                rgb(0xb36682), .88, 52, 0, X);
            grid(
                ends, 108, 8,
                [&](double u, double v) {
                    double x = 563 + 44 * v;
                    V c = mix(milk, rgb(0xc4b3c6), .71 * pow(.5 + .5 * cos(36 * tau * u), 7));
                    return Pt(at(s, u * tau, x, true), c * (.933 + .054 * sin(tau * u)));
                },
                s, outline, true);
            grid(
                ends, 32, 3,
                [&](double u, double v) {
                    return Pt(mix(at(s, u * tau, 607, true), V{s * 601., armY, armZ}, .999 * v), rgb(0xc1afbc));
                },
                s, {}, true);
            wire([&](double u) { return at(s, u * tau, 607, true); }, liner, 1.22, 42, 0, X);
        }
    }
};
void nails(int s) {
    for (int d = 0; d < 5; d++) {
        activeDigit = d;
        V fingertip = handPoint(reflectX(digitPoint(d, 3), s));
        V along = unit(fingertip - handPoint(reflectX(digitPoint(d, 2), s)));
        V axis = d == 4 ? unit(V{0, -.28, .96}) : -Y;
        V side = unit(cross(axis, along)), top = cross(along, side);
        auto point = [&](double u, double v) {
            double r = (u * 2 - 1), h = d == 4 ? 7.6 : d == 3 ? 4.81 : 5.79;
            double width = h * pow(.01 + sin(pi * pow(v, .734)), .6);
            return fingertip + along * (-14. + (d == 3 ? 27. : 32.) * v) + side * (r * width) +
                   top * (h * (1.15 - .24 * v - .22 * sq(r)) - .86 * sq(2 * v - 1));
        };
        grid(ends, 9, 16,
             [&](double u, double v) {
                 V p = point(u, v);
                 double h = u + .32 * v;
                 V c = mix(rgb(0x940346), rgb(0xfa006d), smooth(.09, .66, h));
                 c = mix(c, rgb(0xff73b4), smooth(.69, .71, h) * smooth(.97, .87, h));
                 c = mix(c, white, smooth(1.52, .73, oval(h, v, .72, .61, .069, .22)));
                 return Pt(p, c);
             },
             -1, {.46, 0x590c32});
        for (double u : {.06, .94})
            wire([&](double t) { return point(u, t); }, rgb(0x740732), .42, 12, .76, Z);
        if (d == 1 || d == 3 || d == 4) {
            for (int i : {-1, 0, 1}) {
                double r = i ? 1.21 : 1.92;
                V p = point(.5 + .198 * i, .24 + abs(i) * .094) + top * .53;
                ell(metal, p, {r, r, r}, i ? rgb(0xffeb9b) : rgb(0xffe6f8), 7, 5, {.22, 0x9c4877});
                ell(metal, p + top * (r * .87), {.56, .56, .56}, white, 6, 4);
            }
        }
        activeDigit = -1;
    }
}
void hands() {
    part("12 / Hands with jeweled nails");
    for (int s : {-1, 1})
        palm(s);
    for (auto &[mat, m] : parts.back().primitives)
        for (auto &v : m.pts) {
            v.p = handPoint(v.p);
            v.bind = handPoint(v.bind);
            if (mat == skin)
                v.c = mix(tanSkin, rgb(0xd97d56), .71 * smooth(218, 123, v.c.y));
            if (mat == ends)
                v.c = rgb(0xc6195b);
        }
    for (int s : {-1, 1})
        nails(s);
}
} // namespace atelier::kirara
