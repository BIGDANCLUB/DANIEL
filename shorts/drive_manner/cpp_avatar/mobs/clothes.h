#pragma once

namespace atelier::drivers {
void office() {
    tailor::body();
    tailor::collar();
    auto front = [](double x, double y) { return tailor::shirtPoint(x, y); };
    V wine = rgb(0x783042), shade = rgb(0x381725), shine = rgb(0xae5963);
    auto tie = [&](double u, double t) {
        double y = 253. + 177. * t + 16. * t * t * (1. - abs(2. * u - 1.));
        double x = (u * 2 - 1.) * (8.41 + 10.61 * t) - 3.48 * sin(t * pi) - 1.78;
        return front(x, y) + Z * (4.81 + 3.6 * sin(pi * u) - 1.41 * bell(u, .67, .11) * smooth(.25, 0., t));
    };
    grid(ends, 22, 39, [&](double u, double v) {
        return Pt(tie(u, v),
                  mix(wine, shine, .31 * sin(pi * u) + .07 * sin(9. * u) - .47 * bell(v, .037, .05)));
    });
    for (double s : {0., 1.})
        wire([&](double t) { return tie(s, t); }, shade, .65, 36);
    wire([&](double t) { return tie(t, 1.); }, shade, .67, 24);
    for (double s : {-1., 1.}) {
        auto band = [&](double u, double t) {
            double y = 208. + 33.7 * t;
            double x = s * (32. - 26. * pow(t, 1.21) + (u - .5) * 13.) - 1.51 * t;
            return front(x, y) + Z * (3.5 + .9 * sin(pi * u) + .91 * t);
        };
        grid(ends, 9, 22,
             [&](double u, double t) { return Pt(band(u, t), mix(shade, wine, .49 + .51 * sin(pi * t))); });
        for (double u : {0., 1.})
            wire([&](double t) { return band(u, t); }, shade, .63, 28);
    }
    auto knot = [&](double u, double t) {
        double y = 235. + 20.5 * t + 1.51 * sq(2 * u - 1) + .71 * u;
        double x = (u * 2 - 1) * (13.5 + 1.24 * sin(pi * t) - 4.76 * t) - 1.78;
        return front(x, y) + Z * (7.78 + 6.3 * sin(pi * u) - 2 * t + 2.56 * sin(pi * t));
    };
    grid(ends, 23, 16, [&](double u, double v) {
        return Pt(knot(u, v), mix(wine, shine, .51 * bell(u, .41, .24) - .43 * sq(v)));
    });
    for (double s : {0., 1.}) {
        wire([&](double t) { return knot(s, t); }, shade, .71, 18);
        wire([&](double t) { return knot(t, s); }, shade, .69, 22);
    }
    auto pocket = [&](double u, double t) {
        return front(33. + 58. * u, 289. + 67. * t + 5. * t * sin(pi * u)) + Z * 1.44;
    };
    grid(ends, 22, 15, [&](double u, double t) {
        return Pt(pocket(u, t), mix(tailor::ivory, tailor::shade, .1 + .5 * u * u));
    });
    for (double t : {0., .086, 1.})
        wire([&](double u) { return pocket(u, t); }, rgb(0x998e97), .4, 24);
    for (double u : {0., 1.})
        wire([&](double t) { return pocket(u, t); }, rgb(0x998e97), .37, 16);
    tailor::sleeves();
}
struct Coat {
    bool work = driver == 3;
    V fabric = rgb(work ? 0x84865f : 0x9dbfe2), shadow = rgb(work ? 0x444633 : 0x536d93),
      light = rgb(work ? 0xb7b18a : 0xd2e7ff), edge = rgb(work ? 0x30292a : 0x3b4963);
    Profile form =
        work ? Profile{{193, 33, 31, -39},  {206, 66, 43, -53},  {217, 118, 55, -59}, {228, 137, 62, -64},
                       {254, 139, 72, -77}, {285, 137, 79, -81}, {317, 131, 85, -83}, {355, 127, 89, -78},
                       {400, 126, 88, -77}, {450, 121, 84, -73}, {490, 115, 79, -74}, {508, 114, 76, -74}}
             : Profile{{193, 28, 33, -34},  {202, 48, 38, -44},  {216, 99, 47, -52},  {231, 122, 54, -58},
                       {247, 123, 59, -62}, {282, 119, 79, -69}, {305, 115, 87, -71}, {329, 110, 88, -71},
                       {370, 101, 74, -67}, {418, 99, 71, -64},  {469, 108, 75, -69}, {495, 111, 76, -73}};
    double seam(double y) const {
        return work ? 3.5 + 42. * smooth(329., 202., y)
                    : 29.5 + 10.1 * smooth(281., 205., y) - 5. * bell(y, 349, 67.);
    }
    V body(double a, double y) const {
        V p = form.point(a, y, .922);
        double f = sin(a), r = cos(a), x = abs(p.x);
        double folds = 2.3 * bell(y, 417 - .31 * x, 7.) - 2. * bell(y, 427 - .34 * x, 5.7) +
                       1.81 * bell(y, 445 + .28 * x, 10.) + 1. * sin(13. * a + .021 * y);
        p += V{f, 0, r} * (folds * smooth(301., 408., y));
        if (!work)
            p.z += (1.41 * bell(x, 51, 24) - 2.61 * bell(x, 0, 17)) * bell(y, 313, 36) * smooth(0, .71, r);
        return p;
    }
    V front(double x, double y) const {
        return body(asin(spow(clamp(x / form.w(y), -1., 1.), 1. / .922)), y);
    }
    V clothShade(double amount) const {
        return amount < 0 ? mix(fabric, light, -amount) : mix(fabric, shadow, amount);
    }
    // Use the same fabric colour where the moving sleeve meets the yoke.
    V jacketShade(V p, double shade) const {
        double x = abs(p.x);
        double join = smooth(66., 94., x) * smooth(178., 128., x) * smooth(353., 272., p.y);
        double f = .16 + .24 * smooth(223., 303., p.y) + .047 * sin(.101 * x - .04 * p.y) -
                   .15 * bell(p.y, 227., 17.);
        return clothShade(mix(shade, f, join));
    }
    void top() {
        part("10 / " + string(work ? "Utility jacket" : "Blue jacket"));
        for (int s : {1, -1}) {
            auto panel = [&](double u, double v) {
                double y = 203. + (work ? 300. : 290.) * v, cut = seam(y);
                double a = mix(asin(spow(cut / form.w(y), 1. / .922)), pi, u);
                V p = body(a * s, y);
                p.z += 3. * smooth(18., 0., abs(p.x) - cut) * smooth(.32, .58, cos(a));
                return p;
            };
            grid(ends, 69, 72,
                 [&](double u, double v) {
                     V p = panel(u, v);
                     double a = abs(p.x), y = p.y;
                     double f = .13 - .21 * cos(u * tau) + .075 * sin(26 * u + .026 * y) +
                                .081 * cos(u * 42 - .017 * y) +
                                .31 * bell(a, 109. - .16 * (y - 324.), 7.) * bell(y, 321, 67) +
                                .31 * bell(y, 424. - .3 * a, 5.8) + .61 * bell(y, 258. - a * .21, 15.);
                     return Pt(p, jacketShade(p, f));
                 },
                 s, {.82, work ? 0x35332aU : 0x43516cU});
            wire([&](double t) { return panel(0, t); }, edge, .93, 75);
            wire([&](double t) { return panel(.016, t) + Z * .55; }, shadow, .53, 75);
            wire([&](double t) { return panel(t, .966); }, shadow, .47, 65, 0, Y);
            wire([&](double t) { return panel(t, .201 - .021 * cos(t * tau)); }, shadow, .47, 65, 0, Y);
            if (work) {
                auto zip = [&](double t) { return panel(0, t) + V{-1.96 * s, 0., .23}; };
                wire(zip, edge, 2.26, 80);
                wire([&](double t) { return zip(t) + Z * .96; }, rgb(0xb7b09e), 1.51, 80);
                for (int i = 0; i < 61; i++) {
                    V p = zip(.012 + i * .0066);
                    stroke({p + V{-1.5, .2, 1.9}, p + V{1.5, -.2, 1.9}}, shadow, .42, 2);
                }
            }
        }
        // Inset knit front, ribbed neckline and the narrow skin area below the neck.
        auto insert = [&](double u, double v) {
            double x = (2 * u - 1) * 49., y0 = (work ? 238. : 248.) - 16. * sq(x / 49.);
            return front(x, mix(y0, 489., v)) - Z * 1.;
        };
        V knit = rgb(work ? 0x383a43 : 0xffefd6), rib = rgb(work ? 0x1e1b26 : 0xcebaa8);
        grid(cloth, 52, 65, [&](double u, double v) {
            return Pt(insert(u, v), mix(knit, rib, .04 + .49 * sq(2 * u - 1) + .085 * cos(38 * pi * u)));
        });
        for (double t : {0., .041})
            wire([&](double u) { return insert(u, t) + Z * .67; }, rib, .64, 54);
        for (int i = 1; i < 25; i++)
            wire([&](double t) { return insert(i / 25., .041 * t) + Z * .48; }, rib, .31, 5);
        // Extend the neck itself to the ribbing, keeping the shoulder
        // seam below the collar and the neckline flush with the knit.
        auto neckPart = find_if(parts.begin(), parts.end(), [](auto &p) { return stoi(p.name) == 8; });
        for (auto &[mat, mesh] : neckPart->primitives)
            for (auto &pt : mesh.pts) {
                V &p = pt.p;
                double y = p.y, x = p.x;
                if (y < 189.)
                    continue;
                double f = smooth(189., 229., y) * smooth(-10., 32., p.z);
                x *= 1. + .27 * f;
                double edge = (work ? 238. : 248.) - 16. * sq(x / 49.);
                double z = front(x, y).z - 1.53 + 1.46 * smooth(223., 235., y);
                z -= 8. * smooth(edge - 1., edge + 4., y);
                p.x = x;
                p.z = mix(p.z, z, f);
                pt.bind = p;
            }
        grid(skin, 42, 19, [&](double u, double v) {
            V p = insert(u, 0);
            double y = mix(211. + 1.41 * abs(2. * u - 1.), p.y, v);
            V q = front(p.x, y) - Z * (1.54 + 8.91 * (1 - v));
            return Pt(q, mix(rgb(0xe6aa90), rgb(0xffddc6), .25 + .73 * v));
        });
        if (work) {
            ell(metal, front(0, 329) + Z * 2.4, {4.7, 7.1, 2.51}, rgb(0x94948c), 16, 9, {.63, 0x3c3436});
            wire([&](double t) { return front(-2 * t, 329. + 17. * t) + Z * 5.; }, rgb(0x484749), 2.1, 12);
        }
    }
    void collar() {
        part("09 / Turned collar");
        for (int s : {-1, 1}) {
            auto folded = [&](double u, double v) {
                double a = mix(.87, pi, u), f = cos(a);
                double y = 189. + 23. * smooth(-.42, .74, f) + v * (24. + 25. * smooth(.03, .69, f));
                double x = (40. + v * (14. + 42. * smooth(-.46, .66, f))) * sin(a);
                V p = {s * x, y, (44. + 13. * v) * f};
                if (f > 0) {
                    double outer = (work ? 76. : 74.) + 3. * sin(pi * v);
                    p.x = s * mix(x, mix(work ? 37. : 34., outer, v), smooth(.38, .68, f));
                    p.y -= 11. * u * smooth(.0, .3, f) * v;
                    p.z =
                        mix(p.z, max(p.z, front(p.x, p.y).z + 6.1 + 4.01 * sin(pi * v)), smooth(.02, .41, f));
                }
                return p;
            };
            grid(
                ends, 46, 16,
                [&](double u, double v) {
                    V c = work ? mix(shadow, fabric, .182 + .36 * u + .2 * sin(pi * v))
                               : clothShade(.08 + .23 * bell(u, .34, .15) + .19 * v);
                    return Pt(folded(u, v), c);
                },
                s);
            for (double u : {0., 1.})
                wire([&](double t) { return folded(u, t); }, edge, .67, 23);
            for (double v : {0., 1.})
                wire([&](double t) { return folded(t, v); }, edge, .7, 53);
            if (!work)
                wire([&](double t) { return folded(t, .94) + Z * .54; }, shadow, .42, 46);
        }
    }
    void pockets() {
        for (int s : {-1, 1}) {
            auto patch = [&](double u, double v) {
                double x = s * ((work ? 31. : 51.) + u * (work ? 67. : 42.)),
                       y = (work ? 274. : 291.) + v * (work ? 76. : 54.) + 4 * v * sin(pi * u);
                return front(x, y) + Z * (2. + (work ? 3. : .83) * sin(pi * u) * sin(pi * v));
            };
            grid(ends, 28, 19, [&](double u, double v) {
                return Pt(patch(u, v), clothShade(.22 * u + .079 * cos(6 * pi * u)));
            });
            for (double u : {0., 1.})
                wire([&](double v) { return patch(u, v); }, shadow, .55, 17);
            for (double v : {0., .077, 1.})
                wire([&](double u) { return patch(u, v); }, shadow, .61, 21);
            if (!work)
                continue;
            auto flap = [&](double u, double v) {
                return patch(u, v * (.244 + .07 * sin(pi * u))) + Z * (1.7 + 1.1 * v);
            };
            grid(ends, 29, 7,
                 [&](double u, double v) { return Pt(flap(u, v), clothShade(-.14 + .29 * u + .16 * v)); });
            for (double u : {0., 1.})
                wire([&](double t) { return flap(u, t); }, edge, .72, 12);
            for (double v : {0., 1.})
                wire([&](double t) { return flap(t, v); }, edge, .67, 31);
            wire([&](double t) { return flap(t, .86) + Z * .46; }, shadow, .43, 24);
            ell(metal, flap(.5, .61) + Z * 1.06, {3.6, 3.6, 1.54}, rgb(0x514d49), 14, 9, {.52, 0x241f24});
        }
    }
    void sleeves() {
        part("11 / Jacket sleeves");
        for (int s : {-1, 1}) {
            auto sleeve = [&](double u, double v) {
                double x = tailor::crease(v), a = tau * u;
                double extra = (work ? 6. : 2.71) + 1.54 * cos(a * 5. + 8 * v);
                return reflectX(tailor::sleevePoint(x, a, extra), s);
            };
            grid(
                cloth, 40, 71,
                [&](double u, double v) {
                    double x = tailor::crease(v), f = -sin(tau * u);
                    double fold = .4 * bell(x - f * 31, 202., 8.7) + .53 * bell(x - f * 13, 264., 5.81) +
                                  .48 * bell(x + f * 19, 384., 6.2);
                    V p = sleeve(u, v);
                    return Pt(p, jacketShade(p, .14 + .39 * f + .093 * sin(3 * u * tau - .041 * x) + fold));
                },
                s, {.71, work ? 0x32332bU : 0x414a62U}, true);
            wire([&](double u) { return sleeve(u, .115); }, shadow, .69, 48, 0, X);
            auto cuff = [&](double u, double v) {
                double a = tau * u, r = (work ? 28. : 25.) + 1.91 * cos(v * pi);
                return V{s * (392. + v * 32), axisY - r * sin(a), axisZ + (r + 1.4) * cos(a)};
            };
            grid(
                ends, 42, 9,
                [&](double u, double v) { return Pt(cuff(u, v), clothShade(.23 - .29 * sin(tau * u))); }, s,
                {}, true);
            for (double v : {0., .89, 1.})
                wire([&](double u) { return cuff(u, v); }, v == .89 ? shadow : edge, .67, 48, 0, X);
            grid(ends, 42, 3, [&](double u, double v) {
                return Pt(mix(cuff(u, 1.), V{s * 422., axisY, axisZ}, .63 * v), shadow);
            });
            ell(metal, cuff(.84, .55), {3.51, 3.03, 3.28}, work ? edge : light, 14, 8, {.54, 0x4d4243});
        }
    }
};
void clothes() {
    tailor::neck();
    if (driver == 1)
        office();
    else {
        Coat jacket;
        jacket.top();
        jacket.pockets();
        jacket.collar();
        jacket.sleeves();
    }
}
void finishBody() {
    for (auto &part : parts) {
        int id = stoi(part.name);
        if (id < 8 || id > 18)
            continue;
        for (auto &[mat, m] : part.primitives)
            for (auto &pt : m.pts) {
                if (mat == ink)
                    continue;
                if (id == 8 || mat == skin || id == 12)
                    pt.c = mul(pt.c, palette(0xfffcf5, 0xfffcf8, 0xf4dbca) / 255.);
                if (id == 17 && mat == cloth)
                    pt.c = mul(pt.c, palette(0xe6e6ff, 0xeafaff, 0xfff8ca) / 213.);
            }
    }
}
} // namespace atelier::drivers
