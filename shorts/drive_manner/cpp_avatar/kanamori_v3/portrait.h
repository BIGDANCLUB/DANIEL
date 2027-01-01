namespace atelier {
const V beige = rgb(0xfed1b2), shade = rgb(0xe59361);

double cheekPlane(double a, double y) {
    // A short wedge that opens into the side plane beyond the cheekbone.
    double edge = head.w(y) * mix(.97, .72, smooth(134, 181, y));
    return smooth(133, 148, y) * smooth(edge - 1.8, edge + 2.2, a) *
           mix(.42, .65, smooth(0, 11, a - edge)) * smooth(196, 185, y);
}

// Paint the same two tones on the face, moving lids and lip sheets. Take
// the union of the shadows so overlapping features never darken twice.
V complexionAt(double x, double y) {
    double a = abs(x);
    double hairline = 83.8 + 3.3 * bell(x, 1, 6.7) + 11 * smooth(27., 48., a);
    double shadow = .69 * smooth(hairline + .95, hairline - 2.1, y);
    auto cast = [&](double depth) { shadow = max(shadow, depth); };
    double brow = 116 - .36 * (a - 13);
    cast(.46 * bell(a, 19, 15) * bell(y, brow, 6.8));
    cast(.44 * bell(a, 7.8, 4) * bell(y, 117, 10));
    // Taper the bridge into the wing and sharpen the nostril edge.
    double bridge = x - 4.1 - .20 * (y - 130);
    cast(.71 * smooth(-1., .32, bridge) * smooth(5., .4, bridge) * bell(y, 133, 11));
    cast(.96 * smooth(1.4, .58, sq(x / 7.5) + sq((y - 144.9 + .095 * a) / 1.77)));
    double hollow = y - 151 + .84 * (a - 38);
    cast(.37 * bell(a, 41, 10.2) * smooth(-4, 1, hollow) * smooth(22, 2, hollow));
    cast(cheekPlane(a, y));
    cast(.80 * bell(x, 1.5, 6.6) * bell(y, 174.95 - .065 * x, 1.23) * smooth(176, 175.3, y));

    V c = mix(beige, shade, shadow);
    c = mix(c, rgb(0xff704f), .21 * bell(x, 0, 8.4) * bell(y, 141, 3.85));
    double nose = sq((x + 1.68 + .15 * (y - 136)) / 1.04) + sq((y - 136) / 3.24);
    double cheek = sq((a - 32) / 2.98) + sq((y - 138.3 + .076 * (a - 32)) / .61);
    double lip = sq((x + 2.1) / 3.6) + sq((y - 170.2 + .19 * x) / .59);
    c = mix(c, rgb(0xfff3db), smooth(1.35, .33, min({nose, cheek, lip})));

    // The tapered beard in the existing map includes its skin undercoat.
    // Keep those pixels, including the partially transparent tips, intact.
    if (y > 176 && a < 25) {
        double edge = head.w(y) * .826;
        c = mix(beige, rgb(0xf4b286), smooth(edge - 2.2, edge + 2.2, a));
        V root = v2::pigment(x, y);
        c = mix(c, root, smooth(242, 167, root.x) * smooth(176, 179, y));
    }
    return c;
}
void portrait() {
    Bitmap skinMap(1024, 1024);
    for (int j = 0; j < skinMap.h; j++)
        for (int i = 0; i < skinMap.w; i++)
            skinMap.set(i, j,
                        complexionAt((i + .5) * 120 / skinMap.w - 60, 41 + (j + .5) * 172 / skinMap.h));
    imgs[materials[complexion].texture].second = skinMap.png();
    for (auto &part : parts) {
        int id = stoi(part.name);
        for (auto &[mat, m] : part.primitives)
            for (auto &pt : m.pts) {
                auto p = pt.p;
                if (mat == complexion) {
                    pt.n = unit(mix(Z, v2::transferred(p), .19));
                    pt.c = white;
                }
                if (mat == skin && id == 1) {
                    V side = mix(beige, shade, cheekPlane(abs(p.x), p.y));
                    pt.c = mix(side, rgb(0x342328), smooth(186, 202, p.y) * smooth(31, 17, abs(p.x)));
                }
                // Use the same palette for the helix and lobe, keeping the fine outlines.
                if (mat == skin && id == 3 && pt.c.x > 170 && pt.c.y < 231)
                    pt.c = mix(shade, beige, smooth(96, 201, pt.c.y) +
                                                 .23 * bell(p.y, 164, 6) * smooth(200, 112, pt.c.y));
                if (mat == skin && id == 8) {
                    double edge = 225 - .54 * abs(p.x) - .36 * (54 - p.z);
                    pt.c = mix(beige, shade, smooth(edge + 6, edge - 6, p.y));
                }
                if (mat == metal)
                    pt.c = mix(pt.c, rgb(0xffc244), .16);
            }
    }
}
} // namespace atelier
