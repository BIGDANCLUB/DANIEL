#pragma once
namespace atelier::drivers {
unsigned outlineColour() { return driver == 1 ? 0x1c1922 : driver == 2 ? 0x301a1a : 0x5f5660; }
int silver;
V baseHair() { return palette(0x34323b, 0x694338, 0xeeeae9); }
void atlas() {
    // Broken reflection across the crown, with fine streaks along the part.
    Bitmap tex(variants * 72, 512);
    for (int j = 0; j < tex.h; j++)
        for (int i = 0; i < tex.w; i++) {
            const int k = i / 72;
            double u = sat(((i % 72 + .5) / 72. - .013) / .974), y = (j + .5) * 192. / tex.h;
            double s = u + .031 * sin(pi * u) * sin(.042 * y + 1.63 * k), t = s + 1.645 * k;
            double fibre = sin(43 * t) + .7 * sin(96 * t) + 1.3 * sin(19 * t) + .51 * sin(164 * t);
            double zigzag = 1.86 * zig(t * 3.57) + zig(t * 8.45) + .43 * zig(t * 17.7);
            double centre = choose(51, 64, 49) + 1.23 * sin(2.75 * t) + 1.67 * zigzag;
            double w = 3.1 + 2.3 * zig(t * 2.82) + 1.15 * zig(6.02 * t) + .67 * sin(56. * t);
            double band = smooth(w + .31, w - .26, abs(y - centre));
            double e = min(u, 1. - u);
            V c = baseHair() + V{1, 1, 1} * (fibre + 3. * sin(pi * u));
            c *= 1. - choose(.13, .17, .11) * smooth(100, 169, y);
            c = mix(c, rgb(outlineColour()), .86 * bell(e, 0, .037));
            c += palette(0x383540, 0x533932, 0x171719) * ((.69 * band + .32 * bell(y, centre, 9.)) *
                                                          (.7 + .29 * cos(3 * k + t)) * smooth(.01, .18, e));
            c += palette(0x1f1a23, 0x2d2019, 0x0d0b09) * bell(s, .182, .049) * bell(y, 59., 58.);
            c *= 1 - .17 * bell(s, .74 + .049 * sin(2. * k), .013) * bell(y, 83., 65.);
            tex.set(i, j, c);
        }
    locks = paint("Crown highlights", tex);
    if (driver == 1) {
        for (int j = 0; j < tex.h; j++)
            for (int i = 0; i < tex.w; i++) {
                V c = tex.at(i, j);
                c = mix(c, rgb(0xddd8d5), .18 + .46 * sat((c.x - 28.) / 36.));
                tex.set(i, j, c);
            }
        silver = paint("Grey temples", tex);
    }
}
// Swept locks, closed underneath, with a painted centre rib.
void lock(vector<V> knots, double width, double depth, double light = 1., bool blunt = false) {
    int tile = ++strandId;
    int steps = width < 3. ? 12 : width > 9 ? 26 : 18;
    for (bool reverse : {true, false})
        grid(
            light > 1.6 ? silver : locks,
            reverse     ? 3
            : width < 4 ? 4
                        : 8,
            steps,
            [&](double u, double v) {
                V p = spline(knots, v);
                V axis = unit(spline(knots, v + .0005) - spline(knots, v - .0005));
                V n = unit({p.x, (p.y - 92) * .69, p.z * .91});
                V across = unit(cross(axis, n));
                n = unit(cross(across, axis));
                static const Curve tapered{{0, .12},   {.16, .78},  {.36, 1}, {.59, .905},
                                           {.77, .61}, {.94, .151}, {1, .004}};
                static const Curve round{{0, .19}, {.18, .73}, {.46, 1}, {.79, .945}, {.94, .591}, {1, .028}};
                double amount = blunt ? round(v) : tapered(v);
                double x = spow(2. * u - 1., .87), ridge = 1 - x * x;
                p += across * (amount * width * x) +
                     n * (depth * ridge * sqrt(amount) * (reverse ? -.85 : 1.));
                double f = (reverse ? .78 : 1.) * (.91 + .113 * ridge - .13 * smooth(.71, 1., v)) *
                           (.97 + .054 * rnd(tile));
                if (driver == 3)
                    f = .47 + .53 * f;
                double h = p.y + 9 * sq(p.x / 70.) - 2.31 * cos(.05 * p.z);
                return Pt(p, white * min(1.15, f * (light > 1.6 ? .45 * light : light)), hairU(tile, u),
                          hairV(h));
            },
            reverse ? -1 : 1,
            reverse ? Line{}
                    : Line(width < 3     ? .12
                           : driver == 3 ? .31
                                         : .24,
                           outlineColour()));
}
const Profile cropped{{20, .35, 1, -1},      {24, 21., 26., -25},   {35, 39., 44., -43},
                      {48, 49, 56, -54},     {64, 56.4, 64.5, -64}, {78, 58.1, 67, -68},
                      {94, 58, 63.4, -67.3}, {115, 53.8, 60, -63},  {133, 49.1, 44, -53},
                      {147, 43, 35, -44},    {166, 32., 19, -33.3}, {176, 28, 10, -29.2}};
const Profile bob{{15, .24, 3, 2},        {18, 20.1, 23, -23},      {24, 35.8, 39., -39.7},
                  {39, 48.2, 57., -55.3}, {58, 58.6, 69.8, -68.7},  {81, 65., 73., -78.},
                  {106, 70., 68., -83.4}, {128, 73.1, 56.3, -82.8}, {148, 72.8, 55.3, -73.},
                  {163, 67., 47., -64.},  {174, 57.2, 34.6, -51.3}, {182, 42., 26., -35.6},
                  {187, 31., 21., -27.5}};
double trim(double a) {
    double q = abs(a);
    static const Curve neat{{0, 58.5},   {.28, 59.26},  {.52, 62.4},   {.77, 72.6},   {.93, 92},
                            {1.08, 115}, {1.2, 128},    {1.37, 112.1}, {1.64, 112.2}, {1.83, 137},
                            {2., 149},   {2.48, 162.4}, {pi, 173}};
    static const Curve shortBob{{0, 71},      {.59, 81},     {.89, 100},  {1.07, 107},
                                {1.3, 116},   {1.58, 119},   {1.73, 147}, {1.84, 171},
                                {2.1, 178.4}, {2.38, 181.2}, {pi, 183}};
    static const Curve bristle{{0, 61},        {.32, 56.8},    {.60, 59.5},    {.75, 68.8},    {.85, 77.2},
                               {.96, 91.3},    {1.13, 113.63}, {1.21, 127.33}, {1.34, 113.3},  {1.51, 109.81},
                               {1.76, 114.31}, {1.86, 138.6},  {2.24, 149.31}, {2.62, 154.76}, {pi, 155.56}};
    double noise = zig(a * 14.48) + .47 * zig(a * 29.62);
    if (driver == 2)
        return shortBob(q) + 4.2 * sin(a * 3.44) * smooth(.2, 1., cos(a));
    if (driver == 3)
        return bristle(q) + 2.81 * noise;
    return neat(q) + (1. + smooth(1.8, pi, q)) * noise;
}
V headCap(double a, double y, double lift = 0.) {
    V p = (driver == 2 ? bob : cropped).point(a, y);
    if (driver == 2) {
        double f = smooth(1.94, 1.23, abs(a)) * smooth(.69, 1., abs(a)) * smooth(83, 135, y);
        p.x *= 1. - .27 * f;
        p.z -= 11.2 * f;
    }
    if (driver == 1)
        p.x += 4. * smooth(61, 22, y);
    if (driver == 3)
        p += V{sin(a), 0, cos(a)} * (-2.68 * smooth(56, 111, y));
    return p + unit({p.x, (p.y - 94.) * .76, p.z}) * lift;
}
void foundation() {
    part("06 / Hairline and nape");
    auto cap = [](double u, double v) {
        double a = tau * (u - .5);
        return headCap(a, mix(driver == 2 ? 15.01 : 20.01, trim(a), v * v));
    };
    grid(
        hair, 192, 39,
        [&](double u, double v) {
            V p = cap(u, v), c = baseHair();
            double a = tau * (u - .5);
            if (driver == 3)
                c = mix(c, rgb(0xbab7bc), smooth(91, 108, p.y + 4. * zig(a * 5.)));
            c *= .9 + .024 * cos(28 * a + v * 4) - .1 * smooth(103, 173, p.y);
            return Pt(p, c);
        },
        1, {.58, outlineColour()}, true);
    grid(
        ends, 192, 4,
        [&](double u, double v) {
            V p = cap(u, 1.);
            p.x *= 1 - .37 * v;
            p.z *= 1. - .37 * v;
            p.y -= 8. * v;
            return Pt(p, baseHair() * (driver == 3 ? .68 : .53));
        },
        1, {}, true);
}
void combed() {
    part("07 / Side part");
    // Broad wave to his left, shorter fan to his right, part at x=-17.
    for (int i = 0; i < 8; i++) {
        double t = i / 7.;
        lock({{-18. + 7 * t, 54. - 30 * t, 49. - 27 * t},
              {-7. + 9 * t, 34. - 10 * t, 57. - 42 * t},
              {15. + 3 * t, 32. - 10 * t, 58. - 43 * t},
              {35. + 6 * t, 43. - 11 * t, 51. - 45 * t},
              {47. + 8 * t, 66. - 17 * t, 41. - 46 * t},
              {55. + 7 * t, 90. - 19 * t, 24. - 39 * t},
              {54. + 4 * t, 112. - 22 * t, 12. - 41 * t}},
             11 - 2 * t, 7.1 - 1.71 * t, 1. - .04 * t);
    }
    lock(
        {{-17, 58, 55}, {-7, 47, 63}, {16, 45, 65}, {33, 56, 55}, {42, 77, 48}, {51, 102, 34}, {53, 115, 23}},
        8.25, 5.);
    lock({{-13, 58, 56}, {-2, 53, 65}, {18, 51, 65}, {32, 61, 57}, {46, 90, 39}}, 3.1, 2.6, 1.08);
    for (int i = 0; i < 6; i++) {
        double t = i / 5.;
        lock({{-14, 54. - 22 * t, 51. - 34 * t},
              {-25, 42. - 16 * t, 57. - 32 * t},
              {-41. - 2 * t, 55. - 17 * t, 46. - 34 * t},
              {-51. - 3 * t, 75. - 14 * t, 35. - 40 * t},
              {-56. - 3 * t, 91. - 11 * t, 19. - 38 * t},
              {-56., 106., -1. - 25 * t}},
             9.2, 5.6, .99);
    }
    lock({{-15, 60, 56}, {-25, 53, 62}, {-36, 62, 54}, {-47, 76, 45}, {-55, 104, 23}}, 5.2, 3.43);
    for (int s : {-1, 1}) {
        double b = s;
        for (int i = 0; i < 5; i++) {
            double d = i * 2.95;
            lock({{b * (41. + d * .5), 80. + d, 45. - d * .34},
                  {b * 51.3, 92. + d, 37. - d * .53},
                  {b * 56.54, 100. + d * .8, 22.5 - d * .63},
                  {b * 55, 110. + d * .34, 9. - d * .5}},
                 3.34, 2.49, 2.8 - .19 * i);
        }
        lock({{b * 48, 86, 36}, {b * 53, 104, 26}, {b * 51.6, 120, 22}, {b * 50., 132., 22.4}}, 4.11, 1.94,
             .9);
        for (int i = 0; i <= 18; i++) {
            double a = 1.66 + i * .083, y = trim(a) + rnd(i * 13 + s) * 6.;
            vector<V> knots;
            for (int j = 0; j <= 7; j++) {
                double t = j / 7.;
                knots.push_back(headCap(b * (a + .16 * sin(pi * t)), mix(27. + 19. * rnd(23 * i), y, t),
                                        1.21 + 2.84 * sin(pi * t)));
            }
            lock(knots, 7.01, 3.1, .9 + .14 * rnd(78 * i));
        }
    }
}
void roundBob() {
    part("07 / Curled bob and fringe");
    for (double side : {-1., 1.})
        for (int j = 0; j < 4; j++) {
            double z = -27. + j * 16.;
            lock({{-11., 26., z},
                  {side * 12. - 5., 16. + 1.4 * abs(j - 2), z + 1.},
                  {side * 28. - 3., 20., z + 2.},
                  {side * 48., 37., z},
                  {side * 61., 74., z - 4.}},
                 12., 4.9, .96, true);
        }
    for (double b : {-1., 1.}) {
        for (int i = 0; i < 13; i++) {
            double a = 1.69 + i * .119, stop = 175. + 7. * rnd(21 * i) + 3. * smooth(1.9, pi, a);
            vector<V> knots;
            for (int j = 0; j <= 9; j++) {
                double u = j / 9.;
                double angle = a + .138 * sin(4.7 * u + i * .16) - .16 * smooth(.73, 1., u);
                V p = headCap(b * angle, mix(18., stop, u), 1.1 + sin(pi * u));
                p.x -= 10. * sq(1. - u);
                knots.push_back(p);
            }
            lock(knots, 11., 5.54, .94 + .105 * rnd(i * 37), true);
        }
        for (int i = 0; i < 4; i++) {
            double d = i * 4.7;
            lock({{-11., 19., 0.},
                  {b * 31, 31, 30. - d},
                  {b * 52., 54, 35. - d},
                  {b * 64., 86, 29. - d},
                  {b * 71.8, 124., 17. - d},
                  {b * 69., 152., 8. - d},
                  {b * 55., 170. + .4 * d, 9. - d},
                  {b * 39., 176. + .2 * d, 19. - 1.55 * d}},
                 10.1, 5., .986, true);
        }
        lock(
            {{b * 58, 89, 36}, {b * 68., 112., 30}, {b * 74, 134, 23}, {b * 70., 154, 19}, {b * 61, 165, 21}},
            2., 1.6, 1.12);
        lock({{b * 46, 87, 44}, {b * 49., 104., 30}, {b * 49.2, 121., 23}, {b * 47.1, 133., 19}}, 4.47, 2.8,
             .81);
    }
    for (int i = 0; i < 6; i++) {
        double t = i / 5.;
        lock({{-16. + t * 7, 56. - 33 * t, 61. - 38 * t},
              {-10. + 8 * t, 58. - 33 * t, 72. - 31 * t},
              {4. + 22 * t, 77. - 46 * t, 75. - 31 * t},
              {25. + 19 * t, 91. - 40 * t, 68. - 33 * t},
              {45. + 11 * t, 100. - 24 * t, 52. - 24 * t},
              {58. + 7 * t, 113. - 12 * t, 31. - 19 * t},
              {67., 126., 11. - 20 * t}},
             10.4, 5.7, 1.025);
    }
    lock({{-15, 50, 62}, {-13, 63, 73}, {-8, 80, 77}, {3, 92, 76}, {18, 101, 71}}, 3.2, 2.);
    lock({{-10, 65, 66}, {1, 82, 75}, {19, 95, 71}, {34, 99, 63}, {49, 107, 46}}, 2.1, 1.46, .89);
    for (int i = 0; i < 5; i++) {
        double t = i / 4.;
        lock({{-13, 55. - 29 * t, 62. - 31 * t},
              {-24. - 6 * t, 58. - 24 * t, 66. - 29 * t},
              {-35. - 11 * t, 83. - 28 * t, 63. - 29 * t},
              {-48. - 9 * t, 102. - 25 * t, 49. - 21 * t},
              {-56. - 9 * t, 112. - 8 * t, 29. - 18 * t},
              {-64., 127., 8. - 12 * t}},
             9.9, 5.6, 1.);
    }
    lock({{-23., 63., 62.}, {-32., 84., 67.}, {-42., 103., 54.}, {-55., 111., 31.}}, 2.58, 2.11, .95);
}
// The clippers leave a close silver layer under the slightly longer
// white top. Cut the silhouette into the surface itself, not rows of locks.
void crewCut() {
    part("06 / Brushed white crop");
    auto scalp = [](double a, double t) {
        double end = trim(a);
        double y = mix(20.02, mix(end, 155., smooth(3., pi, abs(a))), t * t);
        double turn = sin(a) * .29 * bell(y, 81., 38.);
        double f = a + turn + .0064 * y;
        double tuft = .9 * zig(6.2 * f + .035 * y) + .47 * zig(12.14 * f - .031 * y) + .31 * zig(25.5 * f);
        double lift = 2.12 + (tuft * .36 + .28 * zig(7.7 * f - .059 * y)) * smooth(pi, 2.56, abs(a));
        lift *= smooth(20., 34., y) * smooth(131., 58., y);
        V p = headCap(a, y, lift);
        p.y -= 1.71 * bell(p.z, 18., 31.) * smooth(43., 21., y);
        return p;
    };
    grid(
        hair, 216, 52,
        [&](double u, double v) {
            double a = (u - .5) * tau;
            V p = scalp(a, v);
            double t = a + .0073 * p.y + .4 * sin(a);
            double k = zig(5.97 * t + .5) + .33 * zig(16. * t) + .25 * zig(32. * t + .15);
            double edge = 94. - 16. * cos(a) + 8.64 * k;
            V c = mix(rgb(0xf1eeee), rgb(0xbbb8bd), smooth(edge - 1.71, edge + 1.71, p.y));
            c += V{1, 1, 1} *
                 (4.2 * k + 1.1 * sin(71. * t) + 2.18 * cos(35. * t) - 16. * smooth(120., 165., p.y));
            return Pt(p, c);
        },
        1, {.38, 0x989198}, true);
    grid(
        ends, 216, 3,
        [&](double u, double v) {
            V p = scalp(tau * (u - .5), 1.);
            p.x *= 1. - v * .36;
            p.z *= 1. - v * .34;
            p.y -= 6. * v;
            return Pt(p, mix(rgb(0xc3bbba), rgb(0x978c85), v));
        },
        1, {}, true);
    part("07 / Bristles");
    // Fine tapering marks follow the sweep from the crown around to the nape.
    for (int i = 0; i < 76; i++) {
        double a = pi * (.52 + .48 * rnd(29 * i)) * (i % 2 ? 1. : -1.), y = 29. + 95. * rnd(37 * i + 4);
        if (y > trim(a) - 7.)
            continue;
        auto comb = [&](double u, double v) {
            double f = a + (i % 2 ? 1. : -1.) * (.26 * u - .035 * v * sin(pi * u));
            double h = (y > 92. ? 12. : 9.) * u + y - 2.71 * sin(pi * u);
            if (abs(f) > pi)
                f -= sgn(f) * tau;
            return scalp(f, sqrt(min(1., (h - 20.) / (trim(f) - 20.)))) +
                   unit(headCap(f, h) - V{0, 94., 0}) * .48;
        };
        grid(ends, 12, 2,
             [&](double u, double v) { return Pt(comb(u, v), rgb(y > 88. ? 0xa1989b : 0xc0baBC)); });
    }
    // Scattered, backward-brushed points. Roots sink into the undercoat.
    auto tuft = [&](V p, V dir, double size, int i) {
        V n = unit({p.x, (p.y - 91.) * .81, p.z}), across = unit(cross(dir, n));
        const double side = smooth(36., 56., abs(p.x));
        dir = unit(dir - n * dot(dir, n) * (.77 + .21 * side));
        V tip = p + dir * size + n * ((1.56 + 1.17 * rnd(i)) * (1. - .69 * side));
        auto point = [&](double u, double v) {
            V q = mix(p - n * 3.21, tip, v);
            q += n * ((3.01 - .49 * side) * sin(pi * v) + 1.48 * sin(pi * u) * (1. - v));
            return q + across * ((u - .5) * size * 1.06 * (1. - v));
        };
        grid(ends, 5, 8, [&](double u, double v) {
            V q = point(u, v);
            double g = .92 + .074 * sin(pi * u) + .018 * v;
            return Pt(q, (p.y > 92. ? rgb(0xbdbabf) : rgb(0xf6f3f0)) * g);
        });
        // Taper the tonal edge into the tip to avoid stray wires at grazing angles.
        grid(ends, 2, 7,
             [&](double u, double v) { return Pt(point(.078 * u, v) + n * .093, rgb(0xc4bec1)); });
    };
    for (int i = 0; i < 134; i++) {
        double a = tau * (rnd(147 * i + 81) - .5), t = .32 + .5 * rnd(i * 791 + 33);
        V p = scalp(a, t);
        if (p.y > 86. || p.z < -26.)
            continue;
        V d = unit(V{.48 * sin(a) + rnd(i * 17) * .51 - .2,
                     .43 - .107 * cos(a) - .86 * smooth(.03, .75, cos(a)), -.91});
        tuft(p, d, 6.98 + 4.7 * rnd(37 * i), i);
    }
    for (int i = -15; i <= 15; i++) {
        double a = .0605 * (i + .4 * rnd(i + 5));
        V p = scalp(a, .972);
        tuft(p, unit({.72 * sin(a), -.98, -.48}), 9.68 + 7.2 * rnd(i * 31), i + 231);
    }
}
void haircut() {
    atlas();
    if (driver != 3)
        foundation();
    if (driver == 1)
        combed();
    else if (driver == 2)
        roundBob();
    else
        crewCut();
}
} // namespace atelier::drivers
