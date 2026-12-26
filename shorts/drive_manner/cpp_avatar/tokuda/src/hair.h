#pragma once
#include "common.h"
namespace atelier::tokuda {
const Line curlInk(1.62, 0x231817);

// Store a local distance function for each lock. At the end we use the
// intersections to draw a fine line where two locks meet, even head-on.
struct Lock {
    size_t part, start;
    int nu, nv;
    function<double(V)> distance;
    bool wave;
    double bend;
};
vector<Lock> locks;

// Bend an ellipsoid around an arc in its tangent plane. Cross sections
// rotate with the arc, keeping a rounded outer edge even on a tight curl.
void roll(V center, double azimuth, double slope, V size, double bend, double tone = 1) {
    double a = azimuth * pi / 180, t = slope * pi / 180;
    V n{sin(a), 0, cos(a)}, d{cos(a), 0, -sin(a)};
    V along = d * cos(t) + Y * sin(t), across = Y * cos(t) - d * sin(t);
    double radius = (sq(size.x) + sq(bend)) / (2 * bend), turn = 2 * atan(bend / size.x);
    auto distance = [=](V p) {
        V q = p - center;
        double x = dot(q, along), y = radius - dot(q, across);
        double u = atan2(x / radius, y / radius) / turn;
        double v = (abs(radius) - hypot(x, y)) / size.y;
        return (sqrt(sq(u) + sq(v) + sq(dot(q, n) / size.z)) - 1) * size.y;
    };
    constexpr int nu = 32, nv = 28;
    locks.push_back({parts.size() - 1, parts.back().primitives[hair].pts.size(), nu, nv, distance, false, bend});
    grid(hair, nu, nv, [&](double u, double v) {
        double phi = (u - .5) * tau, theta = (v - .5) * (pi - .004);
        double x = sin(theta), r = cos(theta), h = radius - size.y * r * sin(phi);
        V p = center + along * (h * sin(turn * x)) + across * (radius - h * cos(turn * x)) +
              n * (size.z * r * cos(phi));
        return Pt(p, white * tone, u, v);
    }, -1, curlInk, true);
}

// Keep the forelock in a stable frame while its spine crosses the part.
void wave(vector<V> path, vector<double> radii, double depth, double tone = 1, double phase = 0, double azimuth = 0) {
    double alpha = azimuth * pi / 180;
    V n{sin(alpha), 0, cos(alpha)};
    constexpr int nu = 36, nv = 56;
    auto point = [&](double t) { return spline(path, t); };
    vector<pair<V, double>> samples;
    for (int j = 0; j <= nv; j++) {
        double t = double(j) / nv;
        samples.emplace_back(point(t), spline(radii, t));
    }
    auto distance = [=](V p) {
        double best = 1e4;
        for (auto &[center, r] : samples) {
            V d = p - center;
            best = min(best, sqrt(dot(d, d) + sq(dot(d, n)) * (1 / sq(depth) - 1)) - .95 * r);
        }
        return best;
    };
    locks.push_back({parts.size() - 1, parts.back().primitives[hair].pts.size(), nu, nv, distance, true, 0});
    grid(hair, nu, nv, [&](double u, double t) {
        V tangent = point(min(1., t + .0001)) - point(max(0., t - .0001));
        V side = unit(cross(tangent, n));
        double a = (u - .5) * tau + phase;
        V p = point(t) + (side * sin(a) + n * (depth * cos(a))) * max(.06, spline(radii, t));
        return Pt(p, white * tone, u, t);
    }, 1, curlInk, true);
}

// Bake the chestnut shading and specular arcs into one atlas. No floating
// highlight geometry, and the curves stay on the same locks from every angle.
void chestnut() {
    constexpr int tile = 288, pad = 6, cols = 7;
    Bitmap map(tile * cols, tile * ((locks.size() + cols - 1) / cols));
    int index = 0;
    for (const auto &lock : locks) {
        auto &pts = parts[lock.part].primitives[hair].pts;
        int x0 = index % cols * tile, y0 = index / cols * tile;
        int row = lock.nu + 1;
        vector<double> distances(row * (lock.nv + 1), 99.);
        for (size_t i = 0; i < distances.size(); i++) {
            auto &pt = pts[lock.start + i];
            for (const auto &other : locks)
                if (&other != &lock)
                    distances[i] = min(distances[i], other.distance(pt.p));
            pt.u = (x0 + pad + (tile - 2 * pad) * pt.u) / map.w;
            pt.v = (y0 + pad + (tile - 2 * pad) * pt.v) / map.h;
        }
        for (int j = 0; j < tile; j++)
            for (int i = 0; i < tile; i++) {
                double u = sat((i + .5 - pad) / (tile - 2 * pad));
                double v = sat((j + .5 - pad) / (tile - 2 * pad));
                int l = min(int(u * lock.nu), lock.nu - 1), m = min(int(v * lock.nv), lock.nv - 1);
                auto p = distances.data() + l + row * m;
                double f = u * lock.nu - l, g = v * lock.nv - m;
                double gap = mix(mix(p[0], p[1], f), mix(p[row], p[row + 1], f), g);
                double x = lock.wave ? v * 2 - 1 : -cos(v * pi), a = (u - .5) * tau;
                double spread = .67 + .39 * rnd(index + 13);
                double arch = a + (.4 * rnd(index + 3) - .2) * x +
                              (lock.bend > 0 ? -spread : spread) * sq(x);
                double light = cos(a + .47) * sqrt(1 - x * x);
                V c = mix(rgb(0x342321), rgb(0x5a3e36), smooth(.07, .21, light));
                c = mix(c, rgb(0x65473e), .7 * smooth(.65, 1, light));
                c = mix(c, rgb(0x2d1e1c), .82 * smooth(.56, .69, a + .35 * x * x));
                auto arc = [&](double h, double start, double length, double width) {
                    double t = (x - start) / length;
                    return smooth(1., .75, sq(t) + sq((arch - h) / width));
                };
                double shine = arc(-.22 + .20 * rnd(index), .36 * rnd(index + 2) - .18,
                                   .47 + .26 * rnd(index + 4), .088 + .044 * rnd(index + 5));
                c = mix(c, rgb(0x8a6457), shine * smooth(2, 12, gap));
                c = mix(c, rgb(0x291917), .88 * arc(.65, .0, .83, .049));
                c = mix(c, rgb(0x382621), smooth(.78, 1, abs(x)));
                c = mix(c, rgb(0x30201c), .27 * smooth(7, 1, gap));
                c = mix(c, rgb(0x281a18), smooth(1.14, .35, gap));
                map.set(i + x0, j + y0, c);
            }
        ++index;
    }
    imgs.emplace_back("Chestnut curls", map.png());
    materials[hair].texture = int(imgs.size()) - 1;
}
void perm() {
    part("04 / Perm foundation");
    grid(hair, 84, 40, [](double u, double v) {
        double a = u * tau, b = cos(a), end = 2.81 - 1.76 * smooth(-.23, .75, b);
        double t = mix(.001, end, v);
        V p = {100 * sin(t) * sin(a), 237 - 124 * cos(t), -8 + 142 * sin(t) * b};
        return Pt(p, white, 0, 0);
    }, 1, outline, true);

    part("05 / Nape and crown");
    // Small curls at the neckline, stepped up behind each ear.
    roll({-5, 349, -74}, 180, 12, {48, 32, 36}, -17, .70);
    for (int s : {-1, 1}) {
        roll({s * 51., 337., -68}, 143 * s, s * 28, {46, 32, 36}, -18, .71);
        roll({s * 80., 320., -34}, 117 * s, s * 37, {44, 35, 30}, -17, .75);
        roll({s * 87., 295., -81}, 124 * s, -s * 12, {50, 41, 41}, -19, .84);
        roll({s * 47., 298., -90}, 156 * s, s * 31, {65, 46, 42}, -21, .81);
    }
    roll({5, 314, -99}, 180, -6, {48, 37, 40}, -27, .82);
    roll({-3, 271, -121}, 180, 1, {65, 45, 44}, -33, .88);
    for (int s : {-1, 1}) {
        roll({s * 109., 251. + 4 * s, -52}, 113 * s, s * 47, {50, 46, 39}, -19, .94);
        roll({s * 78., 244. - 10 * s, -95}, 140 * s, s * 32, {69, 46, 42}, -24, .96);
        roll({s * 86., 189. + 4 * s, -63}, 125 * s, s * 50, {70, 41, 40}, 23, .98);
        roll({s * 53., 183. + 9 * s, -93}, 148 * s, s * 11, {64, 46, 43}, -22, .97);
        roll({s * 43., 153. - 7 * s, -37}, 151 * s, s * 29, {63, 46, 52}, 9);
    }
    roll({-7, 214, -120}, 184, -17, {77, 51, 50}, -36, 1.0);
    roll({9, 169, -107}, 172, 28, {60, 53, 48}, -14, 1.);
    roll({-6, 136, 0}, 178, -3, {66, 40, 81}, 16, 1.02);

    part("06 / Temple waves");
    for (int s : {-1, 1}) {
        double offset = s > 0 ? 6 : 0;
        wave({{s * 70., 202, 63}, {s * 84., 236, 61}, {s * 83., 259, 56}, {s * 82., 286, 55}},
             {5, 15, 12, .1}, .78, .58);
        roll({s * 96., 292. - 2 * s, -29}, s * 97, -s * 24, {48, 38, 34}, -13, .85);
        roll({s * 111., 251. + offset, -14}, s * 88, s * 26, {48, 40, 34}, -16, .93);
        roll({s * 105., 221. + offset, 41}, s * 64, s * 16, {53, 36, 34}, -24, .99);
        roll({s * 82., 164. + offset, 0}, s * 60, s * 47, {57, 37, 34}, 17);
        roll({s * 64., 157. + offset, 38}, s * 51, s * 38, {60, 40, 39}, 13);
        wave({{s * 74., 208, 72}, {s * 95., 233, 73}, {s * 117., 251, 56},
              {s * 126., 276, 32}, {s * 118., 294, 11}, {s * 100., 297, 6}},
             {11, 21, 23, 23, 16, .1}, .92, .94, -.19 * s, 27 * s);
        roll({s * 103., 188. + offset, 31}, s * 67, -s * 19, {56, 39, 37}, -19, 1.);
    }

    part("07 / Swept fringe");
    wave({{17, 173, 98}, {45, 155, 99}, {69, 166, 95}, {83, 189, 88},
          {102, 211, 80}, {124, 216, 64}, {132, 201, 43}},
         {12, 24, 26, 25, 24, 17, .1}, .94, .99, -.29, 8);
    wave({{-36, 149, 70}, {-51, 187, 89}, {-71, 217, 89}, {-99, 224, 84},
          {-119, 209, 66}, {-117, 184, 42}},
         {7, 23, 27, 23, 16, .1}, .95, .93, -.25, -10);
    // The dark return of the roll touches the brow under the curl.
    roll({9, 155, 103}, 0, -3, {46, 23, 27}, 26, .67);
    roll({-14, 140, 58}, -6, -11, {58, 42, 54}, 9, .97);
    wave({{30, 172, 109}, {26, 147, 103}, {8, 126, 92}, {-24, 126, 93},
          {-50, 150, 96}, {-71, 185, 95}, {-95, 199, 88}, {-110, 193, 72}, {-115, 176, 60}},
         {9, 23, 31, 35, 36, 32, 22, 12, .1}, 1.20, 1.02, .13);
    wave({{26, 165, 111}, {15, 145, 124}, {-8, 143, 129}, {-27, 161, 126},
          {-31, 185, 130}, {-40, 201, 128}, {-50, 195, 119}},
         {5, 12, 16, 15, 13, 8, .1}, .85, .99, .29);
    wave({{-2, 156, 113}, {-10, 174, 124}, {-11, 185, 134}, {-18, 192, 132}, {-24, 189, 130}},
         {4, 7, 6, 4, .1}, .86, .94);
    chestnut();
}
} // namespace atelier::tokuda
