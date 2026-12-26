#pragma once
#include "common.h"
namespace atelier::tokuda {
// A swept lock with a local surface frame. A tapered reflection runs along
// each ridge, broken by a smaller notch following the curl.
void curl(vector<V> path, vector<double> radii, V guide = Z, double aspect = .83, double light = 1) {
    auto point = [&](double t) { return spline(path, t); };
    auto at = [&](double a, double t) {
        V d = unit(point(min(1., t + .0001)) - point(max(0., t - .0001)));
        V x = unit(cross(d, guide)), z = cross(x, d);
        double r = max(.08, spline(radii, t));
        V n = x * sin(a) + z * cos(a);
        V p = point(t) + (x * sin(a) + z * (aspect * cos(a))) * r;
        double k = dot(n, unit({-.42, -.9, .52})) + .22 * sin(t * 5) - .16;
        V c = mix(rgb(0x3e2b25), rgb(0x593e35), smooth(-.31, -.09, k));
        c = mix(c, rgb(0x32201d), .57 * smooth(.71, 1, t));
        c += V{10, 7, 7} * k;
        if (light < .85)
            c = mix(c, rgb(0x64473b), .38 * smooth(.08, .91, dot(n, guide)) * smooth(.78, .62, t));
        return Pt(p, c * light);
    };
    grid(hair, 26, 34, [&](double u, double v) { return at(tau * u, v); }, 1, {1.41, 0x251a19}, true);
    if (light > .84)
        for (int j : {0, 1}) {
            grid(hair, 5, 25, [&](double u, double v) {
                double t = (j ? .34 : .19) + v * (j ? .32 : .39);
                double f = pow(sin(pi * v), .87);
                double a = -.31 + .34 * sin(4 * t) + j * .22 + (u - .5) * (j ? .27 : .54) * f;
                auto h = at(a, t);
                V p = h.p + unit(h.p - point(t)) * .64;
                return Pt(p, mix(h.c, rgb(0x956e60) * light, (j ? .56 : .89) * pow(f, .43)));
            });
        }
}
void perm() {
    part("04 / Perm foundation");
    // At the front this cap ends against the forehead. Its back drops to the nape.
    grid(
        hair, 84, 40,
        [](double u, double v) {
            double a = u * tau, b = cos(a), end = 2.84 - 1.77 * smooth(-.23, .75, b) + .063 * sin(7 * a);
            double t = mix(.001, end, v);
            V p = {105 * sin(t) * sin(a), 238 - 125 * cos(t), -4 + 137 * sin(t) * b};
            return Pt(p, mix(rgb(0x30211e), rgb(0x49322c), smooth(286, 134, p.y)));
        },
        1, outline, true);
    part("05 / Nape and crown");
    for (int i = 0; i < 9; i++) {
        double a = 1.52 + i * .405;
        V n{sin(a), 0, cos(a)}, d{cos(a), 0, -sin(a)};
        double y = 322 + 27 * max(.0, -cos(a)) + 6 * sin(i * 3.81);
        curl({n * 86 + Y * (y - 69) - d * 24, n * 86 + Y * (y - 37), n * 82 + Y * (y - 6) + d * 5,
              n * 57 + Y * y, n * 40 + Y * (y - 18) - d * 21},
             {7, 35, 39, 31, 1}, n, .83, .82);
    }
    for (int i = 0; i < 7; i++) {
        double a = 1.68 + i * .49;
        V n{sin(a), 0, cos(a)}, d{cos(a), 0, -sin(a)};
        double y = 272 + 13 * sin(i * 2.31);
        curl({n * 79 + Y * 165 + d * 12, n * 105 + Y * (y - 60) - d * 19, n * 113 + Y * (y - 9) - d * 3,
              n * 95 + Y * (y + 24) + d * 21, n * 83 + Y * y + d * 37},
             {7, 44, 40, 31, 2}, n, .84, .93);
    }
    for (int i = 0; i < 5; i++) {
        double a = 1.63 + i * .74;
        V n{sin(a), 0, cos(a)}, d{cos(a), 0, -sin(a)};
        curl({Y * 145 + d * 34, n * 63 + Y * 147 + d * 19, n * 96 + Y * 179 - d * 11,
              n * 106 + Y * 220 - d * 5, n * 101 + Y * 237 + d * 24, n * 70 + Y * 216 + d * 43},
             {8, 42, 43, 41, 28, 1}, n, .92, 1.);
    }
    // Counterturns over the crown; vary the overlap and the parting.
    curl({{-87, 209, -60},
          {-94, 236, -82},
          {-60, 269, -105},
          {-16, 296, -104},
          {19, 292, -110},
          {31, 268, -112},
          {29, 243, -97}},
         {3, 35, 37, 32, 29, 23, .3}, -Z, .96, .84);
    curl({{98, 211, -43}, {96, 247, -73}, {71, 275, -100}, {44, 280, -112}, {20, 267, -125}, {16, 245, -129}},
         {7, 32, 36, 30, 18, .2}, -Z, .94, .88);
    curl({{-56, 138, -58},
          {-66, 181, -99},
          {-38, 221, -127},
          {-4, 233, -136},
          {37, 215, -125},
          {60, 176, -105},
          {44, 155, -82}},
         {9, 33, 36, 36, 36, 25, .2}, -Z, .72, .99);
    curl({{10, 128, 17},
          {-11, 131, -55},
          {-32, 155, -104},
          {-17, 177, -130},
          {15, 176, -144},
          {32, 198, -144},
          {17, 223, -148},
          {-3, 227, -148}},
         {5, 31, 40, 42, 34, 22, 12, .1}, -Z, .82, 1.02);
    curl(
        {{43, 129, -43}, {45, 140, -79}, {29, 164, -116}, {2, 177, -141}, {-21, 195, -139}, {-11, 211, -145}},
        {3, 27, 29, 26, 16, .2}, -Z, .92);
    part("06 / Temple waves");
    for (int s : {-1, 1}) {
        auto lock = [&](vector<V> path, vector<double> r, double shade = 1., double aspect = .86) {
            for (auto &p : path) {
                p.x *= s;
                if (s > 0) {
                    p.y += 7;
                    p.z -= 4;
                }
            }
            curl(path, r, unit(V{.94 * s, 0, .34}), aspect, shade);
        };
        lock({{63, 193, 70}, {87, 232, 62}, {84, 261, 56}, {84, 288, 54}}, {5, 15, 12, .1}, .68);
        lock({{79, 199, -59}, {104, 245, -69}, {107, 282, -61}, {101, 299, -39}, {96, 294, -13}},
             {8, 37, 37, 28, .1}, .87);
        lock({{49, 243, -86},
              {98, 238, -88},
              {123, 251, -64},
              {131, 272, -25},
              {124, 298, -20},
              {107, 297, -44}},
             {5, 30, 31, 32, 21, .1}, .97);
        lock({{76, 185, 81},
              {98, 216, 76},
              {118, 239, 53},
              {128, 257, 22},
              {125, 273, 3},
              {115, 289, 3},
              {108, 290, 11}},
             {6, 31, 30, 26, 24, 15, .1}, .98);
        lock({{36, 138, 63},
              {91, 159, 62},
              {113, 192, 77},
              {119, 213, 49},
              {125, 211, 17},
              {120, 195, -2},
              {106, 178, -15}},
             {10, 36, 37, 34, 29, 18, .3}, 1.01);
        lock({{27, 123, -37},
              {64, 142, -61},
              {91, 168, -50},
              {110, 195, -39},
              {122, 226, -50},
              {126, 235, -75},
              {121, 230, -89}},
             {5, 30, 33, 33, 29, 16, .1}, .98);
    }
    part("07 / Swept fringe");
    curl({{9, 178, 103},
          {24, 155, 110},
          {14, 127, 82},
          {-25, 126, 82},
          {-60, 153, 95},
          {-81, 189, 82},
          {-106, 204, 69},
          {-124, 182, 51}},
         {11, 19, 29, 35, 35, 33, 19, .1}, Z, 1.08);
    curl({{8, 169, 121},
          {-4, 142, 118},
          {-34, 149, 111},
          {-55, 180, 105},
          {-77, 195, 103},
          {-98, 211, 78},
          {-106, 192, 61}},
         {9, 22, 28, 25, 20, 17, .2}, Z, .94);
    curl({{16, 173, 112},
          {12, 149, 127},
          {-6, 143, 138},
          {-23, 151, 136},
          {-28, 182, 146},
          {-36, 201, 148},
          {-48, 202, 139}},
         {6, 17, 18, 14, 10, 6, .1}, Z, .91);
    curl({{10, 170, 118}, {35, 157, 109}, {61, 163, 112}, {77, 184, 99}, {92, 211, 86}, {110, 223, 77}},
         {8, 20, 21, 19, 13, .2}, Z);
    curl({{-32, 118, 56}, {-60, 133, 95}, {-74, 170, 107}, {-86, 185, 89}, {-97, 192, 59}, {-103, 173, 40}},
         {3, 24, 29, 28, 19, .1}, unit(V{-.68, 0, .74}));
    for (auto &part : parts)
        if (stoi(part.name) >= 4 && stoi(part.name) <= 7)
            for (auto &[mat, m] : part.primitives)
                for (auto &v : m.pts) {
                    V p = v.p;
                    if (stoi(part.name) <= 5) {
                        double mask =
                            smooth(67, 91, abs(p.x)) * smooth(226, 277, p.y) * smooth(354, 321, p.y);
                        v.p.z -= mask * 74 * smooth(-103, 43, p.z);
                    }
                    v.p.x *= .948;
                    if (p.z < 0)
                        v.p.z *= 1 - .145 * smooth(-10, -140, p.z);
                    if (stoi(part.name) == 5 && mat == hair && p.y > 303)
                        v.c = mix(v.c, rgb(0x3b2925), .33 * smooth(302, 323, p.y));
                    if (stoi(part.name) == 7)
                        v.p.z -= smooth(107, 145, p.z) * (4 + 21 * smooth(152, 205, p.y));
                }
}
} // namespace atelier::tokuda
