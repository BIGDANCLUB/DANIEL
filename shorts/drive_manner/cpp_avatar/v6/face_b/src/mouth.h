#pragma once
#include "face.h"

namespace atelier::v5 {
void mouth() {
    part("25 / Lips");
    vector<string> keys;
    for (auto &[name, shape] : mouths)
        if (!name.empty())
            keys.push_back(name);
    Bitmap map(512, 384);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = (i + .5) * 2 / map.w - 1, v = (j + .5) / map.h;
            // すっきりした口の中：やわらかい赤と、丸い舌だけ。ぬれた光や歯ぐきは描かない
            V c = mix(rgb(0x7c3440), rgb(0xa94c55), smooth(.05, .75, v));
            double tongue = .60 + .30 * sq(t);
            c = mix(c, mix(rgb(0xe67f7f), rgb(0xf59d95), smooth(.6, 1., v)), smooth(tongue - .035, tongue + .035, v));
            double teeth = .15 * smooth(.80, .52, abs(t));
            c = mix(c, rgb(0xfff8f3), smooth(teeth + .012, teeth - .012, v) * smooth(.80, .70, abs(t)));
            map.set(i, j, c);
        }
    int inside = paint("Minase | mouth interior", map);
    enum { Cavity, Upper, Lower, Enamel, Glint, Tint, Profile };
    for (int plane : {Cavity, Upper, Lower, Enamel, Glint, Tint, Profile}) {
        // Tint shares the lit skin palette. Only the little wet glint
        // should stay bright at night.
        int layer = plane == Cavity ? inside : (plane == Tint ? skin : detail);
        poseGrid(
            layer, 48,
            plane == Cavity || plane == Profile ? 16
            : plane == Enamel || plane == Tint  ? 8
                                                : 4,
            [&](double u, double v, const string &key) {
                auto f = mouths.at(key);
                double t = -cos(pi * u);
                if (plane == Glint)
                    t = t * .196 - .083;
                if (plane == Enamel)
                    t *= .828;
                double d = pow(max(0., 1. - t * t), f.round);
                double x = t * f.width, gap = d * f.gap, mid = f.y - f.rise * t * t + .06 * bell(t, 0, .33);
                if (key == "scream" || key == "sad") {
                    mid -= .35 * bell(abs(t), .59, .34);
                    gap *= 1. + .24 * sq(t);
                }
                double open = smooth(.10, 3., f.gap);
                double fraction = upperShare(key);
                double y = mid - fraction * gap;
                double w = f.line * (.18 + .82 * pow(sin(pi * u), .61)) * (.87 + .96 * pow(abs(t), 3));
                double lift = .35 + .18 * open;
                V c = white;
                if (plane == Cavity || plane == Profile)
                    y += gap * v;
                if (plane == Profile) {
                    // An inward-facing edge around the aperture appears
                    // only as the mouth turns away from the camera.
                    lift += (.64 - .46 * smooth(.74, 1., v)) * open * smooth(.74, .19, abs(t));
                    c = mix(rgb(0xffdbbb), rgb(0xffeed7), .91 * sin(pi * v));
                }
                if (plane == Upper) {
                    y += w * (v - .49);
                    c = mix(rgb(0x6d2e2a), rgb(0xa85248), .7 * bell(t, 0, .52));
                    lift += .12;
                }
                if (plane == Lower) {
                    y += gap + w * (v - .55) * .42;
                    c = mix(rgb(0xb7655b), rgb(0xe39a89), .85 * bell(t, 0, .6));
                    lift += .088;
                }
                if (plane == Enamel) {
                    // Fold the enamel into the top lip for other shapes. The
                    // strip grows with the viseme so a gentle "ih" can also
                    // reveal teeth. Keep a tiny nonzero rest row for compact().
                    const bool show = key == "grin" || key == "ih";
                    y += (show ? gap : .006) * v;
                    lift += .062;
                    c = mix(rgb(0xfffaf6), rgb(0xecd6d4), .6 * sq(t));  // 歯は1枚の白で、線を入れない
                }
                if (plane == Glint) {
                    y += gap + .9 + (v - .5) * .02 * sin(pi * u);  // ぬれた光は使わない
                    c = rgb(0xffdcc8);
                    lift += .06;
                }
                if (plane == Tint) {
                    y += gap + d * (.04 + v * (1.9 + .3 * open));
                    c = mix(rgb(0xf3a897), rgb(0xffddc6), .28 + .72 * smooth(.0, .8, v));
                    lift = (lift - .11) * (1. - .95 * smooth(.11, 1., v));
                }
                // Keep the sides clear of the cheek through wide blends.
                // A small clearance at the lip centre lets the skin roll
                // around the lower rim in profile.
                lift *= 1. - .47 * open * bell(x, 0., 3.1);
                lift += (key == "scream" ? 1.25 : .22 * open) * smooth(1.3, 7.4, abs(x));
                // The rounded lower lip grows with the opening. Keeping
                // all of its layers on the moving skin avoids an exposed
                // flat edge at the silhouette.
                V p{jawX(x, y), y, lipSurface(x, y)};
                V delta = jawMotion(p, key);
                if (speech(key)) {
                    double roll = .32 * bell(y, mid - fraction * gap - .5, 2.14) -
                                  .79 * bell(y, mid + 1.09, max(1.4, .35 * gap)) +
                                  1.15 * bell(y, mid + (1. - fraction) * gap + 1.52, 2.68);
                    // Curl away from the mouth and return to the skin
                    // under the lower lip, including in the narrow vowels.
                    double curl = smooth(2., 11., f.gap) * 1.13 * bell(y, mid + .599 * gap + 1.24, 1.97);
                    double z = (.43 + .77 * roll + curl) * bell(x, 0., 5.82) * open - .108 * delta.y;
                    delta.z = plane == Tint ? mix(z, delta.z, smooth(.29, .99, v)) : z;
                }
                p += delta;
                p.z += lift;
                Pt point(p, c, .5 + .5 * t, v);
                if (plane == Tint)
                    point.n = transferred(p);
                return point;
            },
            plane == Profile ? -1 : 1, keys);
    }
}
} // namespace atelier::v5
