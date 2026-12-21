#pragma once
#include "common.h"
namespace atelier::kirara {
const Profile jacket{{478, 105, 91, -81},   {495, 148, 116, -103}, {530, 169, 134, -114}, {565, 172, 158, -117},
                     {598, 170, 177, -115}, {625, 169, 175, -112}, {674, 165, 159, -104}, {726, 159, 152, -99},
                     {806, 167, 154, -98},  {860, 183, 155, -106}, {890, 191, 161, -127}, {912, 185, 161, -129},
                     {922, 181, 161, -128}, {940, 182, 163, -129}, {967, 182, 163, -131}};
const Curve opening{{478, 76}, {500, 81}, {530, 87},  {572, 95}, {625, 96},
                    {716, 88}, {770, 90}, {900, 103}, {967, 108}};
struct Jacket {
    V at(int s, double u, double y, double lift = 0) const {
        double a = mix(asin(opening(y) / jacket.w(y)), pi, u);
        V p = jacket.point(a, y);
        double back = smooth(.07, -.97, cos(a));
        double fold = 5.6 * bell(y, 913. - .25 * p.x, 11) - 3.5 * bell(y, 895. - .21 * p.x, 8);
        double underarm = -9.6 * bell(y, 710 + 74 * (a - 1.27), 18) * bell(a, 1.26, .46);
        double fall = bell(a, .88, .23) * sin(.032 * y) * 2.2 * bell(y, 766, 164);
        double r = lift + (fold + underarm + fall) * smooth(920, 890, y);
        p += V{sin(a), 0, cos(a)} * r;
        p.z += smooth(.56, 0., u) * (9 + 17 * smooth(888, 964, y));
        p.y -= back * 46 * smooth(634, 975, y);
        p.x *= s;
        return p;
    }
    V shade(double u, double y, double side) const {
        V p = at(1, u, y);
        double x = p.x, z = p.z;
        V c = mix(rose, petal, .68 * smooth(.21, .34, u) * smooth(.65, .42, u));
        c = mix(c, rgb(0xffcee2), .65 * bell(u, .127, .09));
        V dark = rgb(0xb86889);
        auto fold = [&](double d, double w, double opacity) {
            c = mix(c, dark, opacity * smooth(.86, -.83, abs(d) - max(-1., w)));
        };
        if (z > 0) {
            fold(y - 727 + 1.68 * (x - 154), 23 * (1 - sq((x - 163) / 24.)), .76);
            fold(y - 675 - 2.65 * (x - 142), 32 * (1 - sq((x - 148) / 24.)), .69);
            fold(y - 910 - .4 * (x - 138), 6. * (1 - sq((x - 142) / 39.)), .56);
            fold(y - 874 - 2. * (x - 132), 7.3 * (1 - sq((x - 141) / 21.)), .64);
        } else {
            fold(y - 706 + .641 * x, 34 * (1 - sq(x / 132.)), .7);
            fold(y - 814 + .0093 * sq(x + side * 18), 16. * (1 - sq(x / 91.)), .69);
            fold(y - 906 + .139 * x - 22 * bell(x, 142, 32), 10. * (1 - sq((x - 99) / 87.)), .82);
            fold(y - 766 + 2.1 * (x - 139), 27 * (1. - sq((x - 147) / 23.)), .57);
        }
        return c;
    }
    int fabric() {
        Bitmap b(1024, 1024);
        for (int y = 0; y < b.h; y++)
            for (int i = 0; i < b.w; i++) {
                double u = (i + .5) / b.w;
                b.set(i, y, shade(u, 478 + 443 * (y + .5) / b.h, 1));
            }
        return paint("Rose cotton | folds", b, true);
    }
    void half(int s, int pink) {
        // Split at the elastic seam so the rib stays white at grazing angles.
        grid(pink, 52, 48,
             [&](double u, double v) {
                 double y = mix(478., 921., v);
                 return Pt(at(s, u, y), white, u, v);
             },
             s, {1.16, 0x4e273e});
        grid(ends, 208, 5,
             [&](double u, double v) {
                 V p = at(s, u, mix(921., 966., v), 1.96 * sin(v * pi));
                 V c = mix(milk, rgb(0xbeb2bf), .68 * pow(.5 + .5 * cos(u * tau * 69.), 7));
                 return Pt(p, c * (.97 + .03 * v));
             },
             s, {1.34, 0x392937});
        for (double y : {921., 966.}) {
            wire([&](double t) { return at(s, t, y, 1.1); }, liner, y == 921 ? .88 : 1.27, 56, 0, Y);
        }
        // Zipper tape and piping down the unfastened front.
        grid(
            ends, 5, 64,
            [&](double u, double v) {
                V p = at(s, .024 * u, 478 + 488 * v, 3.4);
                p.x -= 3.7 * s;
                p.z += 4;
                return Pt(p, mix(rgb(0xec86ac), rgb(0xffb8d0), u));
            },
            s, stitch);
        for (double edge : {0., .024}) {
            wire([&](double t) { return at(s, edge, 478 + 488 * t, 3.84) - X * (3.7 * s) + Z * 4; },
                 edge == 0 ? rgb(0x462232) : rgb(0xa24a6f), edge == 0 ? 1.39 : .84, 66);
        }
        // Slanted, raised welt pockets.
        auto pocket = [&](double u, double v) {
            double y = 791 + 86 * v + 7 * u;
            return at(s, .062 + .168 * v - .038 * u, y, 3.3 + 3.1 * sin(pi * u));
        };
        grid(
            ends, 6, 20,
            [&](double u, double v) {
                return Pt(pocket(u, v), mix(rgb(0xffbed6), rgb(0xe68ead), smooth(.17, .91, u)));
            },
            -s, stitch);
        for (double u : {0., 1.})
            wire([&](double t) { return pocket(u, t); }, rgb(0x803954), .97, 24);
        for (double v : {0., 1.})
            wire([&](double t) { return pocket(t, v); }, rgb(0x803954), .93, 5);
    }
    void hood(int s) {
        // A folded hood with a separate lining, V point, and rolled pink lip.
        // Paths share knots at the collar, shoulder, centre back and opening.
        vector<V> collar{{95, 588, 161}, {86, 529, 94},  {72, 482, 36},
                         {66, 470, -39}, {53, 477, -67}, {0, 482, -78}};
        vector<V> lining{{95, 588, 161},  {97, 509, 113},  {125, 455, 36},
                         {134, 462, -62}, {89, 485, -119}, {0, 505, -146}};
        vector<V> fold{{95, 588, 161},  {109, 536, 129},  {146, 495, 44},
                       {158, 498, -69}, {111, 534, -125}, {0, 562, -155}};
        vector<V> lip{{95, 588, 161},  {121, 544, 127},  {161, 496, 47},
                      {174, 516, -71}, {124, 555, -132}, {0, 586, -161}};
        vector<V> end{{95, 588, 161},  {125, 564, 122},  {158, 533, 37},
                      {165, 553, -72}, {117, 597, -120}, {0, 676, -119}};
        vector<V> tuck{{95, 588, 151},  {113, 579, 92},  {137, 574, 23},
                       {151, 586, -40}, {108, 610, -83}, {0, 632, -83}};
        auto shape = [&](double u, double v) {
            vector<V> row;
            for (auto path : {&collar, &lining, &fold, &lip, &end, &tuck})
                row.push_back(spline(*path, u));
            return reflectX(spline(row, v), s);
        };
        for (int layer : {0, 1}) {
            grid(ends, 36, layer ? 18 : 12,
                 [&](double u, double v) {
                     double k = layer ? .4 + .6 * v : .4 * v;
                     V c = mix(rgb(0xd7c4f9), rgb(0xa087c6),
                               .88 * smooth(.75, .985, v) + .68 * smooth(.38, .01, v));
                     if (layer) {
                         double seam = .55 - .17 * sq(sin(pi * u));
                         double f = smooth(seam - .09, seam, v) * smooth(seam + .18, seam + .033, v);
                         c = mix(rose, petal, .89 * f * smooth(.39, .89, u) + .79 * smooth(.66, .945, v));
                     }
                     return Pt(shape(u, k), c);
                 },
                 s, {1.46, 0x42263a});
        }
        for (double v : {.195, .40, .795}) {
            wire([&](double u) { return shape(u, v); }, v == .195 ? rgb(0x5a3863) : liner, 1.21, 52, 0, Y);
        }
    }
    void make() {
        part("14 / Pink hoodie and lilac lining");
        int pink = fabric();
        for (int s : {-1, 1}) {
            half(s, pink);
            hood(s);
        }
    }
};
} // namespace atelier::kirara
