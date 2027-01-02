#pragma once
namespace atelier {
// Use the same coordinates as the face. Angle zero is the middle of the forehead.
double hairEdge(double a) {
    static const Curve line{{0, 70},     {.42, 71},    {.58, 73},   {.61, 74},   {.699, 96},
                            {.91, 100},  {1.055, 140}, {1.15, 141}, {1.22, 127}, {1.46, 121},
                            {1.76, 140}, {2.25, 156},  {2.63, 158}, {pi, 157}};
    return line(abs(a));
}
V cropPoint(double a, double y) {
    double c = cos(a), s = sin(a), d = sqrt(max(.0000001, 1 - sq((y - 102) / 76)));
    V p = {58 * s * d, y, 4 + (c > 0 ? 67 : 71) * c * d};
    if (y < 49)
        return p;
    double w = head.w(y);
    V q = c >= 0 ? v2::surface(w * s, y) : V{w * s, y, skullCenter(y) + (skullCenter(y) - head.b(y)) * c};
    double r = 1.27 + 1.86 * smooth(140, 80, y) - 2.22 * smooth(.98, .66, abs(a));
    q += V{s, 0, c} * r;
    double blend = max(smooth(79, 116, y), smooth(.94, .63, abs(a)) * smooth(51, 73, y));
    p = mix(p, q, blend);
    if (c > 0)
        p.z = max(p.z, q.z - .68);
    double joint = smooth(hairEdge(a) - 15, hairEdge(a), y);
    p = mix(p, q, joint);
    return p;
}
double stripe(double a, double y) {
    double t = sat((a - .58) / 2.03);
    double trace = 78.8 + 30 * t + 2 * t * t;
    double gap = 11.1 - 2.6 * t;
    double dist = min(abs(y - trace), abs(y - trace - gap));
    double w = (2.8 - .96 * t) * smooth(2.79, 2.16, a);
    return smooth(w + .21, w - .20, dist) * smooth(.59, .625, a) * smooth(2.65, 2.59, a);
}
void crop() {
    part("04 / Buzz cut and double razor lines");
    Bitmap map(2048, 1024);
    for (int i = 0; i < map.w; i++) {
        double a = tau * ((i + .5) / map.w - .5), b = abs(a);
        for (int j = 0; j < map.h; j++) {
            double y = 5 + 182 * (j + .5) / map.h;
            double fade = smooth(97 + 5 * smooth(1, 2, b), 135 + 20 * smooth(1.3, 2.6, b), y);
            // Stubble clumps turn over within two millimetres, even on the fade.
            double l =
                noise(408 * a + .37 * y + 1.5 * sin(a * 4 + y * .034) + 1023 * floor(y * .63 + rnd(i))) -
                .5;
            double dots = rnd(i + map.w * j) - .5;
            double shaft = noise(121 * a + 1.9 * y + sin(a * 6) + noise(16 * a + .6 * y)) - .5;
            double tuft = noise(591 * a + 3.5 * sin(2 * a) + 3.8 * noise(.26 * y + floor(123 * a))) - .5;
            double tone = l * 9 + shaft * 13 + dots * 35 + tuft * 27 + 6 * bell(y, 58, 18) * cos(a);
            V hair = rgb(0x302d31) + V{tone, tone, tone};
            V scalp = mix(rgb(0xcc9475), beige, .80 + .09 * cos(a));
            V c = mix(hair, scalp, sat(.98 * fade + (l + dots) * .76 * fade));
            c = mix(c, rgb(0xffceaa), stripe(b, y));
            map.set(i, j, c);
        }
    }
    int mat = paint("Sorikomi | dark taper fade", map);
    auto crown = [](double a, double t) {
        double h = hairEdge(a), y = 26 + (h - 26) * t * t;
        V p = cropPoint(a, y);
        double settle = smooth(h - 5, h, y);
        p -= V{sin(a), 0, cos(a)} *
             (settle * (.98 + 1.86 * smooth(140, 80, y) - 2.22 * smooth(.98, .66, abs(a))));
        return Pt(p, white, .5 + a / tau, (y - 5) / 182);
    };
    grid(
        mat, 240, 72, [&](double u, double v) { return crown((u - .5) * tau, v); }, 1, {.64, 0x18161d},
        true);
    for (auto &pt : parts.back().primitives.at(ink).pts) {
        double side = smooth(41, 62, pt.p.y) * smooth(25, 45, pt.p.z);
        pt.p = mix(pt.p, pt.bind, side);
        pt.p -= Z * (.38 * side);
    }
    grid(
        mat, 240, 2,
        [&](double u, double v) {
            double a = (u - .5) * tau;
            auto pt = crown(a, 1);
            pt.p -= V{sin(a), 0, cos(a)} * (v * 6.5);
            return pt;
        },
        1, {}, true);
}
// A common change of proportions for the head, skin, lines and every pose.
V sculpt(V p, int id) {
    if (id == 3) {
        p.x *= .982;
        p.y = 146 + (p.y - 157.6) * 1.32;
        p.z -= 1.7;
    }
    double j = smooth(148, 200, p.y);
    p.x *= 1.115 - .065 * j;
    p.z = p.z * .95 + 2.1 - 5.7 * bell(p.y, 140, 6) * bell(p.x, 0, 10);
    p.y = 23.6 + .873 * (p.y - 26) - 5.7 * j;
    p.y -= 8.5 * bell(p.y, 103, 34) * smooth(33, 60, p.z) * smooth(64, 101, p.y);
    p.y += 11 * j - 3.1 * j * bell(p.x, 0, 22);
    p.z -= 3 * j * bell(p.x, 0, 22);
    p.z -= 11 * smooth(54, -39, p.z) * smooth(27, 84, p.y);
    p.z += 1.2 * j;
    return p;
}
void shapeHead() {
    for (auto &part : parts) {
        int id = stoi(part.name);
        for (auto &[mat, m] : part.primitives) {
            for (auto &key : expressions[id])
                for (auto &[i, d] : key.offsets[mat]) {
                    V p = m.pts.at(i).p;
                    d = sculpt(p + d, id) - sculpt(p, id);
                }
            for (auto &v : m.pts) {
                v.p = sculpt(v.p, id);
                v.n = unit(mul(v.n, {.90, 1.146, 1.05}));
            }
        }
    }
}
void effects() {
    part("27 / Dread");
    poseGrid(detail, 72, 36,
             [&](double u, double t, const string &key) {
                 double y = 70 + t * 43, x = (2 * u - 1) * (30 + 12 * t);
                 double v = smooth(0, .13, min(u, 1 - u)) * smooth(113, 89, y);
                 V c = mix(complexionAt(x, y), rgb(0x5777b1),
                           v * (.79 + .06 * sin(3 * x) * smooth(111, 82, y)));
                 return Pt(v2::surface(x, y) + Z * (key == "pale" ? .30 - 2.0 * smooth(74, 70, y) -
                                                                        1.2 * smooth(.06, 0, min(u, 1 - u))
                                                                  : -3.7),
                           c);
             },
             1, {"pale"});
    part("28 / Perspiration");
    for (int s : {-1, 1})
        for (int j : {0, 1}) {
            poseGrid(detail, 20, 18,
                     [&](double u, double v, const string &key) {
                         double a = u * tau, t = .002 + .996 * v, h = j ? 4.3 : 7.;
                         double w = (j ? 1.56 : 2.37) * pow(sin(pi * t), .69) * (.24 + 1.37 * t);
                         double x = s * ((j ? 19. : 39.) + .9 * t) + w * sin(a),
                                y = (j ? 82. : 132.) + s * 3 + h * 2 * t;
                         V p = v2::surface(x, y) + Z * ((key == "sweat" ? .35 : -7) + w * cos(a));
                         V c = mix(rgb(0x7397ba), rgb(0xe3f7ff), smooth(-.15, .55, cos(a)));
                         c = mix(c, white, bell(a, 5.68, .38) * bell(t, .56, .3));
                         return Pt(p, c);
                     },
                     1, {"sweat"});
        }
}
} // namespace atelier
