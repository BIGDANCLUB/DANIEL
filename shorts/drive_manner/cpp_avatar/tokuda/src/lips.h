#pragma once
#include "face.h"
namespace atelier::tokuda {
// The same seam parameters drive every strip. With additive vowels, edges
// remain coincident, even when the expression already shows both rows of teeth.
struct Lip {
    double width, y, rise, gap, round, tilt, teeth, lower;
};
const map<string, Lip> lips{
    {"", {30, 339, 6.8, .06, .72, 0, .01, .01}},     {"smug", {34, 337, 8, 14.5, .75, 7, 8.1, 6.1}},
    {"scheme", {29, 339, 9, .11, .8, 3, .02, .02}},  {"typing", {29, 338, 1, 12.5, .22, 0, 5.9, 5.9}},
    {"pale", {29, 343, -7, 32, .29, 0, 1, .1}},      {"laugh", {34, 342, 9, 55, .57, 0, 7, .1}},
    {"angry", {22, 334, -4, .09, .7, 0, .01, .01}},  {"happy", {32, 338, 8, 16, .72, 0, 5, .1}},
    {"sad", {21, 336, -5, .09, .66, 0, .01, .01}},   {"relaxed", {23, 338, 2, .07, .73, 0, .01, .01}},
    {"surprised", {14, 339, .5, 25, .47, 0, 2, .1}}, {"aa", {21, 339, .9, 22, .55, 0, 3, .1}},
    {"ih", {28, 337, 3, 6, .65, 0, 3.1, 1.6}},       {"ou", {12, 337, 0, 9, .49, 0, .12, .1}},
    {"ee", {25, 338, 3, 12, .67, 0, 3.8, .3}},       {"oh", {15, 339, .6, 19, .51, 0, 1, .1}}};
void mouth() {
    part("25 / Mouth");
    vector<string> keys;
    for (auto &[k, f] : lips)
        if (k != "")
            keys.push_back(k);
    for (int band = 0; band < 8; band++)
        poseGrid(
            detail, 60, band == 3 ? 12 : 4,
            [&](double u, double v, const string &k) {
                auto f = lips.at(k);
                double t = -cos(pi * u), r = max(.00001, 1 - sq(t)), q = pow(r, f.round);
                double x = f.width * t, y = f.y - f.rise * t * t - f.tilt * t;
                double top = y - .46 * f.gap * q, bot = top + f.gap * q, a = top + f.teeth * q,
                       b = bot - f.lower * q;
                bool clench = k == "typing", grin = k == "smug";
                // The teeth meet at the incisors, with a little step near each canine.
                if (clench || grin) {
                    double edge = smooth(.87, .96, abs(t));
                    double step = .95 * bell(abs(t), .73, .061) - .72 * bell(abs(t), .84, .055);
                    if (clench) {
                        double flare = q * sq(t);
                        top -= 12 * flare;
                        bot += 4 * flare;
                        a -= 3.2 * flare;
                        b -= 3.2 * flare;
                    }
                    a += q * (step - (clench ? 11.4 : 7.4) * edge);
                    b += q * (step + (clench ? 10.1 : 5.5) * edge);
                }
                double h = pow(r, 1.69) * (clench ? .08 : grin ? .52 : 1.), depth = 1.53;
                V c = rgb(0x854b41);
                switch (band) {
                case 0:
                    y = top - (1 - v) * h * (2.86 + 1.3 * bell(abs(t), .23, .18));
                    c = rgb(0xe58f7f);
                    break;
                case 1:
                    y = top + (v - .5) * (.22 + (clench || grin ? 1.66 : 1.15) * pow(r, .32));
                    depth += .36 + (clench || grin ? .34 * sq(t) : 0);
                    c = rgb(0x57302a);
                    break;
                case 2:
                    y = mix(top, a, v);
                    c = mix(rgb(0xf8f5f1), white, v);
                    break;
                case 3:
                    y = mix(a, b, v);
                    c = mix(rgb(0x613435), rgb(0x99524e), v);
                    break;
                case 4:
                    y = mix(b, bot, v);
                    c = mix(white, rgb(0xf6f2eb), v);
                    break;
                case 5:
                    y = bot + v * h * 6.3;
                    c = mix(rgb(0xe98b7c), rgb(0xf6afa0), v);
                    break;
                case 6:
                    y = bot + (v - .5) * (.13 + (clench || grin ? 1.45 : .63) * pow(r, .28));
                    c = rgb(0x623831);
                    depth += .35;
                    break;
                case 7:
                    y = mix(mix(a, b, .40 + .59 * sq(t)), b, v);
                    depth += clench || grin ? -.8 : .21;
                    c = mix(rgb(0xc47470), rgb(0xe99789), v);
                    break;
                }
                return Pt(facePoint(x, y) + Z * depth, c);
            },
            1, keys);
    for (int s : {-1, 1})
        poseGrid(
            detail, 4, 25,
            [&](double u, double v, const string &k) {
                auto f = lips.at(k);
                double x = f.width + 3. + 6.1 * sin(pi * .8 * v) + (u - .5) * 1.45 * sin(pi * v);
                double y = f.y - 19 + 23 * v - s * f.tilt - f.rise * .35;
                return Pt(facePoint(x * s, y) + Z * 1.7, mix(rgb(0xe8a684), rgb(0x9a5641), sin(pi * v)));
            },
            s, keys);
}
} // namespace atelier::tokuda
