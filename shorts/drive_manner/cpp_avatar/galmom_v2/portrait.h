namespace atelier::kirara {
const V tanShade = rgb(0xd77e54);

V complexionAt(double x, double y) {
    double a = abs(x), r = a / skull.w(y);
    double edge = 259 + 7 * bell(x, 17, 9) + .008 * sq(x) + 3 * sin(.073 * x);
    double shade = .67 * smooth(edge + 8, edge - 1, y);
    auto cast = [&](double f) { shade = max(shade, f); };
    cast(.72 * smooth(.76, .94, r) * smooth(276, 360, y));
    cast(.48 * bell(a, 38, 24) * bell(y, 327 - .35 * (a - 36), 8));
    cast(.32 * bell(a, 13, 6) * bell(y, 339, 13));
    double cheek = y - 365 + .64 * (a - 51);
    cast(.38 * bell(a, 58, 14) * smooth(-5, 2, cheek) * smooth(19, 1, cheek));
    cast(.58 * smooth(415, 426, y));
    double k = y - 368, bridge = x + 2.3 + .16 * k;
    cast(.91 * smooth(1.6, -.35, bridge) * smooth(-7, -1, bridge) * bell(k, 0, 12));
    cast(.96 * smooth(1.46, .39, oval(x, y + .2 * a, 0, 377.7, 5.64, 1.52)));
    cast(.77 * bell(x, 0, 8) * bell(y, 406 - .07 * x, 1.39));
    V c = mix(tanSkin, tanShade, shade);
    c = mix(c, rgb(0xff784e), .16 * bell(a, 48, 17) * bell(y, 360, 8));
    c = mix(c, rgb(0x81391d), .75 * bell(x, -1.9, 1.48) * bell(y, 377.1, .66));
    double nose = oval(x + .1 * k, y, 1, 367, 1.03, 4.12);
    double glint = oval(a, y + .116 * (a - 48), 45, 358.4, 3.31, .62);
    return mix(c, rgb(0xfff1cf), smooth(1.36, .38, min(nose, glint)));
}
template <typename Fn> void repaint(int mat, int width, int height, Fn fn) {
    Bitmap b(width, height);
    for (int j = 0; j < height; j++)
        for (int i = 0; i < width; i++)
            b.set(i, j, fn((i + .5) / width, (j + .5) / height));
    imgs.at(materials.at(mat).texture).second = b.png();
}
// Right half of the atlas is only used on the moving upper lids.
// Thin secondary fans rise from the existing three-dimensional lashes.
V lidInk(double x, double y, V c) {
    double a = abs(x);
    if (a < 25 || a > 63 || y < 309 || y > 349)
        return c;
    Eye eye(1);
    double t = (a - 18.8) / 44.2;
    double above = eye.lid(true, t, "") - y;
    double shimmer = bell(above, 7, .83) * bell(a, 39, 12);
    c += V{18, 43, 41} * shimmer;
    for (int j = 0; j < 11; j++) {
        double root = 29 + 2.66 * j + .98 * (rnd(j + 15) - .5);
        double length = 5.78 + .32 * j + 2.93 * rnd(j);
        double v = (eye.lid(true, (root - 18.8) / 44.2, "") - y) / length;
        if (v < 0 || v > 1)
            continue;
        double shift = (2.3 + .53 * j) * v + 1.04 * sin(pi * v);
        double d = abs(a - root - shift);
        double w = (1.01 + .54 * rnd(j + 24)) * pow(1 - v, .77);
        c = mix(c, rgb(0x1b1025), smooth(w + .15, w - .15, d));
    }
    return c;
}
void portrait() {
    repaint(complexion, 2048, 1024, [](double u, double v) {
        double x = (2 * u - floor(2 * u)) * 192 - 96, y = v * 192 + 240;
        V c = complexionAt(x, y);
        return u < .5 ? c : lidInk(x, y, c);
    });
    for (auto &part : parts) {
        int id = stoi(part.name);
        for (auto &[mat, m] : part.primitives)
            for (auto &v : m.pts) {
                auto p = v.p;
                if (mat == complexion) {
                    v.n = unit({.16 * p.x / 86., .08 * (p.y - 312.) / 126., 1});
                    v.c = white;
                    v.u *= .5;
                }
                if (mat == skin && id == 1)
                    v.c = mix(tanSkin, tanShade, .72 * smooth(276, 360, p.y));
                if (mat == skin && id == 3 && v.c.x > 170)
                    v.c = mix(tanShade, tanSkin, smooth(93, 196, v.c.y));
                if (mat == skin && id == 8) {
                    double line = 456 - .68 * abs(p.x) - .45 * (47 - p.z);
                    double depth = max(smooth(line + 7, line - 8, p.y), .46 * smooth(31, -6, p.z));
                    v.c = mix(tanSkin, tanShade, depth);
                }
            }
    }
}
} // namespace atelier::kirara
