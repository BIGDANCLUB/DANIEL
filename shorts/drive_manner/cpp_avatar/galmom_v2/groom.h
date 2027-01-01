namespace atelier::kirara {
struct Strand {
    V p;
    double w;
};

// Periodic across the seam. V follows arc length, including the return
// around each curl. Use two scales so the long tendrils stay sharp.
int silk(int repeats) {
    Bitmap b(1024, repeats == 1 ? 512 : 1536);
    for (int j = 0; j < b.h; ++j)
        for (int i = 0; i < b.w; ++i) {
            double u = (i + .5) / b.w, v = (j + .5) / b.h * repeats;
            double p = u + .005 * sin(6 * v + tau * u) + .0027 * sin(9 * u * tau - 3 * v);
            auto fibre = [&](int n, double drift) {
                double x = p * n + drift * v;
                return noise(x - floor(x / n) * n);
            };
            double broad = fibre(26, .34), mid = fibre(83, -.21), fine = fibre(231, .61);
            double f = .38 * broad + .34 * mid + .28 * fine;
            V c = mix(rgb(0xb36326), rgb(0xffdf99), smooth(.04, .74, f));
            c += V{19, 24, 19} * (fine - .4);
            double line = fibre(153, .24);
            c = mix(c, rgb(0x8b421e), .51 * smooth(.23, .04, line));
            double t = v + .041 * (broad - .5) + .064 * (f - .5) + .012 * zig(37 * p);
            double d = t - round(t - .46) - .46;
            double shine = bell(d, 0, .069) * (.35 + .75 * f) + bell(d, .017, .018) * smooth(.34, .63, mid);
            c = mix(c, rgb(0xffedb1), min(.93, shine * 1.08));
            c += V{21, 25, 16} * bell(d, -.073, .014) * smooth(.52, .71, fine);
            b.set(i, j, c);
        }
    return paint("Honey | painted glints", b);
}

struct Comb {
    int mat = silk(1), ripple = silk(3), serial = 0;
    void lock(initializer_list<Strand> control, V guide, double ratio = .61, double turns = 0,
              double strength = 1, double peak = .46, double edge = .94, int n = 16) {
        vector<V> path;
        vector<double> radii;
        for (auto c : control) {
            path.push_back(c.p);
            radii.push_back(c.w);
        }
        int seed = ++serial * 139;
        bool tendril = stoi(parts.back().name) == 6;
        bool longCurl = path.size() > 12;
        int steps = (path.size() - 1) * (tendril ? 7 : 5);
        double phase = rnd(seed) * tau;
        vector<V> center, axis, tangent;
        vector<double> arc{0};
        // Smooth tight bends, then parallel transport the short axis.
        for (int j = 0; j <= steps; j++) {
            double t = double(j) / steps, h = 1.7 / steps;
            center.push_back(mix(spline(path, t), (spline(path, t + h) + spline(path, t - h)) * .5, .31));
            if (j)
                arc.push_back(arc.back() + len(center[j] - center[j - 1]));
        }
        for (int j = 0; j <= steps; j++) {
            V d = unit(center[min(j + 1, steps)] - center[max(j - 1, 0)]);
            if (j) {
                V half = unit(d + tangent.back());
                guide -= half * (2 * dot(half, guide));
            }
            guide = unit(guide - d * dot(guide, d));
            tangent.push_back(d);
            double twist = tau * turns * arc[j] / arc.back();
            axis.push_back(guide * cos(twist) + cross(d, guide) * sin(twist));
        }
        auto sample = [&](double u, double t, double off, double tone) {
            double d = spline(arc, t) / arc.back();
            V dir = unit(spline(tangent, t)), b = unit(spline(axis, t)), a = unit(cross(dir, b));
            double angle = (u - .5) * tau, cs = cos(angle), sn = sin(angle);
            double r = max(.10, spline(radii, t));
            double f = angle * (longCurl ? 9 : 6) + phase + .92 * sin(6 * d + phase + angle);
            double flute = .69 * cos(f) + .31 * cos(f * 2 + .8);
            V normal = unit(a * sn + b * (cs / ratio));
            V p = spline(center, t) + (a * sn + b * (cs * ratio)) * r + normal * (off + .053 * r * flute);
            V curve = unit(spline(tangent, t + .045) - spline(tangent, t - .045));
            double inside = smooth(.01, .9, dot(normal, curve));
            double light = dot(normal, unit({-.4, -.82, .53}));
            double value = (.943 + .092 * light + .081 * flute) * (.7 + .3 * strength) * tone;
            double band = longCurl ? d * 3 - .46 : d - peak + .043 * sin(angle + phase);
            value += .074 * bell(band, round(band), .072);
            double depth = max(.68 * inside, .72 * smooth(-.22, -.76, light));
            depth = max(depth, .87 * smooth(.178, .01, d));
            V tint = mul(white * value, mix(V{1, 1, 1}, V{.72, .48, .42}, depth));
            Pt v(p, tint, u, longCurl ? d : sat(.46 + (d - peak) * .92 + .043 * sin(angle + phase)));
            v.n = unit(normal + cross(dir, normal) * (.145 * sin(f)));
            return v;
        };
        int paint = longCurl ? ripple : mat;
        grid(
            paint, n, steps, [&](double u, double t) { return sample(u, t, 0, 1); }, 1,
            {.73 * edge, 0x552719}, true);
        if (strength < .74)
            return;
        // Taper each raised ribbon independently. The last few continue
        // past the guide with a sideways flick, splitting the point.
        int count = longCurl ? 22 : tendril ? 8 : 5;
        for (int j = 0; j < count; j++) {
            int k = seed + j;
            bool split = tendril && j % 3 == 0;
            bool fine = j % 2;
            double start = split ? .72 + .19 * rnd(k) : .02 + .15 * rnd(k);
            double end = split ? 1. : .72 + .27 * rnd(k + 32);
            double base = (j + .34 + .3 * rnd(k + 29)) / count;
            double width = (fine ? .014 : .041) * (.7 + .6 * rnd(k + 41));
            double bow = (fine ? 6.8 : 3.3) * (.45 + .76 * rnd(k + 44));
            double tone = j % 3 == 1 ? .68 : 1.14;
            if (split) {
                // A fine tapered tip has a real cross section, so it
                // remains continuous when seen along its narrow edge.
                int segments = longCurl ? 31 : 17;
                grid(
                    paint, 5, segments,
                    [&](double u, double v) {
                        double t = mix(start, end, v), ease = v * v * (3 - 2 * v);
                        double h = base + .026 * sin(5 * v + phase + j);
                        double off = (4.4 + 6 * rnd(k + 91)) * ease - .55;
                        Pt pt = sample(h, t, off, .78 + .21 * rnd(k + 13));
                        V side = unit(cross(pt.n, spline(tangent, t)));
                        double radius =
                            (fine ? .58 : 1.1) * (.83 + .42 * rnd(k + 81)) * pow(1.001 - v, .64);
                        V radial = side * sin(u * tau) + pt.n * cos(u * tau);
                        pt.p += radial * radius + tangent.back() * ((16 * rnd(k + 28) - 6) * ease);
                        pt.n = radial;
                        return pt;
                    },
                    -1, {}, true);
                continue;
            }
            auto &indices = parts.back().primitives.at(paint).idx;
            size_t startIndex = indices.size();
            grid(paint, fine ? 1 : 2, max(10, int(steps * (end - start))), [&](double u, double v) {
                double t = mix(start, end, v), s = pow(max(.0001, sin(pi * v)), .68);
                double h = base + .026 * sin(5 * v + phase + j) + width * (u - .5) * s;
                double lift = bow * s * (longCurl ? smooth(.16, .31, t) : 1.) - .37;
                Pt pt = sample(h, t, lift, tone);
                return pt;
            });
            // Narrow flyaways can turn edge-on twice in a single twist.
            // Give only the exposed ribbons a reverse face.
            if (tendril || fine) {
                size_t endIndex = indices.size();
                for (size_t i = startIndex; i < endIndex; i += 3)
                    indices.insert(indices.end(), {indices[i], indices[i + 2], indices[i + 1]});
            }
        }
    }
    // Lay combed ribbons on the exposed front of the 129 x 41 cap.
    // These stay with the roots even when the knot is raised for the kimono.
    void parting() {
        // Sweep from the part toward the high knot under the glasses.
        for (int s : {-1, 1}) {
            lock({{{16., 254, 118}, 2},
                  {{12. + s * 20, 236, 126}, 12},
                  {{10. + s * 36, 211, 117}, 16},
                  {{7. + s * 44, 189, 101}, 18},
                  {{1. + s * 38, 166, 73}, 16},
                  {{s * 27., 152, 18}, 9},
                  {{s * 14., 162, -47}, 2}},
                 {s * .42, -.55, 1}, .42, .084 * s, .79, .59, .45);
        }
        auto &cap = parts.back().primitives.at(hair).pts;
        for (auto &p : parts.back().primitives.at(detail).pts)
            p.c = mix(p.c, rgb(0x96532d), .68);
        for (int j = -15; j <= 15; j++) {
            grid(mat, 7, 16, [&](double u, double v) {
                double t = (.22 + .742 * v) * 40;
                double x = 64 + 1.58 * sin(3.9 * v) + .94 * (j + u - .5) * (.79 + .22 * v);
                int row = int(t), col = int(x);
                auto lerp = [&](int r) {
                    int a = r * 129 + col;
                    return mix(cap.at(a).p, cap.at(a + 1).p, x - col);
                };
                V p = mix(lerp(row), lerp(row + 1), t - row);
                V n = unit({p.x, p.y - 249, p.z});
                double lift = (1.58 + .85 * sin(pi * u)) * sin(pi * v) - .2;
                double l =
                    (.776 + .074 * sin(pi * u) - .216 * smooth(.48, 1., v)) * (.93 + .065 * rnd(j + 91));
                return Pt(p + n * lift, white * l, .04 + .029 * (j + 15 + u), .45 + .51 * v);
            });
        }
    }
#include ".tmp/guides.h"
};
} // namespace atelier::kirara
