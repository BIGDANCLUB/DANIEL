#pragma once
#include "common.h"
namespace atelier::kirara {
const Profile neckShape{{330, 37, 49, -46},     {398, 36.5, 53, -45}, {436, 34.6, 44.7, -42.5},
                        {452, 36.2, 45.8, -45}, {466, 49, 53, -51},   {480, 81, 68, -60},
                        {496, 121, 89, -74},    {526, 145, 112, -75}, {562, 125, 130, -66},
                        {614, 109, 84, -63}};
const Profile teeShape{{471, 59, 58, -49},   {483, 110, 74, -71},  {514, 143, 105, -89}, {542, 145, 130, -92},
                       {572, 149, 156, -93}, {604, 150, 168, -94}, {627, 146, 164, -87}, {659, 126, 148, -79},
                       {716, 114, 137, -74}, {734, 117, 139, -78}, {754, 123, 149, -84}, {768, 119, 138, -79},
                       {779, 113, 125, -74}, {791, 101, 112, -69}};
double front(const Profile &shape, double x, double y) {
    return shape.point(asin(clamp(x / shape.w(y), -.999, .999)), y).z;
}
void necklace() {
    part("10 / Heart pendant and chain");
    for (int s : {-1, 1}) {
        chain(
            [&](double t) {
                double a = t * pi, x = s * (40 + 14 * pow(sin(a), 2)) * sin(a);
                double y = 505 - 52 * t + 4.4 * sin(2.1 * a);
                V p = neckShape.point(a * s, y);
                if (t < .43) {
                    double v = t / .43;
                    x = s * (48.4 * pow(v, .75));
                    y = 505 - 23 * v - 12 * v * v;
                    p = {x, y, front(neckShape, x, y)};
                } else {
                    double v = (t - .43) / .57;
                    double az = mix(asin(48.4 / neckShape.w(470)), pi, v);
                    p = neckShape.point(az * s, 470 - 17 * v);
                }
                return p + unit({p.x, 0, p.z}) * 2.4;
            },
            1.6, Y, 42, .54);
    }
    V at{0, 513., front(neckShape, 0, 513) + 3.1};
    ell(metal, at + V{0, -9.4, -7.1}, {2.99, 3.64, 3.01}, rgb(0xffcc41), 14, 8, {.73, 0x572901});
    grid(
        metal, 48, 8,
        [&](double u, double v) {
            double a = tau * u, r = .001 + .999 * v;
            double x = 10.6 * pow(sin(a), 3) * r;
            double y = -.663 * r * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a));
            double z = 3.21 * sqrt(1. - r * r) + .795 * y;
            V c = mix(rgb(0xffc531), rgb(0xb4590b), smooth(.79, .97, r));
            c = mix(c, white, smooth(1.27, .71, oval(x + .42 * y, y, -7, -3.6, 1.8, 3.32)));
            return Pt(at + V{x, y, z}, c);
        },
        -1, {.73, 0x461f0d}, true);
}
V teePoint(double a, double t) {
    double start = 486 + 49 * pow(max(0., cos(a)), 5.3);
    double y = mix(start, 789., t);
    V p = teeShape.point(a, y);
    double x = p.x;
    p.z += smooth(.12, .66, cos(a)) *
           (5.6 * bell(y, 678 - .63 * x, 9) * bell(x, -25, 79) -
            6.1 * bell(y, 691 - .63 * x, 14) * bell(x, -30, 76) +
            3.8 * bell(y, 722 - .57 * x, 11) * bell(x, 34, 52) +
            4.1 * bell(y, 762 + .068 * x, 7) * bell(x, 45, 99) + 2.1 * bell(y, 558 - .102 * x, 6));
    return p;
}
int cotton() {
    Bitmap b(1024, 1024);
    for (int j = 0; j < b.h; j++)
        for (int i = 0; i < b.w; i++) {
            double x = 320 * (i + .5) / b.w - 160, y = 484 + 314 * (j + .5) / b.h;
            V c = mix(rgb(0xfffdfd), rgb(0xf0ecf4), .31 * bell(y, 612, 111) + .55 * smooth(62, 123, abs(x)));
            V shade = rgb(0xbab0c8);
            auto crease = [&](double d, double h, double opacity = 1.) {
                c = mix(c, shade, opacity * smooth(.66, -.66, abs(d) - max(-1., h)));
            };
            double edge = 629 + 10. * cos(.041 * x + .61);
            c = mix(c, shade, .89 * smooth(edge - 1., edge + 1., y) * smooth(694 - .51 * x, 690 - .51 * x, y));
            c = mix(c, milk, smooth(.9, -.31, abs(y + 1.1 * x - 659) - 10. * (1. - sq((x + 25) / 49.))));
            c = mix(c, milk, smooth(.56, -.59, abs(y + .52 * x - 648) - 3.61 * (1. - sq((x + 7) / 41.))));
            crease(y - 702 + .69 * x, 6. * (1. - sq((x - 5) / 48.)));
            crease(y - 716 + .622 * x, 11. * (1. - sq((x - 64) / 60.)));
            crease(y - 741 + .32 * x, 3.9 * (1. - sq((x - 6) / 45.)));
            crease(y - 756 - .08 * x, 6.3 * (1. - sq((x + 31) / 68.)));
            crease(y - 553 + .417 * abs(x), 4.6 * (1. - sq(x / 28.)), .83);
            crease(y - 579 + .065 * abs(x), 1.3 * (1. - sq(x / 25.)), .91);
            crease(y - 603 + .042 * x, 3.9 * (1. - sq(x / 34.)));
            b.set(i, j, c);
        }
    return paint("Ivory cotton | folds", b);
}
void top() {
    part("08 / Neck and shoulders");
    grid(
        skin, 64, 60,
        [](double u, double v) {
            double a = tau * (u - .5), y = mix(331., 610., v);
            V p = neckShape.point(a, y);
            double border = 451.8 - .68 * abs(p.x) - .42 * (47 - p.z);
            V c = mix(rgb(0xd68153), tanSkin, smooth(border - 5., border + 4.6, y));
            c = mix(c, rgb(0xab5b37), smooth(.9, .36, cos(a)) * .37);
            return Pt(p, c);
        },
        1, outlineSkin, true);
    for (int s : {-1, 1}) {
        wire(
            [&](double t) {
                double x = s * (6 + 76 * t), y = 495 - 10 * sin(pi * t * .64) - 3 * t;
                return V{x, y, front(neckShape, x, y) + .51};
            },
            rgb(0x9c4f31), .88, 20, .98);
    }
    part("15 / T-shirt");
    int tee = cotton();
    grid(
        tee, 72, 41,
        [](double u, double t) {
            double a = tau * (u - .5);
            V p = teePoint(a, t);
            return Pt(p, white, .5 + p.x / 320., (p.y - 484) / 314.);
        },
        1, stitch, true);
    for (int j : {0, 1}) {
        wire(
            [&](double t) {
                double a = tau * (t - .5);
                return teePoint(a, j * .029) + V{sin(a), 0, cos(a)} * .68;
            },
            j ? rgb(0xa39aad) : liner, j ? .62 : 1.13, 96, 0, Y);
    }
    necklace();
}
} // namespace atelier::kirara
