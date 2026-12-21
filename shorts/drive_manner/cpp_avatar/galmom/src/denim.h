#pragma once
#include "common.h"
namespace atelier::kirara {
struct Summer {
    Profile hips{{753, 110, 131, -80},  {767, 117, 139, -86},  {790, 123, 144, -86},
                 {827, 137, 145, -94},  {882, 162, 147, -105}, {927, 172, 143, -112},
                 {958, 172, 138, -111}, {995, 171, 133, -105}, {1025, 171, 128, -98}};
    Profile legs{{955, 71, 111, -85, 87},    {1010, 82, 128, -79, 88}, {1055, 78, 126, -68, 90},
                 {1124, 66, 113, -53, 91},   {1188, 52, 93, -43, 89},  {1234, 45, 79, -38, 87},
                 {1264, 44, 74, -37, 87},    {1290, 43, 66, -43, 92},  {1325, 45, 56, -55, 103},
                 {1372, 53, 51, -65, 115},   {1412, 54, 47, -68, 120}, {1470, 48, 41, -61, 124},
                 {1532, 37, 37, -44, 127},   {1592, 28, 33, -31, 128}, {1620, 25.4, 33, -29, 128},
                 {1656, 25.9, 34, -32, 127}, {1712, 29, 38, -36, 127}};
    V leg(int s, double a, double y) const {
        V p = legs.point(a, y);
        p.z += 4 * bell(y, 1250, 33) * bell(cos(a), 1., .09);
        p.x += 2 * sin(a) * bell(y, 1651, 15);
        return reflectX(p, s);
    }
    V shorts(int s, double u, double y, double lift = 0) const {
        double a = pi * u;
        V p = hips.point(a, y, .91);
        double w = hips.w(y) / 2, depth = 2. * u * pi - pi * .5;
        V q{w + spow(sin(depth), .942) * (w - .84), y,
            mix(hips.b(y), hips.f(y), .5 + .5 * spow(cos(depth), .856))};
        double join = smooth(926., 986., y);
        p = mix(p, q, join);
        double ang = mix(a, depth, join);
        p += V{sin(ang), 0, cos(ang)} * lift;
        p.z += bell(y, 904, 36) * 3.2 * sin(.047 * p.x);
        return reflectX(p, s);
    }
    void seam(Path path, V c = blueInk, double w = .96, int n = 16, V guide = Z) {
        wire(path, c, w, n, 0, guide);
    }
    int washes() {
        Bitmap map(1024, 1024);
        for (int j = 0; j < map.h; j++)
            for (int i = 0; i < map.w; i++) {
                double u = (i + .5) / map.w, y = 764 + 263 * (j + .5) / map.h;
                V p = shorts(1, u, y);
                double x = p.x;
                V c = mix(denim, rgb(0x34547c), smooth(.35, .04, abs(.5 - u)) * .8);
                c += V{4, 5, 7} * sin(11 * u);
                auto fade = [&](double d, double w, double a) {
                    c = mix(c, rgb(0x213859), smooth(.81, -.8, abs(d) - max(-1., w)) * a);
                };
                if (u < .5) {
                    fade(y - 875 + .26 * x, 4.35 * (1 - sq((x - 45) / 37.)), .75);
                    fade(y - 926 + .51 * x, 5.44 * (1 - sq((x - 57) / 53.)), .87);
                    fade(y - 963 + .24 * x, 6.1 * (1 - sq((x - 50) / 49.)), .82);
                    fade(y - 977 + .67 * x, 6.8 * (1 - sq((x - 28) / 31.)), .95);
                } else {
                    fade(y - 934 - .32 * x, 8.7 * (1 - sq((x - 42) / 66.)), .8);
                    fade(y - 961 - .41 * x, 6.9 * (1 - sq((x - 39) / 39.)), .83);
                }
                double inner = smooth(904, 976, y) * smooth(.191, .03, min(u, 1 - u));
                c = mix(c, rgb(0x1f3145), inner * .94);
                map.set(i, j, c);
            }
        return paint("Blue denim | wash", map);
    }
    void belt() {
        part("16 / Waistband and belt loops");
        for (int s : {-1, 1}) {
            grid(cloth, 42, 8,
                 [&](double u, double v) {
                     V p = shorts(s, u, 768 + 39 * v, 3.5 + 1.4 * sin(pi * v));
                     return Pt(p, mix(rgb(0x304769), denim, .64 * cos(pi * u) + .23));
                 },
                 s, {1.1, 0x17213b});
            for (double y : {769., 806.})
                seam([&](double t) { return shorts(s, t, y, 4.3); }, blueInk, 1.13, 42, Y);
            for (double a : {.117, .318, .697, .88}) {
                grid(cloth, 5, 9,
                     [&](double u, double v) {
                         V p = shorts(s, a + .034 * (u - .5), 765. + 48. * v, 5.3 + 2.3 * sin(pi * v));
                         return Pt(p, mix(denim, rgb(0x7791ab), .51 * sin(pi * v)));
                     },
                     s, {1.05, 0x13233f});
                for (double u : {-.5, .5})
                    seam(
                        [&](double v) {
                            return shorts(s, a + .034 * u, 765. + 48. * v, 5.6 + 2.3 * sin(pi * v));
                        },
                        blueInk, .89, 9);
            }
            seam([&](double t) { return shorts(s, .162 + .187 * t, 805 + 39 * pow(t, .56), 2.22); }, blueInk,
                 1.61, 18);
            seam([&](double t) { return shorts(s, .165 + .187 * t, 809 + 39 * pow(t, .56), 2.42); },
                 rgb(0x8590a5), .61, 18);
            auto pocket = [&](double u, double v) {
                double y = 869 + 104 * v - 21 * abs(u * 2 - 1) * v;
                return shorts(s, .697 + .181 * u + .046 * v * v, y, 3.1);
            };
            grid(cloth, 14, 14, [&](double u, double v) { return Pt(pocket(u, v), denim); }, s,
                 {.98, 0x172540});
            for (double u : {.01, .99})
                seam([&](double t) { return pocket(u, t); });
            for (double v : {.95, 1.})
                seam([&](double t) { return pocket(t, v); }, v < 1 ? rgb(0x99a9c1) : blueInk, .87);
        }
        // Fly, button and overlapping end of waistband.
        seam([&](double t) { return shorts(1, .003, 802 + 142 * t, 1.4); }, blueInk, 1.19, 23);
        seam([&](double t) { return shorts(1, .049 * (1. - pow(t, 7)), 805 + 116 * t, 2.16); }, rgb(0x253a57),
             .96, 20);
        seam([&](double t) { return shorts(-1, .026, 770 + 36 * t, 5.68); }, blueInk, 1.);
        V p = shorts(1, .022, 786, 6.1);
        ell(metal, p, {8.72, 9.24, 3.4}, rgb(0xffba48), 16, 10, {1.33, 0x3a2d2e});
        ell(metal, p + V{-3, -3, 3.}, {1.8, 2.9, .8}, rgb(0xffefc4), 7, 6);
    }
    void pair() {
        part("17 / Denim shorts and legs");
        int tex = washes();
        for (int s : {-1, 1}) {
            grid(tex, 60, 39,
                 [&](double u, double v) {
                     V p = shorts(s, u, 764. + 263. * v);
                     return Pt(p, white, u, v);
                 },
                 s, {1.3, 0x122034});
            // Slanted denim turn-ups show their paler reverse.
            auto cuff = [&](double u, double v) {
                double a = tau * u;
                double y = 999. + 36.5 * v - 8 * sin(a) - 4. * cos(a);
                double w = 1.38 * sin(pi * v) + .76;
                V p = {88.4 + (86. + w) * spow(sin(a), .905), y, 14.2 + (123. + w) * spow(cos(a), .848)};
                return reflectX(p, s);
            };
            grid(
                cloth, 52, 8,
                [&](double u, double v) {
                    double a = tau * u;
                    V c = mix(rgb(0xb8c9df), rgb(0x8597b5), smooth(.4, -.61, sin(a) - .18 * cos(a)));
                    return Pt(cuff(u, v), c + V{11, 9, 7} * sin(pi * v));
                },
                s, {1.46, 0x182740}, true);
            for (double v : {.003, .985})
                seam([&](double u) { return cuff(u, v); }, blueInk, 1.31, 46, Y);
            grid(
                skin, 38, 57,
                [&](double u, double v) {
                    double a = tau * u, y = 975. + 737. * v;
                    V p = leg(s, a, y);
                    double k = cos(a) + .31 * sin(a);
                    V c = mix(tanSkin, rgb(0xe19066), .46 * smooth(.21, -.91, k));
                    c = mix(c, rgb(0xc1714b), .92 * smooth(1054., 1030., y + 8 * sin(a) + 4 * cos(a)));
                    c = mix(c, rgb(0xf09b78), .3 * bell(y, 1262, 31));
                    c += V{3, 8, 8} * bell(y, 1148, 66) * bell(sin(a), .28, .46);
                    return Pt(p, c);
                },
                s, outlineSkin, true);
            for (int i : {-1, 1})
                for (int view : {0, 1}) {
                    wire(
                        [&](double t) {
                            double y = 1241 + 47 * t + 6 * i;
                            double a = (view ? pi : 0) + i * (.47 + .19 * (t - .5)) + .051 * sin(t * pi);
                            return leg(s, a, y) + Z * (view ? -1. : 1.);
                        },
                        rgb(0xa85837), 1.84, 12, .99);
                }
        }
    }
};
} // namespace atelier::kirara
