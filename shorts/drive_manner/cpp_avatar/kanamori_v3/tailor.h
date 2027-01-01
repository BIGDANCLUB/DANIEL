namespace atelier {
// Periodic diamond groups, with a curved lip on each smaller scale.
// Each tile covers approximately 67 x 79 drawing units on the jacket.
void leatherGrain() {
    Bitmap tile(768, 768);
    for (int j = 0; j < tile.h; j++)
        for (int i = 0; i < tile.w; i++) {
            double x = (i + .5) / tile.w, y = (j + .5) / tile.h;
            double a = 12 * (x + y), b = 12 * (x - y);
            double u = a - floor(a) - .5, v = b - floor(b) - .5;
            double top = u - v, across = u + v;
            double bend = .063 * sq(across);
            double r = pow(pow(2 * abs(u + bend), 5) + pow(2 * abs(v - bend), 5), .2);
            double upper = smooth(.05, -.46, top + .17 * across);
            V c = mix(rgb(0xe31c37), rgb(0xb00628), smooth(-.6, .7, top));
            c = mix(c, rgb(0x480718), smooth(.71, .98, r));
            c = mix(c, rgb(0x270715), smooth(.89, 1., r));
            c += V{100, 109, 84} * (bell(r, .735, .127) * upper);
            tile.set(i, j, c);
        }
    imgs[materials[tailoring::ruby].texture].second = tile.png();
}

// Interpolate on the actual cut panels so stitching moves with the shoulder.
void stitch(Part &p, int offset, int cols, int rows, double x0, double y0, double x1, double y1,
            int count) {
    auto &pts = p.primitives.at(tailoring::ruby).pts;
    auto at = [&](double t) {
        double x = mix(x0, x1, t) * cols, y = mix(y0, y1, t) * rows;
        int i = min(cols - 1, int(x)), j = min(rows - 1, int(y));
        auto row = [&](int k) {
            int a = offset + i + k * (cols + 1);
            return mix(pts.at(a).p, pts.at(a + 1).p, x - i);
        };
        return mix(row(j), row(j + 1), y - j) + Z * .87;
    };
    for (int j = 0; j < count; j++) {
        V a = at((j + .16) / count), b = at((j + .82) / count);
        V n = unit(cross(b - a, Z)) * .49;
        triMesh(detail,
                {{a - n, rgb(0x62152b)},
                 {b - n, rgb(0x78152a)},
                 {a + n, rgb(0xffaa80)},
                 {b + n, rgb(0xffa890)}},
                {0, 1, 2, 1, 3, 2});
    }
}
void tailoringDetails(Part &part) {
    // Order of panels in jacket.h: collar, underside, facing, upper and lower leaf.
    int stride = 31 * 7 + 25 * 7 + 14 * 6 + 15 * 10 + 15 * 30;
    for (int s = 0; s < 2; s++) {
        int offset = s * stride + 31 * 7 + 25 * 7 + 14 * 6;
        stitch(part, offset, 14, 9, .10, .12, .91, .12, 15);
        stitch(part, offset, 14, 9, .91, .12, .91, .89, 5);
        stitch(part, offset + 150, 14, 29, .10, .029, .91, .029, 11);
        stitch(part, offset + 150, 14, 29, .91, .029, .81, .71, 30);
    }
}
void hands(Part &part) {
    auto &nails = part.primitives.at(ends).pts;
    for (int i = 0; i < int(nails.size()); i++) {
        auto &pt = nails[i];
        double r = (i / 17 % 5) * .25, a = tau * (i % 17) / 16;
        double u = r * spow(cos(a), .68), v = r * spow(sin(a), .76);
        V c = mix(rgb(0xe69c86), rgb(0xffc5ad), smooth(-.81, .86, u));
        c = mix(c, rgb(0xffdfc9), smooth(.42, .78, u));
        c += V{21, 51, 49} * bell(v, .37, .24) * bell(u, .08, .55);
        pt.c = mix(c, rgb(0xa95a4a), .74 * smooth(.74, 1, r));
        pt.n = pt.digit == 4 ? unit(V{0, -.2, .98}) : -Y;
    }
    auto &pts = part.primitives.at(skin).pts;
    for (auto &pt : pts) {
        double x = abs(pt.p.x), z = pt.p.z;
        if (pt.digit < 0) {
            for (int k = 0; k < 4; k++) {
                double d = z - fingerZ[k] - .12 * (x - 510);
                pt.c = mix(pt.c, rgb(0xd87657), .38 * bell(d, 0, 6) * bell(x, 515, 10));
                pt.c += V{5, 14, 15} * bell(d, 2, 3.7) * bell(x, 495, 14);
            }
        } else {
            int k = pt.digit;
            double a = digitPoint(k, 1).x, b = digitPoint(k, 2).x;
            pt.c = mix(pt.c, rgb(0xd46150),
                       .29 * bell(x, a, 4) + .20 * bell(x, b, 3) + .24 * smooth(b, b + 11, x));
        }
    }
    // Finger rings are sampled in the same 12 x 19 grid as palm() in v2.
    // Interpolate not only position but the digit index for rig.weights().
    int stride = 25 * 25 + 5 * 13 * 20;
    for (int s = 0; s < 2; s++)
        for (int k = 0; k < 4; k++) {
            activeDigit = k;
            int offset = s * stride + 625 + 260 * k;
            for (double band : {9.92, 12.56, 13.12}) {
                auto crease = [&](double t) {
                    double a = (s == 0 ? 3. : 9.) + 2.88 * (t - .5), b = band - .32 * sin(pi * t);
                    int i = int(a), j = int(b);
                    auto sample = [&](int r) {
                        int l = offset + 13 * r + i;
                        return mix(pts.at(l).p, pts.at(l + 1).p, a - i);
                    };
                    return mix(sample(j), sample(j + 1), b - j) - Y * .31;
                };
                auto &lines = part.primitives.at(detail);
                for (int j = 0; j < 7; j++) {
                    double t = j / 7., v = (j + 1) / 7.;
                    V a = crease(t), b = crease(v);
                    V da = X * (.29 * sin(pi * t)), db = X * (.29 * sin(pi * v));
                    V c = rgb(0xcf8a76);
                    int n = lines.pts.size();
                    for (auto p : {a - da, a + da, b - db, b + db}) {
                        Pt pt(p, c);
                        pt.n = -Y;
                        lines.pts.push_back(pt);
                    }
                    for (int l : {0, 1, 2, 1, 3, 2})
                        lines.idx.push_back(n + l);
                }
            }
        }
    activeDigit = -1;
}
void neckFolds() {
    for (int i = 0; i < 2; i++) {
        grid(ends, 36, 2, [&](double u, double v) {
            double x = (u - .5) * (i ? 29 : 42);
            double y = 234 + 5.2 * i - .008 * x * x + .81 * sin(.13 * x) + .79 * (v - .5) * sin(pi * u);
            V c = mix(rgb(0xf4b89a), rgb(0xad5b48), .64 * sin(pi * u) * (1 - v));
            return Pt(onFront(throat, x, y, .91) + Z * .49, c);
        });
    }
}
// Place folds in the rest frame of each panel, before skinning.
void jacketPaint(Part &part, int id) {
    using namespace tailoring;
    auto &pts = part.primitives.at(ruby).pts;
    for (int i = 0; i < int(pts.size()); i++) {
        auto &pt = pts[i];
        double x = abs(pt.p.x), y = pt.p.y, z = pt.p.z;
        pt.u /= .75;
        pt.v /= .75;
        double light = .82;
        auto fold = [&](double d, double span) {
            light += span * (.23 * bell(d, 10, 6) - .53 * bell(d, 0, 6));
        };
        if (id == 11) {
            double a = (i % 29) * tau / 28 - .5 * pi;
            double t = sin(a);
            // Follow the curve over the sleeve cap, with four full repeats
            // around the sleeve and the seam on the inside of the arm.
            pt.u = (x - 27 * smooth(160, 92, x)) / 66.75;
            pt.v = (a / tau - .25) * 4;
            // Use the sleeve axis for a smooth reflection across the shallow sewn folds.
            double roll = a - .09 * sin(x * .039) + .09 * bell(x, 295 - 9 * t, 11);
            V cylinder{.08 * sgn(pt.p.x), -sin(roll), cos(roll)};
            pt.n = unit(mix(pt.n, cylinder, .84 * smooth(98, 151, x)));
            light += .09 * t - .29 * bell(t, -.58, .28) - .14 * bell(t, .78, .14);
            light += .14 * bell(t, .36 + .08 * sin(.04 * x), .23);
            fold(x - 183 + 9 * t, .62);
            fold(x - 222 + 17 * t, .67);
            fold(x - 201 + 22 * t, smooth(.37, -.7, t));
            fold(x - 267 + 31 * t, smooth(.56, -.45, t));
            fold(x - 297 + 9 * t, smooth(.41, -.6, t));
            fold(x - 316 - 21 * t, smooth(.33, -.56, t));
            fold(x - 393 + 14 * t, bell(t, -.5, .29));
        } else if (id == 14) {
            constexpr int right = 43 * 55 + 21 * 11 + 2 * 13 * 6;
            int index = i >= right ? i - right : i;
            if (index < 43 * 55) {
                // Keep the columns parallel under the curved shoulder seam.
                double a = mix(start(y), pi, (index % 43) / 42.);
                pt.u = across(a, 310) / 66.75;
                light -= .33 * bell(a, 1.48, .49) * bell(y, 308, 106);
                light -= .22 * smooth(.22, 0, a - start(y));
                double roll = a - .98 - .1 * cos(.017 * y);
                light += .18 * bell(roll, 0., .12) - .34 * bell(roll, .20, .11);
                light -= .23 * bell(roll, -.21, .084);
                double arm = smooth(104, 151, x) * smooth(0, 51, z);
                fold(y + .55 * x - 411, arm);
                fold(y + .31 * x - 401, arm);
                if (pt.p.x < 0) {
                    double front = smooth(45, 100, z);
                    fold(y + .28 * x - 494, bell(x, 103, 22) * front);
                    fold(y - .27 * x - 444, bell(x, 103, 14) * front);
                }
            } else if (index < 43 * 55 + 21 * 11) {
                pt.u = x / 66.75;
                pt.v = z / 78.75;
                double seam = z - .24 * (155 - x);
                light = .67 + .18 * bell(seam, 26, 21) - .16 * bell(seam, -14, 24);
            }
        } else {
            int panel = i % (31 * 7 + 25 * 7 + 14 * 6 + 15 * 10 + 15 * 30);
            if (panel < 31 * 7)
                fold(y - 221 - .09 * x, 1);
            else if (panel < 31 * 7 + 25 * 7 + 14 * 6)
                light = .58;
            else {
                double u = ((panel - (31 * 7 + 25 * 7 + 14 * 6)) % 15) / 14.;
                double crest = u - .82 + .00087 * (y - 268);
                light = .91 - .21 * smooth(.34, .03, u) + .22 * bell(crest, 0, .17);
                light -= .12 * bell(crest, -.34, .13);
                V turn{sgn(pt.p.x) * (.51 + .89 * crest), -.18, 1};
                pt.n = unit(mix(pt.n, turn, .96));
                light -= .15 * smooth(325, 469, y);
                fold(y - 219 - .44 * x, smooth(55, 100, x));
            }
        }
        pt.c = white * light;
    }
}
// Taper the dark stroke into a narrow reflected edge. Each strip lives
// on the original panel and uses its existing line material and rig.
void folds(Part &part, int id) {
    using namespace tailoring;
    for (int s : {-1, 1}) {
        auto crease = [&](auto curve, double width) {
            auto &mesh = part.primitives.at(detail);
            for (int i = 0; i <= 24; i++) {
                double u = i / 24.;
                for (int j = 0; j <= 3; j++) {
                    double v = j / 3.;
                    double d = (v - .5) * width * sin(pi * u);
                    V p = curve(u, d);
                    V c = mix(rgb(0x340817), rgb(0xe53734), smooth(.47, .79, v));
                    Pt pt(reflectX(p, s), c);
                    pt.n = Z;
                    int k = mesh.pts.size();
                    mesh.pts.push_back(pt);
                    if (i && j) {
                        int a = s > 0 ? k - 1 : k - 4, b = s > 0 ? k - 4 : k - 1;
                        for (int index : {k - 5, a, b, b, a, k})
                            mesh.idx.push_back(index);
                    }
                }
            }
        };
        if (id == 11) {
            auto pleat = [&](double x, double tilt, double arc, double w) {
                crease(
                    [&](double u, double d) {
                        double a = mix(-1.24, arc, u);
                        return sleeveAt(a, x + tilt * sin(a) + d, 1.13);
                    },
                    w);
            };
            pleat(201, -22, .04, 3.4);
            pleat(267, -31, .18, 3.7);
            pleat(297, -9, .28, 4.7);
            pleat(316, 21, -.36, 2.5);
            pleat(393, -14, -.28, 2.1);
        } else if (id == 14) {
            auto tuck = [&](double x0, double x1, double y, double slope, double w) {
                crease(
                    [&](double u, double d) {
                        double x = mix(x0, x1, u);
                        return frontAt(x, y - slope * x + d + 2 * sin(pi * u), 1.36);
                    },
                    w);
            };
            tuck(114, 161, 411, .55, 3.2);
            tuck(122, 158, 401, .31, 2.1);
            if (s < 0) {
                tuck(96, 130, 494, .28, 3.4);
                tuck(96, 116, 444, -.27, 2.5);
            }
        }
    }
}
void tailor() {
    leatherGrain();
    for (auto &part : parts) {
        int id = stoi(part.name);
        if (id == 15)
            for (auto &pt : part.primitives.at(detail).pts)
                if (pt.c.x == 243 && pt.c.y == 117)
                    pt.c = rgb(0xff503d);
        if (id == 11 || id == 14 || id == 15)
            jacketPaint(part, id);
        if (id == 11 || id == 14)
            folds(part, id);
        if (id == 12)
            hands(part);
        if (id == 10)
            for (auto &pt : part.primitives.at(cloth).pts) {
                double x = abs(pt.p.x);
                double chest = bell(x, 43, 28) * bell(pt.p.y, 334 - .004 * sq(x), 19);
                pt.c += V{21, 20, 23} * (chest * smooth(69, 91, pt.p.z));
            }
        for (auto &[mat, m] : part.primitives)
            for (auto &pt : m.pts) {
                if (mat == metal && id != 4) {
                    double k = dot(pt.n, unit({-.5, -1, .42}));
                    pt.c = mix(pt.c, honey(.15 + .31 * k + .07 * pt.n.z), .32);
                    pt.c += V{53, 56, 43} * pow(abs(k), 10);
                }
            }
    }
}
} // namespace atelier
