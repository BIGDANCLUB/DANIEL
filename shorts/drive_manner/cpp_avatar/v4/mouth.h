#pragma once
#include "face.h"

namespace atelier::v4 {
struct Drawing {
    double width, y, rise, gap, round, line;
};
// Positive rise lifts the corners. The thin neutral strip retains all its
// triangles when compacted, including the ones needed for a wide open aa.
const map<string, Drawing> mouths{
    {"", {7.62, 143.45, .17, .015, .97, .63}},         {"aa", {9.89, 142.94, .62, 11.87, .59, .83}},
    {"ih", {11.2, 142.82, 1.02, 3.94, .69, .71}},      {"ou", {4.37, 142.72, .12, 5.23, .56, .76}},
    {"ee", {10.62, 142.74, 1.49, 7.42, .68, .72}},     {"oh", {5.98, 142.92, .09, 10.44, .51, .81}},
    {"notice", {8.39, 143.13, -1.72, .027, .95, .82}}, {"delight", {10.4, 144.08, 3.59, .033, .88, .73}},
    {"press", {6.02, 143.51, -.23, .01, 1.2, .96}},    {"happy", {11.39, 141.98, 3.92, 14.65, .60, .87}},
    {"angry", {5.98, 142.72, -1.57, .018, 1.1, .8}},   {"sad", {11.68, 141.51, -2.41, 8.88, .47, .95}},
    {"relaxed", {7.33, 143.93, 1.43, .02, .82, .58}},  {"surprised", {7.16, 142.32, -.5, 8.94, .54, .83}}};
void mouth() {
    part("25 / Lips");
    vector<string> keys;
    for (auto& [name, shape] : mouths)
        if (!name.empty())
            keys.push_back(name);
    Bitmap map(512, 256);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = (i + .5) * 2 / map.w - 1, v = (j + .5) / map.h;
            V c = mix(rgb(0x732b3d), rgb(0xb04854), smooth(.05, .41, v));
            double tongue = .453 + .23 * sq(t);
            c = mix(c, mix(rgb(0xe67978), rgb(0xffada1), smooth(.52, .93, v)),
                    smooth(tongue - .021, tongue + .02, v));
            c = mix(c, rgb(0xffcac1), .61 * bell(t, -.23, .25) * bell(v, .825, .051));
            double teeth = .149 * (1 - 1.49 * sq(t));
            c = mix(c, rgb(0xffeee4), smooth(teeth + .013, teeth - .017, v));
            c = mix(c, rgb(0x692c32), .76 * smooth(.84, 1., abs(t)));
            map.set(i, j, c);
        }
    int inside = paint("Minase | mouth interior", map);
    for (int plane : {0, 1, 2}) {
        poseGrid(
            plane ? detail : inside, 40, plane ? 2 : 10,
            [&](double u, double v, const string& key) {
                auto f = mouths.at(key);
                double t = -cos(pi * u), x = t * f.width, d = pow(max(0., 1. - t * t), f.round);
                double gap = d * f.gap, mid = f.y - f.rise * t * t + .08 * bell(t, 0, .354);
                if (key == "sad") {
                    mid -= .74 * bell(abs(t), .714, .26);
                    gap *= 1. + .43 * sq(t);
                }
                if (key == "angry") {
                    mid -= .55 * t;
                    x += .94;
                }
                double y = mid - .375 * gap;
                V c = white;
                double lift = .36 + .39 * smooth(0., 3., f.gap);
                double w = f.line * (.17 + .83 * pow(sin(pi * u), .61)) * (.91 + .49 * abs(t));
                if (!plane)
                    y += gap * v;
                if (plane == 1) {
                    y += w * (v - .45);
                    c = mix(rgb(0x743736), rgb(0xfaac98), .68 * bell(t, -.07, .215));
                    lift += .17;
                }
                if (plane == 2) {
                    y += gap + w * (v - .57) * .62;
                    c = mix(rgb(0x8e443e), rgb(0xf1977f), .73 * bell(t, 0, .59));
                    lift += .084;
                }
                return Pt({x, y, lipSurface(x, y) + lift}, c, .5 + .5 * t, v);
            },
            1, keys);
    }
    // A short crease at one corner of the pursed mouth in pose 058.
    poseGrid(
        detail, 2, 10,
        [](double u, double v, const string& key) {
            double y = 140.8 + 4.85 * v;
            double x = 7.98 - 1.02 * sin(pi * v) + (u - .5) * .6 * sin(pi * v);
            auto color = mix(rgb(0xf2b197), rgb(0x8b4642), .82 * sin(pi * v));
            return Pt({x, y, lipSurface(x, y) + (key == "angry" ? .71 : -2.62)}, color);
        },
        1, keys);
    // Wrap a fine dark edge around the opening seen exactly in profile.
    // It sits behind the interior drawing when seen from the front.
    for (int s : {-1, 1})
        poseGrid(
            detail, 2, 16,
            [&](double u, double v, const string& key) {
                auto f = mouths.at(key);
                double y = f.y + .08 + f.gap * (v - .375);
                double opened = smooth(.08, 2., f.gap);
                double z = lipSurface(0, y) + .36 + .39 * opened;
                double w = .27 + .18 * sin(pi * v);
                return Pt({s * .025, y, z - (1 - u) * .58 + .02}, mix(rgb(0x66353b), rgb(0xa05654), w));
            },
            -s, keys);
}
} // namespace atelier::v4
