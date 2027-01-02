#pragma once
namespace atelier {
const V snow = rgb(0xf3eff7), carbon = rgb(0x35343c), dusk = rgb(0x17151e);
const Line hem(.92, 0x17141e);
const Profile jersey{{174, 65, 62, -60},   {184, 67, 65, -59},   {204, 68, 67, -58},   {211, 79, 70, -60},
                     {227, 121, 77, -65},  {245, 146, 86, -68},  {275, 149, 96, -69},  {304, 139, 101, -68},
                     {342, 127, 105, -65}, {382, 119, 103, -65}, {426, 115, 106, -63}, {462, 118, 110, -65},
                     {498, 123, 113, -62}, {521, 124, 111, -61}, {535, 120, 111, -60}, {542, 114, 111, -60},
                     {550, 116, 111, -60}, {582, 118, 113, -60}};
const Curve opening{{174, 44}, {212, 36}, {259, 18}, {300, 1}, {307, 0}, {582, 0}};
#include "textile.h"
V fibre(V base, double light) {
    V shadow = base.x > 120 ? rgb(0xb8b4c6) : rgb(0x15151c);
    return mix(shadow, base, sat(light));
}
int weave() {
    Bitmap m(256, 256);
    for (int i = 0; i < 256; i++)
        for (int j = 0; j < 256; j++) {
            double a = i * tau / 8., b = j * tau / 8.;
            double v = 247 + 4 * sin(a + .58 * sin(b)) + 3 * cos(2 * b) + 4 * (rnd(256 * j + i) - .5);
            m.set(i, j, {v, v, v});
        }
    return paint("Sorikomi | interlock knit", m);
}
void necklace() {
    part("08 / Neck chest and clavicles");
    auto at = [](double u, double v) {
        V p = throat.point(tau * (u - .5), 145 + 189 * v, .91);
        p.y -= 31 * smooth(250, 145, p.y);
        p.z -= 10.05 * smooth(129, 161, p.y) * smooth(215, 160, p.y) * smooth(10, -39, p.z);
        p.x *= 1 - .16 * smooth(166, 127, p.y) * smooth(20, -26, p.z);
        return p;
    };
    Bitmap cast(1024, 512);
    for (int i = 0; i < cast.w; i++)
        for (int j = 0; j < cast.h; j++) {
            V p = at((i + .5) / cast.w, (j + .5) / cast.h);
            double y = p.y, x = abs(p.x);
            double plane = 203 - .61 * sqrt(121 + x * x) - .54 * (54 - p.z);
            double shadow = max(.88 * smooth(plane + 1.2, plane - .7, y),
                                .34 * bell(x, 38 - .4 * (y - 174), 6) * smooth(240, 205, y));
            shadow *= smooth(-36, 25, p.z);
            cast.set(i, j, mix(beige, shade, shadow));
        }
    grid(
        paint("Neck skin", cast), 64, 42, [&](double u, double v) { return Pt(at(u, v), white, u, v); }, 1,
        {.89, 0x492923}, true);
    for (int s : {-1, 1}) {
        grid(
            ends, 16, 4,
            [&](double t, double u) {
                double y = 175 + 69 * t;
                double x = 36 - 29 * t + sin(pi * t) * 8 * u;
                return Pt(onFront(throat, x * s, y, .91) + Z * .85, mix(shade, beige, u * .59));
            },
            s);
        wire(
            [&](double t) {
                return onFront(throat, s * (2 + 36 * t), 246 - 6 * sin(t * 1.7), .91) + Z * .97;
            },
            rgb(0xa8684a), .74, 22, .998, Y);
    }
    part("09 / Silver curb chain");
    auto point = [](double u) {
        double x = 42 * u, y = 254 - 27 * u * u;
        return onFront(throat, x, y, .91) + Z * 3.6;
    };
    for (int k = -11; k <= 11; k++) {
        double u = k * .09;
        V center = point(u), ax = unit(point(u + .01) - point(u - .01)), side = unit(cross(Z, ax)),
          n = cross(ax, side);
        V b = side * .69 + n * (k % 2 ? .724 : -.724);
        sweep(
            metal, 8, 16,
            [&](double t) { return center + ax * (3.6 * cos(tau * t)) + b * (2.26 * sin(tau * t)); },
            [](double) { return .92; },
            [](V n, double) { return mix(rgb(0x544e58), white, smooth(-.66, .34, n.z - n.y)); },
            cross(ax, b), 1, {.36, 0x292633});
    }
}
V frontSeam(double a, double y, double offset = 0) {
    V p = jersey.point(a, y, .92);
    double x = abs(p.x);
    double fold = 2.8 * bell(y, 480 + .32 * x, 9) - 1.3 * bell(y, 492 + .32 * x, 7) +
                  2.1 * bell(y, 414 - .35 * x, 9) + 1.4 * bell(y, 528 - .12 * x, 6);
    p.y += (11 * cos(a) + 11) * smooth(248, 174, y);
    return p + V{sin(a), 0, cos(a)} * (fold + offset);
}
double zipAngle(double y) { return fromX(jersey, opening(y), y, .92); }
void jacket(int mat) {
    part("10 / Raglan jacket and stand collar");
    for (int s : {1, -1}) {
        auto panel = [&](double u, double v, int section) {
            double y = mix(174., 582., v), start = zipAngle(y);
            double edge = .68 + .24 * smooth(240, 335, y) + .045 * sin(.05 * y);
            if (y < 240)
                edge = mix(start + .244, edge, smooth(206, 240, y));
            double a = section == 0   ? mix(start, edge, u)
                       : section == 1 ? mix(edge, pi - edge, u)
                                      : mix(pi - edge, pi, u);
            V p = frontSeam(a, y);
            V col = section == 1 ? carbon : snow;
            if (y < 210 && section != 0)
                col = carbon;
            if (y >= 548)
                col = carbon;
            double l = 1.04 - .10 * pow(sin(a), 4);
            if (y >= 548)
                l -= .22 * pow(cos(a * 27), 12);
            return Pt(reflectX(p, s), fibre(col, l), a / pi, v);
        };
        for (int k = 0; k < 3; k++)
            grid(mat, k == 1 ? 24 : 26, 95, [&](double u, double v) { return panel(u, v, k); }, s, hem);
        auto zip = [&](double y, double dx, double z) {
            return reflectX(frontSeam(zipAngle(y) + dx / jersey.w(y), y, z), s);
        };
        wire([&](double t) { return zip(174 + 408 * t, 1.8, 1.25); }, dusk, 1.56, 80, 0, X);
        wire([&](double t) { return zip(174 + 408 * t, 1.65, 2.45); }, rgb(0xada9af), .67, 80, 0, X);
        for (int i = 0; i < 133; i++) {
            double y = 176 + 3.03 * i;
            wire([&](double t) { return zip(y, .38 + 2.48 * t, 3.05); }, rgb(0x625f69), .48, 2, 0, Y);
        }
        auto rim = [&](double t) { return mix(zipAngle(174), pi, t); };
        grid(
            ends, 48, 7,
            [&](double u, double v) {
                return Pt(reflectX(frontSeam(rim(u), 174 + 45 * v, -1 - 4 * v), s),
                          fibre(snow, .7 - .7 * v));
            },
            -s);
        wire([&](double t) { return reflectX(frontSeam(rim(t), 174, 0), s); }, snow, 1.82, 48, 0, Y);
        for (double y : {208., 546., 581.})
            wire([&](double t) { return reflectX(frontSeam(mix(zipAngle(y), pi, t), y, .72), s); }, dusk,
                 .88, 64, 0, Y);
        for (int k : {0, 2})
            for (int j = 12; j < 160; j++) {
                double u = k == 0 ? .987 : .013;
                wire(
                    [&](double t) {
                        auto pt = panel(u, (j + .65 * t) / 160., k);
                        return pt.p + V{.69 * s, 0, k ? -.84 : .84};
                    },
                    rgb(0xb8b6c2), .25, 2, 0, X);
            }
    }
    V hook = frontSeam(0, 302, 4);
    ell(metal, hook, {4, 5, 2.3}, rgb(0xc5c5ce), 14, 8, hem);
    wire([&](double t) { return hook + V{.5 * t, 16 * t, 2 + 5 * t}; }, rgb(0x7f7e89), 3.05, 7, 0, X);
    wire([&](double t) { return hook + V{.5 * t, 15 * t, 4.8 + 5 * t}; }, rgb(0xe7e8f3), 1.4, 7, 0, X);
}
void sleeves(int mat) {
    part("11 / Two tone sleeves");
    static Curve radius{{90, 5},   {111, 31}, {133, 46}, {151, 48}, {174, 47}, {196, 42},
                        {234, 38}, {289, 36}, {305, 37}, {321, 34}, {335, 36}, {401, 32},
                        {421, 34}, {430, 31}, {434, 24}, {459, 23}, {463, 20}};
    for (int s : {1, -1}) {
        auto point = [&](double a, double x, double lift = 0) {
            double b = sin(a), f = cos(a);
            double fold = 2.2 * bell(x, 292 - 20 * b, 6) - 2.05 * bell(x, 301 - 18 * b, 5) +
                          2.1 * bell(x, 410 + 16 * b, 7);
            double r = radius(x) + lift + fold;
            return reflectX({x, 270 - r * b, axisZ + (r + 6 + 7 * bell(x, 144, 54)) * f}, s);
        };
        for (int k : {0, 1}) {
            grid(
                mat, 32, 84,
                [&](double u, double v) {
                    double x = 90 + 373 * v;
                    double edge = -.06 + .14 * sin(pi * v) - .95 * smooth(223, 141, x);
                    double a = k ? mix(pi - edge, tau + edge, u) : mix(edge, pi - edge, u), t = sin(a);
                    double l =
                        .84 + .16 * t - .46 * bell(x, 307 - 18 * t, 7) - .61 * bell(x, 421 + 16 * t, 6);
                    if (x > 433)
                        l -= .21 * pow(sin(18 * a), 8);
                    return Pt(point(a, x), fibre(k && x < 434 ? snow : carbon, l), a * 1.23, x / 39);
                },
                s, hem);
        }
        for (double x : {433., 461.})
            wire([&](double t) { return point(t * tau, x, .5); }, dusk, .95, 48, 0, X);
        grid(ends, 40, 3, [&](double u, double v) { return Pt(point(tau * u, 463., -13 * v), dusk); }, s);
    }
}
void pants(int mat) {
    part("17 / Joggers");
    for (int s : {1, -1}) {
        auto point = [&](double u, double y) {
            V p = trousers::panel(u, y);
            p.x *= .868;
            p.z *= .88;
            double a = tau * u - pi * .5;
            p += V{sin(a), 0, cos(a)} * ((7 + 4 * bell(y, 1096, 40)) * smooth(691, 806, y));
            return reflectX(p, s);
        };
        for (int k = 0; k < 3; k++) {
            double e[] = {0, .377, .623, 1};
            grid(
                mat, k == 1 ? 12 : 30, 91,
                [&](double u, double v) {
                    double t = mix(e[k], e[k + 1], u), y = 560 + 595 * v, a = tau * t - pi * .5;
                    double b = sin(a), f = cos(a);
                    double l = .99 + .035 * b + .035 * f - .62 * bell(y, 887 - 23 * b, 12) -
                               .63 * bell(y, 1113 - 16 * b, 11) -
                               .81 * bell(y, 665 - 47 * b, 10) * smooth(.48, -.3, b) -
                               .52 * bell(y, 710 + 68 * b, 11) * smooth(.35, -.9, b);
                    return Pt(point(t, y), fibre(k == 1 ? snow : carbon, l), t, v);
                },
                s, hem);
        }
        wire([&](double t) { return point(t, 1155); }, dusk, 1.12, 56, 0, Y);
        grid(
            ends, 50, 4,
            [&](double u, double v) {
                return Pt(mix(point(u, 1155), V{96. * s, 1141, 11}, .65 * v), dusk);
            },
            s);
    }
}
void tracksuit() {
    int mat = weave();
    necklace();
    jacket(fabricMap(false));
    sleeves(mat);
    pants(fabricMap(true));
}
} // namespace atelier
