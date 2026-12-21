#pragma once
#include "common.h"
namespace atelier::kirara {
struct Platform {
    int s;
    V pivot;
    explicit Platform(int sign) : s(sign), pivot{sign * 127., 0, 0} {}
    V local(V p) const { return pivot + reflectX(p, s); }
    V outsole(double u, double v) const {
        double a = tau * u, b = sin(a), c = cos(a);
        double z = 49 + 138 * spow(c, .741);
        double w = 59. + 3.7 * bell(z, 123, 48) - 5. * bell(z, 5, 37);
        double r = 1.02 - .041 * smooth(.77, 1, v) - .063 * smooth(.31, 0, v);
        double arch = 29. * smooth(8, 16, z) * smooth(61, 28, z);
        double dent = 0.;
        for (double notch : {-66., -33., 88., 127., 164.})
            dent += bell(z, notch, 2.18);
        for (double x : {-43., -17., 17., 43.})
            dent += bell(b * w, x, 2.) * smooth(.73, .87, abs(c));
        r -= .067 * dent * smooth(.58, 1, v);
        V p{r * w * spow(b, .763), 0., 49 + r * (z - 49)};
        double top = 1742. + 16 * smooth(1, 119, z);
        double base = 1830. - arch - 6 * smooth(133, 185, z) - 3 * smooth(-59, -90, z);
        p.y = mix(top, base, v) - 3.8 * dent * smooth(.91, 1, v);
        return local(p);
    }
    void sole() {
        grid(
            leather, 112, 14,
            [&](double u, double v) {
                V p = outsole(u, v);
                V c = mix(rgb(0xfffbff), rgb(0xddd8e5), smooth(.69, .99, v));
                c = mix(c, rgb(0x847887), smooth(.968, 1, v));
                c = mix(c, rgb(0xc6bbca), bell(v, .169, .038));
                return Pt(p, c);
            },
            s, outline, true);
        grid(
            leather, 112, 4,
            [&](double u, double v) {
                V p = outsole(u, 1);
                return Pt(mix(p, local({0, 1814, 49}), .999 * v), rgb(0xa092a0));
            },
            s, {.86, 0x523741}, true);
        // Fill the exposed rim, especially behind the heel.
        grid(
            leather, 112, 3,
            [&](double u, double v) {
                V p = outsole(u, 0);
                return Pt(mix(p, local({0, p.y + 2, 49}), .33 * v), rgb(0xf0e9f1));
            },
            -s, {}, true);
        wire([&](double u) { return outsole(u, .153); }, rgb(0x817284), .94, 128, 0, Y);
        for (double f : {-.89, -.80, -.687, -.527, -.414, -.299, -.193, -.123, -.048, .048, .123, .193, .299,
                         .414, .527, .687, .80, .89}) {
            if (f < 0)
                continue;
            for (int i : {-1, 1}) {
                wire([&](double v) { return outsole(.5 * i * f, .65 + .349 * v); }, rgb(0x7a6473), 1.09, 7, .91,
                     Y);
            }
        }
    }
    Profile shoe{{1633, 43, 48, -55},  {1655, 49, 63, -62},  {1684, 50, 95, -71},  {1707, 52, 128, -74},
                 {1724, 53, 173, -73}, {1742, 55, 180, -71}, {1759, 56, 180, -66}, {1768, 55, 177, -61}};
    V upper(double a, double t, double lift = 0) const {
        double y = mix(1633. + 14. * sq(sin(a)), 1766., t);
        V p = shoe.point(a, y, .78);
        p.x *= 1. - .087 * bell(p.z, 0, 45) + .047 * smooth(60, 149, p.z);
        return local(p + V{sin(a), 0, cos(a)} * lift);
    }
    V eyelet(double x, double y, double off = 0) const {
        double a = asin(spow(x / shoe.w(y), 1. / .78));
        return local({x, y, shoe.point(a, y, .78).z + off});
    }
    void leatherwork() {
        grid(
            ends, 56, 30,
            [&](double u, double v) {
                V p = upper(u * tau, v);
                V c = cel({s * sin(u * tau), -.506, cos(u * tau)}, milk, rgb(0xddd6de));
                return Pt(p, c);
            },
            s, {1.24, 0x382837}, true);
        for (double t : {.001, .191}) {
            wire([&](double u) { return upper(u * tau, t, .64); }, rgb(0x5c485b), 1., 56, 0, Y);
        }
        grid(
            ends, 42, 5,
            [&](double u, double t) {
                V p = upper(u * tau, 0);
                return Pt(mix(p, pivot + Y * 1662., .999 * t), mix(milk, rgb(0x9a8396), smooth(.22, .55, t)));
            },
            s, {}, true);
        // Heel tab and the two low side panels are separate curved pieces.
        for (int j : {-1, 1}) {
            auto shape = [&](double u, double v) {
                double a = j * (pi - u * (1.08 + .21 * v));
                double t1 = .21 + .39 * pow(u, 2.91);
                return upper(a, mix(t1, .91 - .07 * u, v), 1.38);
            };
            grid(ends, 22, 9,
                 [&](double u, double v) {
                     return Pt(shape(u, v), mix(rgb(0xffb3cf), rgb(0xf789b2), .24 + .41 * v));
                 },
                 -s * j, {.81, 0x823349});
            for (double v : {0., 1.})
                wire([&](double u) { return shape(u, v); }, rgb(0x954461), .87, 24, 0, Y);
            auto stripe = [&](double u, double v) {
                double a = j * (2.08 - 1.066 * u);
                return upper(a, .65 + .267 * u + v * (.19 - .184 * u), 1.09);
            };
            grid(
                ends, 18, 4, [&](double u, double v) { return Pt(stripe(u, v), rgb(0xff90ba)); }, -s * j,
                stitch);
            for (double v : {0., 1.})
                wire([&](double u) { return stripe(u, v); }, rgb(0x7d4052), .79, 16, 0, Y);
        }
        auto tongue = [&](double u, double v) {
            double x = (u - .5) * (58. + 5 * v);
            V p = eyelet(x, 1635 + 82 * v, 4.);
            return p + Y * (-22 * pow(1 - v, 3) + 5 * sq(u * 2 - 1));
        };
        grid(ends, 14, 17, [&](double u, double v) { return Pt(tongue(u, v), rgb(0xfffbff)); }, s, stitch);
        for (double u : {0., 1.})
            wire([&](double t) { return tongue(u, t); }, liner, 1., 18);
        wire([&](double t) { return tongue(t, 0); }, liner, 1., 12);
        grid(
            ends, 8, 4,
            [&](double u, double v) { return Pt(tongue(.256 + .488 * u, .074 + .084 * v) + Z, rgb(0xffc0d7)); },
            s, stitch);
        wire([&](double t) { return tongue(.25 + .5 * t, .157) + Z; }, rgb(0xb57a93), .77, 10);
        wire(
            [&](double t) {
                double a = (t - .5) * 1.39;
                return upper(a, .71 + .08 * cos(4.47 * a), 1.23);
            },
            rgb(0x735362), .89, 28);
    }
    void laces() {
        auto tape = [&](Path p, double w, int count) {
            sweep(
                cloth, 8, count, p, [&](double) { return w; },
                [](V n, double t) {
                    return mix(rgb(0xffa6c3), rgb(0xe6709a), smooth(.0, .84, n.y)) +
                           V{14, 19, 22} * bell(t, .37, .135);
                },
                Z, .67, {.86, 0x69273f});
        };
        for (int i = 0; i < 4; i++)
            for (int j : {-1, 1}) {
                double y = 1652 + 16 * i;
                V p = eyelet(j * 27., y, 6.);
                ell(metal, p, {6.3, 5.4, 3.9}, rgb(0xff9dbf), 9, 6, stitch);
                if (i < 3)
                    tape(
                        [&](double t) {
                            return eyelet(j * 27. * (1 - 2 * t), y + t * 16., 7.5 + 3.82 * j * sin(pi * t));
                        },
                        3.78, 11);
            }
        V center = eyelet(0, 1648, 24.);
        for (int j : {-1, 1}) {
            vector<V> bow{{0, 0, 0},           {j * 26., -2., 4},   {j * 48., 5., 3.},  {j * 52., 17., 1.},
                          {j * 46., 24., -1.}, {j * 33., 19., -3.}, {j * 17., 7., -3.}, {0, 1, -4}};
            tape([&](double t) { return center + spline(bow, t); }, 4.89, 26);
            vector<V> tail{{0, 0, 0}, {j * 23., 11., 9}, {j * 38., 29., 17.}, {j * 41., 49. + 5 * j, 29.}};
            tape([&](double t) { return center + spline(tail, t); }, 3.7, 14);
        }
        ell(cloth, center, {8.21, 9.6, 7.6}, rgb(0xff99be), 12, 7, {1.1, 0x74344b});
    }
};
void footwear() {
    part("18 / Platform soles");
    for (int s : {-1, 1})
        Platform(s).sole();
    part("19 / White trainers and ribbon laces");
    for (int s : {-1, 1}) {
        Platform p(s);
        p.leatherwork();
        p.laces();
    }
}
} // namespace atelier::kirara
