#pragma once
#include "common.h"
namespace atelier::tokuda {
const Profile neck{{300, 49, 69, -41},  {371, 52, 68, -49},   {405, 51, 62, -51},
                   {430, 105, 86, -78}, {455, 146, 109, -86}, {512, 121, 84, -81}};
const Profile shirt{{412, 66, 68, -66},    {426, 105, 85, -80},   {450, 161, 102, -94},
                    {487, 187, 126, -106}, {545, 181, 157, -118}, {618, 172, 188, -122},
                    {668, 165, 182, -120}, {743, 166, 175, -120}, {858, 187, 187, -138},
                    {983, 202, 196, -159}, {1120, 203, 202, -164}};
V hem(double a, double t) {
    double b = cos(a), start = 416 + 45 * pow(max(0., b), 2.3);
    double y = mix(start, 1091 + 17 * b + 5 * sin(6 * a) + 3 * sin(11 * a), t);
    V p = shirt.point(a, y, .94 - .156 * smooth(713, 1000, y));
    double w = abs(p.x);
    double d = (6 * sin(9 * a + .004 * y) + 4 * sin(14 * a - .003 * y)) * smooth(725, 1100, y) -
               10 * bell(y, 788 - 1.04 * w, 19) * bell(w, 125, 63) -
               7 * bell(y, 930 - 1.2 * w, 17) * bell(w, 150, 59);
    p += V{sin(a), 0, b} * d;
    return p;
}
// Invert the blended thigh rotation for the seated pose. The cloth drapes
// across both thighs while the back edge remains under the pelvis.
void seatedHem() {
    Morph lap{"lap", {}};
    for (auto &[mat, m] : parts.back().primitives)
        for (size_t i = 0; i < m.pts.size(); i++) {
            V p = m.pts[i].bind;
            if (p.y < 706)
                continue;
            double f = smooth(889, 1107, p.y) * .67, c = 1 - f + f * cos(-1.708), s = f * sin(-1.708);
            double b = clamp((p.z - 20.) / 174., -1., 1.), t = sat((p.y - 706) / 396);
            double front = smooth(-.38, .62, b);
            double y = p.y - (p.y - 718) * smooth(.0, .68, t) * front;
            y += t * t * (44 + 101 * (1. - b)) * front;
            double z = p.z + t * t * (92 + 30 * front) + 19 * front * sin(pi * t);
            z -= smooth(0., -.88, b) * 100 * t * t;
            V q = {p.x * (1 + .128 * t), 956 + (c * (y - 956) - s * (z - 5)) / (c * c + s * s),
                   5 + (s * (y - 956) + c * (z - 5)) / (c * c + s * s)};
            lap.offsets[mat][i] = q - p;
        }
    expressions[14].push_back(move(lap));
}
// Draw the crisp cast shadows and fine creases in surface coordinates.
// This keeps the cel edges intact as the vertex grid flexes.
int tunicMap() {
    Bitmap map(1536, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double a = (i + .5) * tau / map.w, t = (j + .5) / map.h, b = cos(a);
            V p = hem(a, t);
            double x = abs(p.x), y = p.y;
            double shade = smooth(.4, -.53, b) * .074 + smooth(.44, .03, abs(b)) * .55;
            auto fold = [&](double edge, double width, double weight = 1.) {
                shade = max(shade, smooth(-.64, .64, width - abs(edge)) * weight);
            };
            if (b > 0) {
                double h = y - 607;
                shade = max(shade, smooth(-.6, .6,
                                          min({h + 4 - .004 * sq(x - 107), x - 58 - .94 * h,
                                               173 - x - .09 * h, 126 - h})));
                fold(x - 125 + .79 * (y - 809), 16 * (1 - sq((y - 785) / 70)));
                fold(x - 116 - .23 * (y - 940), 18 * (1 - sq((y - 955) / 103)));
                fold(x - 167 - .058 * (y - 968), 10 * (1 - sq((y - 949) / 95)));
                if (p.x < 0)
                    fold(x - 40 + .017 * (y - 1078), 33 * (1 - sq((y - 1141) / 179)));
                else
                    fold(x - 162 + .27 * (y - 612), 5 * (1 - sq((y - 585) / 79)), .69);
            } else {
                fold(x - 144 + .27 * (y - 718), 12 * (1 - sq((y - 705) / 86)));
                fold(x - 125 + .42 * (y - 846), 16 * (1 - sq((y - 854) / 109)));
                fold(x - 57 - .12 * (y - 915), 26 * (1 - sq((y - 1054) / 189)));
            }
            V c = mix(sage, moss, sat(shade));
            map.set(i, j, c + V{2, 2, 2} * (sin(7 * a + t * 4) + .5 * sin(11 * a)));
        }
    return paint("Tunic folds", map);
}
int pantMap() {
    Bitmap map(768, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double a = (i + .5) * tau / map.w, t = (j + .5) / map.h, b = cos(a), f = sin(a),
                   y = mix(882., 1748 - 12 * b + 4 * sin(3 * a), t);
            double shade = max(smooth(-.28, -.94, f) * .7, smooth(1156 - 47 * f, 1150 - 47 * f, y));
            auto fold = [&](double edge, double width, double weight = 1.) {
                shade = max(shade, smooth(-.76, .76, width - abs(edge)) * weight);
            };
            fold(y - 1677 - 51 * abs(f + .18), 24 * (1 - sq(f / .96)));
            if (b > 0) {
                fold(74 * (f + .42) - .243 * (y - 1480), 15 * (1 - sq((y - 1489) / 119)));
                fold(74 * (f - .24) - .337 * (y - 1303), 11 * (1 - sq((y - 1309) / 74)));
                fold(74 * (f + .48) + .096 * (y - 1163), 8 * (1 - sq((y - 1140) / 139)));
            } else {
                fold(y - 1359 - 92 * f, 18 * (1 - sq((f - .08) / .88)));
                fold(y - 1410 + 51 * f, 12 * (1 - sq((f + .2) / .58)));
            }
            map.set(i, j, mix(coffee, dark, max(shade, smooth(.22, -.22, b) * .36)));
        }
    return paint("Trouser folds", map);
}
void top() {
    part("08 / Neck");
    Bitmap skinMap(512, 512);
    for (int j = 0; j < 512; j++)
        for (int i = 0; i < 512; i++) {
            double a = tau * (i + .5) / 512;
            V p = neck.point(a, 300 + 212 * (j + .5) / 512);
            double x = abs(p.x), line = 416 - .0145 * sq(x) + 2 * cos(a);
            V c = mix(warm, tanSkin, smooth(line, line + 1.5, p.y) * smooth(-.69, .12, cos(a)));
            if (cos(a) > 0) {
                double col = 441 - .147 * x + 4 * bell(x, 13, 8);
                c = mix(c, rgb(0xbd8062), .83 * bell(p.y, col, 1.19) * bell(x, 33, 21));
            }
            skinMap.set(i, j, c);
        }
    grid(
        paint("Under chin", skinMap), 64, 36,
        [](double u, double v) { return Pt(neck.point(tau * u, 300 + 212 * v), white, u, v); }, 1,
        outlineSkin, true);
    part("14 / Round neck tunic");
    grid(
        tunicMap(), 112, 90, [](double u, double t) { return Pt(hem(tau * u, t), white, u, t); }, 1, outline,
        true);
    grid(
        ends, 112, 5,
        [](double u, double v) {
            V p = hem(tau * u, 1);
            return Pt(p - unit(V{p.x, 0, p.z}) * v * 6 - Y * v * 13, moss);
        },
        1, {}, true);
    wire([](double u) { return hem(tau * u, 1); }, rgb(0x362b24), 1.5, 112, 0, Y);
    auto band = [](double u, double v) {
        double a = u * tau;
        return hem(a, .024 * v) + V{sin(a), -1, cos(a)} * 2;
    };
    grid(cloth, 88, 5, [&](double u, double v) { return Pt(band(u, v), sage * .96); }, 1, outline, true);
    for (double v : {0., 1.})
        wire([&](double u) { return band(u, v); }, rgb(0x443c2d), 1., 88, 0, Y);
    seatedHem();
}
void trousers() {
    part("17 / Loose trousers");
    int fabric = pantMap();
    static Profile leg{{882, 60, 100, -93, 76},   {966, 81, 110, -90, 85},   {1100, 91, 116, -96, 89},
                       {1200, 87, 122, -102, 91}, {1340, 80, 109, -93, 85},  {1460, 76, 102, -97, 86},
                       {1620, 71, 98, -103, 85},  {1692, 76, 100, -102, 85}, {1750, 69, 101, -93, 86}};
    for (int s : {-1, 1}) {
        auto at = [&](double a, double t) {
            double y = mix(882., 1748 - 12 * cos(a) + 4 * sin(3 * a), t);
            V p = leg.point(a, y, .911);
            double f = sin(a), b = cos(a);
            double d = 4 * sin(5 * a + y * .006) - 7 * bell(y, 1659 + 43 * f, 15) +
                       6 * bell(y, 1688 - 36 * f, 17) - 4 * bell(y, 1353 + 105 * f, 24);
            return reflectX(p + V{f, 0, b} * d, s);
        };
        grid(
            fabric, 64, 74, [&](double u, double v) { return Pt(at(tau * u, v), white, u, v); }, s, outline,
            true);
        wire([&](double u) { return at(tau * u, 1); }, dark, 1.6, 64, 0, Y);
    }
}
void shoes() {
    part("18 / Grey slip ons");
    for (int s : {-1, 1}) {
        auto at = [&](double a, double v, bool sole) {
            double b = spow(cos(a), .77), k = sin(a);
            double z = 55 + 145 * b, base = 1829 - 5 * pow(b, 6), rim = 1807 - 7 * b * b + 3 * sin(5 * a);
            double y = sole ? mix(rim, base, v) : mix(1697., rim, v);
            double c = sole ? 1 + .009 * sin(pi * v) - .052 * sq(v) : .57 + .41 * pow(sin(v * pi * .5), .64);
            if (!sole) {
                z = mix(7 + 77 * b, z, smooth(.11, .936, v));
                y += 25 * smooth(.25, .88, b) * sin(v * pi);
            }
            return V{s * (87 + z * .14 + c * spow(k, .83) * (66 + 5 * b)), y, z};
        };
        for (bool sole : {false, true}) {
            grid(
                leather, 56, 24,
                [&](double u, double v) {
                    double a = tau * u;
                    V p = at(a, v, sole);
                    V c = sole ? mix(rgb(0xdfd0c0), rgb(0xb9a393), smooth(.81, 1., v))
                               : mix(rgb(0x817671), rgb(0x615651), smooth(.4, -.2, cos(a)) + .17 * sin(a));
                    return Pt(p, c);
                },
                s, outline, true);
        }
        grid(
            ends, 56, 3,
            [&](double u, double v) {
                return Pt(mix(at(u * tau, 1, true), V{89. * s, 1830, 55}, v * .999), rgb(0xae9984));
            },
            s, {}, true);
        wire([&](double u) { return at(tau * u, 0, true); }, dark, 1.1, 56, 0, Y);
    }
}
} // namespace atelier::tokuda
