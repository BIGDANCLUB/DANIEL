#pragma once
namespace atelier::drivers {
// Sculpt the neutral, the displaced vertices and the line shells in the same
// coordinates. The eyelid covers still sample the original skin texture chart.
V reshape(V p, int id) {
    static const Curve height[3] = {{{10, 9},
                                     {40, 36},
                                     {83, 77},
                                     {117, 110},
                                     {140, 137.5},
                                     {148, 149},
                                     {160, 165},
                                     {187, 193},
                                     {200, 201}},
                                    {{10, 11},
                                     {40, 38},
                                     {83, 78},
                                     {117, 111},
                                     {140, 132},
                                     {148, 140},
                                     {160, 155},
                                     {187, 181},
                                     {200, 194}},
                                    {{10, 12},
                                     {40, 36},
                                     {83, 72},
                                     {117, 104},
                                     {140, 126},
                                     {148, 136},
                                     {160, 155},
                                     {187, 185},
                                     {200, 194}}};
    // Half widths at the temples, cheeks, jaw angle and chin.
    static const Curve widths[3] = {{{95, 50.3},
                                     {115, 48.2},
                                     {130, 44.75},
                                     {145, 41.58},
                                     {155, 39.3},
                                     {160, 36.3},
                                     {165, 31.4},
                                     {172, 25.8},
                                     {179, 18.9},
                                     {184, 13.4},
                                     {186.45, 8.1},
                                     {187, .06}},
                                    {{95, 55.9},
                                     {115, 54.28},
                                     {130, 51.5},
                                     {145, 48.41},
                                     {155, 45.4},
                                     {160, 43.5},
                                     {165, 40.7},
                                     {172, 34.84},
                                     {179, 25.2},
                                     {184, 14.18},
                                     {186.45, 7.2},
                                     {187, .06}},
                                    {{95, 58.45},
                                     {115, 57.8},
                                     {130, 55.7},
                                     {145, 53.36},
                                     {155, 52.4},
                                     {160, 51.8},
                                     {165, 50.66},
                                     {172, 47.95},
                                     {179, 37.5},
                                     {184, 26.73},
                                     {186.45, 13.7},
                                     {187, .09}}};
    double y = p.y, x = abs(p.x);
    double w = max(.04, head.w(y) * v2::jawScale(y));
    double sx = choose(.949, 1.041, 1.089);
    if (driver == 2 && (id == 6 || id == 7)) {
        p.y += .0023 * sq(p.x) * smooth(42., 18., y);
        // Clear the elevated brow on the swept side of the bob.
        p.y -= 11.31 * bell(p.x, 30., 22.4) * bell(y, 97., 22.) * smooth(34., 58., p.z);
        p.z -= 25.36 * smooth(46., 61., x) * bell(y, 126., 36.) * smooth(-28., 14., p.z);
    }
    if (id == 1 || id == 2 || id >= 20) {
        double a = widths[driver - 1](min(y, 186.45)) /
                   max(.04, head.w(min(y, 186.45)) * v2::jawScale(min(y, 186.45)));
        sx = mix(sx, a, smooth(94, 113, y) * smooth(.15, .96, x / w));
        // A broad shallow muzzle for the worker and a short, curved nose for the woman.
        const double nose = bell(y, 141, 9.8);
        p.z += choose(3.8, -4.42, 3.2) * nose * bell(x, 0, 6.8);
        p.z += choose(1.42, -1.82, 1.31) * bell(y, 129, 13) * bell(x, 0, 4.1);
        if (driver == 3) {
            p.z += 4.26 * bell(y, 144, 6.1) * bell(x, 7.5, 5.21);
            p.z += 2.87 * bell(y, 174, 15.9) * smooth(35, 56, p.z);
        }
        if (driver == 2)
            p.z += 1.6 * bell(x, 31., 12.7) * bell(y, 143., 12.);
    }
    p.x *= sx;
    p.y = height[driver - 1](p.y);
    return p;
}
void sculpt() {
    for (auto &part : parts) {
        int id = stoi(part.name);
        for (auto &[mat, mesh] : part.primitives) {
            for (auto &key : expressions[id]) {
                auto it = key.offsets.find(mat);
                if (it == key.offsets.end())
                    continue;
                for (auto &[i, delta] : it->second) {
                    V p = mesh.pts[i].p;
                    if (id == 1) {
                        // Opening the jaw rotates its lower edge. Do not re-evaluate
                        // the jaw *width* at the lower displaced height.
                        delta *= key.name == "aa" ? 1.69 : 1.;
                    } else
                        delta = reshape(p + delta, id) - reshape(p, id);
                }
            }
            for (auto &pt : mesh.pts) {
                pt.p = reshape(pt.p, id);
                pt.bind = reshape(pt.bind, id);
                if (mat == complexion || mat == skin)
                    pt.c = mul(pt.c, palette(0xfffcf5, 0xfffcf8, 0xf4dbca) / 255.);
            }
        }
    }
}
// Short strokes conform to the cheek even just beyond the orbital hollow.
void line(vector<V> knots, unsigned colour, double width, double offset = .53) {
    grid(detail, 24, 2, [&](double u, double v) {
        V p = spline(knots, u), d = spline(knots, u + .001) - spline(knots, u - .001);
        p += unit(V{-d.y, d.x, 0}) * ((v - .5) * width * pow(sin(pi * u), .65));
        return Pt(v2::surface(p.x, p.y) + Z * offset, rgb(colour));
    });
}
void specs() {
    // The edge of the wire frame is dark below and catches a fine upper glint.
    part("04 / Titanium frames");
    for (int s : {-1, 1}) {
        auto rim = [&](double t) {
            double a = tau * t, b = spow(sin(a), .44), c = spow(cos(a), .52);
            double x = 25.98 + 18.36 * b + .8 * b * c;
            double y = 118.81 - 10.36 * c - .92 * b;
            return V{s * x, y, 71.18 - 6. * sq(x / 46.) - .82 * c};
        };
        sweep(
            metal, 9, 80, rim, [](double t) { return .51 + .32 * smooth(-.27, .95, cos(tau * t)); },
            [](V n, double) { return mix(rgb(0x252331), rgb(0x918e89), .82 * smooth(-.53, -.89, n.y)); }, Z,
            1.16);
        V hinge = rim(.2);
        ell(metal, hinge + X * (1.07 * s), {2.26, 1.81, 1.38}, rgb(0x282735));
        vector<V> temple{hinge,
                         {48. * s, 114, 62},
                         {53. * s, 113.2, 42},
                         {55.9 * s, 113.77, 19},
                         {56.4 * s, 114.92, 6},
                         {54.1 * s, 118.54, -4},
                         {51.7 * s, 131.64, -9}};
        stroke(temple, rgb(0x282431), 1.24, 38, 0, Y, metal);
        for (auto &p : temple)
            p.y -= .935;
        stroke(temple, rgb(0x88828a), .41, 38, .38, Y, metal);
        stroke({rim(.807), {6. * s, 120, 68.}, {6.65 * s, 123.2, 65.}}, rgb(0x897063), .69);
        ell(metal, {6.88 * s, 122.6, 64.6}, {1.1, 2.46, 1.44}, rgb(0xdba889));
    }
    stroke({{-8.26, 116.68, 71.28},
            {-6.4, 115.68, 72.21},
            {0, 114.9, 73.41},
            {6.4, 115.68, 72.21},
            {8.26, 116.68, 71.28}},
           rgb(0x2d2930), 1., 22);
    stroke({{-7.7, 115.91, 71.52}, {0, 114.17, 73.8}, {7.7, 115.91, 71.52}}, rgb(0x959296), .28, 20, .69);
}
void accents() {
    if (driver == 1)
        specs();
    part("27 / Character lines");
    if (driver == 2) {
        V p = v2::surface(36.32, 127.67) + Z * 1.29;
        ell(detail, p, {.85, .88, .8}, rgb(0x562b24), 12, 9);
        for (int s : {-1, 1}) {
            V c = {s * 45.35, 144.95, 15.22};
            ell(metal, c, {2.78, 2.84, 2.78}, rgb(0xb28549), 14, 9, {.36, 0x5e4338});
            ell(metal, c + V{.69 * s, -.41, 1.08}, {2.09, 2.04, 2.03}, rgb(0xffeed2));
            ell(metal, c + V{1.36 * s, -1.39, 2.54}, {.67, .65, .64}, white);
        }
        line({{-3.82, 146.85}, {-2., 147.48}, {-.4, 148.9}}, 0xa4604d, .43);
    }
    if (driver == 1) {
        line({{-1., 121}, {-.8, 132}, {-.43, 140.5}, {.29, 146.2}}, 0xaf705d, .66, .41);
        line({{-6., 167.4}, {-.4, 167.86}, {6.14, 167.2}}, 0xae6250, 1.38);
    }
    for (double s : {-1., 1.}) {
        auto crease = [&](vector<V> pts, unsigned c, double w, double h = .53) {
            for (auto &p : pts)
                p.x *= s;
            line(pts, c, w, h);
        };
        if (driver == 1) {
            crease({{13, 121.6}, {17, 124.72}, {22, 126}, {29, 126.68}}, 0xaa6b51, .64, 1.17);
            crease({{30., 123.8}, {32.47, 123.55}, {34., 122.8}}, 0xc68766, .54, 1.14);
            crease({{2.8, 148.32}, {4.94, 147.52}, {6.41, 147.55}}, 0x854530, .79);
        }
        if (driver == 3) {
            // Crow's feet, upper cheek, nasolabial fold, nostril and glabella.
            crease({{38.75, 116.46}, {41.21, 115.33}, {45., 112.6}}, 0x99563a, .77, 1.35);
            crease({{37.6, 117.94}, {42., 118.1}, {46.6, 120.2}}, 0x985237, .81, 1.32);
            crease({{35.88, 119.86}, {41., 122.1}, {44.9, 125.82}}, 0xa35e40, .71, 1.2);
            crease({{34., 121.95}, {36.1, 124.81}, {38.49, 126.6}}, 0xa76043, .63, 1.98);
            crease({{11.7, 119.69}, {16.25, 125.2}, {25.8, 126.8}, {32.49, 124.3}}, 0x915038, .94, 1.22);
            crease({{30.26, 133.15}, {36.24, 131.64}, {40.8, 128.71}}, 0xb16d4b, 1.06, 1.97);
            crease({{10.71, 145.91}, {15.6, 150.39}, {20.42, 154.64}, {22.66, 161.11}, {20.26, 169.65}},
                   0x9e5d41, .68);
            crease({{10.3, 139.2}, {12.07, 143.17}, {11.63, 146.8}, {8.4, 148.39}, {4.17, 147.91}}, 0x7e3f2a,
                   .99);
            crease({{2.81, 148.67}, {5.27, 147.23}, {8.76, 146.85}}, 0x5e3120, 1.21);
            crease({{5.73, 116.61}, {3.3, 110.14}, {4.19, 104.1}, {5.72, 98.73}}, 0x935139, .83);
        }
    }
    if (driver == 3) {
        line({{-31, 94.7}, {-21, 93.2}, {1., 95.1}, {22., 92.6}, {32, 93.3}}, 0xab6747, .89);
        line({{-19.5, 86.62}, {3.41, 88.31}, {21.43, 86.07}}, 0xb37455, .8);
        line({{-10., 168.82}, {-1., 168.54}, {11., 168.92}}, 0xa46245, 1.57);
    }
}
LipPose shape(const string &k) {
    LipPose f = v2::drawing(k == "haa" ? "angry" : k);
    if (k.empty())
        f = {choose(14.25, 11.24, 16.51), 160.3, choose(-.7, .42, -1.41), .015, 1., choose(.86, .7, 1.05)};
    if (k == "firm")
        f.rise = -.87;
    if (k == "angry" || k == "haa")
        f = {choose(14.32, 12.04, 17.07), 160.39, k == "haa" ? -2.74 : -1.8, .02, 1., 1.04};
    if (k == "aa")
        f = {choose(14.72, 16.16, 17.56), 160.42, choose(-.14, .29, -1.11), choose(19.46, 17.72, 18.85),
             choose(.54, .68, .63),       1.06};
    return f;
}
void lips() {
    part("25 / Lips");
    vector<string> keys{"haa"};
    for (auto &[k, f] : phonemes)
        if (!k.empty())
            keys.push_back(k);
    Bitmap map(384, 192);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double t = 2. * (i + .5) / map.w - 1, v = (j + .5) / map.h;
            V c = mix(rgb(0x581d2b), rgb(0x91323f), smooth(.16, .57, v));
            double edge = .589 + .27 * t * t;
            c = mix(c, mix(rgb(0xe47375), rgb(0xffada4), smooth(.58, .94, v)),
                    smooth(edge - .027, edge + .021, v));
            c = mix(c, rgb(0xffcbc1), .58 * bell(t, -.24, .23) * bell(v, .832, .061));
            double teeth = .187 * (1. - 1.3 * t * t);
            c = mix(c, mix(rgb(0xd7b5b0), rgb(0xfff2e8), smooth(.01, .12, v)),
                    smooth(teeth + .017, teeth - .021, v));
            c = mix(c, rgb(0x55222a), .8 * smooth(.87, 1., abs(t)));
            map.set(i, j, c);
        }
    int inside = paint("Tongue and teeth", map);
    for (int plane : {0, 1, 2})
        poseGrid(
            plane ? detail : inside, 52, plane ? 6 : 14,
            [&](double u, double v, const string &k) {
                auto f = shape(k);
                double t = -cos(pi * u), d = pow(max(0., 1 - t * t), f.round), x = t * f.width;
                double gap = d * f.open, mid = f.y - f.rise * (.62 * sq(t) + .38 * pow(t, 6));
                if (k == "troubled")
                    mid -= 1.28 * t;
                if (k == "haa")
                    mid += choose(.21, -.65, 1.15) * t;
                double y = mid - .354 * gap, z = .53 + .56 * smooth(0., 4., f.open);
                double pen = f.thickness * (.22 + .83 * sqrt(sin(pi * u))) + .28 * bell(abs(t), .96, .048);
                V col = white;
                if (!plane)
                    y += gap * v;
                else {
                    bool lower = plane == 2;
                    double width = pen * (lower ? .73 : 1.);
                    if (driver == 2)
                        width += lower ? 2.57 * pow(d, 1.31) : d * (1.26 + .9 * bell(abs(t), .27, .16));
                    y += (lower ? gap : 0.) + width * (v - (lower ? .13 : .87));
                    double r = lower ? v : 1. - v;
                    col = mix(palette(0x5c2926, 0x702b28, 0x441e17), palette(0xbd6753, 0xe78579, 0xaa573a),
                              smooth(.14, .81, r) * d);
                    if (driver == 2 && lower)
                        col += V{49, 51, 49} * bell(t, -.16, .178) * bell(v, .61, .14);
                    z += lower ? .094 : .17;
                }
                return Pt({x, y, v2::lipSurface(x, y) + z}, col, .5 + .5 * t, v);
            },
            1, keys);
}
} // namespace atelier::drivers
