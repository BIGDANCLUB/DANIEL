#pragma once
#include "face.h"

namespace atelier::v4 {
int irisAtlas() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = 2 * (i + .5) / map.w - 1, y = 2 * (j + .5) / map.h - 1;
            double r = hypot(x, y), a = atan2(y, x);
            // Indigo under the lid, cool blue-grey below, and a lilac pool.
            double band = y + .24 * x * x;
            V c = mix(rgb(0x1b1925), rgb(0x5b5875), smooth(-.35, .39, band));
            c = mix(c, rgb(0x8389a9), .92 * smooth(.086, .507, band));
            c = mix(c, rgb(0xb6badb), .94 * smooth(.482, .595, band));
            double ray = .43 * sin(42 * a + .6) + .36 * sin(22 * a + 2.5) + .21 * sin(93 * a);
            c += V{24, 26, 31} * (ray * bell(r, .66, .179) * smooth(.012, .49, y));
            double pupil = oval(x, y, .0, -.04, .316, .412);
            c += V{44, 42, 47} * bell(pupil, 1.03, .109) * smooth(-.15, .39, y);
            c = mix(c, mix(rgb(0x191521), rgb(0x454158), smooth(-.15, .5, y)), smooth(1.04, .95, pupil));
            double edge = smooth(.82, .927, r);
            c = mix(c, mix(rgb(0x191421), rgb(0x484861), smooth(.28, .92, y)), edge);
            c += V{30, 25, 25} * bell(r, .965, .02) * smooth(.27, .75, y);
            c = mix(c, rgb(0xffe6e5), .54 * bell(y, .722, .097) * bell(x, 0, .48));
            c = mix(c, rgb(0xefe9f4), .82 * smooth(1.08, .87, oval(x, y, -.116, .655, .226, .10)));
            // Two specular shapes painted on the same side of both irises.
            double key = oval(x, y, -.451, -.358, .177, .153);
            double fill = oval(x, y, .468, -.34 + .29 * (x - .46), .145, .097);
            c += V{74, 74, 93} * (bell(key, 0, 1.49) + .63 * bell(fill, 0, 1.47));
            c = mix(c, rgb(0xfffdf9), smooth(1.065, .922, key));
            c = mix(c, rgb(0xe7efff), smooth(1.078, .85, fill));
            c = mix(c, rgb(0xfffcff), smooth(1.13, .78, oval(x, y, -.175, -.129, .047, .043)));
            c += V{65, 77, 87} * bell(x, .603, .072) * bell(y, .277, .125);
            c += V{52, 47, 42} * bell(x, -.53, .066) * bell(y, .42, .052);
            c = mix(c, rgb(0xdfedff), .8 * smooth(1.3, .71, oval(x, y, .563, .366, .059, .055)));
            c = mix(c, rgb(0xbbcbf0), .65 * smooth(1.1, .69, oval(x, y, -.697, .217, .051, .082)));
            map.set(i, j, c);
        }
    return paint("Minase | violet slate iris", map);
}
struct InkEye {
    int s;
    vector<string> keys;
    explicit InkEye(int sign)
        : s(sign), keys{s == 1 ? "blinkLeft" : "blinkRight",
                        "happy",
                        "angry",
                        "sad",
                        "surprised",
                        "relaxed",
                        "notice",
                        "delight",
                        "smilingEyes"} {}
    double x(double t) const { return mix(11.48, 36.84, t); }
    bool shut(const string& key) const {
        return key == keys.front() || key == "smilingEyes" || key == "happy";
    }
    double edge(double t, const string& key, bool top) const {
        static const Curve upper{{0, 108.63},   {.072, 106.31}, {.213, 103.88}, {.40, 102.62},
                                 {.59, 102.51}, {.739, 102.96}, {.89, 104.31},  {1, 105.89}};
        static const Curve lower{{0, 108.63},   {.093, 111.24}, {.198, 113.02}, {.32, 114.27}, {.528, 114.55},
                                 {.68, 114.29}, {.812, 113.12}, {.925, 109.88}, {1, 105.89}};
        double y = top ? upper(t) : lower(t);
        double arch = sin(pi * t);
        if (shut(key))
            return 108.63 - 2.74 * t + (key == keys.front() ? 4.85 : -3.94) * arch + (top ? .26 : -.26);
        if (key == "surprised")
            y += (top ? -3.37 : 1.71) * arch + 1.08 * t;
        if (key == "notice")
            y += (top ? (4.34 - 7.56 * t + .27 * s) : -1.3) * pow(arch, .74) + 1.4 - 2.52 * t;
        if (key == "angry")
            y += (top ? (2.12 - 1.49 * t) : -.62) * arch + 2.4 - 4.1 * t;
        if (key == "sad")
            y += (top ? 1.52 : -2.96) * arch + 4.26 * t - .98;
        if (key == "relaxed")
            y += (top ? 3.01 : -.61) * arch + .53 * t;
        if (key == "delight")
            y += (top ? .46 : -2.17) * arch + .48 * t;
        return y;
    }
    V place(double a, double y, double depth) const {
        V p = surface(a * s, y);
        p.z += depth;
        return p;
    }
    void whiteOfEye() {
        grid(
            detail, 40, 14,
            [&](double t, double v) {
                double end = smooth(0., .106, min(t, 1. - t));
                double y = mix(edge(t, "", true) - 4.51 * end, edge(t, "", false) + 3.83 * end, v);
                V c = mix(rgb(0xfffaf7), rgb(0xefdbd8), .88 * pow(abs(t * 2 - 1), 4));
                c = mix(c, rgb(0xc1bac9), .42 * smooth(.42, .23, v));
                return Pt(place(x(t), y, .245), c);
            },
            s);
    }
    void iris(int mat) {
        vector<string> gaze = {"lookLeft",  "lookRight",  "lookDown",   "lookUp",
                               "surprised", keys.front(), "smilingEyes"};
        poseGrid(
            mat, 56, 14,
            [&](double u, double v, const string& key) {
                double r = .00035 + .99965 * v, h = cos(tau * u) * r, k = sin(tau * u) * r;
                double dx = key == "lookLeft" ? 3.05 : key == "lookRight" ? -3.05 : 0;
                double dy = key == "lookDown" ? 1.91 : key == "lookUp" ? -1.86 : 0;
                double size = key == "surprised" ? .88 : 1.;
                double a = 23.02 + 6.96 * h * size + s * dx, y = 108.29 + 7.86 * k * size + dy;
                V p = place(a, y, .643 + .031 * (1 - r * r));
                if (shut(key))
                    p.z -= .106;
                return Pt(p, white, .5 + .5 * s * h, .5 + .5 * k);
            },
            -s, gaze);
    }
    // Ribbons use the same domain for every expression. Their tips taper
    // in the drawing plane, so a close-up does not reveal cylindrical rods.
    void lids() {
        for (bool top : {true, false}) {
            poseGrid(
                complexion, 42, 10,
                [&](double t, double v, const string& key) {
                    // DM-002/003 add blink on top of surprise on the raw meshes.
                    // The hidden lower cover must still meet the raised upper line.
                    double extra = (!top && key == keys.front()) ? 5.34 * sin(pi * t) : 0;
                    double y = mix(top ? 92.4 : 123.5, edge(t, key, top) - extra, v);
                    double lift = mix(.29, .99, smooth(.0, .27, v));
                    return faceUV(place(x(t), y, lift));
                },
                top ? s : -s, keys);
        }
        // Cast shadow below the moving upper lash, behind the iris.
        poseGrid(
            detail, 40, 3,
            [&](double t, double v, const string& key) {
                double y = edge(t, key, true) + v * (.32 + 2.99 * pow(sin(pi * t), .56));
                return Pt(place(x(t), y, .408), mix(rgb(0xa69ba9), rgb(0xe4dde0), v));
            },
            s, keys);
        poseGrid(
            detail, 48, 5,
            [&](double t, double v, const string& key) {
                double w = .056 + 3.47 * pow(sin(.856 * pi * t), .68) + .65 * bell(t, .83, .152);
                if (shut(key))
                    w *= .825;
                double y = edge(t, key, true) + w * (v - .755);
                V c = mix(rgb(0x17131a), rgb(0x3e282c), .88 * bell(v, .14, .25));
                c += V{34, 24, 20} * bell(t, .68, .13) * bell(v, .28, .18);
                return Pt(place(x(t), y, 1.205), c);
            },
            s, keys);
        // Upper crease and warm waterline.
        poseGrid(
            detail, 32, 2,
            [&](double u, double v, const string& key) {
                double t = .026 + .836 * u, w = sin(pi * u);
                double y = edge(t, key, true) - (2.42 + 2.26 * sqrt(w)) + .57 * (v - .5) * w;
                return Pt(place(x(t), y, 1.14), mix(rgb(0xe7a28e), rgb(0x8a5041), .82 * w));
            },
            s, keys);
        poseGrid(
            detail, 38, 2,
            [&](double t, double v, const string& key) {
                double w = .45 * pow(t, .4) + 1.6 * smooth(.82, .999, t);
                V c = mix(rgb(0xf2b199), rgb(0x3f2327),
                          .21 + .24 * smooth(.21, .72, t) + .55 * smooth(.799, .94, t));
                return Pt(place(x(t), edge(t, key, false) + w * (v - .36), shut(key) ? .31 : 1.092), c);
            },
            s, keys);
        // Brush the long corner into a wing and two finer, upward lashes.
        for (auto l : vector<array<double, 4>>{{.869, 7.21, -2.62, 3.16},
                                               {.814, 3.15, -4.76, 1.32},
                                               {.942, 4.11, -.65, 1.24},
                                               {.673, 2.02, -4.08, .81},
                                               {.576, 1.14, -3.89, .56}}) {
            poseGrid(
                detail, 12, 2,
                [&](double u, double v, const string& key) {
                    double a = x(l[0]) + l[1] * u;
                    double y =
                        edge(l[0], key, true) - .61 + (l[2] + (shut(key) ? 2.89 : 0)) * u + .55 * sin(pi * u);
                    y += l[3] * (v - .5) * pow(1 - .998 * u, .88);
                    return Pt(place(a, y, 1.23), mix(rgb(0x1b141e), rgb(0x422832), u * .54));
                },
                s, keys);
        }
        for (double t : {.694, .763, .822}) {
            poseGrid(
                detail, 7, 1,
                [&](double u, double v, const string& key) {
                    double a = x(t) + (1.03 + .46 * sin(t * 29)) * u;
                    double y = edge(t, key, false) + .96 * u + (v - .5) * .44 * (1 - .999 * u);
                    return Pt(place(a, y, shut(key) ? .3 : 1.15), rgb(0x805049));
                },
                s, keys);
        }
        tears();
    }
    void tears() {
        // Keep the water behind the skin at conversational levels of sad.
        // Its entire length emerges together, instead of scaling out of a dot.
        poseGrid(
            detail, 30, 4,
            [&](double u, double v, const string& key) {
                double t = .214 + .67 * u;
                double y = edge(t, "sad", false) - (.33 + 1.51 * (1 - v)) * pow(sin(pi * u), .65);
                V c = mix(rgb(0x90afce), rgb(0xf7fdff), smooth(.04, .64, v));
                return Pt(place(x(t), y, key == "sad" ? 1.34 : -2.5), c);
            },
            s, keys);
        poseGrid(
            detail, 6, 32,
            [&](double u, double v, const string& key) {
                double y = mix(113.19, s > 0 ? 145.7 : 146.1, v);
                double width = 1.57 - .67 * bell(v, .51, .32) + 1.34 * bell(v, .941, .054);
                double a = 32.34 + .62 * sin(1.26 * pi * v) - 2.12 * smooth(.79, .97, v) +
                           width * (u - .5) * smooth(1., .962, v);
                V c = mix(rgb(0xe39b99), rgb(0xfffeff), .17 + .83 * bell(u, .36, .34));
                c = mix(c, rgb(0xb0cdea), bell(u, .72, .28) * bell(v, .94, .06));
                return Pt(place(a, y, key == "sad" ? 1.31 : -2.73), c);
            },
            s, keys);
    }
    void brow() {
        poseGrid(
            detail, 34, 3,
            [&](double t, double v, const string& key) {
                double a = mix(9.31, 39.41, t);
                double y = 91.12 - 2.04 * sin(pi * pow(t, .79)) - .16 * t;
                if (key == "notice") {
                    a -= 1.01 * (1 - t);
                    y += 8.54 - 13.21 * t + .61 * s;
                }
                if (key == "delight")
                    y += .87 - 3.17 * sin(pi * t);
                if (key == "angry")
                    y += 8.49 - 13.34 * t;
                if (key == "happy")
                    y -= 2.19 * sin(pi * t);
                if (key == "surprised")
                    y -= 4.26 + 2.16 * sin(pi * t);
                if (key == "sad")
                    y += -6.47 + 10.85 * t + 2.17 * sin(pi * t);
                if (key == "relaxed")
                    y += 1.61 * t;
                double w = .044 + 1.59 * pow(sin(pi * t), .45) * (1.38 - .86 * t);
                if (key == "angry" || key == "notice")
                    w *= 1.25;
                y += w * (v - .5);
                return Pt(place(a, y, 1.02), mix(rgb(0x251b20), rgb(0x563330), .53 * sin(v * pi)));
            },
            s, keys);
    }
};
void eyes() {
    int mat = irisAtlas();
    part("20 / Sclera");
    for (int s : {1, -1})
        InkEye(s).whiteOfEye();
    part("21 / Irises");
    for (int s : {1, -1})
        InkEye(s).iris(mat);
    for (int s : {1, -1}) {
        part(s == 1 ? "22 / Left eyelids" : "23 / Right eyelids");
        InkEye(s).lids();
    }
    part("24 / Brows");
    for (int s : {1, -1})
        InkEye(s).brow();
}
} // namespace atelier::v4
