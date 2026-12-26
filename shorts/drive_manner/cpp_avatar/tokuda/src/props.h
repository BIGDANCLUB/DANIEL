#pragma once
#include "common.h"
namespace atelier::tokuda {
// Rigid props use their own local origin at the grip, still in drawing units.
void plate(V center, V r, V color, double round = .19, double rim = .74, double theta = 0) {
    auto point = [&](double a, double z, double w) {
        double x = spow(sin(a), round) * r.x * w, y = -spow(cos(a), round) * r.y * w;
        return center + V{x * cos(theta) - y * sin(theta), y * cos(theta) + x * sin(theta), z * r.z};
    };
    grid(
        ends, 48, 5,
        [&](double u, double v) {
            return Pt(point(tau * u, 2 * v - 1, 1 - .018 * sq(2 * v - 1)),
                      mix(color, white, .21 * bell(v, .22, .17)));
        },
        1, {rim, 0x322e32}, true);
    for (int s : {-1, 1})
        grid(
            ends, 48, 3,
            [&](double u, double v) { return Pt(point(tau * u, s, .982 * (1 - v * .9999)), color); }, s, {},
            true);
}
void bag() {
    part("30 / Bag");
    auto p = [](double a, double t) {
        double x = spow(sin(a), .48), b = spow(cos(a), .55);
        double w = 147 + 21 * sin(pi * t) - 8 * t - 11 * pow(t, 10);
        double z = 56 + 20 * sin(pi * t) + sin(a * 8 + t * 6) * 6 * t;
        double y = 186 + 334 * t + 5 * sin(a * 4) + 8 * (1 - x * x);
        return V{w * x, y, z * b};
    };
    grid(
        ends, 72, 40,
        [&](double u, double t) {
            double a = tau * u;
            V q = p(a, t);
            double fold = abs(q.x) - 85 - 41 * sin(3 * t);
            V c = mix(rgb(0xf5e5cc), rgb(0xd8b995),
                      max(smooth(.58, .13, abs(cos(a))), smooth(0, 5, 22 * sin(t * pi) - abs(fold))));
            return Pt(q, c);
        },
        1, {1.54, 0x664d38}, true);
    grid(
        ends, 72, 5,
        [&](double u, double v) { return Pt(mix(p(u * tau, 1), Y * 531, v * .999), rgb(0xd8be9e)); }, 1, {},
        true);
    for (double t : {.0, .093, .991})
        wire([&](double u) { return p(u * tau, t); }, rgb(0x937658), 1.05, 72, 0, Y);
    for (int s : {1, -1}) {
        vector<V> path{{-88, 218, s * 59.}, {-79, 143, s * 57.}, {-59, 25, s * 40.},
                       {-39, -9, s * 26.},  {0, -18, s * 18.},   {39, -9, s * 26.},
                       {59, 25, s * 40.},   {79, 143, s * 57.},  {88, 218, s * 59.}};
        sweep(
            cloth, 12, 56, [&](double t) { return spline(path, t); }, [](double) { return 11.; },
            [](V n, double) { return mix(rgb(0xd9b896), rgb(0xf5e4c7), smooth(-.18, .65, abs(n.z))); }, Z,
            .19, {1., 0x71563f});
        for (int k : {-1, 1})
            for (int i : {-1, 1})
                stroke({{k * 81. + i * 9, 193, s * 61.},
                        {k * 81., 207, s * 62.},
                        {k * 81. - i * 9, 221, s * 62.}},
                       rgb(0xb39474), .62, 8, 0, X);
    }
}
void goods() {
    bag();
    part("31 / Phone");
    plate({0, 0, 0}, {42, 84, 5.4}, rgb(0x3c3b42), .18, 1.12);
    plate({0, 0, -5.4}, {39, 80, .6}, rgb(0x202532), .17, .31);
    for (int j : {0, 1}) {
        V c = {-24., -65. + 21 * j, 6};
        ell(leather, c, {10., 10., 2.6}, rgb(0x88868a), 24, 10, {.7, 0x17161c});
        ell(leather, c + Z * 1.4, {8.1, 8.1, 2.}, rgb(0x131319), 24, 10);
        ell(leather, c + V{-2, -2, 3.}, {2, 1.45, .7}, rgb(0x696884));
    }
    plate({42, -25, 0}, {1.12, 12, 2.4}, rgb(0x56525c));
    part("32 / Receipts");
    for (int i = -2; i <= 2; i++) {
        double a = i * .255;
        auto q = [&](double x, double y, double z = 0.) {
            return V{x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), i * 2. + z + .00026 * y * y};
        };
        grid(ends, 10, 26, [&](double u, double v) {
            return Pt(q(62 * (u - .5), -202 + 229 * v), mix(rgb(0xfffcf6), rgb(0xe4ded3), v * .65));
        });
        for (int s : {-1, 1}) {
            wire([&](double t) { return q(31. * s, 27 - 229 * t); }, rgb(0x574e48), .74, 16);
            wire([&](double t) { return q(62 * t - 31, s == 1 ? -202 : 27); }, rgb(0x574e48), .74, 8);
        }
        for (int j = 0; j < 11; j++) {
            double y = -187 + j * 13, w = j % 3 == 1 ? 32 : 43;
            grid(ends, 6, 2,
                 [&](double u, double v) { return Pt(q(w * (u - .5), y + v * 2.4, .34), rgb(0xb9b6b0)); });
        }
    }
    part("33 / Ticket");
    plate({0, 0, 0}, {48, 29, .46}, rgb(0xffedbb), .13, .52);
    plate({0, -15, .67}, {47, 4, .27}, rgb(0x997645), .08, 0);
    part("34 / Gum");
    plate({}, {35, 14, 8.2}, rgb(0x8dc9b8), .094, .92);
    plate({28, 0, 0}, {5.7, 14.2, 8.4}, rgb(0xcfe9df), .1, .39);
    part("35 / Sprouts");
    int film = paint("Clear film", true);
    auto sachet = [](double u, double v) {
        double a = u * tau;
        return V{(87 + 10 * sin(pi * v) + 2.8 * sin(12 * v)) * spow(sin(a), .68), 264 * (v - .5),
                 spow(cos(a), .77) * (2 + 45 * pow(sin(v * pi), .64) + 1.5 * sin(19 * a))};
    };
    grid(
        film, 52, 34,
        [&](double u, double v) {
            V p = sachet(u, v);
            return Pt(p, mix(rgb(0xc3d6e3), white, smooth(0, 1, sin(9 * u * tau))));
        },
        1, {}, true);
    for (double v : {.005, .051, .95, .995})
        wire([&](double u) { return sachet(u, v); }, rgb(0x98a3a8), .89, 52, 0, Y);
    for (int i = 0; i < 117; i++) {
        double x = (rnd(20 * i) - .5) * 125, y = (rnd(20 * i + 1) - .5) * 148,
               z = (rnd(20 * i + 2) - .5) * 52;
        double a = rnd(20 * i + 4) * tau;
        V n{sin(a), cos(a), .04}, d{cos(a), -sin(a), .15};
        V c{x, y, z}, seed = c + n * 30;
        vector<V> path{c - n * 32, c - n * 9 + d * (rnd(20 * i + 3) * 21 - 10), c + n * 14, seed};
        sweep(
            leather, 6, 8, [&](double t) { return spline(path, t); },
            [](double t) { return 1. + 2.6 * sin(pi * t * .68); },
            [](V n, double) { return mix(rgb(0xcbb893), rgb(0xfffae1), smooth(-.4, .25, n.z)); }, Z);
        ell(leather, seed, {4.4, 5.7, 4.6}, rgb(0xe3cc75), 8, 6, {.41, 0x9d8248});
    }
    part("36 / Candy");
    ell(leather, {}, {13, 13, 13}, rgb(0xf29370), 26, 16, {.69, 0x934838});
    for (int s : {-1, 1})
        grid(
            ends, 28, 8,
            [&](double u, double v) {
                double a = tau * u + v * 1.17, r = (4 + 7 * v) * (1 + .15 * cos(6 * a));
                return Pt({s * (11 + 15 * v), r * sin(a), r * cos(a)},
                          mix(rgb(0xe27263), rgb(0xffd4a5), .53 + .41 * cos(6 * a)));
            },
            s, {.52, 0xa04846}, true);
}
} // namespace atelier::tokuda
