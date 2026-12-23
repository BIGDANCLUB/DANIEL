#pragma once
#include "../../../v3/anatomy.h"
#include "../../../v3/wardrobe.h"
#include "../../../v3/boots.h"

namespace atelier::v5 {
// Continue the back of each armhole into the bottom edge of the collar.
// The bridge uses the garment's torso weights even with both arms raised.
void yoke() {
    for (auto &section : parts) {
        if (stoi(section.name) != 13)
            continue;
        swap(parts.back(), section);
        for (int s : {-1, 1}) {
            auto seamAt = [&](double t) {
                return V{(16.64 + 9.61 * t) * s, 184.63 + 10.48 * t, -22.79 - 4.77 * t};
            };
            sweep(
                cloth, 10, 9, seamAt, [](double t) { return 2.93 + .34 * sin(pi * t); },
                [](V n, double) { return binding * (.85 + .11 * n.x - .14 * n.y); }, Z, .91, {.37, 0x1d1725});
            grid(
                skin, 9, 11,
                [&](double u, double v) {
                    V a = seamAt(v);
                    V b{(18. + v * 8.4) * s, a.y + 2.2, -11. - 3.45 * v};
                    return Pt(mix(a, b, u), mix(apricot, porcelain, u));
                },
                -s);
        }
        swap(parts.back(), section);
        break;
    }
}
// Reuse the merino texture on the tall red collar. Mirror its U
// coordinate at the back seam to keep the vertical ribs continuous.
void ribbedCollar() {
    auto rib = find_if(materials.begin(), materials.end(),
                       [](const auto &m) { return m.name == "Minase | ribbed merino"; });
    if (rib == materials.end())
        throw runtime_error("Missing knit material");
    for (auto &section : parts)
        if (stoi(section.name) == 11) {
            auto &tape = section.primitives.at(cloth);
            auto &collar = section.primitives[int(rib - materials.begin())];
            collar.pts = tape.pts;
            // The shared compact() step drops unreferenced vertices.
            vector<unsigned> all;
            all.swap(tape.idx);
            for (size_t i = 0; i < all.size(); i += 3) {
                V c = tape.pts[all[i]].c;
                auto &dst = c.x > c.z ? collar.idx : tape.idx;
                dst.insert(dst.end(), all.begin() + i, all.begin() + i + 3);
            }
            for (auto &v : collar.pts) {
                v.u = abs(atan2(v.p.x, v.p.z + 5.5)) / pi;
                v.v = (v.p.y - 158.) / 50.;
                v.c *= 1. - .12 * smooth(180., 168., v.p.y);
            }
        }
}
void finish() {
    yoke();
    ribbedCollar();
    // Warm skin with a small bounce in the penumbra, a soft cel step
    // under each arm and a narrow strip of light along the shoulders.
    for (auto &part : parts) {
        int id = stoi(part.name);
        if (id < 2 || (id > 3 && id < 8) || id > 19)
            continue;
        for (auto &[mat, mesh] : part.primitives)
            for (auto &v : mesh.pts) {
                V p = v.bind, n = v.n;
                double a = abs(p.x), y = p.y;
                if (mat == skin) {
                    v.c = mul(v.c, V{.994, .981, .992});
                    double exposure = dot(n, unit({.41, -.91, .28}));
                    double occlusion = (.068 + .05 * smooth(212, 276, y)) * smooth(-.17, -.43, exposure);
                    v.c = mix(v.c, rgb(0xd28274), occlusion);
                    if (id == 2) {
                        // Keep the stud and lobe together. Shade the ear under the temple fan.
                        double shade = bell(y, 108., 14.5) * (.52 + .43 * smooth(36., 54., a));
                        v.c = mul(v.c, V{.97, .945, .941} - V{.051, .115, .108} * shade);
                    }
                    if (id == 8 || id == 17) {
                        double crescent = bell(n.z, .01, .31) * smooth(.59, .965, abs(n.x));
                        double shoulder = smooth(42., 66., a) * bell(y, 215., 25.);
                        double rim = smooth(-.5, -.94, n.y) * shoulder;
                        v.c = mix(v.c, rgb(0xfff1dc), sat(.9 * rim + (.16 + .58 * shoulder) * crescent));
                        v.c += V{19, 19, 14} * shoulder * bell(y, 209.1, 3.25) * bell(a, 76.1, 4.45);
                        if (id == 17)
                            v.c = mix(v.c, rgb(0xcd785f), .28 * smooth(806., 775., y));
                        if (id == 8)
                            v.c = mix(v.c, rgb(0xdf937e), .19 * bell(y, 345., 10.4));
                    }
                }
                if (id == 2) {
                    // Turn the helix towards the skull, keeping its lower
                    // edge next to the stud and the tragus within the cheek.
                    const double side = sgn(p.x);
                    v.p.x = side * (46.4 + .73 * (side * v.p.x - 47.49) + .074 * (p.z + 11.29));
                    v.p.y = 115.55 + .82 * (v.p.y - 115.91);
                    v.p.z = -9.84 + .83 * (v.p.z + 11.29);
                    v.bind = v.p;
                }
                if (id == 3) {
                    // A short blue lozenge swinging from the original gold stud.
                    double t = smooth(131., 139., y);
                    v.p.y -= .174 * (v.p.y - 129.58) * t;
                    v.p.x -= .19 * (v.p.x - sgn(p.x) * 46.81) * t;
                    v.p.z -= .19 * (v.p.z + 6.6) * t;
                    // Put the stud on the outside of the lobe. The unchanged
                    // pendant pivot still carries the drop during the swing.
                    v.p.x += sgn(p.x) * mix(3.17, .57, t);
                    v.p.z += mix(3.46, 1.12, t);
                    v.p.y -= mix(2.82, .29, t);
                    if (v.c.z > v.c.x + 14.) {
                        v.c = mul(v.c, V{.98, .65, .93}) + V{14, 2, 1};
                    }
                }
                if (id == 12 && mat != ink) {
                    // Break up the diffuse highlight across the ribbing.
                    double front = smooth(8, 51, p.z);
                    double shade = smooth(290., 306., y - 4. * cos(p.x * .057)) * smooth(335, 311, y);
                    double waist = bell(y, 345., 11.) * sin(y * .37 + v.u * 27);
                    v.c = mul(v.c, V{1.02, .954, .96});
                    v.c *= 1. + front * (.041 * bell(y, 264., 13.) - .165 * shade + .038 * waist);
                    // A little ease at the sides of the gathered waist.
                    v.p.x *= 1. - .026 * bell(y, 333., 13.);
                }
                if (id == 12 && mat == ink)
                    v.p.x *= 1. - .026 * bell(y, 333., 13.);
                if (id == 16 && mat != ink && mat != ends) {
                    v.c = mul(v.c, V{1.04, .921, .926});
                    v.c *= 1. - .123 * bell(v.v, 0., .09) + .052 * bell(v.v, .73, .33) * cos(13. * tau * v.u);
                }
                if ((id == 18 || id == 19) && mat == leather) {
                    double x = a - 60.;
                    v.c = mul(v.c, V{1.018, .896, .952});
                    v.c += V{49, 32, 27} * bell(y, 996., 3.56) * bell(x, -5.8, 8.3) * smooth(53., 77., p.z);
                    v.c += V{42, 26, 19} * bell(y, 922., 19.) * bell(x, -7.76, 2.76) * smooth(7., 18., p.z);
                }
            }
    }
}
// Three-vrm ignores vertex colours on MToon materials. Skin swatches
// vary almost entirely in red and in the common lightness of green and
// blue. Encode those two coordinates so the ears and body can receive
// the same incident light as the face, including a blue night sky.
void skinPalette() {
    constexpr int n = 128;
    Bitmap palette(n, n);
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x) {
            double red = 255. * x / (n - 1), green = 255. * y / (n - 1);
            double peach = smooth(48., 156., red);
            V color{.971 * red, green + 3.1 * peach, green + 7. - 15. * peach};
            palette.set(x, y, color);
        }
    for (auto &part : parts) {
        auto it = part.primitives.find(skin);
        if (it == part.primitives.end())
            continue;
        for (auto &v : it->second.pts) {
            double peach = smooth(48., 156., v.c.x);
            double g = .5 * (v.c.y + v.c.z + 25. * peach - 7.);
            v.u = (.5 + (n - 1) * sat(v.c.x / 255.)) / n;
            v.v = (.5 + (n - 1) * sat(g / 255.)) / n;
            v.c = white;
        }
    }
    materials[skin].texture = int(imgs.size());
    imgs.emplace_back("Minase | porcelain", palette.png());
}
} // namespace atelier::v5
