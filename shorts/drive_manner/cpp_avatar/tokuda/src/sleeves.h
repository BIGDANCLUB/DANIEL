#pragma once
#include "common.h"
#include "../../kanamori/src/hands.h"
namespace atelier::tokuda {
struct Sleeves {
    // Build in bind pose. Lean the creases into the elbow and gather the
    // excess cloth just above the narrower rib, as in the elevation.
    Curve widths{{102, 26}, {138, 52}, {171, 62}, {221, 63}, {301, 60},
                 {403, 62}, {504, 66}, {573, 76}, {600, 64}, {606, 39}};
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
        double width = cuff ? 40 + 1.3 * cos((x - 605) * .139) : widths(x) + fold(a, x);
        double ample = cuff ? 0 : bell(x, 474, 87);
        double sag = cuff ? 0 : 8 * bell(x, 405, 164);
        return {s * x, armY - sin(a) * width + sag,
                armZ + cos(a) * width * (1.04 + .071 * ample) - 4 * ample};
    }
    int color() {
        Bitmap f(1024, 1024);
        for (int j = 0; j < 1024; j++)
            for (int i = 0; i < 1024; i++) {
                double x = 102 + 504 * (j + .5) / 1024., a = tau * (i + .5) / 1024.;
                double b = sin(a), z = cos(a);
                V c = mix(sage, rgb(0x83825a), .65 * smooth(.21, -.91, b));
                c += V{3, 3, 2} * bell(b, .24, .51);
                auto shade = [&](double d, double w, double f) {
                    c = mix(c, moss, smooth(.84, -.63, abs(d) - max(-2., w)) * f);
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
        return paint("Gathered sleeves | folds", f);
    }
    void make() {
        part("11 / Gathered sleeves");
        int mat = color();
        for (int s : {-1, 1}) {
            grid(
                mat, 40, 53,
                [&](double u, double v) {
                    double x = 102 + 504 * v;
                    return Pt(at(s, u * tau, x, false), white, u, v);
                },
                s, outline, true);
            wire(
                [&](double u) {
                    double a = tau * u;
                    return at(s, a, 221 - 22 * sin(a), false) + V{0, -sin(a), cos(a)} * .37;
                },
                rgb(0x504e34), .88, 52, 0, X);
            grid(
                ends, 108, 8,
                [&](double u, double v) {
                    double x = 602 + 45 * v;
                    V c = mix(sage, moss, smooth(.07, -.17, sin(tau * u)));
                    return Pt(at(s, u * tau, x, true), c * (.933 + .054 * sin(tau * u)));
                },
                s, outline, true);
            grid(
                ends, 32, 3,
                [&](double u, double v) {
                    return Pt(mix(at(s, u * tau, 647, true), V{s * 641., armY, armZ}, .999 * v),
                              rgb(0x615f41));
                },
                s, {}, true);
            wire([&](double u) { return at(s, u * tau, 647, true); }, liner, 1.22, 42, 0, X);
        }
    }
};
void hands() {
    part("12 / Hands");
    for (int s : {-1, 1})
        palm(s);
    for (auto &[mat, m] : parts.back().primitives)
        for (auto &v : m.pts) {
            v.p = handPoint(v.p);
            v.bind = handPoint(v.bind);
            if (mat == skin)
                v.c = mix(tanSkin, rgb(0xd97d56), .71 * smooth(218, 123, v.c.y));
        }
    // Flatten the fingertip pads along the handset, and oppose each
    // thumb under the near edge. Bind weights stay on the same phalanges.
    Morph grip{"typeGrip", {}};
    for (auto &[mat, m] : parts.back().primitives)
        for (size_t i = 0; i < m.pts.size(); i++) {
            const auto &v = m.pts[i];
            int d = v.digit;
            if (d < 0)
                continue;
            double x = abs(v.bind.x) - handX, s = sgn(v.bind.x);
            if (d == 4) {
                double t = smooth(6, 82, x);
                grip.offsets[mat][i] = V{s * 32.5, 5., -12.} * t;
            } else {
                double reach = array<double, 4>{18., 27., 23., 9.}[d];
                double t = smooth(63, 140, x);
                grip.offsets[mat][i] = V{-s * reach, -1.5, 0} * t;
            }
        }
    expressions[12].push_back(move(grip));
}
} // namespace atelier::tokuda
