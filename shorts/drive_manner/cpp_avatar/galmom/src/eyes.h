#pragma once
#include "face.h"
namespace atelier::kirara {
int amber() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) / 256. - 1, y = (j + .5) / 256. - 1, r = hypot(x, y), a = atan2(y, x);
            double band = y + .17 * x * x;
            V c = mix(rgb(0x351417), rgb(0xab4d04), smooth(-.46, .22, band));
            c = mix(c, rgb(0xfa9416), smooth(.02, .63, band));
            c = mix(c, rgb(0xffc141), smooth(.41, .71, band));
            c += V{47, 48, 31} * (.6 * sin(a * 24) + .28 * sin(a * 45) + .22 * sin(a * 67)) *
                 bell(r, .685, .177) * smooth(-.1, .35, y);
            double pupil = oval(x, y, 0, -.081, .312, .415);
            c += V{38, 28, 12} * bell(pupil, 1., .11);
            c = mix(c, rgb(0x160912), smooth(1.06, .96, pupil));
            c = mix(c, rgb(0x150f12), smooth(.824, .922, r));
            c = mix(c, rgb(0xfff6b5), .63 * bell(x, 0, .31) * bell(y, .713, .089));
            double flash = oval(x + .49 * y, y, -.614, -.102, .218, .195);
            c += V{68, 57, 37} * bell(flash, 0, 1.75);
            c = mix(c, rgb(0xfffefc), smooth(1.08, .89, flash));
            c = mix(c, rgb(0xfffcf3), smooth(1.12, .84, oval(x, y, .552, .175 + .58 * (x - .54), .164, .084)));
            c = mix(c, white, smooth(1.15, .79, oval(x, y, -.33, -.008, .048, .046)));
            c = mix(c, rgb(0xffefb6), smooth(1.32, .82, oval(x, y, -.48, .39, .059, .07)));
            map.set(i, j, c);
        }
    return paint("Kirara | honey amber", map);
}
struct Eye {
    int s;
    string blink;
    vector<string> keys;
    explicit Eye(int s)
        : s(s), blink(s == 1 ? "blinkLeft" : "blinkRight"),
          keys{blink, "angry", "rant", "happy", "sad", "relaxed", "surprised"} {}
    double x(double t) const { return 18.8 + 44.2 * t; }
    double lid(bool top, double t, const string &k) const {
        static Curve hi{{0, 348}, {.135, 342.9}, {.32, 339.2}, {.6, 335.7}, {.85, 334.2}, {1, 334.3}};
        static Curve lo{{0, 348},     {.096, 350.5}, {.31, 351.45}, {.562, 352.2},
                        {.72, 351.3}, {.89, 344.9},  {1, 334.3}};
        double arch = pow(max(0., sin(pi * t)), .65), y = top ? hi(t) : lo(t);
        if (k == blink)
            return 348 - 9.6 * t + 6.22 * sin(pi * t) + (top ? .38 : -.38);
        if (k == "angry")
            y += 3.06 - 6.84 * t + (top ? 3.67 - 3.52 * t : -2.02) * arch;
        if (k == "rant")
            y += 2.16 - 6.2 * t + (top ? 4.7 - 9.8 * t : 2.03) * arch;
        if (k == "sad")
            y += (top ? 2.96 : -1.1) * arch + 1.09 * t;
        if (k == "happy")
            y += (top ? 2.44 : -3.28) * arch + 4.9 * t - .7 + 1.64 * s;
        if (k == "relaxed")
            y += (top ? 8.48 : -.88) * arch + 4.58 * t - 1.25;
        if (k == "surprised")
            y += (top ? -15.1 : 4.67) * arch + 5.14 * t - 2.43;
        return y;
    }
    V place(double a, double y, double lift) const { return facePoint(a * s, y) + Z * lift; }
    void sclera() {
        grid(
            detail, 46, 16,
            [&](double t, double v) {
                double wide = smooth(0, .12, min(t, 1 - t));
                double y = mix(lid(true, t, "") - 19.9 * wide, lid(false, t, "") + 12. * wide, v);
                V c = mix(rgb(0xfffdf9), rgb(0xffdbcd), pow(abs(2 * t - 1), 6) * .82);
                return Pt(place(x(t), y, .41), c);
            },
            s);
    }
    void iris(int mat) {
        poseGrid(
            mat, 56, 12,
            [&](double u, double v, const string &k) {
                double r = .0002 + .9998 * v, h = cos(u * tau) * r, g = sin(u * tau) * r;
                double dx = k == "lookLeft" ? 5.9 : k == "lookRight" ? -5.9 : 0;
                double dy = k == "lookDown"  ? 4.15
                            : k == "lookUp"  ? -4.92
                            : k == "relaxed" ? -.03
                            : k == "happy"   ? 2.3
                                             : 0;
                double f = k == "surprised" ? .438 : k == "rant" ? .84 : k == "angry" ? .91 : 1.;
                double a = 38.7 + 12.25 * h * f + dx * s, y = 341.6 + 11.95 * g * f + dy;
                return Pt(place(a, y, 1.035 + .075 * (1 - r * r)), white, .5 + .5 * s * h, .5 + .5 * g);
            },
            -s,
            {"lookLeft", "lookRight", "lookUp", "lookDown", "surprised", "rant", "angry", "relaxed", "happy"});
    }
    void lids() {
        for (bool top : {true, false}) {
            poseGrid(
                complexion, 48, 11,
                [&](double t, double v, const string &k) {
                    // Overlap the hidden lower lid so a blink can close a surprised eye.
                    double cover = (!top && k == blink) ? 21.5 * pow(sin(pi * t), .56) : 0;
                    double y = mix(top ? 300. : 369.5, lid(top, t, k) - cover, v);
                    return faceUV(place(x(t), y, (top ? 1.72 : 1.48) - .55 * smooth(.38, 0, v)));
                },
                top ? s : -s, keys);
        }
        poseGrid(
            detail, 44, 3,
            [&](double t, double v, const string &k) {
                double y = lid(true, t, k) + v * (.25 + 4.45 * pow(sin(pi * t), .61));
                return Pt(place(x(t), y, .704), mix(rgb(0x998c9b), rgb(0xd6ccd5), v));
            },
            s, keys);
        // The thick base of the cat-eye liner and the lower waterline.
        poseGrid(
            detail, 48, 5,
            [&](double t, double v, const string &k) {
                double w = (.102 + 6.07 * pow(sin(pi * .81 * t), .565) + 2.9 * bell(t, .903, .19)) *
                           (k == blink ? .64 : 1.);
                double y = lid(true, t, k) + w * (v - .825);
                V c = mix(rgb(0x0c0912), rgb(0x4c2834), .68 * bell(v, .19, .17));
                return Pt(place(x(t), y, 2.14), c);
            },
            s, keys);
        poseGrid(
            detail, 46, 3,
            [&](double t, double v, const string &k) {
                double w = .1 + 1.83 * pow(t, .71) + 2.61 * smooth(.71, 1, t);
                double y = lid(false, t, k) + w * (v - .51);
                return Pt(place(x(t), y, k == blink ? .34 : 1.87),
                          mix(rgb(0xf3a687), liner, smooth(.04, .32, t)));
            },
            s, keys);
        poseGrid(
            detail, 35, 2,
            [&](double u, double v, const string &k) {
                double t = .03 + .872 * u, arch = sin(pi * u);
                double y = lid(true, t, k) - (3.56 + 6.3 * pow(arch, .64)) + .91 * (v - .5) * arch;
                return Pt(place(x(t), y, 2.03), mix(rgb(0xd5784e), rgb(0x834229), arch));
            },
            s, keys);
        // A broad upward wing, progressively finer lashes, then the lower fringe.
        for (auto l : vector<array<double, 4>>{{.846, 20.46, -8.96, 9.65},
                                               {.908, 11.2, -12.7, 4.22},
                                               {.767, 8.97, -11.84, 3.46},
                                               {.655, 6.14, -8.88, 1.76},
                                               {.916, 12.7, .51, 3.21},
                                               {.528, 4.56, -7.12, 1.16}}) {
            poseGrid(
                detail, 13, 3,
                [&](double u, double v, const string &k) {
                    double a = x(l[0]) + l[1] * u;
                    double y =
                        lid(true, l[0], k) - 1.43 + (l[2] + (k == blink ? 8.2 : 0.)) * u + 1.41 * sin(pi * u);
                    y += l[3] * (v - .45) * pow(1. - .999 * u, .84);
                    // Stand off the cheek towards the tip, also in true profile.
                    return Pt(place(a, y, 2.28 + 12.3 * sq(u) * l[1] / 19), rgb(0x100b15));
                },
                s, keys);
        }
        for (double t : {.541, .633, .724, .799, .866}) {
            poseGrid(
                detail, 9, 2,
                [&](double u, double v, const string &k) {
                    double a = x(t) + (2.21 + 2.28 * (t - .45)) * u;
                    double y = lid(false, t, k) + (4.25 - 4.22 * (t - .5)) * u - .75 * sin(u * pi) +
                               1.73 * (v - .5) * (1 - u * .988);
                    return Pt(place(a, y, k == blink ? .31 : 2.07 + u), liner);
                },
                s, keys);
        }
    }
    double browY(double t, const string &k) {
        static Curve shape{{0, 332.1},     {.064, 333.27}, {.247, 329.64},
                           {.617, 314.77}, {.84, 306.15},  {1, 305.38}};
        double y = shape(t);
        if (k == "angry")
            y += 2.63 - 8.6 * t;
        if (k == "rant")
            y += 3.84 - 14.34 * t;
        if (k == "happy")
            y += (-5.4 + 18 * t) * (s < 0 ? 1 : .12) - 5.5 * sin(t * pi);
        if (k == "relaxed")
            y += (-26. + 27. * t) + s * 4.5;
        if (k == "sad")
            y += -2.9 + 8.42 * t;
        if (k == "surprised")
            y -= 11.47 - 3. * t + 8. * sin(pi * t);
        return y;
    }
    void brow() {
        vector<string> moods(keys.begin() + 1, keys.end());
        poseGrid(
            detail, 40, 7,
            [&](double t, double v, const string &k) {
                double a = mix(9.63, 62., t), y = browY(t, k);
                double w = (.08 + pow(sin(t * pi), .48) * (4.73 - 4.21 * t) + 1.13 * bell(t, .094, .14));
                w *= k == "angry" || k == "rant" ? 1.23 : 1.;
                V c = mix(rgb(0x4c2115), rgb(0xd68742), .96 * smooth(.02, .32, v) * smooth(.945, .7, v));
                c = mix(c, rgb(0x321720), smooth(.58, 1, t));
                return Pt(place(a, y + w * (v - .52), 2.34 * smooth(0, .135, t) + .19), c);
            },
            s, moods);
        for (int j : {0, 1}) {
            poseGrid(
                detail, 3, 12,
                [&](double u, double t, const string &k) {
                    double a = 9.1 - 2.87 * sin(t * 2.52) + j * 3.06 + (u - .5) * (.18 + .88 * sin(pi * t));
                    double y = browY(0, k) + 5.7 - 12.6 * t + j * 2.3;
                    double fade = k == "surprised" || k == "relaxed" || k == "happy" ? -1 : 1.94;
                    return Pt(place(a, y, fade), mix(tanSkin, rgb(0x883617), sin(pi * t) * (j ? .42 : 1.)));
                },
                -s, moods);
        }
    }
};
void eyes() {
    int mat = amber();
    part("20 / Sclera");
    for (int s : {-1, 1})
        Eye(s).sclera();
    part("21 / Irises");
    for (int s : {-1, 1})
        Eye(s).iris(mat);
    for (int s : {-1, 1}) {
        part(s == 1 ? "22 / Left lashes" : "23 / Right lashes");
        Eye(s).lids();
    }
    part("24 / Brows");
    for (int s : {-1, 1})
        Eye(s).brow();
}
} // namespace atelier::kirara
