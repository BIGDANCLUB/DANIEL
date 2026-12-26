#pragma once
#include "common.h"

namespace atelier::tokuda {
// Elevations in the body drawing. The mouth and both lids follow the same
// local surface used to build the cheeks.
const Profile skull{{129, 1, 21, 19},    {143, 55, 84, -62},  {176, 83, 118, -85}, {200, 90, 133, -92},
                    {222, 90, 137, -93}, {246, 88, 135, -92}, {263, 86, 132, -83}, {293, 83, 139, -69},
                    {310, 81, 136, -55}, {325, 79, 133, -36}, {336, 77, 137, -17}, {348, 72, 136, 0},
                    {360, 64, 129, 16},  {371, 51, 128, 33},  {381, 36, 127, 53},  {389, 22, 123, 70},
                    {392, 12, 115, 80},  {393, 1, 103, 99}};
int complexion;
double seam(double y) { return mix(skull.b(y), skull.f(y), .477); }
V facePoint(double x, double y) {
    double a = abs(x), r = a / skull.w(y), p = mix(2.28, 1.87, smooth(327, 385, y));
    double z = mix(seam(y), skull.f(y), pow(max(0., 1 - pow(r, p)), 1 / p));
    double socket = smooth(212, 236, y) * smooth(297, 278, y) * smooth(6, 18, a) * smooth(76, 64, a);
    z = mix(z, 119. - .51 * (a - 39) - .0018 * sq(y - 260) + 2.7 * smooth(23, 11, a) - 11 * smooth(55, 69, a),
            socket);
    z += bell(x, 0, 9) * (10.3 * bell(y, 294, 9) + 6 * bell(y, 287, 16)) -
         1.7 * bell(x, 0, 10) * bell(y, 311, 5);
    z += 3.2 * bell(a, 49, 20) * bell(y, 300, 18);
    z = mix(z, 138. - .14 * (y - 337) - .009 * sq(y - 337) - .009 * sq(x),
            smooth(308, 320, y) * smooth(379, 357, y) * smooth(53, 34, a));
    return {x, y, z};
}
Pt faceUV(V p) { return Pt(p, white, .5 + p.x / 192., (p.y - 160) / 240.); }
V blush(double x, double y) {
    double a = abs(x);
    V c = mix(tanSkin, rgb(0xf49b83), .20 * bell(a, 54, 23) * bell(y, 289, 11));
    c = mix(c, warm, .39 * smooth(.89, 1, a / skull.w(y)));
    c = mix(c, warm, .56 * smooth(198 + .006 * x * x, 184 + .006 * x * x, y));
    double k = y - 294, side = -1.8 + .014 * sq(k + 1), width = 6.4 * smooth(-11, 3, k) * smooth(12, 3, k);
    c = mix(c, rgb(0xd99574),
            smooth(-.32, .2, side - x) * smooth(-.5, .4, x + width - side) * smooth(.0, 1.2, width));
    c = mix(c, rgb(0x7c4639), smooth(1.2, .6, oval(x - .46 * (k - 7), y, -.2, 301, .65, 3.61)));
    c = mix(c, rgb(0x915849), .77 * bell(y, 300 + .34 * sq(a - 7), .51) * bell(x, 7, 1.91));
    c = mix(c, rgb(0xdc9a78), .66 * bell(x, 0, 7) * bell(y, 352, 1.8));
    return c;
}
void face() {
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++)
            map.set(i, j, blush(192. * (i + .5) / map.w - 96, 160 + 240. * (j + .5) / map.h));
    complexion = paint("Tokuda | complexion", map);
    part("01 / Face");
    auto height = [](double t) {
        static const Curve ys{{0, 129},    {.11, 194},  {.23, 227}, {.5, 274},
                              {.668, 314}, {.899, 372}, {1, 393}};
        return ys(t);
    };
    Line contour(1.16, 0x48221a);
    grid(
        complexion, 112, 86,
        [&](double u, double v) {
            double y = height(v), a = (u - .5) * pi;
            a -= .209 * sin(2 * a);
            return faceUV(facePoint(skull.w(y) * sin(a), y));
        },
        1, contour);
    grid(
        skin, 36, 86,
        [&](double u, double v) {
            double y = height(v), a = pi * (u + .5);
            V p = {skull.w(y) * sin(a), y, mix(seam(y), skull.b(y), -cos(a))};
            return Pt(p, mix(tanSkin, warm, smooth(104, 31, p.z) * smooth(294, 334, y)));
        },
        1, contour);
    for (auto &v : parts.back().primitives[ink].pts) {
        double fade = bell(v.bind.x, 0, 12) * bell(v.bind.y, 295, 12);
        v.p = mix(v.p, v.bind, .67 * fade);
        v.c = mix(v.c, rgb(0xb56039), .8 * fade);
    }
    int jaw = paint("Tokuda | jaw outline");
    grid(jaw, 38, 16, [](double u, double v) {
        double a = (u - .5) * pi, y = 393 - 56 * sq(1 - v);
        V p = facePoint(skull.w(y) * sin(a), y);
        return Pt(p - Z * (.41 + 5.8 * pow(cos(a), 1.67)), rgb(0x552a20));
    });
    for (auto &v : parts.back().primitives[jaw].pts)
        v.p -= v.n * .62;
    for (auto [key, drop] :
         vector<pair<string, double>>{{"laugh", 11}, {"pale", 9}, {"aa", 5}, {"oh", 4}, {"surprised", 6}}) {
        Morph change{key, {}};
        for (auto &[mat, m] : parts.back().primitives)
            for (size_t i = 0; i < m.pts.size(); i++) {
                V p = m.pts[i].bind;
                if (p.y > 357)
                    change.offsets[mat][i] = V{0, 1, -.11} * (drop * smooth(357, 391, p.y));
            }
        expressions[1].push_back(move(change));
    }
}
void skinNormals() {
    V day = unit({.71, -1.107, -.71});
    for (auto &part : parts) {
        auto it = part.primitives.find(complexion);
        if (it == part.primitives.end())
            continue;
        for (auto &pt : it->second.pts) {
            double x = pt.p.x / 86., v = (pt.p.y - 258) / 126.;
            pt.n = unit({.62 * x, .17 * v, sqrt(max(.065, 1 - x * x - v * v)) + .56});
            pt.c = mix(white, rgb(0xfff7f5), smooth(-.711, -.742, dot(pt.n, day)) * smooth(273, 315, pt.p.y));
        }
    }
}
void ears() {
    part("03 / Ears");
    for (int s : {-1, 1}) {
        V center = {86. * s, 290, 39}, h{.69 * s, 0, -.724}, n{.829 * s, 0, .56};
        auto ear = [&](double x, double y, double z) { return center + h * x + Y * y + n * z; };
        auto point = [&](double a, double r) {
            double y = -31 * cos(a) * r;
            double x = sin(a) * r * (21.5 - .137 * y) - .23 * y;
            return ear(x, y, 6.5 * bell(r, .81, .18) - 1.46 * bell(r, .29, .3) + 3 * bell(y, 19, 9));
        };
        grid(
            skin, 38, 14,
            [&](double u, double v) {
                double r = .002 + .998 * v;
                V p = point(u * tau, r);
                V c = mix(rgb(0xd29776), tanSkin, smooth(.48, .739, r));
                return Pt(p, mix(c, tanSkin, smooth(303, 315, p.y)));
            },
            -s, {.82, 0x623323}, true);
        grid(
            skin, 38, 5,
            [&](double u, double v) {
                return Pt(mix(point(u * tau, 1), center - n * 8., .999 * v), mix(tanSkin, warm, v));
            },
            -s, outlineSkin, true);
        auto line = [&](vector<V> shape, V color, double radius) {
            for (auto &p : shape)
                p = ear(p.x, p.y, p.z);
            stroke(shape, color, radius, 22, .96, n, skin);
        };
        line({{-11, -6, 2.9}, {-3, -18, 3.6}, {9, -15, 3}, {13, -4, 4}, {8, 6, 4}, {2, 13, 3}, {-7, 14, 3}},
             rgb(0x945a40), .87);
        line({{-10, -6, 3}, {-1, -3, 2}, {2, 5, 2}, {-3, 9, 2}}, rgb(0xffb47e), 2.4);
        line({{-13, -7, 3}, {-5, -5, 2}, {0, 3, 2}}, rgb(0x9d4b2e), .72);
    }
}
} // namespace atelier::tokuda
