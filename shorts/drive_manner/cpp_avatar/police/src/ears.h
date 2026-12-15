#pragma once
#include "face.h"
namespace atelier {
void makeEars() {
    part("03 / Ears");
    for (int s : {-1, 1}) {
        V center{51.21 * s, 132.55, 4.7}, h{.602 * s, 0, -.799}, n{.799 * s, 0, .602};
        auto ear = [&](double x, double y, double z) {
            return center + h * (x * 1.097) + Y * (y * 1.02) + n * z;
        };
        auto point = [&](double a, double r) {
            double y = (-16.96 * cos(a) - .26) * r;
            double x = sin(a) * r * (12.16 - .103 * y) - .423 * y;
            double z = 4.18 * bell(r, .806, .201) - .85 * bell(r, .29, .314) + 1.83 * bell(y, 11, 5.34);
            return ear(x, y, z);
        };
        grid(
            skin, 38, 14,
            [&](double u, double v) {
                double r = .002 + .998 * v, a = u * tau;
                V p = point(a, r);
                V col = mix(rgb(0xb87055), rgb(0xf5caaf), smooth(.4, .76, r));
                col = mix(col, rgb(0xeeb798), smooth(138, 149, p.y));
                col += V{3, 12, 18} * bell(r, .82, .15) * bell(p.y, 120, 9.7);
                return Pt(p, col);
            },
            -s, {.46, 0x683626}, true);
        grid(
            skin, 38, 7,
            [&](double u, double v) {
                V p = mix(point(u * tau, 1), center - n * 5., .997 * v);
                return Pt(p, mix(rgb(0xffdbbe), rgb(0xd99172), v));
            },
            -s, {.46, 0x683626}, true);
        wire([&](double t) { return point(.1 + t * 2.95, .99); }, rgb(0x774339), .273, 25, .68, n);
        auto ridge = [&](vector<V> q, double r, V c) {
            for (auto &v : q)
                v = ear(v.x, v.y, v.z);
            stroke(q, c, r, 22, .97, n, skin);
        };
        ridge({{-3, -7, 2},
               {3, -11, 2.54},
               {8.2, -8, 2.94},
               {8.8, -2, 2.5},
               {6, 3, 2},
               {-.7, 7, 2},
               {-4.8, 8, 2.6}},
              .51, rgb(0x97503c));
        ridge({{-3.6, -5, 2.4}, {1.6, -3.7, 1.7}, {4.3, .2, 1.27}, {2.6, 3.9, 1.48}, {-2.3, 6.27, 1.96}},
              1.53, rgb(0xf6b9a0));
        ridge({{-6, -4.3, 2.66}, {-.75, -4, 2.84}, {3, -1.98, 2.7}, {5, .92, 2.27}}, .47, rgb(0x8e503a));
        ridge({{2, -11, 2.26}, {6, -10.45, 3.45}, {9, -7., 3.61}}, .56, rgb(0xffecd6));
    }
}
} // namespace atelier
