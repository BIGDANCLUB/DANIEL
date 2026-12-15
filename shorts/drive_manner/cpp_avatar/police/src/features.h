#pragma once
#include "face.h"
namespace atelier {
double oval(double x, double y, double x0, double y0, double w, double h) {
    return sqrt(sq((x - x0) / w) + sq((y - y0) / h));
}
int irisPaint() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = 2 * (i + .5) / map.w - 1, y = 2 * (j + .5) / map.h - 1;
            double r = hypot(x, y), a = atan2(y, x);
            double v = smooth(-.1, .94, y + .255 * x * x);
            V c = mix(rgb(0x281a1a), rgb(0x867066), v);
            c = mix(c, rgb(0x4a3431), .71 * bell(y, -.06, .33) * bell(x, 0, .77));
            c = mix(c, V{162, 141, 110}, .82 * bell(y, .72 - .24 * x * x, .28) * bell(x, 0, .835));
            double striae = (.46 * sin(52 * a + 1) + .37 * sin(27 * a + 1.4) + .21 * sin(114 * a + .52));
            c += V{24, 17, 12} * (striae * bell(r, .68, .22) * smooth(.07, .61, y));
            double p = oval(x, y, 0., -.076, .346, .495);
            c = mix(c, mix(rgb(0x1c1417), rgb(0x3c2823), smooth(-.18, .42, y)), smooth(1.06, .9, p));
            c += V{19, 18, 21} * bell(p, 1.02, .075) * smooth(.15, .39, y);
            c = mix(c, rgb(0x211719), smooth(.827, .946, r) * (.98 - .25 * smooth(.23, .84, y)));
            c += V{33, 24, 20} * bell(r, .946, .027) * smooth(.05, .65, y);
            c = mix(c, rgb(0xffe4e2), .39 * bell(y, .792, .101) * bell(x, .04, .5));
            double glaze = oval(x, y, -.11, -.523 + .16 * x * x, .73, .14);
            c += V{29, 25, 34} * smooth(1.2, .3, glaze);
            double pool = oval(x, y, .022, .65, .31, .19);
            c = mix(c, V{255, 217, 169}, .41 * smooth(1.26, .78, pool));
            for (double f : {-.87, -.58, -.28, .07, .42, .69, .94}) {
                double line =
                    bell(x - y * f, 0, .014) * bell(y, .494 + .047 * sin(f * 21), .073 + .023 * cos(7 * f));
                c += V{63, 61, 69} * line;
            }
            double gl = oval(x, y, -.474, -.137, .164, .157);
            double sm = oval(x, y, .433, -.272 + .16 * x, .112, .076);
            c += V{74, 71, 85} * (bell(gl, 0, 1.68) + .71 * bell(sm, 0, 1.6));
            c = mix(c, rgb(0xfffcff), smooth(1.12, .81, gl));
            c = mix(c, rgb(0xfff4ef), .71 * smooth(1.17, .76, sm));
            c = mix(c, rgb(0xfafaff), smooth(1.21, .73, oval(x, y, -.187, -.174, .054, .047)));
            c += V{56, 47, 42} * bell(x, -.217, .058) * bell(y, .74, .04);
            map.set(i, j, c);
        }
    return paint("Hazel | iris", map);
}
struct Eye {
    int sign;
    vector<string> keys;
    Eye(int s)
        : sign(s), keys{s == 1 ? "blinkLeft" : "blinkRight",
                        "happy",
                        "angry",
                        "sad",
                        "surprised",
                        "relaxed",
                        "firm",
                        "troubled",
                        "bow",
                        "smilingEyes",
                        "lookUp",
                        "lookDown"} {}
    double ax(double u) const { return mix(11.6, 40.22, u); }
    double smile(double t) const { return 118.65 - .68 * t - 3.46 * sin(pi * t); }
    double close(double t) const { return 118.65 - .68 * t + 2.53 * sin(pi * t); }
    double top(double t, const string &key) const {
        static Curve shape{{0, 118.65},   {.07, 116.51}, {.19, 114.65}, {.39, 113.55},
                           {.57, 113.24}, {.78, 114.02}, {.94, 115.61}, {1, 117.97}};
        double y = shape(t) + .86 * sin(pi * t), f = sin(pi * t);
        if (key == "lookUp")
            y -= 1.15 * f;
        if (key == "lookDown")
            y += .86 * f;
        if (key.find("blink") == 0 || key == "bow")
            return close(t) + .099;
        if (key == "smilingEyes")
            return smile(t) + .123;
        if (key == "troubled")
            y += 2.43 * t * f;
        if (key == "firm")
            y += (2.12 - 2.84 * t) * f;
        if (key == "happy")
            y += .59 * f;
        if (key == "angry")
            y += 3.7 * (1. - t) * f;
        if (key == "sad")
            y += 3.36 * t * f;
        if (key == "surprised")
            y -= 3.75 * f;
        if (key == "relaxed")
            y += 3.03 * f;
        return y;
    }
    double bottom(double t, const string &key) const {
        static Curve shape{{0, 118.65},   {.096, 120.45}, {.21, 121.37}, {.47, 121.94},
                           {.67, 121.95}, {.817, 121.2},  {.94, 119.46}, {1, 117.97}};
        double y = shape(t), f = sin(pi * t);
        if (key == "lookUp")
            y -= 1.15 * f;
        if (key == "lookDown")
            y += .86 * f;
        if (key.find("blink") == 0 || key == "bow")
            return close(t) - .099;
        if (key == "smilingEyes")
            return smile(t) - .123;
        if (key == "troubled")
            y -= 1.63 * f;
        if (key == "firm")
            y -= .76 * f;
        if (key == "happy")
            y -= 2.1 * f;
        if (key == "angry")
            y -= .68 * f;
        if (key == "surprised")
            y += 2.24 * f;
        if (key == "relaxed")
            y -= .67 * f;
        return y;
    }
    V p(double a, double y, double d) const { return facePoint(a * sign, y) + Z * d; }
    void sclera() {
        grid(
            detail, 40, 16,
            [&](double u, double v) {
                double t = .001 + .998 * u;
                double y = mix(top(t, "surprised"), bottom(t, "surprised"), v);
                double shadow = .21 * bell(v, .23, .21) + .75 * smooth(.44, .27, v);
                V c = mix(rgb(0xfffdfb), rgb(0xb6a8b0), shadow * .71);
                c = mix(c, rgb(0xe9bfb7), .52 * pow(abs(t * 2 - 1), 5));
                return Pt(p(ax(t), y, .218), c);
            },
            sign);
    }
    void iris(int material) {
        vector<string> gaze = {"lookLeft",  "lookRight",  "lookDown",    "lookUp",
                               "surprised", keys.front(), "smilingEyes", "bow"};
        poseGrid(
            material, 56, 14,
            [&](double u, double v, const string &key) {
                double angle = tau * u, r = .00035 + .99965 * v;
                double x = cos(angle) * r, y = sin(angle) * r;
                double dx = key == "lookLeft" ? 3.9 : key == "lookRight" ? -3.9 : 0;
                double dy = key == "lookDown" ? 2.55 : key == "lookUp" ? -2.72 : 0;
                double size = key == "surprised" ? .839 : 1.;
                double local = 24.36 + 6.12 * x * size + sign * dx;
                double py = 117.19 + 6.9 * y * size + dy;
                V pt = p(local, py, .382 + .163 * (1 - r * r));
                if (key == "smilingEyes" || key == "bow" || key == keys.front())
                    pt.z -= .365;
                return Pt(pt, white, .5 + .5 * sign * x, .5 + .5 * y);
            },
            -sign, gaze);
    }
    void lids() {
        for (bool upper : {true, false}) {
            poseGrid(
                complexion, 40, 9,
                [&](double u, double v, const string &key) {
                    double t = .0001 + .9998 * u;
                    double l = upper ? top(t, key) : bottom(t, key);
                    double boundary = upper ? 102.35 : 131.3;
                    double y = mix(boundary, l, v);
                    double offset = .721 * (.42 + .58 * smooth(0, .183, v));
                    offset *= .39 + .61 * smooth(0., .064, min(t, 1. - t));
                    V pos = p(ax(t), y, offset);
                    Pt a = faceUV(pos);
                    a.c = white - (upper ? V{5, 14, 17} * pow(v, 3.5) : V{0, 6, 6} * pow(v, 7));
                    return a;
                },
                upper ? sign : -sign, keys);
        }
        // Main lash ribbon with a varying thickness.
        poseGrid(
            detail, 46, 4,
            [&](double t, double v, const string &key) {
                double y = top(t, key);
                double w = .062 + 2.09 * pow(sin(pi * t * .864), .628) + .21 * bell(t, .79, .19);
                if (key.find("blink") == 0 || key == "bow")
                    w *= .72;
                if (key == "smilingEyes")
                    w *= .776;
                y += w * (v - .747);
                V c = mix(rgb(0x1b161d), rgb(0x38242a), .78 * bell(v, .15, .31));
                c += V{22, 18, 14} * bell(t, .8, .12) * bell(v, .26, .17);
                return Pt(p(ax(t), y, .912), c);
            },
            sign, keys);
        // Fine upper lid fold. Its endpoint follows the turn of the lid.
        poseGrid(
            detail, 30, 2,
            [&](double u, double v, const string &key) {
                double t = .044 + .799 * u;
                double y = top(t, key) - (2.67 + 2.33 * sqrt(sin(pi * u))) + .76 * (v - .5) * sin(pi * u);
                V c = mix(rgb(0xedbba4), rgb(0x844937), .22 + .75 * sin(pi * u));
                return Pt(p(ax(t), y, .87), c);
            },
            sign, keys);
        // Lower lashes taper into the skin at both corners.
        poseGrid(
            detail, 38, 2,
            [&](double t, double v, const string &key) {
                double w = .53 * pow(t, .56) + 1.32 * smooth(.865, .998, t);
                V c = mix(rgb(0xefa996), rgb(0x563034),
                          .22 + .34 * smooth(.32, .81, t) + .44 * smooth(.825, .94, t));
                return Pt(p(ax(t), bottom(t, key) + w * (v - .36), .816), c);
            },
            sign, keys);
        poseGrid(
            detail, 14, 2,
            [&](double t, double v, const string &key) {
                double x = ax(.921) + 4 * t;
                double y = top(.921, key) - .097 + 1.37 * t + 1.54 * (v - .5) * pow(1. - .994 * t, .82);
                return Pt(p(x, y, 1.05), mix(rgb(0x21171c), rgb(0x4b2822), t));
            },
            sign, keys);
        for (double t : {.76, .827, .893}) {
            poseGrid(
                detail, 6, 1,
                [&](double u, double v, const string &key) {
                    double x = ax(t) + 1.56 * u;
                    return Pt(p(x, bottom(t, key) + .93 * u + (v - .5) * .367 * (1 - .997 * u), .91),
                              rgb(0x83554a));
                },
                sign, keys);
        }
    }
    void brow() {
        vector<string> moods = {"happy", "angry", "sad", "surprised", "relaxed", "firm", "troubled", "bow"};
        auto ridge = [&](double t, const string &key) {
            double x = mix(7.96, 43.62, t);
            double y = 106.8 - 3.31 * sin(pi * pow(t, .817)) - 2.8 * t - .24 * sign;
            if (key == "troubled") {
                x -= 1.35 * (1 - t);
                y += -5.45 + 12.13 * t + 1.17 * sign;
            }
            if (key == "firm") {
                x -= 1.11 * (1 - t);
                y += 3.92 - 5.1 * t;
            }
            if (key == "angry")
                y += 7.34 - 11.98 * t;
            if (key == "happy")
                y -= 1.78 * sin(pi * t) + .33;
            if (key == "surprised")
                y -= 4.5 + 2.65 * sin(pi * t);
            if (key == "sad")
                y += -5.85 + 13.7 * t;
            if (key == "relaxed" || key == "bow")
                y += 1.5 * t;
            double w = .014 + 4.92 * pow(sin(pi * pow(t, .67)), .627) * (1.56 - 1.02 * t);
            return V{x * sign, y, w};
        };
        poseGrid(
            detail, 38, 5,
            [&](double t, double v, const string &key) {
                V a = ridge(t, key);
                V c = mix(rgb(0x241a1c), rgb(0x524c4c), .71 * sin(v * pi));
                return Pt(facePoint(a.x, a.y + (v - .5) * a.z) + Z * (1.07 + .34 * sin(pi * v)), c);
            },
            sign, moods);
        for (int i = 0; i < 5; i++)
            poseGrid(
                detail, 11, 1,
                [&](double t, double v, const string &key) {
                    V a = ridge(.003 + i * .014 + .128 * t, key);
                    return Pt(
                        facePoint(a.x, a.y - (.44 + .22 * sin(t * pi)) * a.z + .25 * (v - .5) * sin(t * pi)) +
                            Z * 1.18,
                        rgb(0x2e2120));
                },
                sign, moods);
    }
};
void makeEyes() {
    int material = irisPaint();
    part("20 / Sclera");
    for (int s : {1, -1})
        Eye(s).sclera();
    part("21 / Irises");
    for (int s : {1, -1})
        Eye(s).iris(material);
    for (int s : {1, -1}) {
        part(s == 1 ? "22 / Left eyelids" : "23 / Right eyelids");
        Eye(s).lids();
    }
    part("24 / Brows");
    for (int s : {1, -1})
        Eye(s).brow();
}
} // namespace atelier
