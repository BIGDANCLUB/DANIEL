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
    double depth = 45.12 - .305 * (a - 24) + 1.16 * smooth(13.1, 8.4, a) - .054 * sq(max(0., a - 27.)) -
                   4. * smooth(35.22, 40.42, a) - 5.64 * smooth(39.12, 45., a);
    double pitch = .022 + .004 * (clamp(a, 16., 32.) - 24);
    return depth + pitch * (y - 107) - .0014 * sq(y - 107);
}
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
// The meridian is shared by the head, lips and mouth lining. In
// profile the upper lip sits back from the nose, and the chin rolls
// forward again below the lower lip.
double lipSurface(double x, double y) {
    static const Curve line{{125, 60.8},    {129, 58.46},    {132.4, 56.57},  {135., 56.03}, {137.9, 55.31},
                            {141.8, 54.62}, {144.12, 54.16}, {150.03, 51.76}, {154., 51.21}, {159.7, 51.79},
                            {162.2, 50.34}, {163.3, 48.73},  {164., 45.67}};
    return line(y) - .706 * (sqrt(sq(x) + 7.84) - 2.8);
}
const map<string, double> openings{{"aa", 3.92},    {"ih", .65},         {"ou", 1.19},    {"ee", 2.03},
                                   {"oh", 3.13},    {"surprised", 1.72}, {"scream", 6.4}, {"openSmile", 5.16},
                                   {"happy", 4.64}, {"grin", .97},       {"sad", 2.46}};

bool speech(const string &key) {
    return key == "aa" || key == "ee" || key == "ih" || key == "oh" || key == "ou" || key == "sad" ||
           key == "surprised";
}
V jawMotion(V p, const string &key) {
    auto it = openings.find(key);
    if (it == openings.end() || p.y < 125.)
        return {};
    double fall = it->second * smooth(144.2, 162., p.y) * smooth(-8., 39., p.z);
    const auto &f = mouths.at(key);
    double top = f.y - (key == "scream" ? .465 : .401) * f.gap, bottom = top + f.gap;
    double amount = smooth(2., 15., f.gap);
    double roll = 1.94 * bell(p.y, top - .42, 1.97) - 2.29 * bell(p.y, f.y + 1.17, .396 * f.gap) +
                  3.92 * bell(p.y, bottom + 1.74, 2.87);
    // In speech the five vowel shapes can add to each other and to
    // "sad" (the distressed call uses aa + oh + sad). Skin is sampled
    // at a fixed latitude but the lip strips travel with the aperture.
    // Use one broad depression and put the lower roll below their sum.
    if (speech(key)) {
        roll = .21 * bell(p.y, 132., 2.8) - 1.21 * bell(p.y, 142.38, 6.64) + .74 * bell(p.y, 154.4, 3.77);
    }
    double depth = amount * roll * bell(p.x, 0., 5.82) * smooth(32., 45., p.z) * smooth(125., 131., p.y);
    return {0, fall, depth - .113 * fall};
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
    // Below the socket, join the cheek directly instead of interpolating
    // twice through the much deeper v3 eye socket. Its rim used to draw
    // an extra silhouette across both cheeks when the head dipped.
    double c = sqrt(max(0., 1. - sq(x / head.w(y))));
    double mid = mix(head.b(y), head.f(y), .49 + .035 * bell(y, 124, 22));
    double cheek = mix(mid, head.f(y), c) + 1.08 * bell(a, 21, 15) * bell(y, 124, 10) * c;
    p.z = mix(p.z, cheek, smooth(109., 116., y) * smooth(138., 129., y) * smooth(4., 10., a));
    p.z = mix(p.z, orbit(a, y), eye);
    // Round off the nose and meet the cheek gradually on each side.
    static const Curve bridge{{107., 52.4},    {112., 53.18},   {116., 55.64},   {119.4, 58.51},
                              {121.73, 60.55}, {123.55, 60.99}, {125.08, 60.67}, {129., 58.38},
                              {132.4, 56.57},  {135., 56.03}};
    double nose = smooth(106., 112., y) * smooth(134., 129., y) * smooth(13.4, 4.5, a);
    double base = head.f(y), height = bridge(y) - base;
    double tip = base - .009 * sq(x) + height * bell(a, 0., 7.86);
    p.z = mix(p.z, tip, nose);
    double lips = smooth(126., 131., y) * smooth(.99 * head.w(y), min(16.3, .60 * head.w(y)), a);
    p.z = mix(p.z, lipSurface(x, y), lips);
    p.x = jawX(x, y);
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
    c = mix(c, rgb(0xe86a64), .4 * bell(x, 0, 7.21) * bell(y, 143.53, 2.28));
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
        complexion, 88, 88,
        [&](double u, double v) {
            double y = height(v), angle = (u - .5) * pi;
            angle -= .228 * sin(2. * angle);
            V p = surface(sin(angle) * head.w(y), y);
            if (u == 0. || u == 1.)
                p.z = mix(head.b(y), head.f(y), .49 + .035 * bell(y, 124, 22));
            return faceUV(p);
        },
        1, contour);
    grid(
        skin, 16, 88,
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
        double cheek = smooth(109., 118., pt.bind.y) * smooth(140., 131., pt.bind.y) *
                       smooth(.948, .72, abs(pt.bind.x) / head.w(pt.bind.y)) *
                       smooth(1.2, 8., abs(pt.bind.x));
        pt.p = mix(pt.p, pt.bind, .98 * cheek);
        pt.c = mix(pt.c, rgb(0xe4a190), .86 * cheek);
        double inside = smooth(.94, .53, abs(pt.bind.x) / head.w(pt.bind.y)) * smooth(162, 157, pt.bind.y) *
                        smooth(126., 136., pt.bind.y);
        pt.p = mix(pt.p, pt.bind, .92 * inside);
        pt.p = mix(pt.p, pt.bind, .53 * fade);
        pt.c = mix(pt.c, rgb(0xc77c66), .90 * fade);
        double seam = smooth(.93, .999, abs(pt.bind.x) / jawX(head.w(pt.bind.y), pt.bind.y)) *
                      smooth(151., 132., pt.bind.y);
        pt.p = mix(pt.p, pt.bind, .96 * seam);
        pt.c = mix(pt.c, rgb(0xe9b19c), seam);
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
    for (const auto &[name, amount] : openings) {
        Morph jaw{name, {}};
        // Only shorten the chin below a wide opening. The lips use the
        // original motion, including when the film mixes aa, oh and sad.
        // Leave more clearance under the very deep scream aperture.
        double lift = 0.;
        if (name == "scream")
            lift = .25 * amount;
        else if (name == "openSmile" || name == "happy")
            lift = .56 * amount;
        else if (name == "aa" || name == "oh")
            lift = .57 * amount;
        for (auto &[mat, mesh] : parts.back().primitives)
            for (size_t i = 0; i < mesh.pts.size(); ++i) {
                V p = mesh.pts[i].bind;
                V delta = jawMotion(p, name);
                if (lift && p.y > 151.) {
                    double lip = smooth(45., 50., p.z) * smooth(10., 4., abs(p.x));
                    double start = mix(151., name == "scream" ? 160.67 : 156.8, lip);
                    double chin = lift * smooth(-6., 38., p.z) * smooth(start, 164., p.y);
                    delta.y -= chin * (.82 + .18 * bell(p.x, 0., 6.1));
                    delta.x += chin * .044 * p.x * bell(p.y, 161., 5.2);
                    // Roll the shortened profile forward just under the lip.
                    if (name == "scream")
                        delta.z += .84 * bell(p.y, 162.31, 1.34) * bell(p.x, 0., 7.6) * lip;
                }
                if (len(delta) > .00001)
                    jaw.offsets[mat][i] = delta;
            }
        expressions[1].push_back(move(jaw));
    }
}
// Lower the eyes together with their sockets, linework, and masks.
// The turntable and the stills share a fixed crown. Shorten only the
// lower face, preserving the path of the jaw through every mouth pose.
void proportions() {
    auto height = [](double y) {
        static const double eye = getenv("EYE") ? atof(getenv("EYE")) : 3.35;
        static const double chin = getenv("CHIN") ? atof(getenv("CHIN")) : 3.53;
        return y + eye * smooth(63., 102., y) * smooth(136., 115., y) - chin * smooth(136., 163., y);
    };
    for (auto &part : parts) {
        const int id = stoi(part.name);
        if (id != 1 && (id < 20 || id > 25))
            continue;
        for (auto &[mat, mesh] : part.primitives) {
            for (auto &m : expressions[id])
                if (auto it = m.offsets.find(mat); it != m.offsets.end())
                    for (auto &[i, delta] : it->second) {
                        double y = mesh.pts.at(i).p.y;
                        delta.y = height(y + delta.y) - height(y);
                    }
            for (auto &p : mesh.pts) {
                p.p.y = height(p.p.y);
                p.bind.y = height(p.bind.y);
            }
        }
    }
}
// Trial controls: a wider head and a slightly lower eye opening.
void variant() {
    const double wide = getenv("WIDE") ? atof(getenv("WIDE")) : 0, flat = getenv("FLAT") ? atof(getenv("FLAT")) : 1;
    const double centre = getenv("CENTRE") ? atof(getenv("CENTRE")) : 107;
    for (auto &part : parts) {
        const int id = stoi(part.name);
        const bool head = id < 8, lids = id >= 20 && id <= 23;
        if (!head && !(id >= 20 && id <= 25))
            continue;
        for (auto &[mat, mesh] : part.primitives) {
            auto sx = [&](double y) { return 1 + wide * smooth(230., 165., y); };
            for (auto &m : expressions[id])
                if (auto it = m.offsets.find(mat); it != m.offsets.end())
                    for (auto &[i, delta] : it->second) {
                        delta.x *= sx(mesh.pts.at(i).p.y);
                        if (lids)
                            delta.y *= flat;
                    }
            for (auto &p : mesh.pts) {
                const double k = sx(p.p.y);
                p.p.x *= k;
                p.bind.x *= k;
                if (lids) {
                    p.p.y = centre + flat * (p.p.y - centre);
                    p.bind.y = centre + flat * (p.bind.y - centre);
                }
            }
        }
    }
}
void neckShadow() {
    // The v3 neck is skinned across the neck and head joints. Tint just the
    // existing vertices below the chin without changing that binding.
    for (auto &part : parts)
        if (stoi(part.name) == 8)
            for (auto &v : part.primitives.at(skin).pts) {
                if (v.p.y > 185)
                    continue;
                double border = 153 + .62 * v.p.z - .14 * abs(v.p.x);
                double t = smooth(border - 5.7, border + 5.9, v.p.y);
                V peach = mix(rgb(0xf0bfae), rgb(0xffdfca), t);
                v.c = mix(peach, v.c, smooth(170., 185., v.p.y));
            }
}
} // namespace atelier::v5
