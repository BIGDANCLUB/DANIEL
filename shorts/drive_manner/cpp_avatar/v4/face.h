#pragma once
#include "../v3/face.h"

namespace atelier::v4 {
// Model units match the turnaround sheet. Keep a common, almost ruled
// surface beneath the moving eye drawings. This also keeps the eye tall in
// profile, including when a character looks down.
double orbit(double a, double y) {
    // Keep the entire gaze range (13..33) linear in x: glTF combines
    // the change of pupil size and the gaze offsets by addition.
    double depth = 42.81 - .387 * (a - 24) + 3.28 * smooth(13., 8.5, a) - 11.36 * smooth(33.01, 40.15, a) -
                   9.52 * smooth(38.5, 46., a);
    double pitch = .047 + .0094 * (clamp(a, 16., 32.) - 24);
    return depth + pitch * (y - 107) - .0015 * sq(y - 107);
}
double lipSurface(double x, double y) {
    // Less relief at the lip line keeps the two corners connected while
    // several visemes and an expression share the same patch.
    static const Curve profile{{132, 58.47}, {136, 58.05}, {139.5, 57.84}, {141, 57.2},  {143, 55.58},
                               {144, 54.93}, {146, 54.02}, {149, 52.87},   {152, 51.27}, {155, 49.72}};
    return profile(y) - .093 * sq(x) / (1 + .011 * sq(x));
}
double jawX(double x, double y) {
    return x * (1. - .089 * bell(y, 149.6, 11.4) * smooth(10, 23, abs(x)));
}
V surface(double x, double y) {
    V p = facePoint(x, y);
    double a = abs(x);
    double eye = smooth(84, 96, y) * smooth(128, 119, y) * smooth(4, 10, a) * smooth(44, 37.7, a);
    p.z = mix(p.z, orbit(a, y), eye);
    double lips = smooth(133.1, 137, y) * smooth(155, 151, y) * smooth(21., 11., a);
    p.z = mix(p.z, lipSurface(x, y), lips);
    p.x = jawX(x, y);
    p.z += bell(y, 123., 5.9) * (2.17 * bell(a, 5.83, 3.6) - 1.17 * bell(a, 0., 4.));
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
    for (auto& part : parts) {
        auto it = part.primitives.find(complexion);
        if (it == part.primitives.end())
            continue;
        for (auto& pt : it->second.pts) {
            pt.n = transferred(pt.p);
            // MToon ignores COLOR_0. Plain GLTFLoader in the driving scenes
            // can still show a quiet, fixed cel shadow using these colours.
            double shadow = smooth(-.711, -.742, dot(pt.n, day));
            pt.c = mix(white, rgb(0xeedfde), shadow * smooth(101, 123, pt.p.y));
        }
    }
}

V skinColor(double x, double y) {
    double a = abs(x), edge = a / head.w(y);
    V c = mix(rgb(0xfae0d5), rgb(0xf9dbd0), bell(y, 115, 26));
    // Short highlights above the cheek tint.
    c = mix(c, rgb(0xf7a09b), .35 * bell(a, 30.5, 11.8) * bell(y, 122.6, 5.69));
    c = mix(c, rgb(0xef987f), .32 * bell(a, 23, 13.1) * bell(y, 99, 4.5));
    c = mix(c, rgb(0xfeede1), .85 * bell(a, 29.7, 1.65) * bell(y, 120, .49));
    c = mix(c, rgb(0xfff1e4), .56 * bell(a, 26.9, .63) * bell(y, 120.4, .43));
    c = mix(c, rgb(0xeeb69e), .55 * smooth(.908, .993, edge));
    c = mix(c, rgb(0xf8bca4), .21 * smooth(99., 72., y - 12 * sq(a / 44.)));
    // Broken, asymmetric light on the bridge and a short pen stroke.
    double glint = sq((x + 1.47 - .19 * (124. - y)) / 1.69) + sq((y - 124.) / 3.8);
    c = mix(c, rgb(0xfff6ea), .65 * smooth(1.31, .07, glint) * smooth(-.28, -.6, x));
    double mark = sq((x - .42 + .061 * (y - 130)) / .34) + sq((y - 129.87) / 1.68);
    c = mix(c, rgb(0xe5917f), .33 * smooth(1.43, .07, sq((x - .94) / 1.58) + sq((y - 129.46) / 1.32)));
    c = mix(c, rgb(0x865449), .98 * smooth(1.48, .37, mark));
    c = mix(c, rgb(0xf69591), .22 * bell(x, 0, 7.5) * bell(y, 143.86, 1.41));
    c = mix(c, rgb(0xc97368), .33 * bell(x, .2, 2.41) * bell(y, 147.81, .57));
    c = mix(c, rgb(0xfff3e8), .92 * bell(x, -.43, 1.65) * bell(y, 145.26, .34));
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
                c = mix(c, rgb(0xe69984), .43 * smooth(.21, .88, f));
            }
            map.set(i, j, c);
        }
    complexion = paint("Minase | complexion", map);
    auto height = [](double t) {
        static const Curve ys{{0, 18},    {.105, 66}, {.2, 87},   {.286, 98}, {.43, 116}, {.53, 126},
                              {.62, 136}, {.78, 147}, {.89, 156}, {.95, 161}, {1, 164}};
        return ys(t);
    };
    Line contour(.601, 0x64382f);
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
            V c = mix(rgb(0xe9a38d), rgb(0xf5c1ae), smooth(.87, 0., -cos(a)));
            double under = smooth(-15., -22., p.z) * smooth(122., 115., p.y);
            return Pt(p, mix(c, rgb(0x251f26), under));
        },
        1, contour);
    for (auto& pt : parts.back().primitives.at(ink).pts) {
        // Taper the short nose break in three-quarter views.
        double fade = bell(pt.bind.x, 0, 9.4) * bell(pt.bind.y, 123.7, 8.52);
        pt.p = mix(pt.p, pt.bind, .77 * fade);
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
    for (auto& pt : parts.back().primitives.at(guide).pts)
        pt.p -= pt.n * .31;
    for (auto [name, amount] : mapJaw()) {
        Morph jaw{name, {}};
        for (auto& [mat, mesh] : parts.back().primitives) {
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
    for (auto& part : parts)
        if (stoi(part.name) == 8)
            for (auto& v : part.primitives.at(skin).pts) {
                if (v.p.y > 178)
                    continue;
                double border = 156 + .82 * v.p.z - .12 * abs(v.p.x);
                double t = smooth(border - 4.6, border + 4.3, v.p.y);
                v.c = mix(rgb(0xe29884), v.c, t);
            }
}
} // namespace atelier::v4
