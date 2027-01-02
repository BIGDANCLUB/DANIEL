#pragma once
#include "../kanamori/v2/face.h"
#include "../kanamori/src/mouth.h"

namespace atelier::v2 {
// Use the v1 viseme set and the same sampling order for every primitive.
struct Smile : Mouth {
    Smile() { keys.insert(keys.end(), {"smug", "laugh", "pale"}); }
    Speech drawing(const string &key) const {
        if (key.empty())
            return {22.5, 0, 161.8, -4.25, .24, 5.88, .735, .58, .411};
        if (key == "smug")
            return {23.85, -1.0, 162, .20, -4.85, 7.7, .735, .58, .411};
        if (key == "laugh")
            return {25.55, .7, 162.5, 4.6, 1.3, 18.45, .71, .35, .22};
        if (key == "pale")
            return {18., 0., 162.3, -3.85, 0., 9.5, .71, .26, .18};
        if (key == "happy")
            return {27.85, 3.29, 162.74, 5.06, 6.37, 21.03, .678, .295, .187};
        if (key == "angry")
            return {22.38, .79, 163.4, -3.65, 1.33, 7.91, .66, .46, .424};
        if (key == "sad")
            return {21.95, .24, 164.14, -6.18, -.41, .088, .676, .24, .16};
        if (key == "relaxed")
            return {20.88, 1.28, 162.45, 4.75, 4.02, .052, .667, .3, .2};
        return shapes.at(key);
    }
    V lip(double t, double v, const string &key) const {
        auto m = drawing(key);
        double x = m.shift + t * m.width;
        double d = pow(max(0., 1 - t * t), m.round);
        double y = m.y - m.rise * t * t - m.skew * t + (v - .428) * m.height * d;
        if (key == "sad")
            y -= .71 * bell(abs(t), .694, .266);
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
                [&](double u, double v, const string &key) {
                    return faceUV(patch(u * 2 - 1, v, top, key));
                },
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
            // One high hooked crease, and a shorter fold on the other cheek.
            for (int k : {0, 1}) {
                poseGrid(
                    detail, 18, 1,
                    [&](double u, double v, const string &key) {
                        V tip = lip(s, .5, key);
                        double slope = key == "sad" ? .71 : 1.;
                        double x = tip.x + s * (1.06 + 2.66 * sin(u * pi) + k * 1.73 +
                                                (v - .5) * (k ? .51 : 1.04) * sin(pi * u));
                        double y = tip.y +
                                   slope * ((s > 0 ? -4.27 : -3.69) + (s > 0 ? 8.64 : 6.97) * u + k * 1.67);
                        V p = surface(x, y) + Z * 1.86;
                        V c = mix(rgb(0xe5a086), rgb(0x703825), (k ? .49 : 1.) * sin(pi * u));
                        if (key == "sad" || key == "surprised" || key == "relaxed" || key == "ou" ||
                            key == "oh")
                            p.z -= k ? 7. : 0.;
                        return Pt(p, c);
                    },
                    -s, keys);
            }
        }
    }
    void inside() {
        part("26 / Smile teeth and tongue");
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
        // Continue the profile contour over both moving lip sheets.
        for (bool top : {true,false}) {
            poseGrid(detail, 32, 12, [&](double u,double v,const string &key){
                double t=u-.5;
                V p=patch(t,v,top,key);
                p.z+=.74*smooth(.5,.12,abs(t));
                return Pt(p,rgb(0x4d2928));
            },top?1:-1, keys);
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
void mouth() {
    Smile m;
    m.cheeks();
    m.inside();
}
} // namespace atelier::v2
