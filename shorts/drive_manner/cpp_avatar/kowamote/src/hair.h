#pragma once
#include "face.h"
namespace atelier::driver {

// Spline sections go from the hairline, over the crown and down the nape.
// q selects a meridian. Its lateral drift gives the combed locks one sweep.
V scalp(double q, double t) {
    double u = abs(q), u2 = q * q, rim = pow(u, 6);
    vector<V> sections = {{53 * q, 74. - 8 * bell(u, .51, .32) + 32 * rim, 70 - 31 * u2 - 19 * rim},
                          {58 * q, 45 + 27 * u2 + 15 * rim, 76 - 40 * u2 - 18 * rim},
                          {61 * q, 24 + 29 * u2 + 21 * rim, 55 - 27 * u2 - 17 * rim},
                          {62 * q, 19 + 24 * u2 + 24 * rim, 23 - 21 * u2},
                          {62 * q, 23 + 19 * u2 + 30 * rim, -18 + 9 * u2},
                          {61 * q, 39 + 29 * u2 + 21 * rim, -52 + 36 * u2},
                          {59 * q, 71 + 19 * u2 + 27 * rim, -71 + 42 * u2},
                          {56 * q, 124 + 18 * u2, -66 + 43 * u2},
                          {47 * q, 171 - 9 * u2, -39 + 27 * u2}};
    V p = spline(sections, t);
    p.x += 7.2 * sin(pi * t) * (1 - u2);
    return p;
}
V radial(double q, double t) {
    V n = unit(cross(scalp(q + .001, t) - scalp(q - .001, t), scalp(q, t + .001) - scalp(q, t - .001)));
    return -n;
}
void sweepBack() {
    materials[hair].name = "Ink and silver";
    part("06 / Swept crown");
    V dark = rgb(0x181925), grey = rgb(0x4a4e59);
    grid(
        hair, 66, 45,
        [&](double u, double t) { return Pt(scalp(2 * u - 1, t), mix(dark, grey, .18 + .34 * sin(pi * u))); },
        -1, {1.23, 0x12101b});
    // Raised ridges, irregular silver ribbons and interrupted reflected light.
    int count = 20;
    for (int i = 0; i < count; i++) {
        auto meridian = [&](double f) { return f + .019 * sin(23 * f) * (1 - f * f) + .022 * sin(9 * f); };
        double q0 = meridian(2. * (i + .5) / count - 1);
        double salt = pow(rnd(i * 51 + 4), 2.36) * .7 + .41 * pow(abs(q0), 3.);
        auto strand = [&](double u, double v, double lift) {
            double t = v * (.91 + .087 * rnd(i + 91)) + .006 * sin(pi * u);
            double q = clamp(meridian(2. * (i + .5) / count - 1 + (u - .5) * 2.36 / count) *
                                     (1 - .51 * smooth(.62, 1, v)) +
                                 .059 * sin(1.51 * pi * v + i * .38) * sin(pi * v),
                             -.999, .999);
            double ridge = (1.2 + 3.7 * rnd(9 + i)) * pow(sin(pi * u), .61) * (.57 + .43 * sin(pi * v));
            return scalp(q, t) + radial(q, t) * (ridge + lift - .13);
        };
        grid(hair, 12, 73,
             [&](double u, double t) {
                 double hi = .141 + .031 * q0 + .021 * q0 * q0 + .019 * sin(i * .27 + u * 1.49);
                 double f = .24 + .73 * pow(sin(pi * u), .47);
                 V c = mix(dark, grey, .17 + .48 * f + .14 * cos(t * 7 + u * 2));
                 c = mix(c, rgb(0xb5b9bc), sat(salt * f));
                 c += V{48, 50, 54} * smooth(.034 + .019 * sin(u * pi), .019, abs(t - hi)) * f;
                 c += V{21, 22, 28} * bell(t, .468 + .013 * sin(u * 5 + i), .024) * f;
                 c = mix(dark, c, .53 + .47 * f);
                 return Pt(strand(u, t, 0), c);
             },
             -1, {.34, 0x15131e});
        for (int j : {0, 1}) {
            wire(
                [&](double t) {
                    return strand(.17 + .32 * j + .089 * sin(5 * t + i),
                                  .019 + t * (.31 + .42 * rnd(17 * i + j)), .41);
                },
                j == 0 ? rgb(0x23212a) : mix(rgb(0x646978), rgb(0xe0e0dd), sat(1.8 * salt)),
                j == 0 ? .39 : .38, 35, .99);
        }
    }
    // Fan the silver temple hair above the ear and taper the short sideburns.
    part("07 / Silver temples");
    for (int s : {-1, 1}) {
        auto wave = [&](double t, double v, double h) {
            vector<V> upper = {{41, 65, 47},  {55, 55, 29},   {58, 49, 3},   {57, 61, -31},
                               {49, 84, -47}, {33, 111, -57}, {21, 155, -43}};
            vector<V> lower = {{44, 92, 42}, {49, 108, 35},  {50, 139, 30}, {53, 151, 21},
                               {54, 134, 4}, {47, 160, -20}, {29, 169, -28}};
            V p = mix(spline(upper, t), spline(lower, t), v);
            p.x += 7.15 * sin(pi * v) + h;
            p.y += 6.8 * sin(pi * t) * sin(pi * v);
            return reflectX(p, s);
        };
        grid(ends, 46, 27,
             [&](double t, double v) { return Pt(wave(t, v, .01), mix(rgb(0x242532), rgb(0x797d87), v)); }, s,
             {.81, 0x151421});
        for (int j = 0; j < 32; j++) {
            double root = (j + .42) / 32.;
            auto line = [&](double t) {
                double v = root + .021 * sin(5 * t + j) * sin(pi * t);
                return wave(.028 + t * .946, v, 1.14);
            };
            double salt = rnd(22 * j + 81) * .61 + .43 * smooth(.23, .94, root);
            wire(line, mix(rgb(0x2c2b39), rgb(0xd5d6d7), salt), .39 + .84 * rnd(j + 73), 42, .987, X, hair);
        }
    }
}
} // namespace atelier::driver
