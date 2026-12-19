#pragma once
#include "../src/face.h"

namespace atelier::v2 {
// All coordinates use the officer's original drawing, with Y downwards.
// Keep a nearly planar surface throughout the iris travel, as in Minase v4.
// The look and expression morphs add their displacements independently.
double orbit(double x, double y) {
    double a = abs(x), t = y - 117;
    double z = 53.94 - .385 * (a - 24.) + 3.64 * smooth(14, 5, a) - 11.65 * smooth(34.8, 45.8, a) -
               8.1 * smooth(41.5, 49., a);
    return z + (.047 + .008 * (clamp(a, 15., 34.) - 24.)) * t - .0016 * sq(t);
}

double lipSurface(double x, double y) {
    static const Curve profile{{149, 71.4}, {153, 69.7}, {157.8, 68.6}, {159.3, 68.1}, {161.3, 66.95},
                               {164, 67.1}, {166, 66.1}, {169.5, 62.6}, {173, 61.24}};
    return profile(y) - (.034 - .017 * smooth(162, 171, y)) * sq(x) / (1 + .0041 * sq(x));
}

double jawX(double x, double y) { return x * (1. - .047 * bell(y, 163, 9.) * smooth(22, 39, abs(x))); }

V surface(double x, double y) {
    V p = facePoint(x, y);
    double a = abs(x);
    double eye = smooth(93, 103, y) * smooth(137, 129.5, y) * smooth(5, 11, a) * smooth(46.5, 40., a);
    p.z = mix(p.z, orbit(x, y), eye);
    p.z -= 1.85 * bell(y, 141.2, 3.9) * bell(x, 0, 5.4);
    double mouth = smooth(148.6, 152.6, y) * smooth(176, 170, y) * smooth(26., 14.5, a);
    p.z = mix(p.z, lipSurface(x, y), mouth);
    p.x = jawX(x, y);
    return p;
}

// Build the hull with geometric normals first, then sample the same flatter
// ellipsoid on the skinned face and both moving eyelid covers.
void transferNormals() {
    const V day = unit({.71, -1.107, -.71});
    for (auto &part : parts) {
        auto it = part.primitives.find(complexion);
        if (it == part.primitives.end())
            continue;
        for (auto &pt : it->second.pts) {
            double q = clamp(pt.p.x / 53., -.999, .999);
            double v = clamp((pt.p.y - 108.) / 91., -.999, .999);
            double z = sqrt(max(.065, 1. - q * q - v * v));
            pt.n = unit({.75 * q, .33 * v, z + .41});
            // Plain GLTFLoader sees COLOR_0. MToon uses the light direction instead.
            double shadow = smooth(-.711, -.742, dot(pt.n, day));
            pt.c = mix(white, rgb(0xeedfde), shadow * smooth(110, 130, pt.p.y));
        }
    }
}

V complexionAt(double x, double y) {
    double a = abs(x), edge = a / max(1., head.w(y));
    V c = mix(rgb(0xf8d6bc), rgb(0xf6ccb1), bell(y, 121., 32.));
    c = mix(c, rgb(0xe6a28b), .51 * smooth(.92, 1., edge));
    c = mix(c, rgb(0xbf846e), .26 * smooth(107., 87., y - 5 * sq(a / 43.)));
    c = mix(c, rgb(0xe59173), .26 * bell(a, 24, 14) * bell(y, 109, 5.6));
    c = mix(c, rgb(0xe88478), .13 * bell(a, 31, 12) * bell(y, 132.3, 6.9));
    c = mix(c, rgb(0xffe5ce), .53 * bell(a, 31.8, 2.04) * bell(y, 130.1, .48));
    c = mix(c, rgb(0xba7060), .21 * bell(y, 126.8 - .025 * sq(a - 26), 1.61) * bell(a, 26, 9));
    // Broken light at the tip, a small plane in shade below it, and a
    // hint of beard colour along the chin. Keep the cheeks clear of gradients.
    double glint = sq((x + 1.63 - .18 * (139.2 - y)) / 1.78) + sq((y - 139.2) / 4.24);
    c = mix(c, rgb(0xfff4e1), .78 * smooth(1.22, .07, glint) * smooth(-.24, -.65, x));
    double shade = sq((x - 1.41) / 3.05) + sq((y - 147.25 + .26 * x) / 1.74);
    c = mix(c, rgb(0xd97e61), .38 * smooth(1.21, .22, shade));
    c = mix(c, rgb(0x8e7675), .16 * smooth(155., 181., y) * smooth(42., 25., a));
    c = mix(c, rgb(0xf58b78), .18 * bell(x, 0, 9.) * bell(y, 160.66, 1.59));
    c = mix(c, rgb(0xb2685c), .45 * bell(x, .22, 4.26) * bell(y, 165.69, .77));
    c = mix(c, rgb(0xfff0db), .92 * bell(x, -.84, 2.16) * bell(y, 162.73, .43));
    return c;
}

void face() {
    part("01 / Face");
    FringeShadow cast;
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) * 116 / map.w - 58, y = 40 + (j + .5) * 151 / map.h;
            V c = complexionAt(x, y);
            if (y < 138 && abs(x) < head.w(y)) {
                double shade = cast.sample(surface(x, y)) * smooth(136, 107, y);
                c = mix(c, rgb(0xcd806b), .48 * smooth(.17, .89, shade));
            }
            map.set(i, j, c);
        }
    complexion = paint("Patrol | complexion", map);
    auto height = [](double t) {
        static const Curve ys{{0, 33},    {.13, 76},  {.22, 101}, {.42, 126},   {.57, 142},
                              {.65, 149}, {.78, 163}, {.88, 176}, {.96, 185.3}, {1, 187}};
        return ys(t);
    };
    const Line contour(.66, 0x64382f);
    grid(
        complexion, 96, 84,
        [&](double u, double v) {
            double y = height(v), a = (u - .5) * pi;
            a -= .213 * sin(2. * a);
            return faceUV(surface(sin(a) * head.w(y), y));
        },
        1, contour);
    grid(
        skin, 24, 84,
        [&](double u, double v) {
            double a = (u + .5) * pi, y = height(v), cz = center(y);
            V p{jawX(head.w(y) * sin(a), y), y, cz + (cz - head.b(y)) * cos(a)};
            return Pt(p, mix(rgb(0xf0b298), rgb(0xd77f68), smooth(0, -.68, cos(a))));
        },
        1, contour);
    for (auto &pt : parts.back().primitives.at(ink).pts) {
        double fade = bell(pt.bind.x, 0, 10.1) * bell(pt.bind.y, 141.3, 10.12);
        // Both halves converge at the tip. Turn the hull down together
        // there so the front and rear strokes cannot split at the seam.
        double tip = smooth(185.3, 187., pt.bind.y);
        pt.p = mix(pt.p, pt.bind + Y * contour.r, tip);
        pt.p = mix(pt.p, pt.bind, .71 * fade);
        pt.c = mix(pt.c, rgb(0xb76b55), .81 * fade);
    }
    // The inset jaw alone gets a minimum screen-space line at a distance.
    int guide = paint("Patrol | jaw outline");
    grid(guide, 36, 18, [](double u, double v) {
        double a = pi * (u - .5), y = 187. - 53. * sq(1 - v);
        V p = surface(sin(a) * head.w(y), y);
        p.z -= pow(cos(a), 1.5) * (.32 + 4.8 * smooth(184., 167., y));
        return Pt(p, rgb(0x673e37));
    });
    for (auto &pt : parts.back().primitives.at(guide).pts) {
        pt.p -= pt.n * .34;
        pt.p.y -= .81 * smooth(184.6, 187., pt.bind.y);
    }

    // Same jaw travel, pivot and target order as v1, including the inset.
    for (auto [name, amount] : std::map<string, double>{
             {"aa", 3.35}, {"ih", .51}, {"ou", .85}, {"ee", 1.45}, {"oh", 2.44}, {"surprised", 1.97}}) {
        Morph jaw{name, {}};
        for (auto &[mat, mesh] : parts.back().primitives)
            for (int i = 0; i < int(mesh.pts.size()); i++) {
                V p = mesh.pts[i].bind;
                double d = amount * smooth(165., 184., p.y) * smooth(-4., 38., p.z);
                if (d > .00001)
                    jaw.offsets[mat][i] = {0, d, -d * .216};
            }
        expressions[1].push_back(move(jaw));
    }
}

// Thin tapered strokes hug the surface, including in three-quarter view.
void strokeOnFace(const vector<V> &path, double width, unsigned color, double depth) {
    grid(detail, 20, 2, [&](double u, double v) {
        V p = spline(path, u);
        V along = spline(path, u + .001) - spline(path, u - .001);
        double pressure = pow(sin(pi * u), .72);
        p += unit(V{-along.y, along.x, 0}) * (width * (v - .5) * pressure);
        return Pt(surface(p.x, p.y) + Z * depth, mix(rgb(0xe5a287), rgb(color), .31 + .69 * pressure));
    });
}
void creases() {
    part("02 / Nose");
    strokeOnFace({{.23, 144.72}, {.08, 146.87}, {.53, 149.29}}, .81, 0x794537, .23);
    strokeOnFace({{3.61, 148.43}, {5.78, 147.57}, {7.62, 147.94}}, .42, 0xa9604d, .23);
    strokeOnFace({{-6.84, 147.82}, {-5.27, 147.56}, {-4.13, 148.05}}, .34, 0xb4715b, .23);
    part("04 / Cheek creases");
    for (int s : {-1, 1}) {
        strokeOnFace({{15.8 * s, 124.3}, {23.3 * s, 126.66}, {29.6 * s, 126.38}, {33.9 * s, 124.68}}, .51,
                     0xa76551, 1.17);
        strokeOnFace({{37.5 * s, 121.13}, {41.2 * s, 122.1}, {43.2 * s, 123.96}}, .50, 0xa36150, 1.15);
        strokeOnFace({{39.3 * s, 119.6}, {41.84 * s, 119.33}, {43.65 * s, 119.49}}, .34, 0xa65d48, 1.17);
        strokeOnFace({{12.1 * s, 150.31}, {16.7 * s, 155.69}, {19.19 * s, 162.76}}, .51, 0xb56d55, .28);
    }
}
} // namespace atelier::v2
