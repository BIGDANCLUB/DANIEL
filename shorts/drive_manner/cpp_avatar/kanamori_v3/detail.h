namespace atelier {
// Beard roots sit in the skin map. Short curved tips grow over it below
// the moving lip patch, all weighted to the head like the jaw.
void beard() {
    for (int j = 0; j < 125; j++) {
        double x0 = (rnd(j + 41) - .5) * 38;
        double y0 = 189 + 6 * rnd(j) + 2.8 * smooth(7, 18, abs(x0)) - 3 * bell(x0, 1, 4);
        double length = 5 + 6 * rnd(j + 513);
        double w = .28 + .90 * rnd(j + 306);
        grid(detail, 2, 6, [&](double u, double t) {
            double y = min(y0 + t * length, 206. - .025 * x0 * x0);
            double x = x0 * (1 - .18 * t) + 1.09 * sin(pi * t) + w * (u - .5) * sin(pi * t);
            V p = v2::surface(x, y);
            V c = mix(rgb(0x211622), rgb(0x72473d), rnd(j + 95) * (.37 + .62 * sin(pi * t)));
            return Pt(p + Z * (.39 + .92 * t), c);
        });
    }
}
void irisMap() {
    Bitmap eye(512, 512);
    for (int j = 0; j < 512; j++)
        for (int i = 0; i < 512; i++) {
            double x = (i + .5) / 256 - 1, y = (j + .5) / 256 - 1, r = hypot(x, y), a = atan2(y, x);
            double glow = smooth(.05, .73, y + .45 * x * x);
            double filaments = noise(a * 33 + sin(r * 5) * .35);
            V c = mix(rgb(0x251622), rgb(0xdf762c), glow);
            c += V{86, 70, 29} * ((filaments - .34) * bell(r, .64, .28) * glow);
            c += V{75, 88, 40} * bell(r, .73, .067) * glow;
            c = mix(c, rgb(0x150f1a), smooth(.83, .99, r));
            c = mix(c, rgb(0x110d18), smooth(.43, .36, hypot(x, y * .78)));
            c += V{65, 62, 85} * bell(y, -.15 - .32 * x * x, .13);
            auto spot = [&](double u, double v, double w, double h) {
                return smooth(1.22, .75, hypot((x - u) / w, (y - v) / h));
            };
            c = mix(c, white, spot(-.44, .01, .17, .139) + spot(.43, .1, .084, .079));
            c = mix(c, rgb(0xffe4a3), spot(-.18, .63, .138, .054) + spot(.31, .58, .061, .058));
            eye.set(i, j, c);
        }
    for (auto &m : materials)
        if (m.name.find("irises") != string::npos)
            imgs[m.texture].second = eye.png();
}
void expressionPaint() {
    irisMap();
    for (auto &part : parts) {
        int id = stoi(part.name);
        auto &ms = part.primitives;
        if (id == 20)
            for (auto &pt : ms.at(detail).pts)
                pt.c = white;
        if (id == 22 || id == 23) {
            auto &upper = ms.at(complexion).pts;
            for (int i = 0; i < 43 * 13; i++) {
                double u = (i % 43) / 42., v = (i / 43) / 12.;
                double weight = smooth(.55, .76, v) * smooth(0, .29, min(u, 1 - u));
                upper.at(i).c = mix(white, rgb(0xf3d3bb), weight);
            }
            // Only the first strip follows the underside of the upper lid.
            auto &pts = ms.at(detail).pts;
            for (int i = 0; i < 45 * 4; i++)
                pts.at(i).c = mix(rgb(0xc2b9bb), white, smooth(1, 3.4, i / 45));
        }
        if (id == 26) {
            auto &pts = ms.at(detail).pts;
            // The cavity and tongue precede two rows of eight teeth.
            int row = 65 * 15 + 57 * 13;
            for (int side = 0; side < 2; side++, row += 8 * 77 + 65 * 3)
                for (int i = 0; i < 8 * 77; i++) {
                    double u = (i % 11) / 5. - 1, v = (i / 11 % 7) / 6.;
                    pts.at(row + i).c =
                        mix(rgb(0xfffefd), rgb(0xe8e8ea), max(pow(abs(u), 8), .48 * pow(v, 8)));
                }
        }
        if (id == 25) {
            auto &verts = ms.at(complexion).pts;
            // Each half contains a 64 x 12 lip patch and a 12 x 24 corner.
            for (int i = 0; i < int(verts.size()); i++) {
                int k = i % (65 * 13 + 13 * 25);
                if (k >= 65 * 13)
                    continue;
                auto &pt = verts[i];
                double u = (k % 65) / 32. - 1, v = (k / 65) / 12.;
                bool top = i < 65 * 13 + 13 * 25;
                double w = bell(u, 0, .78) * bell(v, 0, top ? .17 : .21);
                pt.c = mul(pt.c, mix(white, rgb(top ? 0xf6cebf : 0xffdfd2), w) / 255.);
                if (!top)
                    pt.c += V{18, 30, 29} * bell(u, -.18, .26) * bell(v, .184, .04);
            }
        }
    }
}
} // namespace atelier
