#pragma once
#include "face.h"
namespace atelier::dress {
const V navy = rgb(0x192e4c), brim = rgb(0x111724), silver = rgb(0xdce7ec), gold = rgb(0xe6b663);
const Line outline(.71, 0x161626);

void ageLines() {
    part("04 / Cheek creases");
    for (int s : {-1, 1}) {
        auto line = [&](vector<V> q, unsigned col, double r) {
            wire(
                [&](double t) {
                    V a = spline(q, t);
                    return facePoint(a.x * s, a.y) + Z * (a.y < 131 ? 1.01 : .45);
                },
                rgb(col), r, 19, .989);
        };
        line({{15, 124}, {22, 126}, {30, 125.7}, {34, 124.1}}, 0xa96b54, .229);
        line({{37.5, 121}, {41.9, 122.8}, {44, 125}}, 0xac6b51, .316);
        line({{39, 120}, {42.7, 119.8}, {45, 120.3}}, 0xae7150, .251);
        line({{11.6, 149.2}, {15.5, 153.4}, {19.3, 160.4}, {20., 165.6}}, 0xb97958, .278);
        line({{11.5, 148.9}, {8.6, 147.4}, {5.7, 148.2}}, 0x8c513f, .315);
        line({{1, 166.4}, {4, 166.4}, {6.9, 165.8}}, 0x955441, .238);
        line({{1.8, 99.3}, {3.4, 102.6}, {4., 105}}, 0xae7055, .24);
    }
}

// Close-cropped hair, grey at the temples. Leave the face and ears clear.
void crop() {
    part("06 / Salt and pepper");
    auto scalp = [](double t, double v, double lift = 0.) {
        double a = .955 + (pi - .955) * t;
        double end = 113. + 38 * smooth(.16, .68, t) + 22 * bell(t, .069, .038) - 24 * smooth(.1, 0, t);
        double y = mix(52., end, v);
        V p = head.point(a, y, .92);
        double d = 3.87 + 2.98 * sin(pi * v) + 1.47 * bell(t, .21, .14) - 2.24 * pow(v, 4) + lift;
        p.x += sin(a) * d;
        p.z += cos(a) * d;
        return p;
    };
    for (int s : {-1, 1}) {
        grid(
            hair, 68, 36,
            [&](double t, double v) {
                V c = mix(rgb(0x262531), rgb(0x666471),
                          .69 * bell(t, .134, .17) + .12 * sin(t * 98 + 2 * v) + .06 * sin(t * 126));
                return Pt(reflectX(scalp(t, v), s), c);
            },
            s, outline);
        for (int i = 0; i < 83; i++) {
            double t = (i + .51) / 84.;
            auto path = [&](double v) {
                return reflectX(scalp(t + .018 * sin(v * pi), .38 + .61 * v, .47), s);
            };
            wire(path, mix(rgb(0x241f2c), rgb(0xb5b1b4), rnd(i * 17) * (.19 + .69 * bell(t, .13, .127))),
                 .21 + .33 * rnd(i), 17, .98);
        }
    }
}

void cap() {
    part("07 / Peaked cap");
    const Profile band{{43, 62, 78, -76}, {54, 62, 76, -76}, {72, 61, 73, -73}, {79, 60, 72, -72}};
    const Profile crown{{-2, .1, .1, -.1}, {.2, 36, 54, -47}, {5, 62, 75, -68},  {14, 75, 89, -79},
                        {19, 76, 90, -81}, {24, 72, 88, -80}, {43, 62, 77, -76}, {51, 61, 76, -73}};
    auto top = [&](double a, double y) {
        V p = crown.point(a, y, .92);
        p.y += .156 * p.z * (-1.) + 2.7 * cos(6 * a) * bell(y, 32, 13);
        return p;
    };
    grid(
        cloth, 84, 46,
        [&](double u, double v) {
            double a = u * tau, y = -2 + 53 * v;
            V c =
                mix(navy, rgb(0x426189), .18 + .41 * bell(y, 13, 8) + .17 * cos(a + .6) + .054 * cos(6 * a));
            c = mix(c, brim, .76 * smooth(28, 48, y) + .074 * cos(6 * a));
            return Pt(top(a, y), c);
        },
        1, outline, true);
    auto ring = [&](auto fn, V color, double width) {
        wire([&](double t) { return fn(t * tau); }, color, width, 105, 0, Y);
    };
    ring([&](double a) { return top(a, 19.3); }, rgb(0x0f2136), 1.15);
    ring([&](double a) { return top(a, 17.4); }, rgb(0x5b7794), .63);
    grid(
        cloth, 84, 12,
        [&](double u, double v) {
            double a = tau * u, y = 38. + 40. * v;
            auto p = band.point(a, y);
            p.y -= 10 * cos(a);
            return Pt(p, mix(rgb(0x0d172c), rgb(0x2e3b53), .38 + .20 * cos(a + .8) + .27 * sin(pi * v)));
        },
        1, outline, true);
    for (double y : {54., 57., 76.})
        ring([&](double a) { return band.point(a, y) - Y * (10 * cos(a)); }, y == 54 ? gold : brim,
             y == 54 ? .93 : 1.25);
    auto bill = [](double u, double v) {
        double a = 2 * u - 1;
        double z = 41 + 33 * sqrt(max(0., 1 - sq(a)));
        return V{58 * a * (1 + .055 * sin(v * pi)), 68 + 11.8 * v + 9 * sq(a),
                 z - 9 + v * (16 + 42 * sqrt(max(0., 1 - sq(a))))};
    };
    grid(ends, 64, 16,
         [&](double u, double v) {
             double a = 2 * u - 1;
             V c = mix(brim, rgb(0x485062),
                       .61 * bell(a, -.42, .31) * bell(v, .73, .35) + .17 * bell(a, .66, .1));
             return Pt(bill(u, v), c);
         },
         -1, {.81, 0x0a0a17});
    for (double v : {.90, .965, 1.}) {
        wire([&](double t) { return bill(t, v); }, v < .94 ? rgb(0x646677) : brim, v < .94 ? .56 : 1.25, 62,
             0, Y);
    }
    auto strap = [&](double u, double v) {
        double a = (u - .5) * 2.55;
        return band.point(a, 61 + 9 * v) + V{2.4 * sin(a), -4 * cos(a), 3.1 * cos(a)};
    };
    grid(ends, 52, 4, [&](double u, double v) { return Pt(strap(u, v), rgb(0x141523)); });
    for (double v : {.1, .89})
        wire([&](double t) { return strap(t, v); }, gold, .65, 54, 0, Y);
    for (double t : {0., 1.})
        ell(metal, strap(t, .5), {4.8, 5.5, 5.2}, gold, 16, 10, {.4, 0x382619});
    // Invented open lozenge and a single blue dot. No lettering, crest or seal.
    V origin{0, 32, 85};
    for (int s : {-1, 1}) {
        auto p = [&](double t) { return origin + V{s * 13.6 * sin(t * pi), 31 * t - 15.5, -6 * t}; };
        wire(p, gold, 2.07, 18, 0, Z);
        wire([&](double t) { return p(t) + Z * 2.; }, rgb(0xffe6a5), .61, 18);
    }
    ell(metal, origin - Z * 2., {6.7, 6.7, 2.4}, gold, 24, 11, outline);
    ell(metal, origin + Z * .12, {4.2, 4.2, .84}, rgb(0x73b8dc), 20, 10);
}
} // namespace atelier::dress
