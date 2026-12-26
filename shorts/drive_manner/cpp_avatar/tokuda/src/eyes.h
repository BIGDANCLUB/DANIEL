#pragma once
#include "face.h"
namespace atelier::tokuda {
int amber() {
    Bitmap map(512, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) / 256. - 1, y = (j + .5) / 256. - 1, r = hypot(x, y), a = atan2(y, x);
            double band = y + .17 * x * x;
            V c = mix(rgb(0x27191a), rgb(0x593a2d), smooth(-.46, .22, band));
            c = mix(c, rgb(0x82523c), smooth(.02, .63, band));
            c = mix(c, rgb(0xb17957), smooth(.41, .71, band));
            c += V{47, 48, 31} * (.6 * sin(a * 24) + .28 * sin(a * 45) + .22 * sin(a * 67)) *
                 bell(r, .685, .177) * smooth(-.1, .35, y);
            double pupil = oval(x, y, 0, -.081, .312, .415);
            c += V{38, 28, 12} * bell(pupil, 1., .11);
            c = mix(c, rgb(0x160912), smooth(1.06, .96, pupil));
            c = mix(c, rgb(0x150f12), smooth(.824, .922, r));
            c = mix(c, rgb(0xfbd1a1), .63 * bell(x, 0, .31) * bell(y, .713, .089));
            double flash = oval(x + .49 * y, y, -.614, -.102, .218, .195);
            c += V{68, 57, 37} * bell(flash, 0, 1.75);
            c = mix(c, rgb(0xfffefc), smooth(1.08, .89, flash));
            c = mix(c, rgb(0xfffcf3),
                    smooth(1.12, .84, oval(x, y, .552, .175 + .58 * (x - .54), .164, .084)));
            c = mix(c, white, smooth(1.15, .79, oval(x, y, -.33, -.008, .048, .046)));
            c = mix(c, rgb(0xffefb6), smooth(1.32, .82, oval(x, y, -.48, .39, .059, .07)));
            map.set(i, j, c);
        }
    return paint("Tokuda | warm chestnut", map);
}
struct Eye {
    int s;
    string blink;
    vector<string> keys;
    explicit Eye(int s)
        : s(s), blink(s == 1 ? "blinkLeft" : "blinkRight"),
          keys{blink,   "angry", "smug", "scheme",  "typing",   "pale",
               "laugh", "happy", "sad",  "relaxed", "surprised"} {}
    double x(double t) const { return 23. + 37. * t; }
    double lid(bool top, double t, const string &k) const {
        double arch = pow(max(.0, sin(pi * t)), .70), a = 1 - 2 * t;
        double edge = 264 + 2.1 * t, up = -11.4 - 1.6 * a, lo = 7.4 + 1.2 * a;
        if (k == blink)
            return edge + 5.2 * arch + (top ? .3 : -.3);
        if (k == "laugh")
            return edge - 9.2 * arch + (top ? .3 : -.3);
        if (k == "angry" || k == "typing") {
            edge += 8.6 * a;
            up = k == "typing" ? -1.4 : -4.4;
            lo = 6.9;
        }
        if (k == "smug") {
            edge -= 4 * t;
            up = -1.;
            lo = 7.4;
        }
        if (k == "scheme") {
            edge += 5.6 * a;
            up = -2.1;
            lo = 5.6;
        }
        if (k == "sad") {
            edge -= 3. * a;
            up = -6.4;
        }
        if (k == "happy") {
            lo = .4;
            up = -10.2;
        }
        if (k == "relaxed") {
            up = -3.2;
            lo = 5.;
        }
        if (k == "surprised" || k == "pale") {
            up = -17.9;
            lo = 14.8;
            edge -= 1.;
        }
        return edge + arch * (top ? up : lo);
    }
    V place(double a, double y, double lift) const { return facePoint(a * s, y) + Z * lift; }
    void sclera() {
        grid(
            detail, 46, 16,
            [&](double t, double v) {
                double wide = smooth(0, .14, min(t, 1 - t));
                double y = mix(lid(true, t, "") - 17.6 * wide, lid(false, t, "") + 13. * wide, v);
                V c = mix(rgb(0xfffdf9), rgb(0xffdbcd), pow(abs(2 * t - 1), 6) * .82);
                return Pt(place(x(t), y, .41), c);
            },
            s);
    }
    void iris(int mat) {
        poseGrid(mat, 56, 12,
                 [&](double u, double v, const string &k) {
                     double r = .0002 + .9998 * v, h = cos(u * tau) * r, g = sin(u * tau) * r;
                     double dx = k == "lookLeft" ? 5.9 : k == "lookRight" ? -5.9 : 0;
                     double dy = k == "lookDown"  ? 4.15
                                 : k == "lookUp"  ? -4.92
                                 : k == "relaxed" ? -.03
                                 : k == "typing"  ? 6.1
                                 : k == "smug"    ? 1.7
                                 : k == "scheme"  ? 3.2
                                 : k == "happy"   ? -2.
                                                  : 0;
                     double f = k == "surprised" ? .438
                                : k == "pale"    ? .235
                                : k == "typing"  ? .58
                                : k == "scheme"  ? .69
                                : k == "angry"   ? .91
                                                 : 1.;
                     double a = 38.7 + 9.68 * h * f + dx * s, y = 263.4 + 10.75 * g * f + dy;
                     return Pt(place(a, y, 1.035 + .075 * (1 - r * r)), white, .5 + .5 * s * h, .5 + .5 * g);
                 },
                 -s,
                 {"lookLeft", "lookRight", "lookUp", "lookDown", "surprised", "typing", "scheme", "smug",
                  "pale", "angry", "relaxed", "happy"});
    }
    void lids() {
        for (bool top : {true, false}) {
            poseGrid(
                complexion, 48, 11,
                [&](double t, double v, const string &k) {
                    // Overlap the hidden lower lid so a blink can close a surprised eye.
                    double cover = (!top && (k == blink || k == "laugh")) ? 15.5 * pow(sin(pi * t), .56) : 0;
                    double y = mix(top ? 224. : 298., lid(top, t, k) - cover, v);
                    // At grazing angles the cover also needs to extend past the side of the white.
                    double margin = (2 * t - 1) * 3.1 * (1 - v);
                    return faceUV(place(x(t) + margin, y, (top ? 1.72 : 1.48) - .55 * smooth(.38, 0, v)));
                },
                top ? s : -s, keys);
        }
        poseGrid(
            detail, 44, 3,
            [&](double t, double v, const string &k) {
                double y = lid(true, t, k) + v * (.25 + 3.2 * pow(sin(pi * t), .61));
                return Pt(place(x(t), y, .704), mix(rgb(0x998c9b), rgb(0xd6ccd5), v));
            },
            s, keys);
        poseGrid(
            detail, 48, 4,
            [&](double t, double v, const string &k) {
                double w = (.22 + 3.26 * pow(sin(pi * t), .66) + 1.8 * bell(t, .81, .24));
                return Pt(place(x(t), lid(true, t, k) + w * (v - .74), 2.29), rgb(0x291e1c));
            },
            s, keys);
        poseGrid(
            detail, 46, 3,
            [&](double t, double v, const string &k) {
                double w = .11 + .78 * pow(t, .62) + .6 * smooth(.71, 1, t);
                return Pt(
                    place(x(t), lid(false, t, k) + w * (v - .51), k == blink || k == "laugh" ? .33 : 1.93),
                    mix(rgb(0xf4b294), liner, smooth(.29, .96, t)));
            },
            s, keys);
        for (int j : {0, 1})
            poseGrid(
                detail, 30, 3,
                [&](double u, double v, const string &k) {
                    double t = .02 + u * (j ? .44 : .59), arch = sin(pi * u);
                    double y = lid(true, t, k) - (4 + arch * 2.1 + j * 8) + (v - .5) * arch * (j ? 3.2 : 1.);
                    return Pt(place(x(t), y, 2.01), j ? rgb(0xd49774) : rgb(0x89573e));
                },
                s, keys);
        for (auto l :
             vector<array<double, 4>>{{.87, 8., 1.2, 3.6}, {.82, 5., -3., 1.35}, {.74, 3.4, -3.9, 1.1}}) {
            poseGrid(
                detail, 10, 3,
                [&](double u, double v, const string &k) {
                    double y =
                        lid(true, l[0], k) - .7 + l[2] * u + sin(pi * u) + l[3] * (v - .5) * (1 - .997 * u);
                    return Pt(place(x(l[0]) + l[1] * u, y, 2.38 + 6 * sq(u)), rgb(0x291e1c));
                },
                s, keys);
        }
    }
    double browY(double t, const string &k) {
        double arch = sin(t * pi), y = 226 + 7 * t - 9 * arch;
        if (k == "angry" || k == "typing" || k == "scheme")
            y += (k == "typing" ? 24 : 19) - 30 * t + 5 * arch;
        if (k == "smug")
            y += s == 1 ? -13 + 3 * t : 14 - 21 * t;
        if (k == "sad" || k == "pale")
            y += -9. + 9 * t + 9 * arch;
        if (k == "happy" || k == "laugh")
            y -= 4 * arch + 2;
        if (k == "surprised")
            y -= 10.;
        if (k == "relaxed")
            y += 5.;
        return y;
    }
    void brow() {
        vector<string> moods(keys.begin() + 1, keys.end());
        poseGrid(
            detail, 40, 5,
            [&](double t, double v, const string &k) {
                double a = mix(21., 64., t), w = .11 + pow(sin(pi * t), .62) * (8.4 - 6.4 * t);
                return Pt(place(a, browY(t, k) + w * (v - .5), 2.52),
                          mix(rgb(0x392524), rgb(0x67463a), v * .82));
            },
            s, moods);
        for (int j : {0, 1}) {
            poseGrid(
                detail, 18, 2,
                [&](double t, double v, const string &k) {
                    double y =
                        272 + j * 4 + 3 * t + j * 2 * t - 1.23 * sin(t * pi) + .68 * (v - .5) * sin(t * pi);
                    return Pt(place(57 + 9 * t, y + 2 * (lid(false, .72, k) - 270) * .31, 2.45),
                              rgb(0xc98c6c));
                },
                s, moods);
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
} // namespace atelier::tokuda
