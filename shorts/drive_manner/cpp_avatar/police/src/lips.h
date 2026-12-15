#pragma once
#include "face.h"
namespace atelier {
struct LipPose {
    double width, y, rise, open, round, thickness;
};
const map<string, LipPose> phonemes{{"", {16.18, 160.64, .12, .027, 1, .95}},
                                    {"aa", {12.88, 159.45, 1.17, 14.7, .621, .78}},
                                    {"ih", {16.34, 160.17, 2.68, 4.32, .735, .72}},
                                    {"ou", {5.86, 160.01, .38, 5.76, .49, .781}},
                                    {"ee", {14.65, 159.87, 2.53, 8.81, .675, .72}},
                                    {"oh", {7.69, 159.64, .39, 12.09, .534, .74}},
                                    {"firm", {15.61, 160.36, -1.52, .018, .977, .8}},
                                    {"troubled", {13.72, 160.78, 2.05, .042, 1, .715}},
                                    {"bow", {12.7, 160.02, 1.69, .019, .818, .665}},
                                    {"press", {10.34, 160.61, .83, .008, 1.3, .914}},
                                    {"happy", {17.66, 161.12, 3.87, .066, .8, .745}},
                                    {"angry", {13.3, 160.98, -1.31, .042, 1.1, .71}},
                                    {"sad", {11.84, 161.58, -1.31, .023, 1.1, .592}},
                                    {"relaxed", {11.1, 160.74, 1.76, .057, .86, .635}},
                                    {"surprised", {6.65, 159.88, .27, 9.02, .512, .652}}};
void makeMouth() {
    part("25 / Lips");
    vector<string> names;
    for (auto &k : phonemes)
        if (k.first != "")
            names.push_back(k.first);
    Bitmap map(512, 256);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = (i + .5) * 2 / map.w - 1, v = (j + .5) / map.h;
            V c = mix(rgb(0x562633), rgb(0xc35a5b), smooth(.15, 1., v));
            double tongue = .644 + .254 * sq(t);
            c = mix(c, rgb(0xff9f94), .9 * smooth(tongue - .03, tongue + .025, v));
            c += V{18, 16, 13} * bell(t, -.12, .33) * bell(v, .79, .11);
            double teeth = .233 * (1 - .84 * sq(t));
            c = mix(c, mix(rgb(0xd7b8af), rgb(0xfff3e9), smooth(0, teeth, v)),
                    smooth(teeth + .014, teeth - .015, v));
            map.set(i, j, c);
        }
    int interior = paint("Wine | mouth interior", map);
    auto at = [&](double u, double v, const string &key, int plane) {
        const auto &f = phonemes.at(key);
        double t = 2 * u - 1, x = t * f.width;
        double d = pow(max(0., 1 - sq(t)), f.round);
        double open = d * f.open, mid = f.y - f.rise * (.45 * sq(t) + .55 * pow(t, 6)) +
                                        .103 * bell(t, 0, .265) - (key == "troubled" ? 1.68 * t : 0.);
        double y = mid - .302 * open;
        double z = .61 + 1.56 * smooth(0, 3.5, f.open) + .52 * bell(f.width, 6.1, 1.5);
        V c;
        if (plane == 0) {
            y += open * v;
            c = white;
        } else if (plane == 2) {
            double w = f.thickness * (.215 + .83 * pow(sin(pi * u), .38)) * (.71 + .64 * abs(t));
            y += w * (v - .51);
            c = mix(rgb(0x532623), rgb(0xffc4ad), .96 * bell(t, 0, .219));
            z += .111;
        } else {
            y += open + f.thickness * (v - .58) * .49 * d;
            c = mix(rgb(0xa45350), rgb(0xffab97), .54 * bell(t, 0, .48));
            z += .052;
        }
        return Pt({x, y, facePoint(x, y).z + z}, c, u, v);
    };
    for (int i : {0, 2, 3})
        poseGrid(
            i == 0 ? interior : detail, 48, i == 0 ? 14 : 2,
            [&](double u, double v, const string &key) { return at(u, v, key, i); }, 1, names);
}
} // namespace atelier
