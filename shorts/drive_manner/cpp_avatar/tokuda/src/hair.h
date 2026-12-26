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

// Azimuth from the back, polar angle from the crown, in degrees.
V direction(double a, double t) {
    a *= pi / 180;
    t *= pi / 180;
    return {-sin(a) * sin(t), -cos(t), -cos(a) * sin(t)};
}

// One continuous surface under the swept fringe. Blend the swells before
// making the outline, so the outline cannot divide the hair into scales.
V crown(V n) {
    struct Swell {
        V axis;
        double rise, width;
        Swell(double a, double t, double h, double w) : axis(direction(a, t)), rise(h), width(w) {}
    };
    static const Swell swells[] = {
        {-58, 14, 21, 46},  {115, 18, 22, 48},  {18, 32, 23, 48},    {-46, 43, 18, 42},
        {-86, 50, 18, 43},  {-127, 50, 22, 51}, {55, 44, 21, 51},    {93, 53, 17, 45},
        {132, 48, 22, 52},  {-2, 67, 20, 42},   {24, 72, 10, 48},    {-61, 74, 15, 37},
        {58, 79, 12, 40},   {-99, 78, 17, 42},  {103, 78, 16, 45},   {-121, 74, 33, 54},
        {122, 73, 34, 56},  {1, 98, 24, 44},    {40, 100, 16, 42},   {-32, 90, 15, 39},
        {-74, 99, 24, 42},  {79, 98, 24, 44},   {-98, 111, 15, 36},  {107, 107, 19, 40},
        {-4, 126, 24, 44},  {26, 123, 16, 38},  {-41, 119, 20, 43},  {57, 124, 21, 39},
        {-77, 125, 22, 43}, {107, 128, 18, 40}, {-112, 128, 18, 42}, {8, 149, 19, 39},
        {-52, 149, 21, 35}, {61, 151, 17, 36},  {-130, 152, 18, 39}, {132, 151, 18, 38},
        {-4, 176, 16, 33}};
    // Soften the valleys across the middle. Keep the rounded crests
    // at the top, the nape and the transition into the temple waves.
    double middle = smooth(.87, .57, abs(n.y)) * smooth(.54, .22, n.z);
    double h = 0;
    double k = 7 + 12 * middle;
    for (const auto &b : swells) {
        V d = (n - b.axis) * ((129 - 12 * middle) / b.width);
        double f = b.rise * (1 - dot(d, d));
        h = max(h, f) + .25 * k * sq(max(0., 1 - abs(h - f) / k));
    }
    // Carry three distinct arcs into the profile at the back of the head.
    double back = smooth(-.72, -.95, n.z);
    h -= back * (3 * bell(n.y, -.14, .12) + 3.6 * bell(n.y, .38, .12));
    double y = 239 + (128 + h) * n.y;
    double taper = smooth(255, 365, y);
    double z = -31 - .16 * (y - 239);
    return {(130 + h - 11 * taper) * n.x, y,
            z + (105 + h) * n.z + smooth(0, .85, n.z) * (29 - 61 * smooth(203, 324, y))};
}

// The crown occupies the top of the atlas, above two rows of fringe tiles.
constexpr int tile = 288, pad = 6, cols = 7;
constexpr int capWidth = cols * tile, capHeight = capWidth / 2, border = 8,
              atlasHeight = capHeight + 2 * tile;
void crownMesh() {
    grid(
        hair, 256, 128,
        [&](double u, double v) {
            V p = crown(direction(u * 360 - 180, .001 + v * 179.998));
            return Pt(p, white, (border + u * (capWidth - 2 * border)) / capWidth,
                      (border + v * (capHeight - 2 * border)) / atlasHeight);
        },
        1, curlInk, true);
    for (auto &v : parts.back().primitives[hair].pts) {
        double light = -v.n.y - .21 * v.n.x;
        v.c *=
            1 - .082 * smooth(.26, -.28, light) - .10 * smooth(.97, .78, light) * smooth(145, 111, v.p.y);
    }
}

void crownPaint(Bitmap &map) {
    for (int j = 0; j < capHeight; ++j) {
        double t = 180. * sat((j + .5 - border) / (capHeight - 2 * border));
        for (int i = 0; i < map.w; ++i) {
            double a = 360. * sat((i + .5 - border) / (capWidth - 2 * border)) - 180;
            V p = crown(direction(a, t));
            V c = mix(rgb(0x3e2b25), rgb(0x5c4039), smooth(343, 211, p.y));
            c = mix(c, rgb(0x79584c), smooth(134, 104, p.y) * smooth(44, 20, t));
            map.set(i, j, c);
        }
    }
    // A tapered brush on the unwrapped surface. The third coordinate is
    // half the stroke width. The short arcs never encircle a whole swell.
    auto brush = [&](vector<V> path, unsigned color) {
        int steps = 120 * (path.size() - 1);
        for (int k = 0; k <= steps; ++k) {
            V p = spline(path, double(k) / steps);
            double x = border + (180 + p.x) * (capWidth - 2 * border) / 360.;
            double y = border + p.y * (capHeight - 2 * border) / 180.;
            double r = max(0., p.z) * (capWidth - 2 * border) / 360.;
            for (int j = max(0, int(ceil(y - r))); j <= y + r && j < capHeight; ++j)
                for (int i = max(0, int(ceil(x - r))); i <= x + r && i < map.w; ++i)
                    if (sq(i - x) + sq(j - y) <= sq(r))
                        map.set(i, j, rgb(color));
        }
    };
    auto curve = [&](vector<V> path) {
        brush(path, 0x3b2824);
        for (auto &p : path) {
            p.y += p.z * .65;
            p.z = min(.35, p.z * .14);
        }
        brush(path, 0x2c1b18);
    };
    // The main swirl falls diagonally from the part.
    curve({{-36, 42, 0}, {-19, 32, 1.3}, {0, 32, 1.6}, {14, 37, 0}});
    curve({{-12, 48, 0}, {-17, 59, 1.7}, {-13, 70, 2.9}, {-4, 76, 2.6}, {6, 79, 0}});
    curve({{23, 43, 0}, {18, 56, 2}, {8, 62, 4.7}, {0, 66, 4.3}, {-4, 74, 0}});
    curve({{-34, 62, 0}, {-35, 74, 1.7}, {-29, 85, 3.9}, {-16, 91, 0}});
    curve({{-23, 71, 0}, {-21, 83, 1.6}, {-10, 94, 4.7}, {1, 97, 4.8}, {13, 91, 3.1}, {19, 82, 0}});
    curve({{33, 50, 0}, {39, 63, 1.4}, {35, 76, 3.5}, {26, 82, 3.9}, {17, 86, 0}});
    brush({{-45, 85, 0}, {-39, 98, 2.2}, {-32, 104, 2.6}, {-24, 108, 0}}, 0x66453c);
    curve({{-47, 100, 0}, {-39, 110, 2.4}, {-29, 113, 3.3}, {-17, 113, 0}});
    curve({{-24, 99, 0}, {-18, 114, 1.7}, {-4, 124, 4.2}, {14, 124, 3.5}, {29, 115, 0}});
    curve({{48, 102, 0}, {44, 111, 1.3}, {36, 117, 2.2}, {25, 119, 0}});
    curve({{-43, 123, 0}, {-31, 131, 1.3}, {-13, 132, 0}});
    curve({{-29, 143, 0}, {-15, 151, 1.3}, {8, 153, 1.2}, {25, 147, 0}});
    // The strokes follow the turn above the ear and break up at the nape.
    for (double d : {-1., 1.}) {
        curve({{66 * d, 34, 0}, {54 * d, 45, 1.4}, {52 * d, 57, 0}});
        curve({{94 * d, 55, 0}, {84 * d, 68, 1.3}, {84 * d, 80, 2.8}, {91 * d, 88, 3.1}, {101 * d, 91, 0}});
        curve({{77 * d, 74, 0}, {76 * d, 85, 1.8}, {82 * d, 91, 2.5}, {91 * d, 92, 0}});
        curve({{112 * d, 53, 0},
               {101 * d, 66, 1.5},
               {99 * d, 78, 3.8},
               {107 * d, 86, 5.1},
               {119 * d, 87, 3},
               {132 * d, 80, 0}});
        curve({{120 * d, 53, 0},
               {114 * d, 63, 1.2},
               {117 * d, 71, 2.8},
               {125 * d, 74, 3.8},
               {138 * d, 72, 0}});
        curve({{105 * d, 91, 0},
               {96 * d, 102, 1.7},
               {97 * d, 112, 3.3},
               {105 * d, 118, 1.9},
               {111 * d, 118, 0}});
        curve(
            {{60 * d, 73, 0}, {62 * d, 85, 1.1}, {57 * d, 96, 3.1}, {48 * d, 102, 3.8}, {39 * d, 105, 0}});
        curve({{73 * d, 88, 0},
               {67 * d, 102, 1.3},
               {67 * d, 113, 2.9},
               {75 * d, 119, 3.4},
               {84 * d, 119, 0}});
        curve({{85 * d, 103, 0},
               {83 * d, 116, 1.6},
               {89 * d, 126, 3.4},
               {103 * d, 129, 3.2},
               {113 * d, 123, 0}});
        curve({{32 * d, 116, 0}, {36 * d, 128, 1}, {51 * d, 135, 1.5}, {67 * d, 133, 0}});
        curve({{80 * d, 132, 0}, {96 * d, 142, 1.6}, {118 * d, 143, 1.5}, {131 * d, 137, 0}});
        brush({{117 * d, 45, 0}, {105 * d, 53, 3.7}, {95 * d, 58, 4.1}, {86 * d, 67, 0}}, 0x835d50);
        brush({{102 * d, 54, 0}, {98 * d, 51, 2.1}, {103 * d, 46, 0}}, 0x835d50);
        brush({{84 * d, 53, 0}, {76 * d, 62, 3.8}, {65 * d, 73, 0}}, 0x7e574a);
        brush({{104 * d, 68, 0}, {107 * d, 76, 2.2}, {115 * d, 79, 2.3}, {122 * d, 79, 0}}, 0x7b574a);
        brush({{54 * d, 78, 0}, {51 * d, 87, 3.1}, {45 * d, 93, 2.8}, {37 * d, 96, 0}}, 0x704c41);
        brush({{81 * d, 96, 0}, {76 * d, 104, 1.8}, {76 * d, 111, 0}}, 0x644338);
    }
    brush({{-31, 64, 0}, {-18, 52, 3.4}, {-2, 47, 4.4}, {11, 44, 3.1}, {17, 38, 0}}, 0x805b4f);
    brush({{-22, 56, 0}, {-19, 47, 3.1}, {-11, 40, 0}}, 0x805b4f);
    brush({{-19, 70, 0}, {-14, 80, 2.5}, {-6, 85, 2.6}, {4, 85, 0}}, 0x795548);
    brush({{1, 115, 0}, {13, 112, 2.7}, {23, 105, 3.2}, {32, 94, 0}}, 0x644339);
    brush({{8, 78, 0}, {22, 70, 3.4}, {27, 57, 0}}, 0x7d584c);
}

// Bake the chestnut shading and specular arcs into one atlas. No floating
// highlight geometry, and the curves stay on the same locks from every angle.
void chestnut() {
    Bitmap map(capWidth, atlasHeight);
    crownPaint(map);
    int slot = 0;
    for (const auto &lock : locks) {
        // Keep the original brush variations on the forelock.
        static constexpr array<int, 11> seeds{24, 30, 32, 38, 40, 41, 42, 43, 44, 45, 46};
        int index = seeds.at(slot);
        auto &pts = parts[lock.part].primitives[hair].pts;
        int x0 = slot % cols * tile, y0 = capHeight + slot / cols * tile;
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
                double arch =
                    a + (.4 * rnd(index + 3) - .2) * x + (lock.bend > 0 ? -spread : spread) * sq(x);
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
                        max(shine, smooth(1., .68,
                                          sq((x + .46) / .31) + sq((a - 1.04 + 2.6 * sq(x + .51)) / .11)));
                }
                c = mix(c, rgb(0x896355), shine * smooth(2, 12, gap));
                c = mix(c, rgb(0x291917), .88 * arc(.65, .0, .83, .049));
                c = mix(c, rgb(0x3d2a24), smooth(.78, 1, abs(x)));
                c = mix(c, rgb(0x30201c), .27 * smooth(7, 1, gap));
                c = mix(c, rgb(0x271a18), smooth(1.13, .31, gap));
                // Fade the two side returns into the temples.
                if (slot == 4 || slot == 5)
                    c = mix(c, rgb(0x543932), .83 * smooth(.19, .58, v) * smooth(.37, 1.05, a));
                map.set(i + x0, j + y0, c);
            }
        ++slot;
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
            V p = {100 * sin(t) * sin(a), 237 - 124 * cos(t), -8 + (b < 0 ? 103 : 142) * sin(t) * b};
            p.x *= 1 - .35 * smooth(254, 297, p.y);
            return Pt(p, white, 0, double(capHeight + pad) / atlasHeight);
        },
        1, outline, true);

    part("05 / Nape and crown");
    crownMesh();

    part("06 / Temple waves");
    for (int s : {-1, 1}) {
        wave({{s * 70., 202, 63}, {s * 84., 236, 61}, {s * 83., 259, 56}, {s * 82., 286, 55}},
             {5, 15, 12, .1}, .78, .58);
        wave({{s * 74., 206, 72},
              {s * 97., 226, 76},
              {s * 118., 243, 58},
              {s * 126., 264, 26},
              {s * 119., 286, 7},
              {s * 101., 292, 8}},
             {11, 22, 23, 20, 15, .1}, .95, .94, -.26 * s, 40 * s);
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
