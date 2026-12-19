#pragma once
#include "../src/face.h"

namespace atelier::v2 {
// All dimensions use v1 drawing coordinates (x=0 at the nose, +Y down).
// A nearly ruled surface across the gaze range keeps the iris underneath
// both lids when a glance and a change in pupil size are added together.
double orbit(double a, double y) {
    double z = 54.06 - .382 * (a - 24) + 3.64 * smooth(13.7, 8.2, a) - 10.2 * smooth(33.8, 43.6, a) -
               12.25 * smooth(40, 50, a);
    return z + (.038 + .007 * (clamp(a, 14., 34.) - 24)) * (y - 117) - .0018 * sq(y - 117);
}
double lipSurface(double x, double y) {
    static const Curve profile{{149, 71.8},    {153, 69.7},  {157, 68.66}, {159, 68.19}, {161, 67.04},
                               {163.3, 66.57}, {166, 65.21}, {169, 63.65}, {174, 61.7}};
    return profile(y) - .0675 * sq(x) / (1 + .0059 * sq(x));
}
double jawScale(double y) {
    static const Curve width{{137, 44},    {149, 40.25}, {155, 38},   {160, 35.25},   {165, 30.65},
                             {172, 23.08}, {179, 14.41}, {184, 8.28}, {186.45, 5.02}, {187, .04}};
    return mix(1., width(y) / head.w(y), smooth(137, 150, y));
}
V surface(double x, double y) {
    double a = abs(x);
    V p = facePoint(x, y);
    double eye = smooth(91, 102, y) * smooth(139, 129, y) * smooth(5.4, 10.8, a) * smooth(46.4, 40.6, a);
    p.z = mix(p.z, orbit(a, y), eye);
    // Keep the long, straight bridge from the side drawing. Round off its
    // end and keep the nostril from drawing a second silhouette at 35°.
    p.z += bell(y, 141., 6.85) * (1.34 * bell(a, 6.1, 3.72) - 2.16 * bell(a, 0., 4.96));
    // Taper the patch before reaching the seam of the back half, even
    // where the horizontal section of the jaw gets narrower than the lips.
    double lips =
        smooth(149.2, 154, y) * smooth(175, 169, y) * smooth(25., 17.7, a) * smooth(.98, .73, a / head.w(y));
    p.z = mix(p.z, lipSurface(x, y), lips);
    // End the small v1 eye socket correction before the very last column.
    if (a > .96 * head.w(y)) {
        double c = sqrt(max(0., 1. - sq(a / head.w(y))));
        double base = mix(center(y), head.f(y), pow(c, .94));
        p.z = mix(p.z, base, smooth(.96, 1., a / head.w(y)));
    }
    p.z += .34 * bell(y, 178., 5.44) * smooth(.94, 0., a / head.w(y));
    p.x *= jawScale(y);
    return p;
}

// Field shared between the front of the face and both moving lid covers.
// The hull was offset along geometric normals before this transfer.
V transferred(V p) {
    double q = clamp(p.x / 53., -.999, .999), v = clamp((p.y - 106.) / 84., -.999, .999);
    double z = sqrt(max(.065, 1. - q * q - v * v));
    return unit({.75 * q, .33 * v, z + .41});
}
void transferNormals() {
    const V day = unit({.71, -1.107, -.71});
    for (auto& part : parts) {
        auto it = part.primitives.find(complexion);
        if (it == part.primitives.end()) continue;
        for (auto& pt : it->second.pts) {
            pt.n = transferred(pt.p);
            double d = smooth(-.711, -.742, dot(pt.n, day));
            pt.c = mix(white, rgb(0xeedfde), d * smooth(114, 136, pt.p.y));
        }
    }
}

V skinColor(double x, double y) {
    double a = abs(x), edge = a / max(1., head.w(y) * jawScale(y));
    V c = mix(rgb(0xfbe0d0), rgb(0xfadaca), bell(y, 123, 29));
    c = mix(c, rgb(0xf59b8a), .235 * bell(a, 30, 12.1) * bell(y, 132.7, 6.45));
    c = mix(c, rgb(0xe99075), .27 * bell(a, 24.3, 13.7) * bell(y, 108, 5.6));
    c = mix(c, rgb(0xffeee0), .61 * bell(a, 29.6, 1.77) * bell(y, 129.18, .45));
    c = mix(c, rgb(0xfff0df), .47 * bell(a, 26.9, .61) * bell(y, 129.51, .42));
    c = mix(c, rgb(0xeeb49a), .47 * smooth(.91, .998, edge));
    c = mix(c, rgb(0xf6b89a), .22 * smooth(102., 72., y - 12 * sq(a / 45.)));
    double light = sq((x + 1.84 - .165 * (138. - y)) / 1.93) + sq((y - 138.) / 5.26);
    c = mix(c, rgb(0xfff5e4), .68 * smooth(1.34, .06, light) * smooth(-.17, -.7, x));
    c = mix(c, rgb(0xe29378), .38 * smooth(1.47, .11, sq((x - .94) / 2.05) + sq((y - 147.1) / 1.71)));
    c = mix(c, rgb(0xf59985), .23 * bell(x, 0, 9.92) * bell(y, 160.7, 1.68));
    c = mix(c, rgb(0xc9775e), .32 * bell(x, .16, 3.65) * bell(y, 166.12, .86));
    c = mix(c, rgb(0xfff0e2), .93 * bell(x, -1.29, 2.08) * bell(y, 163.3, .35));
    return c;
}
void nose() {
    part("02 / Nose");
    // Short, flat brush strokes hug the bridge. No line runs between the eyes.
    grid(detail, 3, 16, [](double u, double v) {
        double x = .19 + .21 * v + (u - .5) * (.04 + .68 * pow(sin(pi * v), .72));
        return Pt(surface(x, 144.28 + 4.69 * v) + Z * .19,
                  mix(rgb(0xca8065), rgb(0x764137), pow(sin(pi * v), .45)));
    });
    grid(detail, 10, 2, [](double u, double v) {
        double y = 148.04 - .89 * u + (v - .5) * .46 * sin(pi * u);
        return Pt(surface(2.91 + 1.49 * u, y) + Z * .23, rgb(0xc17c61));
    });
}

void headAndSkin() {
    part("01 / Face");
    FringeShadow cast;
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) * 116 / map.w - 58, y = 40 + (j + .5) * 151 / map.h;
            V c = skinColor(x, y);
            if (y < 144 && abs(x) < head.w(y)) {
                double f = cast.sample(surface(x, y)) * smooth(144., 111., y);
                c = mix(c, rgb(0xe49879), .43 * smooth(.21, .88, f));
            }
            map.set(i, j, c);
        }
    complexion = paint("Haakari | complexion", map);
    auto height = [](double t) {
        static const Curve ys{{0, 33},    {.12, 76},  {.21, 101}, {.41, 126},     {.55, 142},
                              {.62, 149}, {.76, 163}, {.91, 181}, {.969, 186.38}, {1, 187}};
        return ys(t);
    };
    Line contour(.675, 0x64382f);
    grid(
        complexion, 96, 86,
        [&](double u, double v) {
            double y = height(v), a = pi * (u - .5);
            a -= .204 * sin(2 * a);
            return faceUV(surface(sin(a) * head.w(y), y));
        },
        1, contour);
    grid(
        skin, 24, 86,
        [&](double u, double v) {
            double y = height(v), a = pi * (u + .5), m = center(y);
            V p{jawScale(y) * head.w(y) * sin(a), y, m + (m - head.b(y)) * cos(a)};
            return Pt(p, mix(rgb(0xf6b8a6), rgb(0xd88368), smooth(.0, -.72, cos(a))));
        },
        1, contour);
    // Both halves must meet at every row. A gap would expose the inner
    // edge of the ink shell in profile.
    const auto& front = parts.back().primitives.at(complexion).pts;
    const auto& back = parts.back().primitives.at(skin).pts;
    for (int j = 0; j <= 86; ++j)
        if (len(front[97 * j].p - back[25 * j + 24].p) > 1e-5 ||
            len(front[97 * j + 96].p - back[25 * j].p) > 1e-5)
            throw runtime_error("Open jaw seam at row " + to_string(j));
    for (auto& pt : parts.back().primitives.at(ink).pts) {
        double fade = bell(pt.bind.x, 0, 10.1) * bell(pt.bind.y, 139.8, 10.2);
        pt.p = mix(pt.p, pt.bind, .55 * fade);
        pt.c = mix(pt.c, rgb(0xa35a47), .82 * fade);
    }
    // The small inset duplicates only the jaw for MToon's screen-space
    // minimum stroke. All four surfaces follow the same v1 jaw channels.
    int guide = paint("Haakari | jaw outline");
    grid(guide, 34, 19, [](double u, double v) {
        double a = pi * (u - .5), y = 187. - 53. * sq(1 - v);
        V p = surface(sin(a) * head.w(y), y);
        p.z -= pow(cos(a), 1.5) * (.3 + 4.71 * smooth(184., 168., y));
        return Pt(p, rgb(0x673e37));
    });
    for (auto& pt : parts.back().primitives.at(guide).pts)
        pt.p -= pt.n * .36;
    for (auto [name, amount] : std::map<string, double>{
             {"aa", 3.35}, {"ih", .51}, {"ou", .85}, {"ee", 1.45}, {"oh", 2.44}, {"surprised", 1.97}}) {
        Morph jaw{name, {}};
        for (auto& [mat, m] : parts.back().primitives)
            for (int i = 0; i < int(m.pts.size()); i++) {
                V p = m.pts[i].bind;
                double d = amount * smooth(165., 184., p.y) * smooth(-4., 38., p.z);
                if (d > .00001) jaw.offsets[mat][i] = {0, d, -d * .216};
            }
        expressions[1].push_back(move(jaw));
    }
    nose();
}
} // namespace atelier::v2
