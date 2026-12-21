#pragma once
#include "common.h"

namespace atelier::kirara {
void shades() {
    part("07 / Black cat eye sunglasses");
    Bitmap glass(512, 512);
    for (int i = 0; i < 512; i++)
        for (int j = 0; j < 512; j++) {
            double x = (i + .5) / 256. - 1, y = (j + .5) / 256. - 1;
            double ray = x + y;
            V c = mix(rgb(0x17171b), rgb(0x49474b), smooth(-1.41, 1.14, ray));
            c += V{38, 37, 42} * (smooth(-.31, -.371, ray) + .59 * smooth(.96, 1.03, ray));
            c = mix(c, rgb(0x97949c), .46 * bell(ray, -.76, .46) * bell(y, -.38, .43));
            c = mix(c, rgb(0xebeaf0), smooth(1.04, .951, oval(x + .39 * y, y, -.691, -.431, .221, .356)));
            c = mix(c, rgb(0xb6b7c0), smooth(1.09, .91, oval(x + .49 * (y - .71), y, .592, .647, .069, .235)));
            c *= 1. - .4 * smooth(.81, 1.11, sq(x) + sq(y));
            glass.set(i, j, c);
        }
    int lens = paint("Smoked glass", glass, true);
    auto frame = [](V n, double) {
        double l = dot(n, unit({-.51, -.61, .72}));
        return mix(rgb(0x141318), rgb(0x34343d), smooth(.14, .9, l)) + V{78, 80, 83} * bell(l, .91, .03);
    };
    V N{0, -.527, .85};
    // Frame and lens use the same noncircular perimeter. The arc wraps
    // towards the hinges, with angled temples running back into the hair.
    for (int s : {-1, 1}) {
        auto at = [&](double a, double r, double off) {
            double h = spow(cos(a), .811), v = spow(sin(a), .814);
            double x = 50. + r * (39.5 * h * (1. - .069 * v) - 2.4 * v);
            double y = 204. + r * (26. * v - 1.61 * h - 2.57 * sq(h));
            return V{x * s, y, 135. + .578 * (y - 204.) - .00339 * sq(x) + off};
        };
        grid(
            lens, 54, 9,
            [&](double u, double v) {
                V p = at(tau * u, v, 5.1 * (1 - v * v));
                return Pt(p, white, .5 + (p.x - s * 50) / 81., .5 + (p.y - 203) / 57.);
            },
            -s);
        sweep(
            leather, 12, 62, [&](double t) { return at(tau * t, 1., 0); },
            [](double t) { return 4.4 + 3.42 * bell(t, .893, .091) + 1.08 * bell(t, .52, .14); }, frame, N, .98,
            {.83, 0x09080c});
        V hinge = at(5.72, 1., 0);
        vector<V> side{
            hinge, {s * 95., 190., hinge.z - 7}, {s * 108., 223, 62}, {s * 109., 253, 29}, {s * 84., 279, -15}};
        sweep(
            leather, 10, 32, [&](double t) { return spline(side, t); },
            [](double t) { return (7.83 - 3.41 * t) * (.15 + .85 * smooth(1., .94, t)); }, frame, X, .67,
            {.99, 0x0c0a0e});
        ell(metal, hinge + N * 6.8, {2.63, 1.12, 1.36}, rgb(0xc6c5c9), 12, 6, {.46, 0x120d12});
    }
    sweep(
        leather, 12, 20,
        [](double t) {
            double x = (2 * t - 1) * 12.6;
            return V{x, 194.4 + .042 * sq(x), 129.4 - .021 * sq(x)};
        },
        [](double t) { return 5.04 + 1.66 * sq(2 * t - 1); }, frame, Z, 1., {.88, 0x09090c});
}
} // namespace atelier::kirara
