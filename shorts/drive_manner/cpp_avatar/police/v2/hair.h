#pragma once
#include "../src/cap.h"

namespace atelier::v2 {
// The original close crop, drawn in curved bands from the cap to the ears.
// Use a few fine strands at the temples and paint the rest on the surface.
double hairline(double t) {
    return 113. + 38 * smooth(.16, .68, t) + 22 * bell(t, .069, .038) - 24 * smooth(.1, 0, t);
}
V scalp(double t, double v, double lift = 0.) {
    double a = .955 + (pi - .955) * t, y = mix(52., hairline(t), v);
    V p = head.point(a, y, .92);
    double d = 3.87 + 2.98 * sin(pi * v) + 1.47 * bell(t, .21, .14) - 2.24 * pow(v, 4) + lift;
    return p + V{sin(a) * d, 0, cos(a) * d};
}
void crop() {
    part("06 / Salt and pepper");
    for (int s : {-1, 1}) {
        grid(hair, 88, 38,
             [&](double t, double v) {
                 V p = scalp(t, v);
                 return Pt(reflectX(p, s), white, t, (p.y - 52.) / 100.);
             },
             s, {.88, 0x17141f});
        for (int i = 0; i < 20; i++) {
            double start = .012 + .024 * i + .013 * rnd(i);
            double end = .94 + .077 * rnd(7 * i + 1);
            V c = mix(rgb(0x211d2a), rgb(0xc4bdbe), (.26 + .65 * rnd(17 * i + 1)) * bell(start, .136, .115));
            auto path = [&](double v) {
                double t = start + .021 * sin(pi * v) - .011 * v;
                return reflectX(scalp(t, .382 + (end - .382) * v, .38), s);
            };
            wire(path, c, .19 + .29 * rnd(3 * i), 18, .997);
        }
    }
    for (auto &pt : parts.back().primitives.at(ink).pts) {
        double outer = max(smooth(46., 58., abs(pt.bind.x)), smooth(0., -43., pt.bind.z));
        pt.p = pt.bind - pt.n * mix(.45, .93, outer);
    }
}

void paintHair() {
    Bitmap map(1024, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = (i + .5) / map.w, y = 52. + 100. * (j + .5) / map.h;
            double a = t - .022 * sin((y - 68.) * .066) + .004 * sin(47 * t + .131 * y);
            double temple = bell(t, .131, .145),
                   grain = sin(160 * a) + .52 * sin(381 * a) + .24 * cos(826 * a);
            V c = mix(rgb(0x2c2935), rgb(0x625e6a), temple * .73);
            c += V{6, 5, 6} * grain;
            double silver = pow(sat(.51 + .31 * sin(212 * a) + .29 * cos(336 * a)), 6.);
            c += V{97, 95, 91} * (silver * temple * bell(y, 97, 21));
            // Broken satin band, interrupted by dark slivers between clumps.
            double u = 13.74 * a;
            double mid = 94.25 + 8.3 * t + 1.08 * sin(3.61 * u) + 1.16 * zig(3.1 * u) + .46 * zig(8.21 * u);
            double w = 3.66 + 2.21 * zig(u * 2.7) + 1.4 * zig(6.68 * u) + .95 * zig(13.11 * u);
            double stripe = smooth(w + .31, w - .32, abs(y - mid));
            double glow = bell(y, mid, 8.44) * (.62 + .34 * zig(3.61 * u));
            double glint = bell(y, mid - 1.47, 5.78) * pow(sat(.53 + .51 * zig(u * 11.4)), 4.);
            double strength = (.72 + .17 * cos(4. * u) + .15 * zig(u * 6.43)) * smooth(0, .023, t);
            c += V{48, 46, 57} * ((.79 * stripe + .36 * glow + .59 * glint) * strength);
            c *= 1. - .25 * pow(sat(.5 + .5 * sin(106 * a)), 9.) - .17 * smooth(114., 149., y);
            c = mix(c, rgb(0x1d1723), .76 * smooth(.019, 0., t));
            map.set(i, j, c);
        }
    // Append after the v1 neck texture. Keep the original texture slots in order.
    materials[hair].texture = imgs.size();
    imgs.emplace_back("Patrol | cropped hair", map.png());
}
} // namespace atelier::v2
