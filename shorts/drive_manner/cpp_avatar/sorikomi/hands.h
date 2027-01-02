#pragma once
namespace atelier {
// Enlarge the proximal web slightly. Keep the original articulated fingertips and nail beds.
void makePalms() {
    part("12 / Palms and fingers");
    for (int s : {-1, 1}) {
        palm(s);
        for (int k = 0; k < 4; k++) {
            activeDigit = k;
            V p = digitPoint(k, 0);
            wire(
                [&](double t) {
                    double a = .94 * (t - .5);
                    return reflectX(p + V{-3. - 1.2 * cos(a * 3), -8.25 * cos(a), 6.4 * sin(a)}, s);
                },
                rgb(0xdc9474), .39, 12, .99, X);
            activeDigit = -1;
        }
        for (int k : {0, 1})
            wire(
                [&](double t) {
                    double z = k ? 11. - 29 * t : -27 + 31 * t;
                    double x = k ? 477 + 18 * t : 508 - 8 * t;
                    double b = (z + 8) / 28.4;
                    double y = 270 + (k ? 17.0 : 15.1) * pow(1 - pow(abs(b), 2 / .83), .34);
                    return reflectX({x, y, z}, s);
                },
                rgb(0xc68566), .38, 20, .99, Y);
    }
    for (auto &[mat, m] : parts.back().primitives) {
        for (auto &p : m.pts) {
            if (mat == ends) {
                p.c = mix(p.c, rgb(0xffead5), .33 * smooth(154, 208, p.c.y));
            }
            if (mat == skin && p.digit == -1) {
                double x = abs(p.p.x);
                double crease = bell(x, 514, 5.) * smooth(277, 271, p.p.y);
                p.c = mix(p.c, rgb(0xf3b08b), .39 * crease);
            }
        }
    }
}
} // namespace atelier
