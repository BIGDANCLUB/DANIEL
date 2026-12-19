#pragma once
#include "face.h"
#include "../src/features.h"

namespace atelier::v2 {
// Keep his hazel eyes. Use v4's dark rim, two iris values, a pool of
// reflected light and two different highlights in the same image space.
int irisAtlas() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = 2 * (i + .5) / map.w - 1, y = 2 * (j + .5) / map.h - 1;
            double r = hypot(x, y), a = atan2(y, x), band = y + .23 * x * x;
            V c = mix(rgb(0x1e1925), rgb(0x654b47), smooth(-.27, .4, band));
            c = mix(c, rgb(0x9a7461), .94 * smooth(.11, .47, band));
            c = mix(c, rgb(0xc6a183), .9 * smooth(.465, .59, band));
            double ray = .43 * sin(42 * a + .6) + .36 * sin(22 * a + 2.5) + .21 * sin(93 * a);
            c += V{28, 25, 19} * (ray * bell(r, .66, .179) * smooth(.012, .49, y));
            double pupil = oval(x, y, 0., -.033, .342, .42);
            c += V{43, 37, 36} * bell(pupil, 1.03, .11) * smooth(-.15, .39, y);
            c = mix(c, mix(rgb(0x191520), rgb(0x473536), smooth(-.15, .51, y)), smooth(1.04, .95, pupil));
            c = mix(c, mix(rgb(0x1b1520), rgb(0x513d3b), smooth(.28, .92, y)), smooth(.82, .929, r));
            c += V{31, 25, 21} * bell(r, .96, .026) * smooth(.27, .75, y);
            c = mix(c, rgb(0xffe0bd), .42 * bell(y, .695, .105) * bell(x, 0, .49));
            c = mix(c, rgb(0xffebd1), .74 * smooth(1.08, .87, oval(x, y, -.113, .638, .21, .096)));
            double key = oval(x, y, -.454, -.243, .162, .151);
            double fill = oval(x, y, .448, -.228 + .29 * (x - .46), .124, .085);
            c += V{68, 71, 89} * (bell(key, 0, 1.49) + .67 * bell(fill, 0, 1.47));
            c = mix(c, rgb(0xfffdfa), smooth(1.069, .89, key));
            c = mix(c, rgb(0xe7efff), smooth(1.12, .82, fill));
            c = mix(c, rgb(0xfffcff), smooth(1.13, .78, oval(x, y, -.179, -.038, .049, .043)));
            c += V{63, 69, 77} * bell(x, .593, .067) * bell(y, .277, .122);
            c = mix(c, rgb(0xe3eeff), .77 * smooth(1.3, .71, oval(x, y, .557, .367, .06, .052)));
            c = mix(c, rgb(0xd7e3fd), .66 * smooth(1.1, .69, oval(x, y, -.694, .217, .044, .08)));
            map.set(i, j, c);
        }
    return paint("Patrol | hazel iris", map);
}

struct InkEye : Eye {
    using Eye::Eye; // keep v1's left/right key lists and target order
    double x(double t) const { return mix(11.58, 39.97, t); }
    bool shut(const string &key) const { return key == keys.front() || key == "bow" || key == "smilingEyes"; }
    double edge(double t, const string &key, bool upper) const {
        static const Curve high{{0, 118.99},   {.076, 116.63}, {.218, 114.64}, {.41, 113.85},
                                {.61, 113.81}, {.794, 114.51}, {.91, 115.41},  {1, 117.73}};
        static const Curve low{{0, 118.99},   {.114, 120.91}, {.254, 121.99}, {.49, 122.48},
                               {.68, 122.33}, {.804, 121.66}, {.928, 119.84}, {1, 117.73}};
        double y = upper ? high(t) : low(t), arch = sin(pi * t);
        if (shut(key))
            return 118.99 - 1.26 * t + (key == "smilingEyes" ? -3.83 : 3.1) * arch + (upper ? .21 : -.21);
        if (key == "happy")
            y += (upper ? .66 : -2.72) * arch + .91 * t;
        if (key == "firm")
            y += (upper ? (3.01 - 4.27 * t) : -.94) * arch + .84 - 1.59 * t;
        if (key == "troubled")
            y += (upper ? 2.52 * t : -1.16) * arch + 1.41 * t;
        if (key == "angry")
            y += (upper ? (3.01 - 2.83 * t) : -.69) * arch + 2.07 - 3.48 * t;
        if (key == "sad")
            y += (upper ? 1.76 : -1.89) * arch + 3.36 * t - 1.;
        if (key == "surprised")
            y += (upper ? -3.77 : 2.1) * arch;
        if (key == "relaxed")
            y += (upper ? 3.14 : -.71) * arch;
        if (key == "lookUp")
            y -= 1.17 * arch;
        if (key == "lookDown")
            y += .97 * arch;
        return y;
    }
    V at(double a, double y, double lift) const { return surface(a * sign, y) + Z * lift; }
    void whites() {
        grid(
            detail, 42, 14,
            [&](double t, double v) {
                double taper = smooth(.0, .12, min(t, 1. - t));
                double y = mix(edge(t, "", true) - 4.32 * taper, edge(t, "", false) + 3.63 * taper, v);
                V c = mix(rgb(0xfffaf8), rgb(0xecd3cd), .83 * pow(abs(t * 2 - 1), 4));
                c = mix(c, rgb(0xc6bdc9), .45 * smooth(.46, .25, v));
                return Pt(at(x(t), y, .215), c);
            },
            sign);
    }
    void pupils(int material) {
        vector<string> gaze = {"lookLeft",  "lookRight",  "lookDown",    "lookUp",
                               "surprised", keys.front(), "smilingEyes", "bow"};
        poseGrid(
            material, 56, 14,
            [&](double u, double v, const string &key) {
                double r = .00035 + .99965 * v, h = cos(tau * u) * r, k = sin(tau * u) * r;
                double dx = key == "lookLeft" ? 3.75 : key == "lookRight" ? -3.75 : 0;
                double dy = key == "lookDown" ? 2.37 : key == "lookUp" ? -2.48 : 0;
                double size = key == "surprised" ? .864 : 1.;
                double a = 24.3 + 6.39 * h * size + sign * dx, y = 117.62 + 6.69 * k * size + dy;
                double lift = .58 + .041 * (1. - r * r) - (shut(key) ? .116 : 0.);
                return Pt(at(a, y, lift), white, .5 + .5 * sign * h, .5 + .5 * k);
            },
            -sign, gaze);
    }
    void lids() {
        for (bool upper : {true, false})
            poseGrid(
                complexion, 42, 10,
                [&](double t, double v, const string &key) {
                    // Extend the hidden cover to close the eye even when another
                    // expression is added to the blink by the film player.
                    double extra = !upper && shut(key) ? 4.45 * sin(pi * t) : 0.;
                    double y = mix(upper ? 101. : 131.6, edge(t, key, upper) - extra, v);
                    double lift = mix(.29, .91, smooth(.0, .24, v));
                    return faceUV(at(x(t), y, lift));
                },
                upper ? sign : -sign, keys);
        // The moving cast shadow lies between the white and the iris.
        poseGrid(
            detail, 42, 3,
            [&](double t, double v, const string &key) {
                double y = edge(t, key, true) + v * 2.54 * pow(sin(pi * t), .55);
                return Pt(at(x(t), y, .365), mix(rgb(0xa99cab), rgb(0xe7dfe0), v));
            },
            sign, keys);
        poseGrid(
            detail, 48, 5,
            [&](double t, double v, const string &key) {
                double w = .051 + 1.94 * pow(sin(.879 * pi * t), .64) + .35 * bell(t, .83, .135);
                if (shut(key))
                    w *= .777;
                double y = edge(t, key, true) + w * (v - .737);
                V c = mix(rgb(0x17131b), rgb(0x40282c), .82 * bell(v, .13, .27));
                c += V{29, 24, 18} * bell(t, .72, .137) * bell(v, .29, .19);
                return Pt(at(x(t), y, 1.151), c);
            },
            sign, keys);
        poseGrid(
            detail, 34, 2,
            [&](double u, double v, const string &key) {
                double t = .046 + .824 * u, w = sin(pi * u);
                double y = edge(t, key, true) - 2.34 - 2.69 * sqrt(w) + .68 * (v - .5) * w;
                return Pt(at(x(t), y, 1.117), mix(rgb(0xe3a387), rgb(0x834838), .88 * w));
            },
            sign, keys);
        poseGrid(
            detail, 40, 2,
            [&](double t, double v, const string &key) {
                double w = .45 * pow(t, .57) + .89 * smooth(.853, .998, t);
                V c = mix(rgb(0xeda692), rgb(0x542f32),
                          .22 + .24 * smooth(.21, .81, t) + .54 * smooth(.8, .94, t));
                return Pt(at(x(t), edge(t, key, false) + w * (v - .39), shut(key) ? .22 : 1.064), c);
            },
            sign, keys);
        // Short, tapered flicks on the outer third. Leave the inner corner fine.
        for (auto lash : vector<array<double, 4>>{
                 {.919, 4.31, .52, 1.37}, {.825, 2.27, -2.03, .53}, {.94, 2.39, -.64, .67}})
            poseGrid(
                detail, 12, 2,
                [&](double u, double v, const string &key) {
                    double a = x(lash[0]) + lash[1] * u;
                    double y = edge(lash[0], key, true) - .45 + (lash[2] + (shut(key) ? 1.79 : 0)) * u +
                               .37 * sin(pi * u);
                    y += lash[3] * (v - .5) * pow(1. - .998 * u, .81);
                    return Pt(at(a, y, 1.18), mix(rgb(0x19141d), rgb(0x49272a), u * .67));
                },
                sign, keys);
        for (double t : {.724, .798})
            poseGrid(
                detail, 8, 1,
                [&](double u, double v, const string &key) {
                    double y = edge(t, key, false) + .98 * u + (v - .5) * .37 * (1. - .999 * u);
                    return Pt(at(x(t) + 1.13 * u, y, shut(key) ? .22 : 1.131), rgb(0x855140));
                },
                sign, keys);
    }
    void brows() {
        vector<string> moods = {"happy", "angry", "sad", "surprised", "relaxed", "firm", "troubled", "bow"};
        poseGrid(
            detail, 42, 5,
            [&](double t, double v, const string &key) {
                double a = mix(8.49, 43.54, t);
                double y = 106.71 - 2.76 * sin(pi * pow(t, .97)) - 2.41 * t - .29 * sign;
                if (key == "happy")
                    y += -1.97 + 3.16 * t - 1.09 * sin(pi * t);
                if (key == "firm") {
                    a -= 1.48 * (1. - t);
                    y += 4.48 - 7.14 * t + .34 * sign;
                }
                if (key == "angry")
                    y += 7.31 - 12.56 * t;
                if (key == "troubled")
                    y += -4.24 + 10.54 * t + 1.13 * sign;
                if (key == "surprised")
                    y -= 5.45 + 1.89 * sin(pi * t);
                if (key == "sad")
                    y += -5.41 + 12.15 * t;
                if (key == "relaxed" || key == "bow")
                    y += 2.61 * t;
                double w = .03 + 4.75 * pow(sin(pi * pow(t, .713)), .499) * (1.56 - 1.07 * t);
                if (key == "angry" || key == "firm")
                    w *= 1.117;
                y += w * (v - .5);
                V c = mix(rgb(0x201822), rgb(0x473a3b), .74 * sin(pi * v));
                c += V{14, 13, 14} * bell(t, .64, .18) * bell(v, .23, .24);
                return Pt(at(a, y, 1.023), c);
            },
            sign, moods);
        // A fine crease between the brows, strongest in the firm expression.
        poseGrid(
            detail, 2, 16,
            [&](double u, double v, const string &key) {
                double tension = key == "firm" || key == "angry" ? 1. : 0.;
                double y = 100.65 + v * (5.75 + 1.73 * tension) - (key == "happy" ? 1.47 : 0.);
                double a = 2.41 + 2.51 * v - .54 * sq(v) + .21 * sign + (u - .5) * .42 * sin(pi * v);
                V c = mix(rgb(0xeaa78c), rgb(0xac614d), .84 * sin(pi * v));
                return Pt(at(a, y, .21 + .21 * tension), c);
            },
            sign, moods);
    }
};

void eyes() {
    int mat = irisAtlas();
    part("20 / Sclera");
    for (int s : {1, -1})
        InkEye(s).whites();
    part("21 / Irises");
    for (int s : {1, -1})
        InkEye(s).pupils(mat);
    for (int s : {1, -1}) {
        part(s == 1 ? "22 / Left eyelids" : "23 / Right eyelids");
        InkEye(s).lids();
    }
    part("24 / Brows");
    for (int s : {1, -1})
        InkEye(s).brows();
}
} // namespace atelier::v2
