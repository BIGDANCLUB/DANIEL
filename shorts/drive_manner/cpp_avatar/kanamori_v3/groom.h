namespace atelier::wave {
// Rotation-minimising frame. Smooth the centreline before transporting
// the lateral axis to avoid pinches when a curl turns into the guide.
struct Lock {
    vector<V> points, axes;
    double aspect, seed;
    Lock(vector<V> path, V guide, double ratio, double phase) : aspect(ratio), seed(phase) {
        double dt = .38 / (path.size() - 1);
        for (int i = 0; i <= 96; i++) {
            double t = i / 96.;
            points.push_back(spline(path, t) * .6 + (spline(path, t + dt) + spline(path, t - dt)) * .2);
        }
        V axis;
        for (int i = 0; i <= 96; i++) {
            V d = unit(points[min(i + 1, 96)] - points[max(i - 1, 0)]);
            if (i == 0)
                axis = unit(cross(d, guide));
            axis = unit(axis - d * dot(axis, d));
            axes.push_back(axis);
        }
    }
    V point(double a, double t, double r, V *normal) const {
        V d = unit(spline(points, t + .006) - spline(points, t - .006));
        V w = unit(spline(axes, t)), b = unit(cross(w, d));
        *normal = unit(w * sin(a) + b * (cos(a) / aspect));
        return spline(points, t) + (w * sin(a) + b * (aspect * cos(a))) * r;
    }
};
using pompadour::auburn;
using pompadour::undercut;
int lockNumber = 0;

// Keep the original guide curves. The section is fluted, with separately
// tapered crescent strips breaking the silhouette on its exposed side.
void curl(vector<V> path, vector<double> width, V guide, double ratio = 1, double value = 1,
          double line = .53, int n = 26, int sides = 16) {
    // crest() starts with two recessed guides, then the outer roll.
    bool forelock = stoi(parts.back().name) == 6;
    bool core = forelock && value < .7;
    // Overlap the two concentric arcs at the crown of the roll so that
    // no transverse strands from the back show through the narrow gap.
    if (core && width.size() == 7) {
        width[2] += .94;
        width[3] += 2.6;
        width[4] += 1.34;
    }
    bool roll = forelock && width.size() == 9;
    int seed = ++lockNumber * 87;
    Lock h(path, guide, ratio, rnd(seed));
    double size = *max_element(width.begin(), width.end());
    int flutes = size > 9 ? 11 : size > 5 ? 8 : 5;
    auto ridge = [&](double a, double t) {
        return flutes * (a + .095 * sin(4 * t + h.seed * 7 + a) + .14 * t) + seed;
    };
    auto sample = [&](double a, double t, double lift, double tone) {
        V normal;
        double r = max(.02, spline(width, t));
        auto p = h.point(a, t, r, &normal);
        double f = ridge(a, t);
        double groove = .54 * cos(f) + .31 * cos(f * 2 + 1) + .15 * cos(f * 3);
        p += normal * (r * (.043 * groove - .058 * sq(cos(a))) + lift);
        double l = .78 + .19 * dot(normal, unit({-.4, -1, .5})) + .14 * groove;
        l *= .54 + .46 * pow(max(0., sin(t * pi)), .48);
        l *= 1 - .36 * smooth(54, 87, p.y - 34 * smooth(23, -66, p.z));
        l *= .81 + .19 * smooth(-.36, .46, cos(a));
        double u = a / tau;
        Pt pt(p, white * (l * value * tone) + V{3, 4, 12} * (1 - sat(l)), u + h.seed,
              .024 + .94 * t + .037 * sin(a + 6 * h.seed));
        // The last eighth of the atlas has softer fibres for the two
        // inner locks. Keep the same UV direction around the entire curl.
        if (core) {
            pt.v = .89 + .092 * t;
            pt.c = white * (value * (.55 + .51 * l + .12 * sin(t * pi)));
        } else {
            pt.v = .018 + .83 * pt.v;
        }
        pt.n = unit(normal + unit(cross(normal, guide)) * (.095 * sin(f)));
        return pt;
    };
    grid(
        auburn, max(sides, flutes * 2), n + 5, [&](double u, double t) { return sample(u * tau, t, 0, 1); },
        1, {core ? 0. : line * .78, 0x29141c}, true);
    if (core)
        return;
    int count = size > 9 ? 10 : size > 4 ? 5 : 1;
    for (int j = 0; j < count; j++) {
        int k = seed + j;
        double a0 = -1.81 + 3.62 * (j + .74 * rnd(k)) / count;
        double start = .012 + .15 * rnd(k + 17), end = .66 + .33 * rnd(k + 29);
        double w = (.11 + .21 * rnd(k + 57)) * (j % 3 == 0 ? .32 : 1);
        if (roll)
            end = min(end, .57);
        double height = (.31 + 3.3 * rnd(k + 32)) * min(1., size / 6.);
        double tone = .75 + .55 * rnd(k + 46);
        grid(auburn, 2, n, [&](double u, double v) {
            double t = mix(start, end, v), s = sin(pi * v);
            double a = a0 + .28 * sin(3 * v + h.seed * 8) + .31 * (rnd(k + 22) - .5) * v +
                       w * (u - .5) * pow(s, .64);
            double lift = height * (.32 + .78 * v) * pow(s, .73) + .48 * sin(pi * u) * s - .22;
            return sample(a, t, lift, tone * (.64 + .46 * sin(pi * u)));
        });
    }
    // Fine, detached hair tips share the original double-sided ink material.
    if (size > 4 && !roll)
        for (int j = 0; j < 4; j++) {
            double start = .06 + .13 * rnd(seed + j + 32), end = .66 + .29 * rnd(seed + j + 65);
            double phi = (j % 2 ? 1 : -1) * (.38 + .93 * rnd(seed + j + 79));
            double width = .012 + .027 * rnd(seed + j);
            grid(ends, 1, n, [&](double u, double v) {
                double t = mix(start, end, v);
                double a = phi + .3 * sin(3 * v + seed) + width * (u - .5) * sin(pi * v);
                auto pt = sample(a, t, -.19 + (.88 + 2.72 * rnd(seed + 35 + j)) * sin(pi * v), 1.);
                pt.c = rgb(j == 1 ? 0xe58145 : 0x441821) * (.46 + .44 * sin(pi * v));
                return pt;
            });
        }
}
#include ".tmp/guides.h"

void maps() {
    Bitmap map(1536, 896), fade(1024, 512);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double u = (i + .5) / map.w, v = ((j + .5) / map.h - .018) / .83;
            double p = u + .004 * sin(tau * (v + u * 3)) + .003 * sin(tau * (2 * v - u));
            double f = .43 * noise(408 * p) + .32 * noise(175 * p + v) + .25 * noise(58 * p - .4 * v);
            double g = noise(26 * p + v * 1.22);
            V c = mix(rgb(0x431019), rgb(0xe3572f), f * 1.22 + .48 * g - .15);
            double t = v + .07 * (g - .5) + .056 * (f - .5);
            double band = bell(t, .302, .047) + .63 * bell(t, .67, .042);
            c += V{115, 66, 37} * (band * (.16 + 1.55 * f) * (.25 + g));
            double sparkle = bell(t, .309 + .014 * zig(p * 49), .018) * smooth(.39, .69, f);
            c += V{78, 57, 36} * sparkle;
            c *= 1 - .45 * smooth(.25, .01, noise(p * 171 + v));
            c.y = min(c.y, c.x * .79);
            c.z = min(c.z, c.x * .54);
            if (j >= map.h * .875) {
                double along = ((j + .5) / map.h - .89) / .092;
                double q = u + .012 * sin(3 * along + tau * u);
                double fibres = .38 * noise(48 * q) + .39 * noise(113 * q) + .23 * noise(231 * q);
                c = mix(rgb(0x742516), rgb(0xc65531), fibres);
                c += V{76, 50, 29} * bell(along, .39 + .07 * fibres, .105) * fibres;
            }
            map.set(i, j, c);
        }
    // One non-repeating field per side. Scatter short, tilted hairs over
    // a warm scalp, keeping their size independent of the hairline slope.
    for (int j = 0; j < fade.h; j++)
        for (int i = 0; i < fade.w; i++) {
            double a = pi * (i + .5) / fade.w, y = 40 + 150 * (j + .5) / fade.h;
            double base = pompadour::fringe(max(a, 1.085));
            base = mix(158., base, smooth(1.17, 1.62, a));
            double skin = smooth(base - 53, base + 12, y);
            skin *= 1 - .53 * smooth(1.34, 1.06, a);
            V root = rgb(0x251619);
            V c = mix(root, beige, .87 * skin);
            double hair = 0;
            int col = i / 4, row = j / 4;
            for (int k = row - 1; k <= row + 1; k++)
                for (int l = col - 1; l <= col + 1; l++) {
                    int seed = 7 * (k * 260 + l + 200);
                    double dx = i - 4 * (l + rnd(seed)), dy = j - 4 * (k + rnd(seed + 1));
                    dx -= dy * (.20 + .38 * rnd(seed + 2));
                    double r = sq(dx / (.8 + .37 * rnd(seed + 3))) + sq(dy / (1.2 + .7 * rnd(seed + 4)));
                    hair = max(hair, smooth(1.4, .19, r) * (.28 + .47 * rnd(seed + 5)));
                }
            fade.set(i, j, mix(c, rgb(0x170e10), hair));
        }
    auburn = paint("Kanamori | combed copper", map);
    undercut = paint("Kanamori | dark taper fade", fade);
}
void stubble() {
    using namespace pompadour;
    part("05 / Taper and sideburns");
    for (int s : {-1, 1}) {
        grid(undercut, 160, 26,
             [&](double u, double v) {
                 double a = pi * u;
                 double y = mix(46., fringe(a), v);
                 auto p = reflectX(cap(a, y), s);
                 return Pt(p, white, u, (y - 40) / 150);
             },
             s, {.16, 0x704739});
        for (int i = 0; i < 370; i++) {
            int k = i + 377 * (s + 1);
            double a = 1.055 + 2.08 * rnd(k);
            double w = .003 + .006 * rnd(k + 203);
            double length = .76 + 1.21 * rnd(k + 19);
            grid(ends, 1, 2, [&](double u, double t) {
                double q = a + (t - 1) * .009 + (u - .5) * w * (1 - t);
                double y = fringe(a) + .85 * rnd(k + 102) - length * (1 - t);
                V p = cap(q, y) + V{sin(q), 0, cos(q)} * .31;
                V c = mix(rgb(0x28191a), rgb(0x966951), rnd(k + 27));
                return Pt(reflectX(p, s), c);
            });
        }
    }
}
} // namespace atelier::wave
namespace atelier {
void groom() {
    wave::maps();
    wave::stubble();
    wave::sides();
    wave::crest();
    wave::combBack();
    for (auto &p : parts)
        if (stoi(p.name) >= 6 && stoi(p.name) <= 7)
            for (auto &v : p.primitives[ink].pts) {
                double outside = max(
                    {smooth(47, 67, abs(v.bind.x)), smooth(32, 13, v.bind.y), smooth(-43, -75, v.bind.z)});
                v.p = v.bind - v.n * mix(.29, .68, outside);
                v.c = rgb(0x28131b);
            }
}
} // namespace atelier
