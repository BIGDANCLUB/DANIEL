#pragma once
#include "face.h"

namespace atelier::v2 {
int amber() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) / 256. - 1, y = (j + .5) / 256. - 1, r = hypot(x, y), a = atan2(y, x);
            double band = y + .24 * x * x;
            V c = mix(rgb(0x211821), rgb(0x77402a), smooth(-.19, .38, band));
            c = mix(c, rgb(0xc3773d), .93 * smooth(.34, .57, band));
            double ray = .5 * sin(37 * a) + .31 * sin(68 * a + .53) + .19 * sin(115 * a);
            c += V{37, 32, 22} * (ray * bell(r, .67, .211) * smooth(.04, .51, y));
            double pupil = hypot(x / .371, (y + .03) / .456);
            c += V{55, 35, 23} * bell(pupil, 1.05, .109) * smooth(-.19, .42, y);
            c = mix(c, mix(rgb(0x16111a), rgb(0x422221), smooth(.04, .53, y)), smooth(1.05, .93, pupil));
            c = mix(c, mix(rgb(0x19131b), rgb(0x562b25), smooth(.27, .83, y)), smooth(.81, .937, r));
            c = mix(c, rgb(0xffd489), .78 * bell(x, .07, .33) * bell(y, .657, .087));
            auto oval = [&](double x0, double y0, double w, double h) {
                return hypot((x - x0) / w, (y - y0) / h);
            };
            double key = oval(-.41, -.117, .198, .166), fill = oval(.464, -.035, .114, .089);
            c += V{84, 79, 85} * (bell(key, 0, 1.53) + .62 * bell(fill, 0, 1.66));
            c = mix(c, rgb(0xfffdfa), smooth(1.063, .899, key));
            c = mix(c, rgb(0xffecd2), smooth(1.069, .78, fill));
            c = mix(c, rgb(0xfffefa), smooth(1.11, .74, oval(-.17, .116, .052, .045)));
            map.set(i, j, c);
        }
    return paint("Kanamori | dark amber irises", map);
}

const vector<string> feelings = {"happy", "angry", "sad", "surprised", "relaxed"};
struct Eye {
    int s;
    vector<string> keys;
    explicit Eye(int sign) : s(sign), keys(feelings) {
        keys.push_back("lookUp");
        keys.push_back("lookDown");
        keys.push_back(s > 0 ? "blinkLeft" : "blinkRight");
    }
    bool blink(const string& key) const { return key == keys.back(); }
    double x(double t) const { return 10.26 + 28.25 * t; }
    V place(double t, double y, double lift) const { return surface(s * x(t), y) + Z * lift; }
    // A long, nearly straight top edge, tipped up at the temple. The
    // asymmetric squint follows the raised corner of the grin.
    double edge(double t, bool top, const string& key) const {
        double arch = sin(pi * t), d = pow(max(0., arch), .59);
        double h = 122.3 - 4.37 * t - .55 * s, gap = 6.25;
        if (key == "happy") {
            h -= .64 + .56 * s;
            gap = 4.83;
        }
        if (key == "angry") {
            h += 1.58 - 3.45 * t + .42 * s;
            gap = 7.63;
        }
        if (key == "lookUp")
            h -= 1.04 * arch;
        if (key == "lookDown")
            h += 1.03 * arch;
        if (key == "relaxed") {
            h += .3 + .9 * t;
            gap = 3.18;
        }
        if (blink(key))
            return h + 3.14 * arch + (top ? .24 : -.24);
        if (key == "surprised")
            return 121.21 + .27 * t + (top ? -10.38 : 9.24) * d;
        if (key == "sad")
            return 120.05 + 3.49 * t + 1.18 * arch + (top ? -.51 : 4.62) * d;
        return h - .61 * pow(arch, .67) + .45 * sin(2 * pi * (t - .48)) * arch + (top ? 0. : gap * d);
    }
    void whiteEye() {
        grid(
            detail, 42, 14,
            [&](double t, double v) {
                double end = smooth(0., .068, min(t, 1. - t));
                double y =
                    mix(edge(t, true, "surprised") - 2.12 * end, edge(t, false, "surprised") + 3.36 * end, v);
                V c = mix(rgb(0xfffbf7), rgb(0xf4d5c8), pow(abs(2 * t - 1), 4));
                return Pt(place(.006 + .988 * t, y, .226), c);
            },
            s);
    }
    void iris(int mat) {
        vector<string> gaze = {"lookLeft",  "lookRight", "lookUp", "lookDown",
                               "surprised", "sad",       "angry",  "happy"};
        poseGrid(
            mat, 56, 11,
            [&](double u, double v, const string& key) {
                double r = .00041 + .99959 * v, a = tau * u, h = cos(a) * r, k = sin(a) * r;
                double dx = key == "lookLeft" ? 5.79 : key == "lookRight" ? -5.79 : 0;
                double dy = key == "lookDown" ? 2.39 : key == "lookUp" ? -2.41 : 0;
                double x0 = 21.74 + s * dx + (key == "surprised" ? 1.34 : 0);
                double y0 = 120.98 - .55 * s + dy;
                if (key == "happy")
                    y0 -= .93 + .56 * s;
                if (key == "angry")
                    y0 += .94 + .42 * s;
                if (key == "sad")
                    y0 = 124.23;
                if (key == "surprised")
                    y0 = 121.16;
                double f = key == "surprised" ? .67 : 1.;
                V p = surface(s * (x0 + 4.13 * f * h), y0 + 4.53 * f * k) + Z * (.629 + .042 * (1 - r * r));
                return Pt(p, white, .5 + .5 * s * h, .5 + .5 * k);
            },
            -s, gaze);
    }
    void lids() {
        for (bool top : {true, false}) {
            poseGrid(
                complexion, 42, 12,
                [&](double t, double v, const string& key) {
                    double y = mix(top ? 106.2 : 135.4, edge(t, top, key), v);
                    double lift = mix(.26, top ? 1.036 : .917, smooth(0., .22, v));
                    return faceUV(place(t, y, lift));
                },
                top ? s : -s, keys);
        }
        // Raw GLTFLoader mixes surprise and blink additively. An extra
        // cover emerges behind the upper line only as the blink completes.
        // At intermediate weights it stays clear of both visible lids.
        poseGrid(
            complexion, 42, 8,
            [&](double t, double v, const string& key) {
                double y = edge(t, true, key) + 14.3 * v * pow(sin(pi * t), .59);
                return faceUV(place(t, y, blink(key) ? .834 : -4.1));
            },
            s, keys);
        // A narrow moving shadow under the upper line, behind the iris.
        poseGrid(
            detail, 44, 3,
            [&](double t, double v, const string& key) {
                double y = edge(t, true, key) + v * (.11 + 1.55 * pow(sin(pi * t), .62));
                return Pt(place(t, y, .41), mix(rgb(0xa99da8), rgb(0xeee6e5), v));
            },
            s, keys);
        poseGrid(
            detail, 46, 5,
            [&](double t, double v, const string& key) {
                double w = .23 + 1.76 * pow(sin(.866 * pi * t), .61) + .52 * bell(t, .864, .146);
                if (blink(key))
                    w *= .86;
                double y = edge(t, true, key) + (v - .767) * w;
                V c = mix(rgb(0x1c131d), rgb(0x50292a), .8 * bell(v, .12, .23));
                return Pt(place(t, y, 1.24), c);
            },
            s, keys);
        poseGrid(
            detail, 42, 2,
            [&](double t, double v, const string& key) {
                double w = .14 + .58 * sqrt(t) + .73 * smooth(.77, .96, t);
                V c = mix(rgb(0xaa5d49), rgb(0x2c1920), .38 + .62 * smooth(0., .89, t));
                double y = edge(t, false, key) + w * (v - .39);
                return Pt(place(t, y, blink(key) ? .32 : 1.16), c);
            },
            s, keys);
        poseGrid(
            detail, 36, 2,
            [&](double u, double v, const string& key) {
                double t = .024 + .875 * u, f = sin(pi * u);
                double y = edge(t, true, key) - 1.36 - 2.16 * sqrt(f) + .58 * (v - .5) * f;
                return Pt(place(t, y, 1.11), mix(rgb(0xdda185), rgb(0x804235), .94 * f));
            },
            s, keys);
        // Crease at the outside corner, and one broken accent near the nose.
        for (bool outer : {true, false})
            poseGrid(
                detail, 22, 1,
                [&](double u, double v, const string& key) {
                    double t = outer ? .705 + .294 * u : .027 + .264 * u;
                    double y = edge(t, false, key) + (outer ? 3.14 - 1.22 * u : 1.48 + 1.41 * u) +
                               .46 * (v - .5) * sin(pi * u);
                    return Pt(place(t, y, blink(key) ? .13 : 1.1),
                              mix(rgb(0xeab69a), rgb(0x914b39), sin(pi * u)));
                },
                s, keys);
        // Short pointed strokes take the place of rounded wire ends.
        for (auto l : vector<array<double, 4>>{{.896, .229, -2.89, 2.04},
                                               {.928, .176, -.74, .83},
                                               {.811, .089, -2.81, .66},
                                               {.067, -.128, 1.62, .974}}) {
            poseGrid(
                detail, 12, 2,
                [&](double u, double v, const string& key) {
                    double y = edge(l[0], true, key) - .43 + l[2] * u + .32 * sin(pi * u);
                    y += l[3] * (v - .5) * pow(1 - .999 * u, .93);
                    return Pt(place(l[0] + l[1] * u, y, 1.26), mix(rgb(0x1c141b), rgb(0x45232a), u * .52));
                },
                l[1] > 0 ? s : -s, keys);
        }
        // The wet edge belongs to the lids. The drops on the cheek use a
        // separate sad binding so closing the lids cannot wipe those away.
        poseGrid(
            detail, 30, 4,
            [&](double u, double v, const string& key) {
                double t = .36 + .606 * u;
                double y = edge(t, false, "sad") - (.09 + 1.35 * (1 - v)) * pow(sin(pi * u), .61);
                V c = mix(rgb(0x90b1ce), rgb(0xfffeff), smooth(.11, .67, v));
                return Pt(place(t, y, key == "sad" ? 1.39 : -3.9), c);
            },
            s, keys);
    }
    void brow();
};

void Eye::brow() {
    auto arch = [&](double t, const string& key) {
        static const Curve line{{0, 112.82},   {.082, 112.65}, {.33, 108.04}, {.63, 99.83},
                                {.755, 97.05}, {.824, 96.78},  {.94, 99.16},  {1, 102.89}};
        double y = line(t) - .73 * s;
        if (key == "happy")
            y -= 1.81 + 4.27 * s * bell(t, .58, .45);
        if (key == "angry")
            y += 4.3 - 6.9 * t + .71 * s;
        if (key == "relaxed")
            y += 1.47;
        if (key == "sad")
            y = 106.06 + 9.74 * t - 4.2 * bell(t, .02, .134) - .47 * s - 1.67 * sin(pi * t);
        if (key == "surprised")
            y = 102.64 - 10.46 * sin(pi * t * .944) + .42 * s;
        return y;
    };
    auto width = [](double t) { return .07 + 7.31 * pow(sin(pi * pow(t, .61)), .52) * (1.43 - .91 * t); };
    auto place = [&](double t, double y, double h) {
        return surface(s * (4.98 + 36.89 * t), y) + Z * (1.43 + h);
    };
    poseGrid(
        detail, 54, 7,
        [&](double t, double v, const string& key) {
            double y = arch(t, key) + width(t) * (v - .5);
            V c = mix(rgb(0x20151c), rgb(0x3b2b2a), .95 * smooth(.03, .27, v) * smooth(.99, .73, v));
            c += V{18, 15, 16} * bell(t, .715, .18) * bell(v, .28, .087);
            return Pt(place(t, y, .31 * sin(v * pi)), c);
        },
        s, feelings);
    for (int i = 0; i < 10; i++) {
        poseGrid(
            detail, 9, 1,
            [&](double t, double v, const string& key) {
                double q = .014 + .035 * i + t * (.061 + .032 * rnd(i));
                double y = arch(q, key) - width(q) * (.163 + .42 * t) + .81 * (v - .5) * (1 - .999 * t);
                y -= t * (i < 3 ? 2.45 - .64 * i : .31);
                return Pt(place(q, y, .51), rgb(i % 3 == 1 ? 0x48302b : 0x24181d));
            },
            s, feelings);
    }
    // Tension folds grow from the inner ends of the brows.
    for (int i : {0, 1})
        poseGrid(
            detail, 24, 1,
            [&](double t, double v, const string& key) {
                double y = arch(.02, key) + 4.26 - t * (i ? 7.8 : 15.8);
                double a = 3.74 - 1.64 * sin(t * pi) + 3.01 * sq(t);
                if (i)
                    a += 2.13 - 2.15 * sin(pi * t * .64);
                if (key == "sad")
                    a = 5.44 + 1.41 * sin(t * pi) - 2.51 * t + i * 1.16;
                a += (v - .5) * (.84 + .21 * i) * sin(pi * t);
                return Pt(surface(s * a, y) + Z * 1.07, mix(rgb(0xe3a187), rgb(0x824434), sin(pi * t)));
            },
            s, feelings);
}
void eyes() {
    int mat = amber();
    part("20 / Sclera");
    for (int s : {-1, 1})
        Eye(s).whiteEye();
    part("21 / Irises");
    for (int s : {-1, 1})
        Eye(s).iris(mat);
    for (int s : {-1, 1}) {
        part(s > 0 ? "22 / Left lids" : "23 / Right lids");
        Eye(s).lids();
    }
    part("24 / Eyebrows");
    for (int s : {-1, 1})
        Eye(s).brow();
}
} // namespace atelier::v2
