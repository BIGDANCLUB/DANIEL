#pragma once
#include "face.h"

namespace atelier::v5 {
int irisAtlas() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = 2 * (i + .5) / map.w - 1, y = 2 * (j + .5) / map.h - 1;
            double r = hypot(x, y), a = atan2(y, x);
            // The reflected sky sits behind a dark pupil. A second,
            // warmer reflection is visible through the lower third.
            double band = y + .21 * x * x;
            V c = mix(rgb(0x1c182b), rgb(0x574c6c), smooth(-.69, -.06, band));
            c = mix(c, rgb(0xa59ab5), smooth(-.01, .597, band));
            double spoke = .49 * sin(51 * a + .6) + .22 * cos(91 * a - 1.2) + .29 * sin(17 * a);
            c += V{21, 24, 30} * (spoke * bell(r, .685, .22) * smooth(-.26, .28, y));
            c += V{17, 18, 31} * bell(r, .708, .073) * smooth(-.14, -.4, y);
            double shadow = smooth(.032, -.069, y - .19 * sq(x));
            c *= 1 - .134 * shadow;
            double pupil = oval(x, y, 0., -.019, .218, .338);
            c += V{46, 42, 56} * bell(pupil, 1.072, .15) * smooth(-.12, .28, y);
            c = mix(c, mix(rgb(0x181327), rgb(0x614865), smooth(.005, .39, y)), smooth(1.05, .92, pupil));
            double pool = oval(x, y, 0., .696, .465, .374);
            c = mix(c, rgb(0xf4cfc4), .87 * smooth(1.13, .82, pool));
            c = mix(c, rgb(0xffe0d6), .61 * bell(x, -.09, .29) * bell(y, .732, .21));
            c = mix(c, mix(rgb(0x221a31), rgb(0x5f506e), .83 * smooth(.42, .84, y)), smooth(.823, .935, r));
            c += V{48, 39, 43} * bell(r, .968, .024) * smooth(.22, .74, y);
            // The catchlights face the same way on both irises.
            double key = oval(x, y, -.231, -.299, .105, .112);
            double fill = oval(x, y, .492, -.268 + .41 * (x - .497), .136, .081);
            c += V{81, 73, 99} * (bell(key, 0, 1.9) + .52 * bell(fill, 0, 1.7));
            c = mix(c, rgb(0xfffdf7), smooth(1.09, .87, key));
            c = mix(c, rgb(0xd5cbe7), smooth(1.05, .73, fill));
            c = mix(c, rgb(0xfffcff), smooth(1.21, .82, oval(x, y, .031, -.166, .056, .055)));
            c = mix(c, rgb(0xfff5ec), .98 * smooth(1.1, .52, oval(x, y, .121, .627, .063, .069)));
            c = mix(c, rgb(0xfff5eb),
                    .94 * smooth(1.14, .64, oval(x, y, -.775, .261 - .48 * (x + .775), .101, .039)));
            c = mix(c, rgb(0xffeee6),
                    .96 * smooth(1.1, .61, oval(x, y, .766, .282 + .52 * (x - .766), .093, .036)));
            c += V{57, 53, 85} * bell(x, .596, .081) * bell(y, .307, .157);
            c += V{62, 54, 49} * bell(x, -.53, .055) * bell(y, .45, .058);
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
                        "smilingEyes",
                        "smile",
                        "grin",
                        "closedSmile",
                        "openSmile",
                        "worried",
                        "scream"} {}
    double x(double t) const { return mix(10.76, 36.78, t); }
    bool shut(const string &key) const {
        return key == keys.front() || key == "smilingEyes" || key == "closedSmile" || key == "happy";
    }
    double edge(double t, const string &key, bool top) const {
        // The arc of the lid remains continuous into the outer wing.
        // The lower lid rises later and meets it in a soft almond point.
        static const Curve lower{{0, 108.32},   {.105, 110.91}, {.24, 112.74},  {.413, 113.81},
                                 {.57, 113.88}, {.739, 113.11}, {.881, 110.88}, {1, 106.88}};
        double arch = sin(pi * t);
        double upper = 108.32 - 1.44 * t - 6.21 * pow(4. * t * (1. - t), .88);
        double y = top ? upper : lower(t) + .62 * arch;
        if (shut(key))
            return 108.32 - 2.31 * t + (key == keys.front() ? 4.28 : -3.66) * arch +
                   (key == "closedSmile" ? 1.97 * t : 0) + (top ? .22 : -.22);
        if (key == "surprised" || key == "scream")
            y += (top ? -3.35 : 1.89) * pow(arch, .9) + 1.14 * t;
        if (key == "smile")
            y += (top ? -1.11 : -.04) * arch;
        if (key == "openSmile")
            y += (top ? -1.94 : .69) * arch;
        if (key == "grin")
            y += (top ? -1.45 : -.78) * arch;
        if (key == "worried")
            y += (top ? .67 : -1.12) * arch + 2.72 * t + .74;
        if (key == "notice")
            y += (top ? (4.34 - 7.56 * t + .27 * s) : -1.3) * pow(arch, .74) + 1.4 - 2.52 * t;
        if (key == "angry")
            y += (top ? (2.21 - 1.32 * t) : -.38) * arch + 5.08 - 6.73 * t;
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
                double y = mix(edge(t, "", true) - 7.74 * end, edge(t, "", false) + 6.22 * end, v);
                V c = mix(rgb(0xf7e9e6), rgb(0xe6afaa), .88 * pow(abs(t * 2 - 1), 4));
                c = mix(c, rgb(0xa3919f), .31 * smooth(.42, .23, v));
                return Pt(place(x(t), y, .245), c);
            },
            s);
    }
    void iris(int mat) {
        vector<string> gaze = {"lookLeft",  "lookRight",   "lookDown",    "lookUp",
                               "surprised", keys.front(),  "smilingEyes", "scream",
                               "worried",   "closedSmile", "angry"};
        poseGrid(
            mat, 56, 14,
            [&](double u, double v, const string &key) {
                double r = .00035 + .99965 * v, h = cos(tau * u) * r, k = sin(tau * u) * r;
                double dx = key == "lookLeft" ? 3.05 : key == "lookRight" ? -3.05 : 0;
                double dy = key == "lookDown" ? 1.91 : key == "lookUp" ? -2.59 : 0;
                double size = key == "surprised" ? .937 : key == "scream" ? .383 : 1.;
                // DM-006 drives the surprise iris beyond 2.2 in the scream.
                // Leave the extreme contraction to the separate scream pose.
                double a = 23.52 + 8.77 * h * size + s * dx;
                double y = 107.01 + 9.53 * k * size + dy;
                if (key == "surprised" || key == "scream")
                    y += .91;
                if (key == "worried" || key == "angry")
                    y += 1.27;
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
                [&](double t, double v, const string &key) {
                    // DM-002/003 add blink on top of surprise on the raw meshes.
                    // The hidden lower cover must still meet the raised upper line.
                    double extra = (!top && key == keys.front()) ? 4.65 * pow(sin(pi * t), .72) : 0;
                    double y = mix(top ? 92.4 : 125.6, edge(t, key, top) - extra, v);
                    double lift = mix(.29, .99, smooth(.0, .27, v));
                    return faceUV(place(x(t), y, lift));
                },
                top ? s : -s, keys);
        }
        // Cast shadow below the moving upper lash, behind the iris.
        poseGrid(
            detail, 40, 3,
            [&](double t, double v, const string &key) {
                double y = edge(t, key, true) + v * (.32 + 2.99 * pow(sin(pi * t), .56));
                return Pt(place(x(t), y, .408), mix(rgb(0xaa8e97), rgb(0xe4c8cb), v));
            },
            s, keys);
        poseGrid(
            detail, 48, 5,
            [&](double t, double v, const string &key) {
                double w = .069 + 2.78 * pow(sin(.904 * pi * t), .71) + .85 * bell(t, .805, .17);
                if (shut(key))
                    w *= .78;
                double y = edge(t, key, true) + w * (v - .755);
                V c = mix(rgb(0x1e121d), rgb(0x542428), .75 * bell(v, .14, .25));
                c += V{39, 24, 26} * bell(t, .68, .13) * bell(v, .28, .18);
                return Pt(place(x(t), y, 1.256 + (shut(key) ? .44 : 0.) * sin(pi * t)), c);
            },
            s, keys);
        // Upper crease and warm waterline.
        poseGrid(
            detail, 32, 2,
            [&](double u, double v, const string &key) {
                double t = .026 + .836 * u, w = sin(pi * u);
                double y = edge(t, key, true) - (1.95 + 1.97 * sqrt(w)) + .44 * (v - .5) * w;
                return Pt(place(x(t), y, 1.23 + (shut(key) ? .43 : 0.) * sin(pi * t)),
                          mix(rgb(0xdc8b7e), rgb(0x8f413c), .82 * w));
            },
            s, keys);
        poseGrid(
            detail, 38, 2,
            [&](double t, double v, const string &key) {
                double w = .29 * pow(t, .52) + .58 * smooth(.86, .995, t);
                V c = mix(rgb(0xf5b6a8), rgb(0xaa635d),
                          .07 + .19 * smooth(.21, .72, t) + .72 * smooth(.799, .94, t));
                return Pt(place(x(t), edge(t, key, false) + w * (v - .36), shut(key) ? .31 : 1.092), c);
            },
            s, keys);
        // Feather the red outer edge into the liner. The ribbon lies
        // above the opening, so it also follows the shut eyelid.
        poseGrid(
            detail, 42, 4,
            [&](double t, double v, const string &key) {
                double w = pow(sin(pi * t), .45);
                double y = edge(t, key, true) - (2.8 - .94 * v) * w;
                V c = mix(rgb(0xd58473), rgb(0x803631), .49 * v + .36 * bell(t, .82, .2));
                return Pt(place(x(t), y, 1.18 + (shut(key) ? .42 : 0.) * sin(pi * t)), c);
            },
            s, keys);
        // Brush the long corner into a wing and two finer, upward lashes.
        for (auto l : vector<array<double, 4>>{{.817, 7.82, .85, 2.89},
                                               {.788, 3.91, -4.22, .91},
                                               {.862, 6.24, -2.06, 1.04},
                                               {.684, 2.46, -4.71, .71},
                                               {.582, 1.4, -4.65, .59},
                                               {.479, .81, -4.39, .49},
                                               {.372, .44, -3.72, .37},
                                               {.764, 2.84, -3.52, .71},
                                               {.88, 4.7, -3.07, .59}}) {
            poseGrid(
                detail, 12, 2,
                [&](double u, double v, const string &key) {
                    double a = x(l[0]) + l[1] * u;
                    double y = edge(l[0], key, true) - .61 + (l[2] + (shut(key) ? 2.24 : 0)) * u +
                               (l[3] > 2. ? 1.06 : .53) * sin(pi * u);
                    // Use the normal to each stroke for its width. The
                    // short lashes curl forwards and read in profile too.
                    double w = l[3] * (v - .5) * pow(1 - .998 * u, .88) / hypot(l[1], l[2]);
                    a -= l[2] * w;
                    y += l[1] * w;
                    // Lift the wing off the socket beyond the outer corner.
                    // Otherwise the strip wraps around to the temple in profile.
                    double curl = smooth(.82, .41, l[0]) * (shut(key) ? .57 : 1.);
                    V p = place(a, y, 1.27 + u * (2.03 + 2.16 * curl) + (shut(key) ? .44 : 0.));
                    p.z += curl * (w * 4.3 + .27 * sin(pi * u));
                    double limit = l[3] > 2. ? 39.02 - 2.57 * u : 41.3 - 1.76 * u;
                    double dz = limit - p.z;
                    p.z += .5 * (dz + sqrt(dz * dz + .36));
                    return Pt(p, mix(rgb(0x25131d), rgb(0x6b2a25), u * .49));
                },
                s, keys);
        }
        // A tapered ribbon normal to the stroke stays visible on the
        // near-vertical lower lashes. The roots follow the moving lid.
        for (double t : {.319, .431, .563, .659, .738, .819, .878}) {
            poseGrid(
                detail, 6, 1,
                [&](double u, double v, const string &key) {
                    double dx = (t - .42) * 2.64 + .17 * sin(t * 29);
                    double dy = .94 + .21 * cos(t * 43) + .24 * bell(t, .55, .22);
                    double w =
                        (.44 + .14 * sin(41.4 * t)) * (v - .5) * pow(1. - .999 * u, .72) / hypot(dx, dy);
                    double a = x(t) + dx * u - dy * w;
                    double y = edge(t, key, false) - .045 + dy * u + dx * w;
                    return Pt(place(a, y, shut(key) ? .29 : 1.19), mix(rgb(0x743b41), rgb(0xc78074), u));
                },
                s, keys);
        }
        // A short line of moisture on the lower eyelid catches the key.
        poseGrid(
            detail, 14, 2,
            [&](double u, double v, const string &key) {
                double t = .52 + .156 * u;
                double y = edge(t, key, false) + .09 + .36 * (v - .5) * sin(pi * u);
                return Pt(place(x(t), y, shut(key) ? .22 : 1.204),
                          mix(rgb(0xeeae9b), rgb(0xfff8df), sin(pi * u)));
            },
            s, keys);
        tears();
    }
    void tears() {
        // A bead at the corner of the eye in the scream drawing.
        poseGrid(
            detail, 22, 6,
            [&](double u, double v, const string &key) {
                double dx = cos(tau * u) * v, dy = sin(tau * u) * v;
                double l = bell(v, .83, .083) + .85 * bell(dx, -.3, .21) * bell(dy, -.38, .16);
                V c = mix(rgb(0xd79b96), rgb(0xfff8ee), sat(.11 + .98 * l + .28 * dy));
                return Pt(place(33. + dx * 3.3, 115.3 + dy * 2.47, key == "scream" ? 1.45 : -2.3), c);
            },
            -s, keys);
        // Keep the water behind the skin at conversational levels of sad.
        // Its entire length emerges together, instead of scaling out of a dot.
        poseGrid(
            detail, 30, 4,
            [&](double u, double v, const string &key) {
                double t = .214 + .67 * u;
                double y = edge(t, "sad", false) - (.33 + 1.51 * (1 - v)) * pow(sin(pi * u), .65);
                V c = mix(rgb(0x90afce), rgb(0xf7fdff), smooth(.04, .64, v));
                return Pt(place(x(t), y, key == "sad" ? 1.34 : -2.5), c);
            },
            s, keys);
        poseGrid(
            detail, 6, 32,
            [&](double u, double v, const string &key) {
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
            [&](double t, double v, const string &key) {
                double a = mix(7.4, 39.17, t);
                double y = 88.91 - 2.08 * sin(pi * pow(t, .79)) + 3.44 * t;
                if (key == "notice") {
                    a -= 1.01 * (1 - t);
                    y += 8.54 - 13.21 * t + .61 * s;
                }
                if (key == "delight")
                    y += .87 - 3.17 * sin(pi * t);
                if (key == "angry")
                    y += 17.65 - 18.9 * t - 1.47 * bell(t, .0, .08);
                if (key == "worried" || key == "scream")
                    y += (key == "worried" ? -3.2 : -8.2) + 9.9 * t + 5.5 * sin(pi * pow(t, .71));
                if (key == "openSmile" || key == "grin" || key == "closedSmile")
                    y -= 1.14 * sin(pi * t) + .61;
                if (key == "happy")
                    y -= 2.19 * sin(pi * t);
                if (key == "surprised")
                    y -= 4.26 + 2.16 * sin(pi * t);
                if (key == "sad")
                    y += -6.47 + 10.85 * t + 2.17 * sin(pi * t);
                if (key == "relaxed")
                    y += 1.61 * t;
                double w = .042 + 1.38 * pow(sin(pi * t), .45) * (1.38 - .86 * t);
                if (key == "angry" || key == "notice")
                    w *= 1.25;
                y += w * (v - .5);
                return Pt(place(a, y, 1.02), mix(rgb(0x503436), rgb(0x745047), .62 * sin(v * pi)));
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
} // namespace atelier::v5
