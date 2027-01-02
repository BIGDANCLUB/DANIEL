#pragma once
namespace atelier {
void sandals() {
    part("18 / Bare feet and slides");
    for (int s : {-1, 1}) {
        auto at = [&](V p) { return reflectX({98 + p.x + .207 * p.z, p.y, p.z}, s); };
        auto soleAt = [&](double a, double y, double d) {
            double z = 38 + spow(cos(a), .72) * (94 + d);
            return at({(39 + 5 * sin(z * .012) + d) * spow(sin(a), .76), y, z});
        };
        grid(
            leather, 64, 12,
            [&](double u, double v) {
                return Pt(soleAt(tau * u, 1219 + 14.93 * v, 1.4 * sin(pi * v)),
                          mix(dusk, carbon, smooth(.7, .4, v)));
            },
            s, {.52, 0x100f15}, true);
        for (double y : {1219., 1233.93}) {
            grid(
                leather, 64, 8,
                [&](double u, double v) {
                    return Pt(mix(soleAt(tau * u, y, 0), at({0, y, 38}), v), rgb(0x19171d));
                },
                y > 1220 ? s : -s);
        }
        for (double y : {1221., 1230.})
            wire([&](double t) { return soleAt(t * tau, y, 1.2); }, rgb(0x0e0e13), .74, 64, 0, Y);
        ell(skin, at({0, 1161, 0}), {29, 50, 35}, beige, 24, 18, cocoa);
        ell(skin, at({0, 1198, 2}), {34, 26, 51}, beige, 26, 16, cocoa, .207 * s);
        ell(skin, at({0, 1196, 40}), {35, 29, 62}, beige, 30, 18, cocoa, .207 * s);
        for (int i = 0; i < 5; i++) {
            double sizes[] = {11.2, 8.45, 7.61, 6.84, 6.0}, xs[] = {-30, -11, 5, 19, 31};
            double x = xs[i], r = sizes[i], z = 103 - i * 3.7;
            ell(skin, at({x, 1210, z}), {r, 9.6, 20 - i * 1.45}, beige, 16, 12, {.58, 0x845444}, .207 * s);
            ell(skin, at({x, 1201.4, z + 7}), {.62 * r, 1.81, 6. - i * .55}, rgb(0xffddbf), 12, 6,
                {.34, 0xca8b76}, .207 * s);
        }
        auto strap = [&](double u, double v, double dr) {
            double a = (u - .5) * pi;
            return at({(41 + dr) * sin(a), 1219 - (62 - 14 * v + dr) * pow(max(0., cos(a)), .75),
                       36 + 48 * v - 5 * sin(a)});
        };
        grid(
            ends, 40, 16,
            [&](double u, double v) { return Pt(strap(u, v, 0), fibre(carbon, .58 + .39 * sin(pi * u))); },
            s, hem);
        for (double v : {.01, .09, .91, .99})
            wire([&](double t) { return strap(t, v, .67); }, v == .01 || v == .99 ? dusk : rgb(0x45424b),
                 .74, 44);
    }
}
} // namespace atelier
