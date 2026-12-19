#pragma once
#include "../src/hair.h"

namespace atelier::v2 {
// Reuse the swept geometry, curl UVs and undercut from v1. The band is
// broken into fine points along each lock as in Minase v4's hair atlas.
void copper() {
    Bitmap atlas(1024, 1024), taper(1024, 512);
    for (int j = 0; j < atlas.h; j++)
        for (int i = 0; i < atlas.w; i++) {
            double u = (i + .5) / atlas.w, v = (j + .5) / atlas.h;
            double t = u + .004 * sin(tau * (v + 2 * u)) + .003 * cos(tau * (2 * v - u));
            double streak = noise(91 * t) * .74 + .26 * noise(228 * t);
            double group = .46 * noise(38 * t + .83 * v) + .54 * noise(17 * t - 1.24 * v);
            V c = mix(rgb(0x952e22), rgb(0xd9552d), .55 * group + .35 * streak + .085);
            c += V{8, 6, 5} * sin(231 * tau * t);
            double shine = 0;
            for (int k : {0, 1}) {
                double a = t + .021 * k, y = k ? .658 : .306;
                double center = y + .017 * zig(17 * a + .31) + .01 * zig(32 * a) + .011 * sin(tau * 7 * a);
                double w =
                    .03 + .034 * zig(13 * a) + .014 * zig(34 * a) + .012 * zig(59 * a) + .011 * zig(109 * a);
                double d = v - center;
                double band = smooth(w + .003, w - .004, abs(d));
                double sheen = bell(d, 0, .066) * (.66 + .37 * zig(29 * a));
                double flare = bell(d, -.012, .043) * pow(sat(.54 * zig(67 * a) + .52), 4.);
                shine += (k ? .76 : 1.) * (.91 * band + .29 * sheen + .82 * flare) *
                         (.59 + .27 * zig(9 * a) + .44 * streak);
            }
            c += V{77, 89, 74} * shine;
            c *= 1. - .29 * smooth(.29, .05, noise(156 * t + 1.38 * v)) * smooth(.23, .82, noise(83 * t));
            atlas.set(i, j, c);
            if (j < taper.h) {
                V b = mix(rgb(0x271d23), rgb(0x554548), .36 * streak + .64 * group);
                b += V{15, 14, 14} * bell(v, .243, .045) * streak;
                taper.set(i, j, b);
            }
        }
    pompadour::auburn = paint("Kanamori | combed copper", atlas);
    pompadour::undercut = paint("Kanamori | dark taper fade", taper);
}
void hairAndInk() {
    copper();
    pompadour::fade();
    pompadour::sides();
    pompadour::crest();
    pompadour::combBack();
    for (auto& p : parts) {
        if (stoi(p.name) < 5 || stoi(p.name) > 7)
            continue;
        for (auto& v : p.primitives.at(ink).pts) {
            double outside =
                max({smooth(47, 67, abs(v.bind.x)), smooth(32, 13, v.bind.y), smooth(-43, -75, v.bind.z)});
            v.p = v.bind - v.n * mix(.47, .96, outside);
            v.c = rgb(0x24151e);
        }
    }
}
} // namespace atelier::v2
