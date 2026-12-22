#pragma once
#include "../v3/face.h"

namespace atelier::v5 {
// Model units match the turnaround sheet. Keep a common, almost ruled
// surface beneath the moving eye drawings. This also keeps the eye tall in
// profile, including when a character looks down.
double orbit(double a, double y) {
    // Put the inner corners close to the bridge, then carry the outer
    // corners around the skull. Use a shallow, nearly ruled middle patch.
    // Both displaced irises and lids share this field through the turn.
    double depth = 45.74 - .288 * (a - 24) + 1.16 * smooth(13.1, 8.4, a) - 8.8 * smooth(34.15, 39.9, a) -
                   13.5 * smooth(38.1, 45., a);
    double pitch = .022 + .004 * (clamp(a, 16., 32.) - 24);
    return depth + pitch * (y - 107) - .0014 * sq(y - 107);
}
double lipSurface(double x, double y) {
    // Morph targets interpolate in 3D. Keep the vertical profile
    // nearly linear across the aperture so no intermediate lip runs
    // through the skin, even half-way to a wide-open scream.
    double center = 56.07 - .318 * (y - 142.) + .293 * bell(y, 139.37, 2.34) - .139 * bell(y, 142.87, 1.49) -
                    .014 * sq(max(0., y - 151.));
    return center - .724 * (sqrt(sq(x) + 8.41) - 2.9);
}
double jawX(double x, double y) {
    double a = abs(x);
    // Taper below the cheekbone and leave a short rounded chin.
    double taper = .065 * bell(y, 139.2, 14.4) + .045 * bell(y, 152.1, 7.2);
    return x * (1. - taper * smooth(12., 30., a) + .039 * bell(y, 161.6, 3.1));
}
V surface(double x, double y) {
    V p = facePoint(x, y);
    double a = abs(x);
    double eye = smooth(84, 96, y) * smooth(131., 115.8, y) * smooth(4, 10, a) * smooth(44, 37.7, a);
    p.z = mix(p.z, orbit(a, y), eye);
    double lips = smooth(125.7, 130.8, y) * smooth(162.2, 150.1, y) *
                  smooth(.92 * head.w(y), min(16.3, .56 * head.w(y)), a);
    p.z = mix(p.z, lipSurface(x, y), lips);
    // A small dip between the nose and upper lip rounds the silhouette.
    p.z -= .82 * bell(y, 132.6, 3.38) * bell(x, 0., 5.7);
    p.x = jawX(x, y);
    p.z += .14 * bell(y, 144.9, 1.43) * bell(a, 0, 3.) +
           smooth(129., 125., y) * bell(y, 123., 5.9) * (1.46 * bell(a, 5.83, 3.6) - 1.22 * bell(a, 0., 4.));
    return p;
}
// Inverse-transpose normal of an ellipsoid, flattened across the centre
// of the face. The same field is sampled on the eyelid covers. Do this
// AFTER building the inverted hull, whose offset needs geometric normals.
V transferred(V p) {
    double q = clamp(p.x / 51., -.999, .999), v = clamp((p.y - 93.) / 78., -.999, .999);
    double z = sqrt(max(.065, 1. - q * q - v * v));
    return unit({.75 * q, .33 * v, z + .41});
}
void transferNormals() {
    const V day = unit({.71, -1.107, -.71});
    for (auto &part : parts) {
        auto it = part.primitives.find(complexion);
        if (it == part.primitives.end())
            continue;
        for (auto &pt : it->second.pts) {
            pt.n = transferred(pt.p);
            // MToon ignores COLOR_0. Plain GLTFLoader in the driving scenes
            // can still show a quiet, fixed cel shadow using these colours.
            double shadow = smooth(-.711, -.742, dot(pt.n, day));
            pt.c = mix(white, rgb(0xecd4d0), shadow * smooth(94, 120, pt.p.y));
        }
    }
}

V skinColor(double x, double y) {
    double a = abs(x), edge = a / jawX(head.w(y), y);
    V c = mix(rgb(0xf4d9cb), rgb(0xf2cdc0), bell(y, 107, 22));
    c += V{4, 6, 5} * bell(a, 5, 21) * bell(y, 123, 27);
    // Warm reflected light, low-contrast cheek hatching and tiny glints.
    double blush = bell(a, 28.1, 11.8) * bell(y, 120.7, 6.52);
    c = mix(c, rgb(0xff877c), .313 * blush);
    c = mix(c, rgb(0xd46e65),
            .12 * blush * bell(zig(.49 * x + .134 * y), 0, .195) * bell(a, 32, 7) * bell(y, 123, 3.8));
    c = mix(c, rgb(0xffead0), .8 * bell(a, 31.3, .61) * bell(y, 119.82, .33));
    c = mix(c, rgb(0xffedda), .49 * bell(a, 29.7, .34) * bell(y, 120.17, .25));
    c = mix(c, rgb(0xba635c), .39 * bell(a, 25, 15.1) * bell(y, 100., 4.55));
    c = mix(c, rgb(0xe98b81), .22 * bell(a, 25, 12.5) * bell(y, 114., 2.4));
    c = mix(c, rgb(0xc85d56), .34 * bell(a, 36.7, 4.6) * bell(y, 107, 4.7));
    c = mix(c, rgb(0xecad9d), .39 * smooth(.873, .981, edge));
    c = mix(c, rgb(0xffead5), .21 * smooth(.967, 1., edge) * smooth(102., 135., y));
    c = mix(c, rgb(0xeca995), .23 * smooth(97., 68., y - 13 * sq(a / 44.)));
    // A pointed glint and a short warm mark under the nose.
    double glint = pow(abs(x + 1.65 - .18 * (122.7 - y)) / 1.37, 1.41) + pow(abs(y - 122.7) / 2.51, 1.3);
    c = mix(c, rgb(0xffefd2), .43 * bell(glint, 0, 2.1));
    c = mix(c, rgb(0xfffae6), .91 * smooth(1.22, .78, glint));
    double mark = sq((x - .24 + .15 * (y - 128.5)) / .24) + sq((y - 128.5) / .92);
    c = mix(c, rgb(0xe1836e), .45 * bell(x, .51, .91) * bell(y, 128.6, 1.05));
    c = mix(c, rgb(0x8e4f44), .95 * smooth(1.6, .41, mark));
    c = mix(c, rgb(0xe86a64), .34 * bell(x, 0, 7.21) * bell(y, 143.53, 2.09));
    return c;
}
void headAndSkin() {
    part("01 / Face");
    FringeShadow cast;
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) * 108 / map.w - 54, y = 63 + (j + .5) * 108 / map.h;
            V c = skinColor(x, y);
            if (y < 136 && abs(x) < head.w(y)) {
                double f = cast.sample(surface(x, y)) * smooth(132, 105, y);
                c = mix(c, rgb(0xd48171), .29 * smooth(.08, .92, f));
            }
            map.set(i, j, c);
        }
    complexion = paint("Minase | complexion", map);
    auto height = [](double t) {
        static const Curve ys{{0, 18},    {.105, 66}, {.2, 87},   {.286, 98}, {.43, 116}, {.53, 126},
                              {.62, 136}, {.78, 147}, {.89, 156}, {.95, 161}, {1, 164}};
        return ys(t);
    };
    Line contour(.491, 0x7a3930);
    grid(
        complexion, 84, 76,
        [&](double u, double v) {
            double y = height(v), angle = (u - .5) * pi;
            angle -= .228 * sin(2. * angle);
            return faceUV(surface(sin(angle) * head.w(y), y));
        },
        1, contour);
    grid(
        skin, 16, 76,
        [&](double u, double v) {
            double a = (u + .5) * pi, y = height(v);
            double m = mix(head.b(y), head.f(y), .49 + .035 * bell(y, 124, 22));
            V p{jawX(head.w(y) * sin(a), y), y, m + (m - head.b(y)) * cos(a)};
            V c = mix(rgb(0xefaf9e), rgb(0xfad3bf), smooth(.87, 0., -cos(a)));
            double under = smooth(-15., -22., p.z) * smooth(122., 115., p.y);
            return Pt(p, mix(c, rgb(0x251f26), under));
        },
        1, contour);
    for (auto &pt : parts.back().primitives.at(ink).pts) {
        // Taper the short nose break in three-quarter views.
        double fade = bell(pt.bind.x, 0, 8.3) * bell(pt.bind.y, 123.7, 6.31);
        double inside = smooth(.94, .53, abs(pt.bind.x) / head.w(pt.bind.y)) * smooth(162, 157, pt.bind.y) *
                        smooth(126., 136., pt.bind.y);
        pt.p = mix(pt.p, pt.bind, .82 * inside);
        pt.p = mix(pt.p, pt.bind, .37 * fade);
        pt.c = mix(pt.c, rgb(0xc77c66), .90 * fade);
    }
    // An inset surface under the jaw provides a thin screen-space minimum
    // when the world-space contour falls below a pixel. No painted eyelids
    // or front-facing skin share its two-pass MToon material.
    int guide = paint("Minase | jaw outline");
    grid(guide, 32, 17, [](double u, double v) {
        double a = pi * (u - .5), y = 164. - 46. * sq(1 - v);
        V p = surface(sin(a) * head.w(y), y);
        p.z -= pow(cos(a), 1.5) * (.3 + 4.3 * smooth(161., 148., y));
        return Pt(p, rgb(0x673e37));
    });
    for (auto &pt : parts.back().primitives.at(guide).pts)
        pt.p -= pt.n * .31;
    auto openings = mapJaw();
    openings["scream"] = 5.15;
    openings["openSmile"] = openings["happy"] = 2.6;
    openings["grin"] = .83;
    openings["surprised"] = 1.18;
    for (auto [name, amount] : openings) {
        Morph jaw{name, {}};
        for (auto &[mat, mesh] : parts.back().primitives) {
            for (int i = 0; i < int(mesh.pts.size()); i++) {
                V p = mesh.pts[i].bind;
                double l = amount * smooth(146., 163., p.y) * smooth(-8., 39., p.z);
                if (l > .00001)
                    jaw.offsets[mat][i] = {0, l, -l * .214};
            }
        }
        expressions[1].push_back(move(jaw));
    }
}
void neckShadow() {
    // The v3 neck is skinned across the neck and head joints. Tint just the
    // existing vertices below the chin without changing that binding.
    for (auto &part : parts)
        if (stoi(part.name) == 8)
            for (auto &v : part.primitives.at(skin).pts) {
                if (v.p.y > 178)
                    continue;
                double border = 156 + .82 * v.p.z - .12 * abs(v.p.x);
                double t = smooth(border - 4.6, border + 4.3, v.p.y);
                v.c = mix(rgb(0xf0b4a2), v.c, t);
            }
}
} // namespace atelier::v5
