#pragma once
#include "cap.h"
#include "sleeves.h"
#include "shoes.h"
#include "trousers.h"
namespace atelier::dress {
const V signal = rgb(0xe7ed63), blue = rgb(0x2e6090), tape = rgb(0xe6eced);
void recolour() {
    for (auto &item : parts) {
        int id = stoi(item.name);
        if (id == 10)
            item.name = "10 / Summer blue uniform";
        if (id == 18)
            item.name = "18 / Polished black shoes";
        for (auto &[m, mesh] : item.primitives)
            for (auto &v : mesh.pts) {
                double light = dot(v.c, {.37, .47, .16});
                if (id == 10 || id == 11 || id == 9) {
                    double t = sat((light - 155.) / 99.);
                    v.c = mix(rgb(0x253953), rgb(0x97c5e7), t * t);
                    if (m == ink)
                        v.c = rgb(0x172841);
                    if (m == metal)
                        v.c = mix(silver, brim, .17);
                }
                if (id == 18)
                    v.c = mix(rgb(0x100f17), rgb(0x59616e), sat((light - 17) / 131.));
                if (id == 17)
                    v.c = mul(v.c, {.57, .8, 1.17});
                if (id == 12)
                    v.c = mul(v.c, {1., .93, .87});
            }
    }
}
V vestPoint(double x, double y, int s, double lift = 0) {
    auto p = tailor::shirtPoint(x, y, s);
    return p + Z * ((4 + lift) * s);
}

void vest() {
    part("13 / High visibility waistcoat");
    // Trim along neckline, blue mesh bib with contrast binding and reflective bands.
    for (int s : {1, -1}) {
        auto side = [&](double t, double v, int sign) {
            double y = 213. + 237 * v;
            double edge = tailor::torso.w(y);
            double inner = 4. + (s == 1 ? 42. : 32.) * smooth(s == 1 ? 306 : 231, 212, y);
            double outer = edge * (.77 + .204 * smooth(255, 329, y));
            double x = sign * mix(inner, outer, t);
            V p = vestPoint(x, y, s);
            p.y -= 4.51 * t * smooth(262, 218, y);
            return p;
        };
        for (int k : {-1, 1}) {
            grid(
                cloth, 27, 62,
                [&](double t, double v) {
                    V p = side(t, v, k);
                    V c = mix(rgb(0x102d49), blue,
                              .54 + .18 * sin(t * pi) + .12 * sin(4 * t * pi + v) + .12 * cos(7 * v));
                    c = mix(c, brim, .34 * smooth(.89, 1, t) + .31 * smooth(.87, 1, v));
                    return Pt(p, c);
                },
                s * k, outline);
            for (double t : {.007, .987}) {
                wire([&](double v) { return side(t, v, k) + Z * (1.2 * s); }, navy, 2.61, 47, 0, Z);
                wire([&](double v) { return side(t, v, k) + Z * (3.5 * s); }, silver, .29, 47);
            }
            for (double v : {.004, .994})
                wire([&](double t) { return side(t, v, k); }, navy, 2.39, 26);
            auto stripe = [&](double u, double v, double z) {
                double y = 214 + 228 * v;
                double x = 66. - 19 * smooth(265, 420, y) + 37 * (u - .5);
                return vestPoint(k * x, y, s, z);
            };
            grid(ends, 16, 48, [&](double u, double v) {
                V c = (u < .23 || u > .77) ? signal : tape;
                double t = (.83 + .14 * sin(u * pi) + .043 * cos(v * tau));
                return Pt(stripe(u, v, 1.7), c * t);
            });
            for (double u : {0., .24, .76, 1.})
                wire([&](double v) { return stripe(u, v, 2.3); }, rgb(0x757c59), .27, 29);
            // Epaulettes with one narrow gold stitch, no rank insignia.
            auto shoulder = [&](double u, double v) {
                double x = k * mix(61., 108., u);
                return V{x, 211. + u * 4. + 3 * sq(2 * v - 1), -23. + 47 * v};
            };
            grid(
                ends, 17, 12,
                [&](double u, double v) { return Pt(shoulder(u, v), mix(navy, blue, .37 * sin(pi * v))); }, k,
                outline);
            wire([&](double t) { return shoulder(.81, t) - Y * .4; }, gold, .59, 15);
            ell(metal, shoulder(.168, .5), {3.7, 1.76, 3.7}, gold, 14, 6);
        }
        for (double top : {329., 392.}) {
            grid(ends, 53, 9, [&](double u, double v) {
                double y = top + 33 * v;
                double x = (2 * u - 1) * .974 * tailor::torso.w(y);
                V c = v < .22 || v > .78 ? signal : tape;
                return Pt(vestPoint(x, y, s, 3.75), c * (.86 + .14 * sin(pi * u)));
            });
        }
    }
    // Tongue, zipper teeth and chain pull.
    grid(ends, 12, 42, [&](double u, double v) {
        double y = 222. + 105 * v;
        return Pt(vestPoint((2 * u - 1) * (9 + v * 4), y, 1, 1.25), mix(navy, brim, .41 * u));
    });
    ell(cloth, {0, 225, 56}, {11, 11, 6}, navy, 16, 10, outline);
    wire([&](double t) { return vestPoint(0, 304 + 145 * t, 1, 5.1); }, brim, 2.92, 34);
    for (int i = 0; i < 31; i++)
        stroke({vestPoint(-1.6, 306. + 4.56 * i, 1, 8), vestPoint(1.6, 307. + 4.56 * i, 1, 8)}, silver, .44,
               2);
    ell(metal, vestPoint(.5, 312, 1, 9), {2.9, 7, 1.2}, silver, 10, 7, outline);
    for (int s : {-1, 1}) {
        auto patch = [&](double u, double v) { return vestPoint(s * (17. + 71 * u), 276. + 35 * v, 1, 5.2); };
        grid(ends, 22, 8,
             [&](double u, double v) { return Pt(patch(u, v), mix(navy, blue, v < .24 ? .51 : .12)); });
        for (double v : {0., 1.})
            wire([&](double t) { return patch(t, v) + Z * .53; }, brim, .76, 23);
        for (double u : {0., 1.})
            wire([&](double t) { return patch(u, t); }, brim, .7, 8);
        if (s > 0) {
            for (int sign : {-1, 1})
                wire(
                    [&](double t) { return patch(.51 + .146 * sign * sin(pi * t), .21 + .59 * t) + Z * 1.8; },
                    gold, 1.56, 18);
            ell(metal, patch(.51, .5) + Z * 2.1, {3.73, 3.73, 1.36}, silver);
        } else {
            for (int i = 0; i < 4; i++)
                wire([&](double t) { return patch(.25 + .53 * t, .36 + .114 * i) + Z * 1.36; }, rgb(0x577490),
                     .76, 14);
        }
    }
    part("16 / Belt and clasp");
    auto belt = [](double u, double v) {
        double y = 455. + 29 * v;
        V p = trousers::seat.point(u * tau, y, .882);
        return p + V{sin(tau * u) * 5, 0, cos(tau * u) * 6};
    };
    grid(
        leather, 76, 8,
        [&](double u, double v) { return Pt(belt(u, v), mix(brim, navy, .66 * sin(v * pi))); }, 1, outline,
        true);
    grid(ends, 14, 8, [&](double u, double v) {
        return Pt(V{39 * (u - .5), 456 + 27 * v, 73 - 2 * sq(2 * u - 1)},
                  mix(silver, navy, .3 * v + .24 * u));
    });
    for (double v : {460., 479.})
        stroke({{-14, v, 74}, {14, v, 74}}, navy, 1.84, 6);
    for (int i : {-1, 1})
        for (double v : {.071, .19, .35})
            wire(
                [&](double t) {
                    auto p = belt(i * v, t);
                    p.x *= 1.035;
                    p.z *= 1.04;
                    return p;
                },
                navy, 4, 7);
}
} // namespace atelier::dress
