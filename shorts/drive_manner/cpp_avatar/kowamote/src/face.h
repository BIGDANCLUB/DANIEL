#pragma once
#include "../../kanamori/v2/eyes.h"
#include "../../kanamori/src/ears.h"
#include "../../kanamori/src/mouth.h"
namespace atelier::driver {
using v2::surface;

// Matte skin, cool side planes, very little flush. Keep the same UV space as
// the eyelid and lip inserts so changes in the mouth never open a colour seam.
V pigment(double x, double y) {
    double a = abs(x), edge = a / max(1., head.w(y));
    V c = mix(rgb(0xeab392), rgb(0xf7c8aa), bell(y, 131, 56));
    c = mix(c, rgb(0xd3876d), .58 * smooth(.78, 1, edge));
    c = mix(c, rgb(0xa75f4b),
            .38 * bell(a, 22, 15) * bell(y, 117, 9.7) + .27 * bell(a, 9, 5) * bell(y, 111, 12));
    c = mix(c, rgb(0xcb7d60), .26 * bell(a, 23, 14) * bell(y, 131, 4.4));
    c = mix(c, rgb(0xffdfc5), .61 * bell(a, 32, 5.6) * bell(y, 138, .92));
    c = mix(c, rgb(0xbe775c), .43 * smooth(81. + 13 * smooth(34, 48, a), 68., y));
    c = mix(c, rgb(0xffecd9), .88 * bell(x, -2.3, 1.31) * bell(y, 137.1, 2.14));
    c = mix(c, rgb(0xae5842), .79 * bell(x, 0, 5) * bell(y, 145.4, 1.5));
    c = mix(c, rgb(0xbe7764), .46 * bell(x, .7, 8.7) * bell(y, 172.9, 1.65));
    c = mix(c, rgb(0xffdcc4), .76 * bell(x, -2.3, 4.9) * bell(y, 169.4, .61));
    c = mix(c, rgb(0xb28479), .26 * smooth(163, 197, y) * smooth(9, 35, a));
    return c;
}
void features() {
    v2::face();
    int tex = materials[complexion].texture;
    Bitmap faceMap(1024, 1024);
    for (int j = 0; j < faceMap.h; j++)
        for (int i = 0; i < faceMap.w; i++)
            faceMap.set(i, j, pigment((i + .5) * 120 / faceMap.w - 60, 41 + (j + .5) * 172 / faceMap.h));
    imgs[tex] = {"Kowamote | complexion", faceMap.png()};
    materials[complexion].name = imgs[tex].first;
    materials[v2::jawGuide].name = "Kowamote | jaw outline";
    for (auto &v : parts.front().primitives[skin].pts)
        v.c = mix(rgb(0xe2a584), rgb(0xc17f68), smooth(20, -38, v.p.z));

    // Tapered folds radiate from the eyes, with a softly shaded plane beside the nose.
    for (int s : {-1, 1}) {
        auto mark = [&](vector<V> path, V colour, double r) {
            wire(
                [&](double t) {
                    V p = spline(path, t);
                    return surface(s * p.x, p.y) + Z * .98;
                },
                colour, r, 22, .998);
        };
        mark({{14, 143}, {18.6, 146}, {22.8, 151.4}, {26.7, 161}, {27.7, 165.5}}, rgb(0xa15b46), .47);
        mark({{16, 130}, {24, 132.9}, {32, 132.7}, {36, 130}}, rgb(0xb27259), .4);
        mark({{38, 124}, {41, 124.7}, {44, 127}}, rgb(0x95523d), .46);
        mark({{38, 122.6}, {40.3, 121.9}, {43, 121.7}}, rgb(0xaf664f), .34);
        mark({{.1, 89}, {12, 89.7}, {22, 88.9}, {27, 89.34}}, rgb(0xc38163), .34);
    }
    makeEars();
    // Narrow, cool dark irises with the two v4 catchlights. The lower eyelid
    // cuts the reflection off when the actor directs his gaze downward.
    Bitmap iris(512, 512);
    for (int j = 0; j < 512; j++)
        for (int i = 0; i < 512; i++) {
            double x = (i + .5) / 256 - 1, y = (j + .5) / 256 - 1, r = hypot(x, y), a = atan2(y, x);
            V c = mix(rgb(0x15121e), rgb(0x755342), smooth(-.31, .66, y));
            c += V{23, 22, 25} * (sin(51 * a) + cos(33 * a) * .5) * bell(r, .675, .19) * smooth(-.36, .61, y);
            c = mix(c, rgb(0x12111c), smooth(.79, .944, r));
            c = mix(c, rgb(0x120f18), smooth(.518, .391, hypot(x * 1.21, y + .076)));
            c = mix(c, rgb(0xe6c18d), .84 * bell(x, .13, .41) * bell(y, .674, .079));
            for (V dot : vector<V>{{-.39, -.176, .193}, {.42, -.021, .101}}) {
                c = mix(c, white, smooth(1.1, .85, hypot(x - dot.x, (y - dot.y) * 1.18) / dot.z));
            }
            iris.set(i, j, c);
        }
    int mat = paint("Kowamote | smoked umber irises", iris);
    part("20 / Sclera");
    for (int s : {-1, 1})
        v2::Eye(s).whiteEye();
    part("21 / Irises");
    for (int s : {-1, 1})
        v2::Eye(s).iris(mat);
    for (int s : {1, -1}) {
        part(s > 0 ? "22 / Left lids" : "23 / Right lids");
        v2::Eye eye(s);
        eye.keys = {"angry", "lookDown", "lookUp", s > 0 ? "blinkLeft" : "blinkRight"};
        eye.lids();
    }
    part("24 / Brows");
    for (int s : {1, -1}) {
        auto yAt = [&](double t, const string &k) {
            double y = 104.8 - 4.9 * t - 2.95 * sin(pi * t) + 2.8 * smooth(.74, 1, t);
            return y + (k == "angry" ? 7.61 - 12.26 * t : .23 * s);
        };
        auto brow = [&](double t, double v, const string &k) {
            double x = 5.4 + 37.1 * t;
            double w = .07 + 7.83 * pow(max(0., sin(pi * pow(t, .62))), .39) * (1.27 - .71 * t);
            return surface(s * x, yAt(t, k) + (v - .5) * w) + Z * 1.46;
        };
        poseGrid(detail, 48, 6,
                 [&](double t, double v, const string &k) {
                     return Pt(brow(t, v, k), mix(rgb(0x17151e), rgb(0x37323a), .77 * sin(pi * v)));
                 },
                 s, {"angry"});
        for (int i = 0; i < 13; i++) {
            poseGrid(detail, 9, 1,
                     [&](double t, double v, const string &k) {
                         double f = .012 + .053 * i;
                         return Pt(brow(f + .013 + .063 * t, .37 - .45 * t + .11 * (v - .5) * (1 - t), k) +
                                       Z * .46,
                                   rgb(i % 4 ? 0x27232a : 0x6e6461));
                     },
                     s, {"angry"});
        }
        poseGrid(detail, 19, 1,
                 [&](double t, double v, const string &k) {
                     double y = yAt(0, k) + 4.7 - t * 17;
                     double x = 3.48 - 1.37 * sin(pi * t) + 2.9 * t * t + (v - .5) * .88 * sin(pi * t);
                     return Pt(surface(s * x, y) + Z * .67, mix(rgb(0xe8ac8e), rgb(0x874839), sin(pi * t)));
                 },
                 s, {"angry"});
    }
}

// A closed, almost horizontal resting line. Keep the v2 lip patch and the
// dental arch topology. Only vowels move the mouth, independently of glare.
struct Voice {
    const vector<string> keys = {"aa", "ih", "ou", "ee", "oh"};
    Speech drawing(const string &key) const {
        if (key.empty())
            return {19.61, 0., 163.3, -1.35, .19, .066, .72, .23, .09};
        auto m = shapes.at(key);
        m.skew *= .14;
        m.rise *= .36;
        m.shift *= .23;
        m.width *= .93;
        m.height *= .86;
        return m;
    }
    V lip(double t, double v, const string &key) const {
        auto m = drawing(key);
        double x = m.shift + t * m.width;
        double d = pow(max(0., 1 - t * t), m.round);
        double y = m.y - m.rise * t * t - m.skew * t + (v - .428) * m.height * d;

        V p = surface(x, y);
        p.z += d * (key == "ou" || key == "oh" ? 3.42 : 1.44) - .55 * pow(abs(t), 4);
        return p;
    }
    V patch(double t, double v, bool top, const string &key) const {
        V a = lip(t, !top, key);
        V p = surface(mix(a.x, 34 * t, v), mix(a.y, top ? 148. : 184., v));
        p.z += sq(1 - v) * (a.z - surface(a.x, a.y).z);
        return p;
    }
    void cheeks() {
        part("25 / Cheeks and lips");
        for (int s : {-1, 1}) {
            bool top = s < 0;
            poseGrid(
                complexion, 64, 12,
                [&](double u, double v, const string &key) { return faceUV(patch(u * 2 - 1, v, top, key)); },
                s, keys);
            poseGrid(
                complexion, 12, 24,
                [&](double u, double v, const string &key) {
                    V a = lip(s, 0, key);
                    V p = surface(mix(a.x, 34. * s, u), mix(a.y, 148 + 36 * v, u));
                    p.z -= .55 * sq(1 - u);
                    return faceUV(p);
                },
                s, keys);
            poseGrid(
                detail, 64, 4,
                [&](double u, double v, const string &key) {
                    double t = 2 * u - 1;
                    V p = lip(t, !top, key);
                    double w =
                        (top ? 1.24 : .91) * (.67 + .53 * abs(t)) * (.47 + .53 * pow(sin(pi * u), .25));
                    p.y += w * (v - .49);
                    p.z += top ? .63 : .45;
                    V c = mix(rgb(0x341922), rgb(top ? 0x6a302b : 0x9d4939), bell(t, .03, .53));
                    return Pt(p, c);
                },
                1, keys);
        }
    }
    void inside() {
        part("26 / Cavity, teeth and tongue");
        auto at = [&](double t, double v, const string &key, double depth) {
            V p = lip(t, v, key);
            p.z -= depth * sqrt(max(0., 1 - t * t));
            return p;
        };
        poseGrid(
            detail, 64, 14,
            [&](double u, double v, const string &key) {
                double t = 2 * u - 1;
                V c = mix(rgb(0x381421), rgb(0x832f40), smooth(.06, .81, v));
                c = mix(c, rgb(0x38121c), .81 * smooth(.63, 1, abs(t)));
                return Pt(at(t, v, key, 2.61 * pow(sin(pi * v), .57)), c);
            },
            1, keys);
        // The curved boundary of the tongue is a sampled arc, not a colour
        // threshold on the sparse cavity grid. It stays behind both rows.
        poseGrid(
            detail, 56, 12,
            [&](double u, double v, const string &key) {
                double t = (2 * u - 1) * .86;
                double y = .482 + .314 * sq(t) + .06 * bell(t, .04, .076);
                V c = mix(rgb(0xd55c66), rgb(0xffa39a), smooth(.01, .81, v));
                c = mix(c, rgb(0xffc3ac), .61 * bell(t, -.24, .31) * bell(v, .44, .067));
                c = mix(c, rgb(0x96313e), .81 * bell(t, .038, .037) * smooth(.45, 0, v));
                return Pt(at(t, mix(y, .932, v), key, 1.37), c);
            },
            1, keys);
        for (bool top : {true, false}) {
            for (int i = 0; i < 8; i++) {
                static const double cuts[] = {-.951, -.803, -.559, -.287, 0, .287, .559, .803, .951};
                poseGrid(
                    detail, 10, 6,
                    [&](double u, double v, const string &key) {
                        auto m = drawing(key);
                        double corner = pow(abs(u * 2 - 1), 6);
                        double inset = .0013 + (.0014 + .011 * pow(v, 5)) * corner;
                        double t = mix(cuts[i], cuts[i + 1], u) + (1 - 2 * u) * inset;
                        double arch = 1. - .072 * corner;
                        double fill = (top ? m.teeth : m.lower) * arch * min(1., 5.38 * (1 - abs(t)));
                        double a = mix(.013, fill, v);
                        V c = mix(rgb(0xdcbdb3), rgb(0xfff9f2), smooth(-.24, .42, v));
                        c *= 1 - .141 * pow(abs(t), 3) - .059 * corner;
                        return Pt(at(t, top ? a : 1 - a, key, .29 + .28 * v + .23 * corner), c);
                    },
                    top ? 1 : -1, keys);
            }
            // A dark rim connects the cavity and lips at grazing angles.
            poseGrid(
                detail, 64, 2,
                [&](double u, double v, const string &key) {
                    return Pt(at(u * 2 - 1, top ? .018 * v : 1. - .018 * v, key, 1.12 * v), rgb(0x4a1d24));
                },
                top ? 1 : -1, keys);
        }
        // Use a reversed hull behind the teeth for the profile contour.
        // A central stroke here would show across the tongue in oblique views.
        poseGrid(
            detail, 64, 14,
            [&](double u, double v, const string &key) {
                double t = 2 * u - 1;
                V p = lip(t, v, key);
                p.z += .108 * sqrt(max(0., 1. - t * t));
                return Pt(p, rgb(0x582b2c));
            },
            -1, keys);
    }
};
} // namespace atelier::driver
