#pragma once
#include "common.h"

namespace atelier::kirara {
// Profile includes the nose tip. Its extra width is local to the midline.
// A flatter strip over each orbit lets the iris move under both lids.
const Profile skull{{156, .5, 8, 7},      {174, 49, 66, -55},  {208, 79, 108, -85},   {245, 88, 122, -93},
                    {277, 87, 124, -94},  {305, 84, 121, -90}, {326, 80, 116, -82},   {341, 77, 115, -73},
                    {350, 74, 116, -67},  {359, 71, 119, -56}, {368, 68.8, 123, -42}, {375, 66.2, 122, -29},
                    {386, 62.6, 118, -7}, {395, 57, 116, 10},  {404, 46, 111, 34},    {414, 30, 104, 63},
                    {422, 16, 102, 81},   {427, 7, 99, 87},    {429, 1.2, 96, 94}};
int complexion;
double orbital(double a, double y) {
    return 102.8 - .50 * (a - 38) + .025 * (y - 340) - .0013 * sq(y - 340) + 2.8 * smooth(22, 12, a) -
           12.5 * smooth(59., 72., a);
}
double lipPlane(double x, double y) {
    return 115.6 - .295 * (y - 396) - .0074 * sq(y - 394) - .022 * sq(x) / (1 + .00081 * sq(x));
}
double seam(double y) {
    return mix(skull.b(y), skull.f(y), .496);
}
V facePoint(double x, double y) {
    double a = abs(x), r = a / skull.w(y);
    double p = mix(2.37, 1.83, smooth(355, 413, y));
    double z = mix(seam(y), skull.f(y), pow(max(0., 1 - pow(r, p)), 1. / p));
    double socket =
        smooth(291, 315, y) * smooth(375, 358, y) * smooth(7, 17, a) * smooth(76, 64, a) * smooth(1., .92, r);
    z = mix(z, orbital(a, y), socket);
    z += bell(x, 0, 7.9) * (9.5 * bell(y, 369.5, 8.5) + 4.5 * bell(y, 363., 12.1)) -
         .90 * bell(x, 0, 13) * bell(y, 383, 4.1);
    z = mix(z, lipPlane(x, y),
            smooth(372, 382, y) * smooth(426, 413, y) * smooth(42, 24, a) * smooth(1., .77, r));
    return {x, y, z};
}
Pt faceUV(V p) {
    return Pt(p, white, .5 + p.x / 192., (p.y - 240) / 192.);
}
V blush(double x, double y) {
    double a = abs(x);
    V c = mix(rgb(0xffc999), rgb(0xffc08b), .5 * bell(y, 331, 56));
    c = mix(c, rgb(0xee886b), .39 * bell(a, 49, 18) * bell(y, 358.7, 7.4));
    c = mix(c, rgb(0xc16442), .4 * bell(a, 41, 22) * bell(y, 328. - .268 * (a - 36), 6.5));
    c = mix(c, rgb(0xffe4be), .94 * bell(a, 51, 2.25) * bell(y, 355.5, .57));
    double border = 250 + .0095 * sq(x) + 8 * sin(.062 * x);
    c = mix(c, rgb(0xcc7449), .35 * smooth(border + 7, border + 3, y) * smooth(322, 278, y));
    c = mix(c, warm, .47 * smooth(.895, 1, a / skull.w(y)));
    // Single angular cel on the nose and tiny reflected highlight.
    double k = y - 368.;
    double side = -1.6 - .088 * k;
    double width = 6.2 * smooth(-13, 2, k) * smooth(11, 1, k);
    c = mix(c, rgb(0xcc794e),
            smooth(-.38, .1, side - x) * smooth(-.37, .2, x + width - side) * smooth(12, 9, abs(k)));
    c = mix(c, rgb(0x522020), smooth(1.25, .65, oval(x + .27 * (k - 9), y, -1.3, 377.5, .56, 2.65)));
    c = mix(c, rgb(0xfff5d9), smooth(1.19, .81, oval(x, y, 1., 369.9, .68, 2.24)));
    c = mix(c, rgb(0xab634e), .7 * bell(x, 4.35, 1.2) * bell(y, 376.9, .38));
    return mix(c, rgb(0xb16442), .47 * bell(x, 0, 5.6) * bell(y, 405.5, 1.46));
}
void face() {
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++)
            map.set(i, j, blush(192. * (i + .5) / map.w - 96, 240 + 192. * (j + .5) / map.h));
    complexion = paint("Kirara | complexion", map);
    part("01 / Face");
    auto height = [](double t) {
        static const Curve ys{{0, 156}, {.11, 236}, {.23, 299}, {.5, 349}, {.668, 380}, {.899, 415}, {1, 429}};
        return ys(t);
    };
    Line contour(1.07, 0x48221a);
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
            return Pt(p, mix(rgb(0xffc697), rgb(0xc36c43), smooth(50, 1, p.z) * smooth(320, 391, y)));
        },
        1, contour);
    for (auto &v : parts.back().primitives[ink].pts) {
        double fade = bell(v.bind.x, 0, 12) * bell(v.bind.y, 368, 12);
        v.p = mix(v.p, v.bind, .67 * fade);
        v.c = mix(v.c, rgb(0xb56039), .8 * fade);
    }
    int jaw = paint("Kirara | jaw outline");
    grid(jaw, 38, 16, [](double u, double v) {
        double a = (u - .5) * pi, y = 429 - 56 * sq(1 - v);
        V p = facePoint(skull.w(y) * sin(a), y);
        return Pt(p - Z * (.41 + 5.8 * pow(cos(a), 1.67)), rgb(0x552a20));
    });
    for (auto &v : parts.back().primitives[jaw].pts)
        v.p -= v.n * .62;
    // The lower face actually deforms for shouting and puffed cheeks.
    for (auto [key, drop] : vector<pair<string, double>>{{"rant", 9.8},
                                                         {"happy", 3.1},
                                                         {"surprised", 5.3},
                                                         {"aa", 4.9},
                                                         {"oh", 3.6},
                                                         {"ee", 2.},
                                                         {"sad", 0}}) {
        Morph change{key, {}};
        for (auto &[mat, m] : parts.back().primitives) {
            for (size_t i = 0; i < m.pts.size(); i++) {
                V p = m.pts[i].bind;
                double w = drop * smooth(402, 428, p.y);
                V d = {0, w, -.16 * w};
                if (key == "sad") {
                    double puff = bell(p.y, 388., 17) * smooth(22, 54, abs(p.x)) * smooth(-9, 42, p.z);
                    d = V{sgn(p.x) * 10.1, 1.1, 5.8} * puff;
                }
                if (len(d) > .00001)
                    change.offsets[mat][i] = d;
            }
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
            double x = pt.p.x / 86., v = (pt.p.y - 312) / 126.;
            pt.n = unit({.75 * x, .33 * v, sqrt(max(.065, 1 - x * x - v * v)) + .41});
            pt.c = mix(white, rgb(0xeedfde), smooth(-.711, -.742, dot(pt.n, day)) * smooth(322, 357, pt.p.y));
        }
    }
}
void ears() {
    part("03 / Ears and hoops");
    for (int s : {-1, 1}) {
        V center = {80. * s, 343, 20}, h{.56 * s, 0, -.829}, n{.829 * s, 0, .56};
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
                V c = mix(rgb(0xb5603a), tanSkin, smooth(.48, .739, r));
                return Pt(p, mix(c, tanSkin, smooth(356, 369, p.y)));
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
             rgb(0x693524), .87);
        line({{-10, -6, 3}, {-1, -3, 2}, {2, 5, 2}, {-3, 9, 2}}, rgb(0xffb47e), 2.4);
        line({{-13, -7, 3}, {-5, -5, 2}, {0, 3, 2}}, rgb(0x9d4b2e), .72);
        V lobe{65. * s, 372, 29};
        ell(metal, lobe, {5.1, 5.3, 5.7}, rgb(0xffc22b), 14, 8, {.64, 0x692f18});
        V axis{.378 * s, 0, -.926};
        chain([&](double t) { return lobe + axis * (26.8 * sin(tau * t)) + Y * (30. * (1. - cos(tau * t))); },
              4.05, unit(cross(axis, Y)), 54, 1.05);
    }
}
} // namespace atelier::kirara
