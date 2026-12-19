#pragma once
#include "face.h"
#include "../src/features.h"

namespace atelier::v2 {
// Brown iris with a warm, reflected crescent. The two windows are painted
// in screen order, never mirrored with the left eye.
int irisAtlas() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = 2 * (i + .5) / map.w - 1, y = 2 * (j + .5) / map.h - 1;
            double r = hypot(x, y), a = atan2(y, x);
            double band = y + .24 * x * x;
            V c = mix(rgb(0x241923), rgb(0x68433d), smooth(-.33, .37, band));
            c = mix(c, rgb(0xaa7050), .92 * smooth(.056, .481, band));
            c = mix(c, rgb(0xe8ad72), .89 * smooth(.426, .556, band));
            double ray = .43 * sin(42 * a + .6) + .36 * sin(22 * a + 2.5) + .21 * sin(93 * a);
            c += V{28, 24, 18} * (ray * bell(r, .66, .18) * smooth(.012, .47, y));
            double p = oval(x, y, 0., -.041, .325, .409);
            c += V{54, 44, 37} * bell(p, 1.035, .105) * smooth(-.14, .38, y);
            c = mix(c, mix(rgb(0x19141a), rgb(0x402623), smooth(-.06, .47, y)), smooth(1.04, .95, p));
            c = mix(c, mix(rgb(0x21151b), rgb(0x533632), smooth(.25, .89, y)), smooth(.805, .936, r));
            c += V{34, 27, 20} * bell(r, .957, .025) * smooth(.24, .67, y);
            c = mix(c, rgb(0xffecdc), .61 * bell(y, .692, .1) * bell(x, 0, .46));
            c = mix(c, rgb(0xffdfb4), .75 * smooth(1.11, .85, oval(x, y, -.057, .62, .247, .099)));
            double key = oval(x, y, -.455, -.245, .183, .151);
            double fill = oval(x, y, .459, -.222 + .27 * (x - .46), .131, .087);
            c += V{74, 74, 93} * (bell(key, 0, 1.49) + .63 * bell(fill, 0, 1.47));
            c = mix(c, rgb(0xfffdf9), smooth(1.066, .92, key));
            c = mix(c, rgb(0xf2efff), smooth(1.09, .82, fill));
            c = mix(c, rgb(0xfffcff), smooth(1.13, .78, oval(x, y, -.181, -.088, .047, .043)));
            c += V{73, 62, 46} * bell(x, .613, .069) * bell(y, .281, .13);
            c += V{60, 50, 42} * bell(x, -.53, .066) * bell(y, .41, .057);
            c = mix(c, rgb(0xffead6), .79 * smooth(1.3, .71, oval(x, y, .563, .362, .059, .055)));
            c = mix(c, rgb(0xffcfac), .63 * smooth(1.1, .69, oval(x, y, -.69, .251, .051, .082)));
            map.set(i, j, c);
        }
    return paint("Haakari | coffee iris", map);
}

struct InkEye : Eye {
    using Eye::Eye; // Keep the v1 lid target names and order, including gaze.
    double x(double t) const { return mix(11.61, 40.49, t); }
    bool shut(const string& key) const { return key == keys.front() || key == "smilingEyes" || key == "bow"; }
    double edge(double t, const string& key, bool upper) const {
        static const Curve top{{0, 118.56},    {.075, 116.35}, {.21, 114.24}, {.38, 113.16},
                               {.554, 112.94}, {.732, 113.44}, {.91, 114.96}, {1, 117.07}};
        static const Curve bottom{{0, 118.56},    {.101, 120.53}, {.264, 121.69}, {.49, 122.09},
                                  {.706, 121.87}, {.84, 120.78},  {.945, 118.55}, {1, 117.07}};
        double y = upper ? top(t) : bottom(t);
        double f = sin(pi * t);
        if (shut(key)) {
            double arc = key == "smilingEyes" ? -3.96 : key == "bow" ? 2.88 : 3.17;
            return 118.56 - 1.49 * t + arc * f + (upper ? .24 : -.24);
        }
        if (key == "lookUp") y -= .89 * f;
        if (key == "lookDown") y += .97 * f;
        if (key == "happy") y += (upper ? .63 : -2.69) * f + .32 * t;
        if (key == "firm") y += (upper ? 2.33 - 3.35 * t : -.67) * f + .87 - 1.7 * t;
        if (key == "troubled") y += (upper ? 1.79 * t : -1.5) * f + 3.13 * t - .9 + .39 * sign * f;
        if (key == "sad") y += (upper ? 1.69 : -1.33) * f + 4.21 * t - 1.09;
        if (key == "angry") y += (upper ? 3.02 - 2.51 * t : -.72) * f + 2.56 - 4.26 * t;
        if (key == "surprised") y += (upper ? -3.79 : 2.33) * f;
        if (key == "relaxed") y += (upper ? 3.16 : -.84) * f + .77 * t;
        return y;
    }
    V place(double a, double y, double z) const { return surface(a * sign, y) + Z * z; }
    void whiteOfEye() {
        grid(
            detail, 44, 15,
            [&](double t, double v) {
                double end = smooth(0., .115, min(t, 1. - t));
                double y = mix(edge(t, "", true) - 4.51 * end, edge(t, "", false) + 3.96 * end, v);
                V c = mix(rgb(0xfffaf7), rgb(0xe8ceca), .83 * pow(abs(2 * t - 1), 4));
                c = mix(c, rgb(0xc1bac9), .41 * smooth(.41, .234, v));
                return Pt(place(x(t), y, .24), c);
            },
            sign);
    }
    void pupils(int mat) {
        vector<string> gaze{"lookLeft",  "lookRight",  "lookDown",    "lookUp",
                            "surprised", keys.front(), "smilingEyes", "bow"};
        poseGrid(
            mat, 56, 14,
            [&](double u, double v, const string& key) {
                double r = .00035 + .99965 * v, h = cos(tau * u) * r, k = sin(tau * u) * r;
                double dx = key == "lookLeft" ? 3.57 : key == "lookRight" ? -3.57 : 0;
                double dy = key == "lookDown" ? 2.29 : key == "lookUp" ? -2.37 : 0;
                double size = key == "surprised" ? .866 : 1.;
                double a = 24.41 + 6.91 * h * size + sign * dx, y = 117.13 + 7.47 * k * size + dy;
                V p = place(a, y, .631 + .033 * (1 - r * r));
                if (shut(key)) p.z -= .144;
                return Pt(p, white, .5 + .5 * sign * h, .5 + .5 * k);
            },
            -sign, gaze);
    }
    void eyelids() {
        for (bool upper : {true, false}) {
            poseGrid(
                complexion, 44, 10,
                [&](double t, double v, const string& key) {
                    // Extra overlap below a blink also covers the enlarged white
                    // when using the raw GLB with surprised and blink together.
                    double overlap = !upper && key == keys.front() ? 5.9 * sin(pi * t) : 0;
                    double y = mix(upper ? 100.4 : 132.5, edge(t, key, upper) - overlap, v);
                    double z = mix(.26, .995, smooth(0., .27, v));
                    return faceUV(place(x(t), y, z));
                },
                upper ? sign : -sign, keys);
        }
        // Moving shadow on the sclera, behind the pupil.
        poseGrid(
            detail, 44, 3,
            [&](double t, double v, const string& key) {
                double y = edge(t, key, true) + v * (.32 + 2.29 * pow(sin(pi * t), .56));
                return Pt(place(x(t), y, .403), mix(rgb(0xa69ba9), rgb(0xe4dde0), v));
            },
            sign, keys);
        poseGrid(
            detail, 48, 5,
            [&](double t, double v, const string& key) {
                double w = .052 + 2.58 * pow(sin(.855 * pi * t), .674) + .46 * bell(t, .83, .176);
                if (shut(key)) w *= .794 * (1. - .93 * smooth(.925, 1., t));
                double y = edge(t, key, true) + w * (v - .755);
                V c = mix(rgb(0x1a131a), rgb(0x402528), .86 * bell(v, .13, .248));
                c += V{31, 23, 18} * bell(t, .72, .126) * bell(v, .27, .177);
                return Pt(place(x(t), y, 1.22), c);
            },
            sign, keys);
        poseGrid(
            detail, 32, 2,
            [&](double u, double v, const string& key) {
                double t = .029 + .846 * u, w = sin(pi * u);
                double y = edge(t, key, true) - (2.46 + 2.31 * sqrt(w)) + .58 * (v - .5) * w;
                return Pt(place(x(t), y, 1.145), mix(rgb(0xe2a58c), rgb(0x814432), .86 * w));
            },
            sign, keys);
        poseGrid(
            detail, 42, 2,
            [&](double t, double v, const string& key) {
                double w =
                    (.49 * pow(t, .414) + 1.21 * smooth(.835, .977, t)) * (1. - .81 * smooth(.96, 1., t));
                V c = mix(rgb(0xf4b49a), rgb(0x492629),
                          .24 + .19 * smooth(.25, .73, t) + .57 * smooth(.805, .94, t));
                return Pt(place(x(t), edge(t, key, false) + w * (v - .36), shut(key) ? .28 : 1.096), c);
            },
            sign, keys);
        // Shorter and closer to the lid than Minase's long upswept lashes.
        for (auto l : vector<array<double, 4>>{
                 {.912, 4.94, 0., 1.91}, {.864, 2.82, -2.35, .92}, {.768, 1.65, -2.75, .65}}) {
            poseGrid(
                detail, 12, 2,
                [&](double u, double v, const string& key) {
                    double tilt = l[0] > .9 ? edge(1., key, true) - edge(l[0], key, true) - .39 : l[2];
                    double y = edge(l[0], key, true) - .53 + tilt * u + .37 * sin(pi * u) +
                               l[3] * (v - .5) * pow(1 - .998 * u, .88);
                    return Pt(place(x(l[0]) + l[1] * u, y, 1.23), mix(rgb(0x1b141e), rgb(0x452730), u * .64));
                },
                sign, keys);
        }
        for (double t : {.706, .786, .872}) {
            poseGrid(
                detail, 7, 1,
                [&](double u, double v, const string& key) {
                    double a = x(t) + (1.19 + .31 * sin(t * 28)) * u;
                    double y = edge(t, key, false) + .97 * u + (v - .5) * .41 * (1 - .999 * u);
                    return Pt(place(a, y, shut(key) ? .27 : 1.15), rgb(0x835249));
                },
                sign, keys);
        }
    }
    void eyebrows() {
        vector<string> moods{"happy", "angry", "sad", "surprised", "relaxed", "firm", "troubled", "bow"};
        poseGrid(
            detail, 42, 5,
            [&](double t, double v, const string& key) {
                double a = mix(7.87, 43.94, t);
                double arch = sin(pi * pow(t, .75));
                double y = 104.57 - 3.45 * arch + .52 * t - .21 * sign;
                if (key == "happy") y -= 2.19 * arch + .42;
                if (key == "angry") y += 7.54 - 12.16 * t;
                if (key == "sad") y += -7.61 + 14.72 * t + 2.81 * arch;
                if (key == "surprised") y -= 4.71 + 2.42 * arch;
                if (key == "relaxed") y += .59 + 1.48 * t;
                if (key == "firm") y += 3.47 - 5.31 * t;
                if (key == "troubled") {
                    a -= 1.35 * (1 - t);
                    y += -6.28 + 12.26 * t + 1.21 * sign + 1.26 * arch;
                }
                if (key == "bow") y += -4.46 + 9.66 * t + 1.96 * arch;
                double w = .04 + 2.31 * pow(sin(pi * pow(t, .642)), .623) * (1.59 - .943 * t);
                if (key == "angry" || key == "firm") w *= 1.09;
                V c = mix(rgb(0x251b20), rgb(0x504044), .57 * sin(pi * v));
                return Pt(place(a, y + (v - .5) * w, 1.17), c);
            },
            sign, moods);
    }
};
void eyes() {
    int mat = irisAtlas();
    part("20 / Sclera");
    for (int s : {1, -1})
        InkEye(s).whiteOfEye();
    part("21 / Irises");
    for (int s : {1, -1})
        InkEye(s).pupils(mat);
    for (int s : {1, -1}) {
        part(s == 1 ? "22 / Left eyelids" : "23 / Right eyelids");
        InkEye(s).eyelids();
    }
    part("24 / Brows");
    for (int s : {1, -1})
        InkEye(s).eyebrows();
}
} // namespace atelier::v2
