#pragma once
#include "face.h"
#include "../src/lips.h"

namespace atelier::v2 {
// A smile is already present at zero. Keep "happy" compatible with the
// speech on top of it in Carry / Place, including a fully closed "press".
LipPose drawing(const string& key) {
    if (key.empty()) return {15.38, 160.34, 2.44, .024, .99, .696};
    if (key == "happy") return {17.53, 160.82, 5.32, .062, .83, .806};
    if (key == "troubled") return {13.64, 160.98, 1.86, .024, .97, .749};
    if (key == "bow") return {12.55, 160.21, -.29, .017, .94, .68};
    if (key == "sad") return {11.91, 160.13, -2.048, .022, 1.1, .714};
    if (key == "firm") return {14.31, 160.27, 1.81, .018, .977, .81};
    return phonemes.at(key);
}
void mouth() {
    part("25 / Lips");
    vector<string> keys;
    for (auto& [name, shape] : phonemes)
        if (!name.empty()) keys.push_back(name);

    Bitmap map(512, 256);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = (i + .5) * 2 / map.w - 1, v = (j + .5) / map.h;
            V c = mix(rgb(0x6a2636), rgb(0xa8464e), smooth(.05, .438, v));
            double tongue = .498 + .23 * sq(t);
            c = mix(c, mix(rgb(0xe27876), rgb(0xffafa1), smooth(.55, .93, v)),
                    smooth(tongue - .022, tongue + .02, v));
            c = mix(c, rgb(0xffcac1), .6 * bell(t, -.23, .25) * bell(v, .825, .051));
            double teeth = .177 * (1 - 1.37 * sq(t));
            c = mix(c, rgb(0xfff1e6), smooth(teeth + .013, teeth - .017, v));
            c = mix(c, rgb(0x692c32), .78 * smooth(.84, 1., abs(t)));
            map.set(i, j, c);
        }
    int inside = paint("Haakari | mouth interior", map);
    for (int plane : {0, 1, 2}) {
        poseGrid(
            plane ? detail : inside, 48, plane ? 3 : 12,
            [&](double u, double v, const string& key) {
                auto f = drawing(key);
                double t = -cos(pi * u), x = t * f.width, d = pow(max(0., 1. - sq(t)), f.round);
                double gap = d * f.open;
                double mid = f.y - f.rise * (.48 * sq(t) + .52 * pow(t, 6)) + .073 * bell(t, 0, .335);
                if (key == "troubled") mid -= 1.54 * t - .42 * sin(pi * t);
                if (key == "sad") mid -= .35 * bell(abs(t), .61, .23);
                if (key == "angry") mid += .64 * t;
                double y = mid - .352 * gap;
                double z = .412 + .53 * smooth(0., 3., f.open);
                double w = f.thickness * (.14 + .85 * pow(sin(pi * u), .5)) * (.91 + .56 * abs(t));
                w += .33 * bell(abs(t), .966, .046);
                V c = white;
                if (plane == 0) y += gap * v;
                if (plane == 1) {
                    y += w * (v - .45);
                    c = mix(rgb(0x602b2a), rgb(0xfcac95), .82 * bell(t, -.04, .193));
                    z += .17;
                }
                if (plane == 2) {
                    y += gap + w * (v - .57) * .59;
                    c = mix(rgb(0x874239), rgb(0xf19980), .71 * bell(t, 0, .558));
                    z += .084;
                }
                return Pt({x, y, lipSurface(x, y) + z}, c, .5 + .5 * t, v);
            },
            1, keys);
    }
    // Complete the edge where the painted interior turns away in profile.
    for (int s : {-1, 1})
        poseGrid(
            detail, 2, 18,
            [&](double u, double v, const string& key) {
                auto f = drawing(key);
                double y = f.y + .073 + f.open * (v - .352);
                double z = lipSurface(0, y) + .412 + .53 * smooth(0., 3., f.open);
                return Pt({s * .025, y, z - (1 - u) * .74 + .02},
                          mix(rgb(0x63313a), rgb(0xb05554), .27 + .18 * sin(pi * v)));
            },
            -s, keys);
}
} // namespace atelier::v2
