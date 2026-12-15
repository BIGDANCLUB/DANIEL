#pragma once
#include "officer.h"
namespace atelier {
struct Take {
    string name, line;
    int frames;
};
const vector<Take> takes = {{"Stand", "まじめ", 45},
                            {"Smile", "少し笑う", 45},
                            {"Stern", "きびしい", 45},
                            {"Walk", "歩いて近づく", 84},
                            {"Window", "窓の高さまでかがんで話す", 87},
                            {"Tablet", "画面を持ち上げて見せる", 78},
                            {"Signal", "手のひらで合図する", 69},
                            {"Talk", "柵の外で話す", 72}};
double pulse(double a, double b, double c, double d, double t) {
    return smooth(a, b, t) * smooth(d, c, t);
}
void speak(Pose &p, double t) {
    // Editable vowel beats. Use external lip sync by overriding the vowels in seek().
    vector<string> vowels = {"ou", "aa", "aa", "oh", "aa", "ih", "ee", "ih", "aa", "ih", "aa", "ee"};
    for (int i = 0; i < int(vowels.size()); ++i) {
        double f = t - .132 * i;
        p.values[vowels[i]] += .65 * pulse(-.097, -.019, .009, .085, f);
    }
}
void march(Pose &p, double t) {
    auto &r = p.rig;
    // Four alternating steps, with double support. Solve each ankle after moving the pelvis.
    double u = t / .7, k = pulse(0, .43, 3.57, 4, u), stride = 246.;
    double z = stride * (smooth(0, 1, u) * .5 + smooth(1, 2, u) + smooth(2, 3, u) + smooth(3, 4, u) * .5);
    double swing = sin(pi * (u + .5)) * k;
    p.shift = {-15 * sin(pi * u) * k, (18. - 8 * sq(sin(pi * u))) * k, z};
    p.local[r.hips] = rot(-1 * k, 3.1 * swing, 1.2 * sin(pi * u) * k);
    for (int s : {1, -1}) {
        auto &b = s > 0 ? r.left : r.right;
        double d = s > 0 ? smooth(.05, .95, u) + 2 * smooth(2.05, 2.95, u)
                         : 2 * smooth(1.05, 1.95, u) + smooth(3.05, 3.95, u);
        double f = clamp(fmod(u + (s < 0 ? 1. : 0.), 2.), 0., 1.);
        p.leg(s, p.rest(b.ankle) + V{0, -37 * sq(sin(pi * f)), d * stride});
        p.local[b.arm] = rot(-17. * s * swing, 0, s * (81. - 3 * k));
        p.local[b.elbow] = rot(0, -s * (6. + k * 8.), s * 1.4);
    }
    p.local[r.waist] = rot(-2 * k, -5.1 * swing);
    p.local[r.chest] = rot(-1 * k, -2 * swing, -1.2 * sin(pi * u) * k);
    p.local[r.head] = rot(k * 2, 4 * swing);
}
void speakAtWindow(Pose &p, double t) {
    auto &r = p.rig;
    double b = pulse(.08, .79, 2.32, 2.89, t);
    p.shift = {0, 62 * b, -54 * b};
    p.local[r.hips] = rot(-13 * b);
    p.local[r.waist] = rot(-8 * b);
    p.local[r.chest] = rot(-5 * b);
    p.local[r.neck] = rot(8 * b);
    p.local[r.head] = rot(9 * b + 1.3 * sin(t * 6), 3 * b);
    p.values["lookDown"] = .24 * b;
    for (int s : {-1, 1}) {
        auto &arm = s > 0 ? r.left : r.right;
        p.leg(s, p.rest(arm.ankle));
        p.local[arm.arm] = rot(18 * b, 0, 81 * s);
        p.local[arm.elbow] = rot(0, -s * (6. + 10 * b), 1.4 * s);
    }
    speak(p, t - .68);
}
void screen(Pose &p, double t) {
    auto &r = p.rig;
    double raise = pulse(.16, .98, 2.23, 2.59, t);
    p.plate = {-7 * raise, 434. - 128 * raise, 188. + 66 * raise};
    p.local[r.waist] = rot(-3 * raise);
    p.local[r.head] = rot(-14 + 10 * raise, 1.6 * raise);
    p.local[r.neck] = rot(-4 + 3 * raise);
    p.values["lookDown"] = .7 - .66 * raise;
    for (int s : {-1, 1}) {
        auto &arm = s > 0 ? r.left : r.right;
        // Support each bottom corner with the palm. The thumb falls on the bezel.
        V wrist = p.plate + V{s * 61., 71.41, -48.15};
        Q hand = Q::axis(Z * s, 180) * Q::align(X, Z * s);
        p.aimArm(s, wrist, {s * .87, 1., -.63}, hand);
        p.local[arm.fingers[4][0]] = rot(0, 0, 7.53 * s) * rot(-34, 12 * s, 44 * s);
        for (int j = 0; j < 4; j++) {
            const auto &f = arm.fingers[j];
            p.local[f[0]] = rot(0, 0, (j == 3 ? 42. : 51.) * s);
            p.local[f[1]] = rot(0, 0, 51 * s);
            p.local[f[2]] = rot(0, 0, 27 * s);
        }
    }
    speak(p, t - .63);
}
void signal(Pose &p, double t) {
    auto &r = p.rig;
    double k = pulse(.14, .785, 1.64, 2.23, t);
    auto &b = r.right;
    V target = mix(V{-165, 554, 23}, V{-226, 201, 184}, k);
    target.z += 112 * sin(k * pi);
    Q open = Q::frame(unit({.085, .994, -.031}), Z);
    p.aimArm(-1, target, {-.68, .88, -.72}, blend(rot(0, 0, -84), open, k));
    for (int i = 0; i < 4; i++)
        for (int j : b.fingers[i])
            p.local[j] = blend(p.local[j], rot(0, (i - 1.5) * 1.35, 0), k);
    p.local[r.neck] = rot(0, -6 * k);
    p.local[r.head] = rot(-3 * k, -5 * k);
    p.values["lookRight"] = .36 * k;
}
void act(Pose &p, const Take &take, double t) {
    auto &r = p.rig;
    string a = take.name;
    if (a == "Walk")
        march(p, t);
    if (a == "Window")
        speakAtWindow(p, t);
    if (a == "Tablet")
        screen(p, t);
    if (a == "Signal")
        signal(p, t);
    if (a == "Talk") {
        double nod = pulse(.11, .47, .63, 1.01, t);
        p.local[r.head] = rot(-5 * nod + 1.28 * sin(4 * t), -1.79 * sin(2.24 * t));
        p.local[r.chest] = rot(-1.7 * nod);
        p.values["firm"] = .43 + .45 * smooth(.78, 1.18, t);
        speak(p, t - .31);
    }
    if (a == "Smile")
        p.values["happy"] = .77;
    if (a == "Stern" || a == "Signal")
        p.values["firm"] = 1;
    double blink = pulse(.143, .222, .244, .333, t);
    p.values["blinkLeft"] = p.values["blinkRight"] = blink;
    p.fk();
}
} // namespace atelier
