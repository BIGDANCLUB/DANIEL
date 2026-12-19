#pragma once
#include "face.h"
#include "../src/lips.h"

namespace atelier::v2 {
// Keep all v1 phonemes. A small closed smile suits the sampled Smile take.
LipPose drawing(const string &key) {
    if (key.empty())
        return {13.62, 160.39, .13, .018, 1., .76};
    if (key == "happy")
        return {16.36, 161.02, 4.39, .038, .83, .79};
    if (key == "firm")
        return {13.19, 160.48, -1.96, .017, .97, .86};
    auto f = phonemes.at(key);
    f.width *= .92;
    return f;
}
void mouth() {
    part("25 / Lips");
    vector<string> keys;
    for (auto &[name, f] : phonemes)
        if (!name.empty())
            keys.push_back(name);
    Bitmap map(512, 256);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = (i + .5) * 2 / map.w - 1, v = (j + .5) / map.h;
            V c = mix(rgb(0x612535), rgb(0xa44552), smooth(.05, .51, v));
            double tongue = .523 + .215 * sq(t);
            c = mix(c, mix(rgb(0xda696d), rgb(0xffa095), smooth(.51, .93, v)),
                    smooth(tongue - .021, tongue + .023, v));
            c = mix(c, rgb(0xffc2b6), .63 * bell(t, -.23, .25) * bell(v, .827, .054));
            double teeth = .159 * (1. - 1.48 * sq(t));
            c = mix(c, rgb(0xfff0e5), smooth(teeth + .013, teeth - .017, v));
            c = mix(c, rgb(0x602c32), .81 * smooth(.86, 1., abs(t)));
            map.set(i, j, c);
        }
    int inside = paint("Patrol | mouth interior", map);
    for (int plane : {0, 1, 2})
        poseGrid(
            plane ? detail : inside, 48, plane ? 2 : 12,
            [&](double u, double v, const string &key) {
                auto f = drawing(key);
                double t = -cos(pi * u), x = t * f.width, gap = f.open * pow(max(0., 1. - sq(t)), f.round);
                double mid = f.y - f.rise * (.73 * sq(t) + .27 * pow(t, 6)) + .083 * bell(t, 0, .29);
                if (key == "troubled")
                    mid -= 1.68 * t;
                if (key == "firm")
                    mid += .29 * t;
                if (key == "happy")
                    mid -= .53 * t;
                double y = mid - .355 * gap;
                double lift = .42 + .48 * smooth(.0, 3., f.open);
                V c = white;
                double w = f.thickness * (.14 + .86 * pow(sin(pi * u), .59)) * (.95 + .46 * abs(t));
                if (!plane)
                    y += gap * v;
                if (plane == 1) {
                    y += w * (v - .46);
                    c = mix(rgb(0x602c2b), rgb(0xf3a08c), .65 * bell(t, -.04, .189));
                    lift += .162;
                }
                if (plane == 2) {
                    y += gap + w * (v - .57) * .61;
                    c = mix(rgb(0x853837), rgb(0xe88a71), .68 * bell(t, 0, .59));
                    lift += .077;
                }
                return Pt({x, y, lipSurface(x, y) + lift}, c, .5 + .5 * t, v);
            },
            1, keys);
    // Wrap the edge of the opening for a true side view.
    for (int s : {-1, 1})
        poseGrid(
            detail, 2, 16,
            [&](double u, double v, const string &key) {
                auto f = drawing(key);
                double y = f.y + .083 + f.open * (v - .355);
                double z = lipSurface(0, y) + .42 + .48 * smooth(.0, 3., f.open);
                return Pt({s * .024, y, z - .68 * (1 - u) + .017},
                          mix(rgb(0x633234), rgb(0x9a504b), .37 * sin(pi * v)));
            },
            -s, keys);
}
} // namespace atelier::v2
