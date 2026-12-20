#pragma once
#include "face.h"
namespace atelier::driver {
// Each temple pivots at the ear. The front travels down the nose and a little
// forward. Frame, lenses, bridge and specular line all share one morph.
void shades() {
    part("04 / Smoke lenses and graphite rims");
    int lens = paint("Polarised smoke", true);
    materials[lens].opacity = .927;
    V rim = rgb(0x14141d), steel = rgb(0x777e88);
    auto zAt = [](double x) { return 86. - .0066 * x * x; };
    for (int s : {-1, 1}) {
        auto glass = [&](double t, double r, double lift) {
            double a = t * tau, u = spow(sin(a), .551) * r, v = -spow(cos(a), .56) * r;
            double x = 30. + 22.83 * u + 1.21 * v;
            double y = 120.23 + 13.82 * v - 1.9 * u - .75 * u * u;
            return V{s * x, y, zAt(x) + lift - 1.06 * v * v};
        };
        grid(
            lens, 80, 26,
            [&](double t, double r) {
                V p = glass(t, .0001 + .9999 * r, 0);
                double x = p.x, y = p.y;
                V col = mix(rgb(0x0c0c17), rgb(0x363644), smooth(116, 136, y));
                double sky = y + .126 * x + .003 * x * x;
                col = mix(col, rgb(0x50566a), .56 * smooth(117.6, 116.9, sky));
                col += V{22, 22, 24} * bell(x + .56 * (y - 122), s * 42, 3.35);
                return Pt(p, col);
            },
            -s, {}, true);
        sweep(
            detail, 10, 88, [&](double t) { return glass(t, 1, .12); },
            [&](double t) { return 1.66 + .77 * cos(tau * t) + .28 * sq(sin(tau * t)); },
            [&](V n, double) {
                return mix(rim, steel, .73 * pow(max(0., dot(n, unit({-.24, -1, .32}))), 8));
            },
            Z, 1.09, {.38, 0x110e16});
        wire([&](double t) { return glass(.8 + .39 * t, .936, 1.9); }, rgb(0x9ea6b4), .33, 22, .96);
        vector<V> temple = {{50, 110, 69}, {55, 110, 65}, {56, 114, 48},
                            {56, 126, 22}, {55, 136, 7},  {54, 152, -3}};
        for (V &p : temple)
            p.x *= s;
        stroke(temple, rim, 2.26, 32, .18, Y);
        wire([&](double t) { return spline(temple, .49 * t) + X * (s * 1.79) - Y * .61; }, steel, .51, 18,
             .79);
        ell(metal, {54. * s, 110, 66}, {2.54, 3.28, 3.71}, rim, 14, 9);
    }
    auto bridge = [](double t) {
        double k = 2 * t - 1;
        return V{10.7 * k, 111.7 + 3.73 * k * k, 86.3 - .91 * k * k};
    };
    wire(bridge, rim, 2.13, 27);
    wire([&](double t) { return bridge(t) - Y * 1.68 + Z * 1.41; }, steel, .46, 19, .84);
    Morph lower{"lowerGlasses", {}};
    for (auto &[m, mesh] : parts.back().primitives) {
        for (size_t i = 0; i < mesh.pts.size(); i++) {
            auto p = mesh.pts[i].p;
            double f = smooth(6, 63, p.z);
            lower.offsets[m][i] = {0, f * (22.65 + .058 * (p.z - 78) - .135 * (p.y - 120)),
                                   f * (12.9 - .057 * (p.y - 120))};
        }
    }
    expressions[4].push_back(lower);
}
} // namespace atelier::driver
