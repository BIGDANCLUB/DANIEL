#pragma once
#include "../../kanamori/src/sleeves.h"
#include "../../kanamori/src/trousers.h"
#include "../../kanamori/src/hands.h"
#include "../../kanamori/src/shoes.h"
namespace atelier::driver {
const Profile wool{{196, 51, 51, -48},   {209, 98, 68, -60},   {221, 150, 78, -74},  {239, 171, 88, -83},
                   {270, 174, 100, -91}, {310, 172, 117, -91}, {342, 165, 123, -85}, {372, 160, 128, -81},
                   {408, 151, 130, -77}, {467, 141, 132, -76}, {511, 148, 135, -76}, {552, 154, 142, -73},
                   {604, 164, 142, -73}, {650, 167, 137, -72}};
const V pitch = rgb(0x10101a), fabric = rgb(0x262936), shine = rgb(0x484d5d);
const Line seam(1.02, 0x0e0e17);
V jacketPoint(double a, double y) {
    V p = wool.point(a, y, .842);
    double x = abs(p.x);
    p.y -= 9.4 * bell(a, 1.58, .5) * smooth(251, 212, y);
    p.z += cos(a) * (1.9 * bell(y, 420 - .49 * x, 9.6) + 2.36 * bell(y, 482 + .41 * x, 11.4) +
                     1.38 * sin(10 * a + .01 * y) * smooth(434, 622, y));
    return p;
}
V front(double x, double y, double lift = 0) {
    return jacketPoint(fromX(wool, x, y, .842), y) + Z * lift;
}
V charcoal(double k, double spec) {
    return mix(mix(pitch, fabric, smooth(.23, .66, k)), shine, .63 * sat(spec));
}
double curveWithKnot(double y) {
    static const Curve shape{{218, 13}, {225, 16}, {244, 9}, {254, 10}, {341, 17}, {412, 3}};
    return shape(y);
}
void tailor() {
    neck();
    part("10 / Single-breasted worsted suit");
    grid(
        cloth, 98, 82,
        [&](double u, double v) {
            double a = tau * u, y = 202 + v * (431 + 11 * sq(cos(a)));
            V p = jacketPoint(a, y);
            double x = abs(p.x), f = cos(a);
            double light = .53 + .22 * f + .16 * sq(cos(a * 3.7)) - .28 * bell(a, 1.47, .35);
            light -=
                .28 * bell(y, 415 - .49 * x, 12) + .28 * bell(y, 475 + .41 * x, 13) + .26 * bell(x, 117, 7);
            light -= .41 * bell(x, 68, 38) * bell(y, 308, 74) * smooth(0., .5, f);
            double gloss = .56 * bell(x, 125 + 9 * sin(.023 * y), 14) + .39 * bell(y, 421 - .5 * x, 6) +
                           .29 * bell(y, 477 + .4 * x, 8);
            gloss *= .85 - .34 * smooth(389, 551, y);
            return Pt(p, charcoal(light, gloss));
        },
        1, seam, true);
    grid(
        cloth, 64, 5,
        [&](double u, double v) {
            V p = jacketPoint(tau * u, 633 + 11 * sq(cos(tau * u)));
            return Pt(mix(p, V{0, 597, 0}, .99 * v), pitch);
        },
        1);
    auto stitch = [](vector<V> path, V c, double r) {
        wire(
            [&](double u) {
                V p = spline(path, u);
                return front(p.x, p.y, p.z);
            },
            c, r, 30, .39);
    };
    stitch({{-5, 419, 1}, {-6, 489, 1}, {-2, 567, 1}, {-19, 627, 1}, {-38, 643, 1}}, pitch, 1.1);
    wire([](double u) { return jacketPoint(pi, 222 + 418 * u) - Z * .59; }, pitch, .91, 53);
    for (int s : {-1, 1}) {
        // Overlapping lapel, shirt and collar leaves lifted above the canvassed chest.
        auto panel = [&](vector<V> points, V c, V highlight, double lift) {
            auto pos = [&](double u, double v) {
                V a = mix(points[0], points[1], u), b = mix(points[3], points[2], u), p = mix(a, b, v);
                double d = (lift + p.z) * (.61 + .39 * smooth(341, 229, p.y));
                return front(s * p.x, p.y, d + 1.12 * sin(pi * u));
            };
            grid(ends, 16, 27, [&](double u, double v) {
                double h = .37 + .41 * pow(u, .6) + .18 * sin(pi * v) - .38 * smooth(.85, 1., v);
                return Pt(pos(u, v), mix(c, highlight, h));
            });
            for (double d : {0., 1.}) {
                wire([&](double t) { return pos(t, d); }, pitch, .82, 16);
                wire([&](double t) { return pos(d, t); }, pitch, .83, 29);
                grid(ends, 3, 24, [&](double u, double v) {
                    V a = pos(d, v);
                    return Pt(a - Z * (u * (lift + 9)), mix(c, pitch, .32 + .51 * u));
                });
            }
        };
        panel({{-.85, 204, 1}, {49, 206, 1}, {.4, 420, 1}, {-.85, 420, 1}}, rgb(0xbfc8d6), white, 3);
        panel({{45, 201, 4}, {97, 249, 1}, {72, 251, 2}, {36, 242, 3}}, fabric, shine, 7);
        panel({{44, 219, 3}, {111, 245, 1}, {2, 435, 1}, {-2, 421, 1}}, rgb(0x1b1c28), rgb(0x3b3e4d), 8);
        panel({{12, 222, 3}, {44, 199, 3}, {47, 222, 5}, {24, 268, 7}}, rgb(0xcdd4de), white, 12);
        // Trim welts and pocket flaps, with no buttons or decoration on the lapels.
        panel({{60, 497, 1}, {141, 486, 1}, {142, 508, 1}, {63, 519, 1}}, pitch, fabric, 3);
        if (s > 0)
            panel({{72, 321, 1}, {130, 311, 1}, {130, 318, 1}, {73, 329, 1}}, pitch, shine, 3);
        stitch({{42. * s, 393, 1}, {70. * s, 382, 2}, {110. * s, 355, 2}}, pitch, .9);
        stitch({{26. * s, 469, 1}, {65. * s, 485, 2}, {109. * s, 490, 2}}, pitch, .71);
    }
    // Close the shirt at the neck. A narrow, woven graphite tie sits under both lapels.
    grid(
        ends, 32, 6,
        [&](double u, double v) {
            V p = throat.point(u * tau, 194 + 27 * v, .9);
            p.x *= 1.074;
            p.z *= 1.139;
            p.y += 3.14 * smooth(-27, 52, p.z);
            return Pt(p, mix(rgb(0xcdd0db), white, .24 + .71 * v));
        },
        1, {.79, 0x352e35}, true);
    auto tie = [](double u, double v) {
        double y = 218 + 197 * v;
        double width = curveWithKnot(y);
        return front((2 * u - 1) * width, y, 5.2 + 1.38 * sin(u * pi) + 4.21 * smooth(255, 233, y));
    };
    grid(ends, 24, 77, [&](double u, double v) {
        double e = .23 + .13 * sq(sin(24 * pi * v + 3 * u)) + .27 * sin(u * pi) + .28 * bell(u, .24, .087);
        return Pt(tie(u, v), mix(rgb(0x171a2b), rgb(0x5a627b), e));
    });
    for (double a : {0., 1.})
        wire([&](double t) { return tie(a, t); }, pitch, .83, 48);
    grid(ends, 17, 2, [&](double u, double v) {
        V p = tie(u, 0);
        return Pt(p + V{0, -4 * v, -8 * v}, rgb(0x2b2e3b));
    });
    wire([&](double t) { return tie(t, .132) + Z * .6; }, pitch, .96, 13);
    for (double y : {435., 509.}) {
        V p = front(4, y, 4);
        ell(detail, p, {6.9, 6.9, 3.1}, rgb(0x11121d), 16, 8, {.71, 0x06070d});
        ell(detail, p + Z * 2.23, {4.3, 4.3, 1.11}, rgb(0x414353), 14, 6);
        stroke({p + V{-1, -1, 3.6}, p + V{1, 1, 3.6}}, pitch, .87, 4);
    }
}
void sleeves() {
    part("11 / Suit sleeves with linen cuffs");
    for (int s : {-1, 1}) {
        auto sleeve = [&](double t, double x, double d = 0.) {
            V p = tailoring::sleeveAt(t * tau, x, d);
            p.y = axisY + (p.y - axisY) * (1.02 + .14 * bell(x, 186, 99));
            p.z = axisZ + (p.z - axisZ) * (1. + .17 * bell(x, 193, 107));
            return reflectX(p, s);
        };
        grid(
            cloth, 38, 54,
            [&](double u, double v) {
                double x = 89 + 355 * v, a = u * tau, t = sin(a);
                double k = .50 + .21 * t + .11 * cos(4 * a) - .28 * bell(x, 201 - 9 * t, 7) -
                           .31 * bell(x, 293 - 16 * t, 8) - .32 * bell(x, 314 + 19 * t, 5) -
                           .41 * bell(x, 365 - 21 * t, 6);
                double hi = .67 * bell(t, .74 + .09 * sin(x * .033), .18) + .35 * bell(x, 295 + 13 * t, 7);
                return Pt(sleeve(u, x), charcoal(k, hi));
            },
            s, seam, true);
        grid(
            cloth, 32, 6,
            [&](double u, double v) {
                V p = sleeve(u, 438, -6);
                p.x = s * (435 + 18 * v);
                return Pt(p, mix(rgb(0xc3c6ce), white, .49 + .42 * sin(u * tau)));
            },
            s, {.89, 0x181721}, true);
        for (int k : {0, 1}) {
            grid(
                cloth, 36, 4,
                [&](double u, double v) {
                    V p = sleeve(u, 444, k ? -6 : 0);
                    p.x = s * (444. + 9 * k);
                    return Pt(mix(p, V{p.x, axisY, axisZ}, .997 * v), pitch);
                },
                s, {}, true);
        }
        for (double x : {169., 442.})
            wire([&](double t) { return sleeve(t, x, .41); }, pitch, 1.12, 44, 0, X);
        for (int j = 0; j < 4; j++)
            ell(detail, sleeve(-.14, 384 + j * 13.15, 1.6), {5.3, 5.4, 5.4}, rgb(0x353747), 14, 7,
                {.69, 0x0d0e18});
    }
    part("12 / Hands");
    for (int s : {1, -1})
        palm(s);
    part("17 / Pressed trousers");
    for (int s : {1, -1})
        trousers::pants(s);
    oxford::make();
}
} // namespace atelier::driver
