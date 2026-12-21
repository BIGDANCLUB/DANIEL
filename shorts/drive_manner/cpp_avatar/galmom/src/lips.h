#pragma once
#include "face.h"

namespace atelier::kirara {
struct Lip {
    double width, center, rise, gap, round, tilt, purse;
};
const map<string, Lip> lips{{"", {25.85, 395.86, 4.2, .062, .83, .73, .77}},
                            {"angry", {18.1, 396.46, -3.71, .08, .67, .45, .58}},
                            {"rant", {21.1, 400., -2.61, 34.3, .43, .0, 0}},
                            {"happy", {27.22, 394., 8.43, 22.42, .71, 4.42, .09}},
                            {"sad", {10.5, 396.9, -.69, .38, .68, 1.41, 2.65}},
                            {"relaxed", {12.7, 396., -1.5, 10.81, .62, -1.43, .21}},
                            {"surprised", {13.1, 395.9, .2, 26.8, .48, .0, .56}},
                            {"aa", {17.22, 394.4, .55, 24.6, .58, 0, .12}},
                            {"ih", {22.3, 395.21, 2.1, 6.46, .81, 0, .14}},
                            {"ou", {8.36, 395.48, -.23, 9.76, .48, 0, 2.39}},
                            {"ee", {20.24, 395.13, 2.52, 13.32, .72, 0, .21}},
                            {"oh", {12.1, 395.25, .49, 20.9, .51, 0, 1.33}}};
int tongue() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = 2. * (i + .5) / map.w - 1, y = (j + .5) / map.h;
            V c = mix(rgb(0x431425), rgb(0x913147), smooth(.02, .55, y));
            double line = .429 + .353 * x * x + .056 * bell(x, 0, .19);
            V pink = mix(rgb(0xed727c), rgb(0xffabba), smooth(.51, .986, y));
            pink = mix(pink, rgb(0xb5435e), .77 * bell(x, .013, .024) * bell(y, .504, .078));
            c = mix(c, pink, smooth(line - .012, line + .009, y));
            c += V{22, 13, 17} * bell(x, .212, .37) * bell(y, .77, .035);
            double teeth = .18 - .214 * sq(x) + .057 * bell(abs(x), .693, .087);
            c = mix(c, mix(rgb(0xfffcf6), rgb(0xc5bccb), smooth(.35, .97, abs(x))),
                    smooth(teeth + .011, teeth - .012, y));
            c = mix(c, rgb(0x461424), smooth(.905, 1, abs(x)) * .84);
            map.set(i, j, c);
        }
    return paint("Kirara | teeth and tongue", map);
}
void mouth() {
    part("25 / Berry gloss");
    vector<string> keys;
    for (auto &[k, f] : lips)
        if (!k.empty())
            keys.push_back(k);
    int inside = tongue();
    // Coordinates shared by the opening, upper / lower lipstick and ink.
    // Narrow closed strip retains its topology when opening into a vowel.
    for (int band : {0, 1, 2, 3, 4}) {
        poseGrid(
            band ? detail : inside, 56,
            band == 0   ? 13
            : band <= 2 ? 9
                        : 2,
            [&](double u, double v, const string &k) {
                const auto &f = lips.at(k);
                double t = -cos(pi * u), r = max(.0001, 1. - sq(t)), a = abs(t), bow = bell(t, 0, .153);
                double x = f.width * t, mid = f.center - f.rise * sq(t) - f.tilt * t + .75 * bow;
                double gap = f.gap * pow(r, f.round);
                if (k == "rant")
                    mid -= 3.1 * sq(a) + 1.6 * bell(a, .54, .29);
                double y = mid - .428 * gap;
                double off = 1.09 + f.purse * r;
                V c = white;
                if (!band) {
                    y += gap * v;
                    off += .65 * r;
                } else if (band <= 2) {
                    bool bottom = band == 2;
                    double h = (bottom ? 8.16 : 4.61) * pow(r, bottom ? 2.08 : 2.49);
                    h += bottom ? .68 * r : 1.13 * bell(a, .251, .157) * r;
                    h *= 1. - .27 * smooth(7, 27, f.gap);
                    y += bottom ? gap + .07 + v * h : .06 - (1 - v) * h;
                    double q = bottom ? v : 1 - v;
                    off += r * (2.92 + 2.53 * sin(pi * q) - 3.24 * q);
                    c = mix(rgb(0x780932), bottom ? rgb(0xee2968) : rgb(0xd0155a), smooth(.01, .36, q));
                    c = mix(c, rgb(0x93103b), .78 * smooth(.71, .996, q));
                    if (bottom) {
                        double shine = oval(t, v, -.177, .412 + t * .34, .123, .079);
                        c = mix(c, rgb(0xffeaf1), .97 * smooth(1.89, .25, shine));
                        c = mix(c, rgb(0xffc1d6), smooth(1.57, .06, oval(t, v, .166, .41, .124, .084)));
                    }
                } else {
                    double width = (.56 + .86 * pow(r, .32)) * (band == 4 ? .63 : 1);
                    y += (band == 4 ? gap : 0) + width * (v - .5);
                    off += .25 + 3.31 * r;
                    c = band == 4 ? rgb(0x751531) : rgb(0x330b1a);
                }
                return Pt(facePoint(x, y) + Z * off, c, (t + 1) * .5, v);
            },
            1, keys);
    }
    for (int s : {-1, 1})
        poseGrid(
            detail, 7, 4,
            [&](double u, double v, const string &k) {
                const auto &f = lips.at(k);
                double a = (u - .5) * 1.83,
                       y = f.center - f.rise - f.tilt * s + (v - .62) * 1.79 * pow(sin(pi * u), .59);
                return Pt(facePoint(s * f.width + a, y) + Z * 1.46, rgb(0x56212a));
            },
            1, keys);
}
} // namespace atelier::kirara
