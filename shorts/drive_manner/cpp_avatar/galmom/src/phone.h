#pragma once
#include "common.h"
namespace atelier::kirara {
// No extra bone or unattached stage prop. The phone shares the right wrist
// and folds completely inside the palm at weight zero.
void phone() {
    part("13 / Rose gold phone");
    V c{-handX - 91, armY + 25, armZ + 38};
    auto plate = [&](V center, double w, double h, double deep, V color) {
        auto edge = [&](double u) {
            double a = u * tau;
            return V{w * spow(cos(a), .205), 0, h * spow(sin(a), .205)};
        };
        grid(
            ends, 44, 6,
            [&](double u, double v) {
                V p = center + edge(u) * (1. - .024 * sq(2 * v - 1)) + Y * (deep * (2 * v - 1));
                return Pt(p, mix(color, white, .49 * bell(v, .27, .14)));
            },
            -1, {.77, 0x481932}, true);
        for (int side : {-1, 1})
            grid(
                ends, 44, 2,
                [&](double u, double v) {
                    return Pt(center + Y * (side * deep) + edge(u) * (.976 * v), color);
                },
                side);
    };
    plate(c, 37, 76, 5, rgb(0xf896ab));
    plate(c + Y * 5, 34.5, 73., .58, rgb(0x242338));
    plate(c + V{-16, -5., 53}, 15, 16, 1.5, rgb(0xea778e));
    for (int i : {-1, 1}) {
        V camera = c + V{-16 + i * 6.7, -7., 53. + i * 6.7};
        ell(leather, camera, {6.31, 1.62, 6.31}, rgb(0x231f31), 14, 7, {.66, 0xffe5bc});
        ell(leather, camera + V{-1.6, -1.6, 1.2}, {1.7, .61, 1.7}, rgb(0x8d9dc1), 8, 5);
    }
    ell(metal, c + V{37, 1.6, -25}, {1.72, 1.78, 12}, rgb(0xffdfa3));
    Morph reveal{"phone", {}};
    V hidden{-handX - 32, armY, armZ};
    for (auto &[mat, m] : parts.back().primitives)
        for (size_t i = 0; i < m.pts.size(); i++) {
            Pt &v = m.pts[i];
            V original = v.p;
            v.p = v.bind = hidden + (v.p - c) * .026;
            reveal.offsets[mat][i] = original - v.p;
        }
    expressions[13].push_back(move(reveal));
}
} // namespace atelier::kirara
