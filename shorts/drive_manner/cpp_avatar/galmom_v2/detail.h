namespace atelier::kirara {
V amberLight(double u, double v) {
    double x = 2 * u - 1, y = 2 * v - 1, a = atan2(y, x), r = hypot(x, y);
    double glow = smooth(-.46, .74, y + .31 * x * x);
    double f = .61 * noise(a * 18 + .36 * sin(8 * r)) + .39 * noise(a * 46 - .34 * r);
    V c = mix(rgb(0x371623), rgb(0xff9818), glow);
    c += V{106, 92, 34} * ((f - .43) * bell(r, .644, .213) * (.46 + glow));
    c += V{38, 74, 42} * (bell(r, .71, .069) * glow);
    c = mix(c, rgb(0x21101c), smooth(.78, .91, r));
    double pupil = hypot(x, (y + .061) * .81);
    c += V{64, 40, 28} * bell(pupil, .399, .031);
    c = mix(c, rgb(0x160c19), smooth(.368, .314, pupil));
    c += V{53, 48, 72} * bell(y, -.155 - .34 * x * x, .096) * smooth(.95, .56, r);
    double spot = oval(x + .35 * y, y, -.476, -.014, .185, .163);
    double dot = oval(x, y, .49, .204, .094, .092);
    c += V{46, 28, 32} * bell(spot, 0, 2.05);
    return mix(c, white, smooth(1.13, .85, min(spot, dot)));
}
void makeup(Part &part) {
    // Both lids retain the original 49 x 12 vertices and UVs. The lash
    // roots, fold and liner have separate strips in the same morph mesh.
    auto &skin = part.primitives.at(complexion).pts;
    for (int i = 0; i < 49 * 12; i++) {
        double t = (i % 49) / 48., v = (i / 49) / 11.;
        double mask = smooth(.04, .37, t) * smooth(1., .87, t);
        auto &p = skin.at(i);
        V colour = mix(rgb(0xffbd84), rgb(0x982c50), smooth(.36, .96, t));
        p.c = mix(white, colour, mask * smooth(.52, .86, v) * .83);
        p.c += V{15, 27, 19} * bell(v, .75, .041) * mask;
    }
    auto &p = part.primitives.at(detail).pts;
    for (int i = 0; i < 180; i++)
        p.at(i).c = mix(rgb(0xa892a4), white, smooth(.2, 3.8, i / 45));
    int start = 180;
    for (int i = 0; i < 49 * 6; i++) {
        double v = (i / 49) / 5., u = (i % 49) / 48.;
        p.at(start + i).c =
            mix(rgb(0x110b19), rgb(0x723049), .84 * bell(v, .13, .17) * smooth(.98, .61, u));
    }
    start += 49 * 6 + 47 * 4;
    for (int i = 0; i < 36 * 3; i++) {
        double u = (i % 36) / 35.;
        p.at(start + i).c = mix(rgb(0xcf6940), rgb(0x662134), pow(sin(pi * u), .58));
    }
    start += 36 * 3;
    for (int i = 0; i < 6 * 56; i++) {
        double u = (i % 14) / 13., v = (i / 14 % 4) / 3.;
        p.at(start + i).c = mix(rgb(0x100915), rgb(0x53243a), .84 * bell(v, .23, .22) * bell(u, .42, .31));
    }
}
void cosmetics() {
    for (auto &part : parts) {
        auto &ms = part.primitives;
        int id = stoi(part.name);
        if (id == 21)
            repaint(ms.begin()->first, 512, 512, amberLight);
        if (id == 22 || id == 23) {
            makeup(part);
            auto &lids = ms.at(complexion).pts;
            for (int i = 0; i < 49 * 12; i++)
                lids.at(i).u += .5;
        }
        if (id == 25) {
            auto &p = ms.at(detail).pts;
            for (int i = 0; i < 2 * 570; i++) {
                bool lower = i >= 570;
                double x = -cos(pi * (i % 57) / 56.), y = (i / 57 % 10) / 9., t = lower ? y : 1 - y;
                V c = mix(rgb(0x7f113c), rgb(lower ? 0xf92d76 : 0xc5185d), smooth(.0, .43, t));
                c = mix(c, rgb(0x99083e), .77 * smooth(.62, 1., t));
                double arc = t - .406 - .17 * x;
                c += V{14, 44, 35} * bell(arc, 0, .144) * bell(x, 0, .53);
                double flash = bell(arc, 0, .081) * (bell(x, -.197, .152) + .92 * bell(x, .116, .068) +
                                                     .81 * bell(x, .294, .042));
                p.at(i).c = mix(c, rgb(0xfff8ee), min(1., (lower ? 1.52 : .32) * flash));
            }
        }
        if (id == 7)
            for (auto &p : ms.rbegin()->second.pts)
                p.n = unit({.00678 * p.p.x + .25 * (p.u - .5), -.578 + .35 * (p.v - .5), 1});
        if (id == 7)
            repaint(ms.rbegin()->first, 512, 512, [](double u, double v) {
                double x = 2 * u - 1, y = 2 * v - 1, sky = y - .18 * x + .16 * x * x, bar = x + .72 * y;
                V c = mix(rgb(0x201827), rgb(0x685363), smooth(-.11, .95, sky));
                c = mix(c, rgb(0x555069), smooth(-.08, -.15, sky) * smooth(.63, -.87, y));
                c += V{75, 81, 92} *
                     (smooth(-.67, -.63, bar) * smooth(-.19, -.24, bar) + .68 * bell(bar, -.79, .03)) *
                     smooth(.68, -.62, y);
                c += V{82, 86, 92} * bell(sky, -.158, .027) * bell(x, -.28, .37);
                return c * (1 - .48 * smooth(.66, 1.13, x * x + y * y));
            });
        if (id == 12) {
            auto &nails = ms.at(ends).pts;
            // Smooth the polar centre of the short inset nails.
            for (int i = 0; i < 850; i++) {
                auto &p = nails.at(i);
                double r = (i / 17 % 5) * .25, a = tau * (i % 17) / 16;
                p.n = p.digit == 4 ? unit(V{0, -.2, .98}) : -Y;
                p.c = mix(rgb(0xa60549), rgb(0xf62672), smooth(-.82, .47, r * cos(a)));
                p.c += V{12, 49, 38} * bell(r * sin(a), .23, .19);
            }
            for (int i = 0; i < 1700; i++) {
                auto &p = nails.at(nails.size() - 1700 + i);
                double u = (i % 10) / 9., v = (i / 10 % 17) / 16.;
                p.c = mix(rgb(0x940238), rgb(0xff197d), smooth(.48, .03, abs(u - .5)));
                p.c = mix(p.c, rgb(0xffc1da), smooth(.78, .86, v));
                p.c = mix(p.c, white,
                          bell(u, .663 - .07 * (v - .5), .083) * bell(v, .49, .31) +
                              bell(u, .33, .058) * bell(v, .69, .08));
            }
            for (auto &p : ms.at(skin).pts)
                if (p.digit >= 0) {
                    double x = abs(p.p.x), a = handPoint(digitPoint(p.digit, 1)).x,
                           b = handPoint(digitPoint(p.digit, 2)).x;
                    p.c = mix(p.c, tanShade, .26 * bell(x, a, 4) + .22 * bell(x, b, 3));
                }
        }
        if (id == 3 || id == 7 || id == 10 || id == 12)
            for (auto &p : ms.at(metal).pts) {
                V n = p.n;
                double t = dot(n, unit({-.54, -.68, .76}));
                p.c = mix(p.c, gild(n), id == 7 ? .3 : .43);
                p.c += V{55, 75, 103} * bell(t, .81, .057);
            }
    }
}
} // namespace atelier::kirara
