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
    bool fringe;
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
    locks.push_back(
        {parts.size() - 1, parts.back().primitives[hair].pts.size(), nu, nv, distance, false, false, bend});
    grid(
        hair, nu, nv,
        [&](double u, double v) {
            double phi = (u - .5) * tau, theta = (v - .5) * (pi - .004);
            double x = sin(theta), r = cos(theta), h = radius - size.y * r * sin(phi);
            V p = center + along * (h * sin(turn * x)) + across * (radius - h * cos(turn * x)) +
                  n * (size.z * r * cos(phi));
            return Pt(p, white * tone, u, v);
        },
        -1, curlInk, true);
}

// Keep the forelock in a stable frame while its spine crosses the part.
void wave(vector<V> path, vector<double> radii, double depth, double tone = 1, double phase = 0,
          double azimuth = 0, bool fringe = false) {
    double alpha = azimuth * pi / 180;
    V n{sin(alpha), 0, cos(alpha)};
    constexpr int nu = 36, nv = 56;
    auto point = [&](double t) { return spline(path, t); };
    // Find the cross section through p. A sphere around each sample
    // would overestimate the volume where the radius changes quickly.
    struct Section {
        V center, axis;
        double r;
    };
    vector<Section> samples;
    for (int j = 0; j <= nv; j++) {
        double t = double(j) / nv;
        V tangent = point(min(1., t + .0001)) - point(max(0., t - .0001));
        samples.push_back({point(t), unit(tangent - n * dot(n, tangent)), spline(radii, t)});
    }
    auto distance = [=](V p) {
        double best = 99;
        double prev = dot(p - samples[0].center, samples[0].axis);
        for (size_t i = 1; i < samples.size(); ++i) {
            const auto &a = samples[i - 1], &b = samples[i];
            double next = dot(p - b.center, b.axis);
            if (prev >= 0 && next < 0) {
                double t = prev / (prev - next);
                V d = p - mix(a.center, b.center, t);
                double r = sqrt(dot(d, d) + sq(dot(d, n)) * (1 / sq(depth) - 1));
                best = min(best, r - mix(a.r, b.r, t));
            }
            prev = next;
        }
        return best;
    };
    locks.push_back(
        {parts.size() - 1, parts.back().primitives[hair].pts.size(), nu, nv, distance, true, fringe, 0});
    grid(
        hair, nu, nv,
        [&](double u, double t) {
            const auto &section = samples[lround(t * nv)];
            V side = cross(section.axis, n);
            double a = (u - .5) * tau + phase;
            V p = section.center + (side * sin(a) + n * (depth * cos(a))) * max(.06, section.r);
            return Pt(p, white * tone, u, t);
        },
        1, curlInk, true);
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
                double arch = a + (.4 * rnd(index + 3) - .2) * x + (lock.bend > 0 ? -spread : spread) * sq(x);
                double light = cos(a + .47) * sqrt(1 - x * x);
                V c = mix(rgb(0x362521), rgb(0x5a3e36), smooth(.07, .21, light));
                c = mix(c, rgb(0x65473e), .7 * smooth(.65, 1, light));
                c = mix(c, rgb(0x2d1e1c), .82 * smooth(.56, .69, a + .35 * x * x));
                auto arc = [&](double h, double start, double length, double width) {
                    double t = (x - start) / length;
                    return smooth(1., .75, sq(t) + sq((arch - h) / width));
                };
                double shine = arc(-.18 + .22 * rnd(index), .36 * rnd(index + 2) - .18,
                                   .50 + .22 * rnd(index + 4), .093 + .047 * rnd(index + 5));
                if (lock.fringe) {
                    // A second arc curls over the crest and is visible in profile.
                    double side = a + 1.82 * sq(x + .12);
                    shine = max(shine, smooth(1., .68, sq((x + .12) / .365) + sq((side + 1.14) / .103)));
                    shine =
                        max(shine,
                            smooth(1., .68, sq((x + .46) / .31) + sq((a - 1.04 + 2.6 * sq(x + .51)) / .11)));
                }
                c = mix(c, rgb(0x896355), shine * smooth(2, 12, gap));
                c = mix(c, rgb(0x291917), .88 * arc(.65, .0, .83, .049));
                c = mix(c, rgb(0x3d2a24), smooth(.78, 1, abs(x)));
                c = mix(c, rgb(0x30201c), .27 * smooth(7, 1, gap));
                c = mix(c, rgb(0x271a18), smooth(1.13, .31, gap));
                map.set(i + x0, j + y0, c);
            }
        ++index;
    }
    // The foundation uses the dark corner of the atlas between locks.
    imgs.emplace_back("Chestnut curls", map.png());
    materials[hair].texture = int(imgs.size()) - 1;
}
void perm() {
    locks.clear();
    part("04 / Perm foundation");
    grid(
        hair, 84, 40,
        [](double u, double v) {
            double a = u * tau, b = cos(a), end = 2.81 - 1.76 * smooth(-.23, .75, b);
            double t = mix(.001, end, v);
            V p = {100 * sin(t) * sin(a), 237 - 124 * cos(t), -8 + 142 * sin(t) * b};
            return Pt(p, white, 0, 0);
        },
        1, outline, true);

    part("05 / Nape and crown");
    // Small curls at the neckline, stepped up behind each ear.
    roll({-5, 349, -74}, 180, 12, {48, 32, 36}, -17, .70);
    for (int s : {-1, 1}) {
        roll({s * 51., 337., -68}, 143 * s, s * 28, {46, 32, 36}, -18, .71);
        roll({s * 77., 322., -41}, 117 * s, s * 37, {44, 35, 30}, -17, .75);
        roll({s * 90., 288., -78}, 124 * s, -s * 14, {52, 44, 41}, -22, .84);
        roll({s * 46., 288., -91}, 156 * s, s * 26, {61, 48, 44}, -17, .81);
    }
    roll({2, 309, -106}, 180, -10, {61, 40, 42}, -27, .82);
    roll({-3, 271, -121}, 180, 1, {65, 45, 44}, -33, .88);
    for (int s : {-1, 1}) {
        roll({s * 105., 251. + 7 * s, -49}, 113 * s, s * 39, {53, 41, 39}, -21, .94);
        roll({s * 78., 249. - 13 * s, -96}, 140 * s, s * 42, {70, 42, 43}, -30, .96);
        roll({s * 89., 182. + 8 * s, -61}, 125 * s, s * 47, {62, 40, 41}, 20, .98);
        roll({s * 57., 183. + 10 * s, -91}, 148 * s, s * 24, {61, 47, 41}, -21, .97);
        roll({s * 42., 154. - 7 * s, -50}, 151 * s, s * 36, {64, 47, 48}, 18);
    }
    roll({-12, 219, -120}, 188, -20, {72, 46, 48}, -36, 1.0);
    roll({10, 166, -110}, 171, 37, {65, 47, 52}, -17, 1.);
    roll({-7, 140, 4}, 178, -3, {68, 40, 75}, 15, 1.02);

    part("06 / Temple waves");
    for (int s : {-1, 1}) {
        double offset = s > 0 ? 6 : 0;
        wave({{s * 70., 202, 63}, {s * 84., 236, 61}, {s * 83., 259, 56}, {s * 82., 286, 55}},
             {5, 15, 12, .1}, .78, .58);
        roll({s * 93., 294. - 2 * s, -26}, s * 97, -s * 24, {48, 38, 34}, -13, .85);
        roll({s * 111., 250. + offset, -23}, s * 88, s * 30, {47, 40, 39}, -17, .93);
        roll({s * 106., 209. + offset, 38}, s * 65, s * 14, {54, 36, 36}, -22, .99);
        roll({s * 79., 165. + offset, -2}, s * 60, -s * 43, {64, 41, 34}, 13);
        roll({s * 61., 161. + offset, 41}, s * 51, s * 43, {60, 42, 39}, 14);
        wave({{s * 74., 206, 72},
              {s * 97., 226, 76},
              {s * 118., 243, 58},
              {s * 126., 264, 26},
              {s * 119., 286, 7},
              {s * 101., 292, 8}},
             {11, 22, 23, 20, 15, .1}, .95, .94, -.26 * s, 40 * s);
        roll({s * 95., 178. + offset, 30}, s * 69, -s * 25, {53, 37, 36}, -18, 1.);
    }

    part("07 / Swept fringe");
    wave({{17, 173, 98},
          {44, 154, 99},
          {69, 165, 95},
          {85, 190, 88},
          {102, 207, 80},
          {124, 213, 64},
          {132, 201, 43}},
         {12, 24, 26, 25, 24, 17, .1}, .94, .99, -.29, 8);
    wave({{-36, 149, 70}, {-55, 185, 89}, {-75, 214, 90}, {-99, 220, 86}, {-116, 204, 67}, {-113, 184, 42}},
         {7, 23, 26, 23, 16, .1}, 1., .95, -.22, -16);
    // The dark return of the roll touches the brow under the curl.
    roll({8, 154, 103}, 0, -6, {46, 23, 27}, 26, .69);
    roll({-14, 140, 58}, -6, -11, {58, 42, 54}, 9, .97);
    wave({{30, 172, 109},
          {26, 147, 103},
          {8, 126, 92},
          {-24, 126, 93},
          {-50, 150, 96},
          {-71, 185, 95},
          {-95, 199, 88},
          {-113, 193, 79},
          {-116, 175, 66}},
         {9, 23, 31, 35, 36, 32, 22, 12, .1}, 1.20, 1.02, .13, 0, true);
    wave({{26, 165, 111},
          {15, 145, 124},
          {-8, 143, 129},
          {-27, 161, 126},
          {-31, 184, 130},
          {-38, 199, 131},
          {-46, 200, 125},
          {-52, 192, 114}},
         {5, 12, 16, 15, 13, 8, 4, .1}, .85, .99, .29);
    wave({{-2, 156, 113}, {-9, 174, 123}, {-10, 185, 133}, {-16, 191, 133}, {-24, 186, 126}},
         {4, 7, 6.5, 4, .1}, .86, .94);
    // Let the inner tips sit flush against the hairline.
    for (auto &[mat, mesh] : parts.back().primitives)
        for (auto &v : mesh.pts) {
            V p = v.p;
            if (mat == ink)
                v.p = mix(v.p, v.bind, .51 * smooth(164, 202, p.y) * smooth(79, 120, p.z));
            if (p.z > 110 && p.y > 161)
                v.p.z -= 4.2 * smooth(110, 132, p.z) * smooth(161, 199, p.y);
        }
    chestnut();
}
} // namespace atelier::tokuda
