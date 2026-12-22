#pragma once
#include "face.h"

namespace atelier::v5 {
struct Drawing {
    double width, y, rise, gap, round, line;
};
// Half-span, centre, corner lift, aperture, curvature and pen width.
// All targets share a parametric strip. Even a nearly closed mouth retains
// its full topology, including the inside of the mouth and the teeth.
const map<string, Drawing> mouths{
    {"", {9.56, 142.98, 1.49, .011, .82, .51}},
    {"aa", {11.36, 141.86, .69, 13.28, .62, .66}},
    {"ih", {11.39, 142.01, 1.16, 3.87, .72, .6}},
    {"ou", {4.34, 142.43, .11, 5.03, .57, .66}},
    {"ee", {11.57, 141.78, 1.53, 7.78, .67, .67}},
    {"oh", {6.78, 142.04, .05, 10.85, .48, .72}},
    {"notice", {8.47, 142.09, -1.38, .012, .95, .62}},
    {"delight", {10.52, 143.04, 2.67, .013, .88, .58}},
    {"press", {6.7, 142.73, -.86, .01, 1.2, .72}},
    {"happy", {12.65, 141.73, 3.48, 15.56, .66, .8}},
    {"angry", {7.66, 141.63, -2.34, .012, 1.1, .64}},
    {"sad", {11.58, 141.13, -2.51, 9.48, .47, .81}},
    {"relaxed", {7.63, 142.81, 1.81, .011, .82, .53}},
    {"surprised", {3.19, 141.72, -.17, 6.87, .51, .58}},
    {"smile", {11.03, 143.09, 2.42, .012, .87, .61}},
    {"grin", {14.02, 141.73, 2.93, 6.44, .83, .68}},
    {"closedSmile", {11.42, 143.07, 3.18, .016, .8, .62}},
    {"openSmile", {12.68, 141.87, 4.48, 17.5, .61, .77}},
    {"worried", {12.23, 142.89, -.55, .017, .87, .76}},
    {"scream", {16.05, 143.54, -.28, 25.12, .435, .86}},
};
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
            V c = mix(rgb(0x441c2b), rgb(0x913f48), smooth(.14, .79, v));
            double tongue = .456 + .185 * sq(t) + .057 * bell(t, 0, .22);
            V base = mix(rgb(0xb04a56), rgb(0xff958e), smooth(.44, .99, v));
            base += V{17, 12, 9} * bell(abs(t), .28, .248) * bell(v, .59, .095);
            c = mix(c, base, smooth(tongue - .009, tongue + .018, v));
            c = mix(c, rgb(0xffc5b0), .57 * bell(t, -.21, .166) * bell(v, .877, .028));
            double teeth = .137 * (1 - .73 * sq(t)) * smooth(.81, .654, abs(t));
            c = mix(c, mix(rgb(0xc6a4aa), rgb(0xfff6ee), smooth(0, .137, v)),
                    smooth(teeth + .013, teeth - .01, v));
            c = mix(c, rgb(0xffe2d6), .94 * smooth(.937, .957, v) * smooth(.81, .57, abs(t)));
            c = mix(c, rgb(0x5e2027), .8 * smooth(.78, .982, abs(t)));
            map.set(i, j, c);
        }
    int inside = paint("Minase | mouth interior", map);
    enum { Cavity, Upper, Lower, Enamel, Glint, Tint };
    for (int plane : {Cavity, Upper, Lower, Enamel, Glint, Tint}) {
        poseGrid(
            plane == Cavity ? inside : detail, 48,
            plane == Cavity   ? 16
            : plane == Enamel ? 8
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
                    mid -= .89 * bell(abs(t), .59, .34);
                    gap *= 1. + .24 * sq(t);
                }
                if (key == "worried")
                    mid += .81 * sin(3.41 * pi * t) * (.45 + .55 * abs(t)) + .15 * sin(5.1 * pi * t);
                double open = smooth(.10, 3., f.gap);
                double fraction = key == "scream" ? .465 : .401;
                double y = mid - fraction * gap;
                double w = f.line * (.18 + .82 * pow(sin(pi * u), .61)) * (.87 + .96 * pow(abs(t), 3));
                double lift = .41 + .30 * open;
                V c = white;
                if (plane == Cavity)
                    y += gap * v;
                if (plane == Upper) {
                    y += w * (v - .49);
                    c = mix(rgb(0x60201c), rgb(0xdb6b5c), .83 * bell(t, -.04, .52));
                    lift += .16;
                }
                if (plane == Lower) {
                    y += gap + w * (v - .55) * .69;
                    c = mix(rgb(0x852f2d), rgb(0xed8c7b), .86 * bell(t, 0, .55));
                    lift += .088;
                }
                if (plane == Enamel) {
                    // Fold the enamel into the top lip for other shapes. The
                    // strip grows with the viseme so a gentle "ih" can also
                    // reveal teeth. Keep a tiny nonzero rest row for compact().
                    const bool show = key == "grin" || key == "ih";
                    y += (show ? gap : .006) * v;
                    lift += .062;
                    c = mix(rgb(0xfff9f6), rgb(0xd3adb0), .75 * (sq(t) + .69 * sq(v - .41)));
                    c = mix(c, rgb(0xc28c90), .55 * bell(v, .52, .062));
                }
                if (plane == Glint) {
                    y += gap + 1.44 + (v - .5) * .49 * sin(pi * u);
                    c = mix(rgb(0xf7a08a), rgb(0xffefdf), sin(pi * u));
                    lift += .13;
                }
                if (plane == Tint) {
                    y += gap + d * (.08 + v * 2.58);
                    c = mix(rgb(0xe77565), rgb(0xf6c2ae), .21 + .71 * v);
                    lift -= .11;
                }
                // Roll the lip edges out and recede towards each corner.
                // This is a curved patch with two visible halves in profile.
                double z = lipSurface(x, y) + lift + .14 * bell(y, 144.9, 1.43) * bell(x, 0, 3.);
                if (plane == Upper || plane == Lower)
                    z += .14 * open * (1. - t * t);
                double jaw = key == "scream"                          ? 5.15
                             : (key == "openSmile" || key == "happy") ? 2.6
                             : key == "grin"                          ? .83
                             : key == "surprised"                     ? 1.18
                                                                      : 0.;
                if (key == "aa" || key == "ih" || key == "ou" || key == "ee" || key == "oh")
                    jaw = mapJaw().at(key);
                double shift = jaw * smooth(146., 163., y);
                return Pt({jawX(x, y), y + shift, z - shift * .214}, c, .5 + .5 * t, v);
            },
            1, keys);
    }
}
} // namespace atelier::v5
