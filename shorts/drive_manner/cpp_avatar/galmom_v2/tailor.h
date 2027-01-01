namespace atelier::kirara {
// Use the same distances as the shaping functions. Each crease shades
// the trough, with a narrow return on its upper edge.
struct Folds {
    double shadow = 0, light = 0;
    void add(double d, double width, double amount) {
        shadow = max(shadow, amount * (.67 * bell(d, 0, width) + .33 * smooth(.76, .24, abs(d) / width)));
        light = max(light, amount * bell(d, -1.46 * width, .64 * width));
    }
    V paint(V base, V shade) const { return mix(base, shade, sat(shadow)) + V{16, 27, 21} * light; }
};
V tShirt(double u, double v) {
    double x = 320 * u - 160, y = 484 + 314 * v;
    Folds f;
    f.add(y - 691 + .63 * x, 10, .67 * bell(x, -30, 79));
    f.add(y - 730 + .57 * x, 6, .64 * bell(x, 34, 58));
    f.add(y - 771 - .068 * x, 6, .73 * bell(x, 24, 108));
    f.add(y - 566 + .102 * x, 4, .43 * bell(x, -12, 50));
    f.add(y - 650 + .38 * x, 12, .36 * bell(x, 57, 49));
    f.add(y - 756 - .26 * x, 4, .52 * bell(x, -48, 36));
    f.shadow = max(f.shadow, .67 * smooth(54, 104, abs(x)));
    return f.paint(rgb(0xfffdfc), rgb(0xb3a9c4));
}
V fleece(double u, double v) {
    double a = tau * u, x = 102 + 467 * v, b = sin(a), z = cos(a);
    Folds f;
    f.shadow = .37 * smooth(.07, -.72, b);
    double front = smooth(-.21, .67, z);
    f.add(x - 390 + 37 * b, 11, .79 * front);
    f.add(x - 457 - 30 * b, 10, .87 * front);
    f.add(x - 493 + 36 * b, 9, .91 * front);
    f.add(x - 535 - 12 * cos(3 * a), 8, .73 * front);
    f.add(x - 355 - 38 * b, 9, .38 * (1 - front));
    f.add(x - 448 + 41 * b, 14, .77 * (1 - front));
    f.add(x - 522 + 29 * b, 11, .63 * (1 - front));
    f.add(x - 222 + 22 * b, 3, .46);
    f.add(x - 563, 8, .71);
    V c = f.paint(rose, rgb(0xac527b));
    double line = bell(abs(x - 221 + 22 * b) - 5, 0, .85) * smooth(-.3, .04, cos(57 * a));
    return mix(c, milk, line * .86);
}
V bodyCloth(double u, double v) {
    double y = 478 + 443 * v;
    V p = Jacket().at(1, u, y);
    double x = p.x, a = mix(asin(opening(y) / jacket.w(y)), pi, u);
    Folds f;
    f.shadow = max({.64 * bell(u, .318, .146), .41 * bell(u, .025, .015), .6 * smooth(898, 924, y)});
    f.add(y - 710 - 74 * (a - 1.27), 14, .84 * bell(a, 1.26, .42));
    f.add(y - 681 + 93 * (a - 1.28), 11, .54 * bell(a, 1.25, .38));
    f.add(y - 895 + .21 * x, 9, .7);
    f.add(y - 914 + .25 * x, 7, .58);
    f.add(y - 689 + .41 * x, 15, .57 * smooth(.44, .73, u));
    f.add(y - 804 + .004 * sq(x), 12, .41 * smooth(.46, .84, u));
    f.add(y - 878 + 1.3 * (x - 124), 5, .46 * bell(x, 133, 35) * smooth(.31, .09, u));
    V c = f.paint(rose, rgb(0xb45e85));
    double line = max(bell(u, .036, .0016) * smooth(-.22, .08, sin(y * .92)),
                      bell(y, 914, 1) * smooth(-.24, .03, sin(420 * u)));
    return mix(c, milk, .97 * line);
}
void cords(int s) {
    // Follow the front of the hoodie; hang just clear of the pocket.
    auto path = [&](double t) {
        double y = 546 + (s > 0 ? 196 : 175) * t;
        double u = .076 - .035 * sin(4 * t + .32 * s);
        V p = Jacket().at(s, u, y);
        p.z += 9 + 24 * bell(t, 0, .27) + 7 * sin(pi * t);
        return p;
    };
    auto brass = [](V n, double t) { return gild(n, t); };
    sweep(
        ends, 8, 32, path, [](double) { return 3.28; },
        [](V n, double t) {
            return mix(rgb(0xbc91ad), milk, smooth(-.88, .48, n.z - .3 * n.x)) + V{5, 7, 5} * sin(t * 96);
        },
        X, 1, {.69, 0x793956});
    sweep(
        ends, 10, 7, [&](double t) { return path(1) + Y * (16 * t); },
        [](double t) { return 3.77 + .39 * cos(4 * pi * t); }, brass, X, 1, {.55, 0x75331a});
    sweep(
        ends, 8, 24,
        [&](double t) { return path(0) + X * (6.4 * cos(t * tau)) + Y * (7.3 * sin(t * tau)); },
        [](double) { return 1.86; }, brass, Z, 1, {.58, 0x50212b});
    // Filled facing and small zipper teeth. Keep the original open edge.
    auto edge = [&](double y) { return Jacket().at(s, .003, y, 4) - X * (3.7 * s) + Z * 4; };
    grid(
        ends, 3, 60,
        [&](double u, double v) {
            V p = edge(478 + 488 * v);
            return Pt(p - Z * (9 * u), mix(rgb(0xe578a2), rgb(0x9b4467), u));
        },
        s);
    for (int i = 0; i < 67; i++) {
        double y = 561 + i * 6.;
        grid(
            ends, 2, 2,
            [&](double u, double v) {
                V p = edge(y + 3.1 * v) + X * (s * (u - .5) * 4) + Z * (2.7 - 1.14 * u);
                return Pt(p, mix(rgb(0x9f5d68), rgb(0xffeed9), 1 - v));
            },
            s);
    }
}
void sewing() {
    for (auto &part : parts) {
        int id = stoi(part.name);
        auto &ms = part.primitives;
        if (id == 15) {
            repaint(ms.rbegin()->first, 1024, 1024, tShirt);
            for (int hem : {0, 1}) {
                auto neck = [&](double u, double v) {
                    double a = tau * (u - .5);
                    V p = teePoint(a, hem ? .947 + .046 * v : .042 * v);
                    return p + V{sin(a), 0, cos(a)} * (1.8 + 1.6 * sin(pi * v));
                };
                // Temporarily append to this existing part, with its own skinning.
                swap(parts.back(), part);
                grid(
                    detail, 128, 6,
                    [&](double u, double v) {
                        return Pt(neck(u, v), mix(rgb(0xbab0c6), milk, sin(pi * v)));
                    },
                    1, {}, true);
                for (int j = 0; j < 49; j++)
                    wire([&](double t) { return neck(.32 + .36 * (j + .66 * t) / 49., .69) + Z * .48; },
                         rgb(0xb7a5b8), .48, 2);
                swap(parts.back(), part);
            }
        }
        if (id == 14 || id == 11) {
            repaint(ms.rbegin()->first, 1024, 1024, id == 14 ? bodyCloth : fleece);
            auto &pts = ms.at(ends).pts;
            int cols = id == 14 ? 209 : 109, rows = id == 14 ? 6 : 9;
            for (int half = 0; half < 2; half++)
                for (int i = 0; i < cols * rows; i++) {
                    auto &v = pts.at(half * pts.size() / 2 + i);
                    double u = (i % cols) / double(cols - 1), t = (i / cols) / double(rows - 1);
                    double rib = cos(tau * (id == 14 ? 69 : 36) * u);
                    v.p += v.n * (.65 * rib);
                    v.c = mix(milk, rgb(0xae8eac),
                              .32 * (1 - rib) + .33 * bell(t, 0, .17) + .19 * bell(t, 1, .14));
                }
            if (id == 14) {
                swap(parts.back(), part);
                for (int side : {-1, 1})
                    cords(side);
                swap(parts.back(), part);
            }
        }
    }
}
} // namespace atelier::kirara
