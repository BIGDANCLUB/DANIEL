#pragma once

namespace atelier::drivers {
// Distance from the inner corner along each lid, in the common facial chart.
// The lid outlines, lash line and shadow all follow the same spline.
struct Gaze : Eye {
    Gaze(int side) : Eye(side) { keys.push_back("haa"); }
    double x(double t) const { return mix(choose(11.2, 11.85, 10.9), choose(37.85, 39.65, 38.23), t); }
    bool shut(const string &k) const { return k == keys[0] || k == "smilingEyes" || k == "bow"; }
    double rim(double t, const string &k, bool top) const {
        const double f = sin(pi * t), q = pow(max(0., f), .78);
        double base = choose(118.4, 120.2, 118.3) - t * choose(.35, 4.15, 2.45);
        if (shut(k))
            return base + (k == "smilingEyes" ? -3.4 : 3.3) * f + (top ? .3 : -.3);
        const double offset = choose(-.36, -.27, .13);
        double up = choose(3.9, 7.58, 3.86), down = choose(3.18, 5.93, 3.12);
        double y = base + offset * q + (top ? -up : down) * q;
        y += choose(.42, .62, 1.1) * (1 - 2 * t) * f;
        if (k == "lookUp")
            y -= .65 * f;
        if (k == "lookDown")
            y += .82 * f;
        if (k == "surprised")
            y += (top ? -4.1 : 2.2) * q;
        if (k == "sad" || k == "troubled") {
            y += 4.6 * t - 1.64 + (top ? 1.31 : -.83) * f;
            if (k == "troubled")
                y += sign * .72 * q;
        }
        if (k == "happy")
            y += (top ? .63 : -2.57) * q;
        if (k == "relaxed")
            y += (top ? 2.5 : -.52) * q + .5 * t;
        if (k == "angry" || k == "firm")
            y += (k == "firm" ? .55 : 1.) * (2.4 - 4.96 * t + (top ? 2.1 - 1.5 * t : -.58) * q);
        if (k == "haa") {
            if (driver == 1)
                y += 2.4 - 3.8 * t + (top ? -6.57 : 3.9) * q;
            if (driver == 2)
                y += 3.2 - 5.55 * t + (top ? 1.28 - 4.45 * t : .35) * q;
            if (driver == 3)
                y += 3.27 - 6.85 * t + (top ? 2.41 - 1.91 * t : -.55) * q;
        }
        return y;
    }
    // Ease the outside corner forward in profile.
    V pos(double a, double y, double z) const {
        V p = v2::surface(sign * a, y);
        double outer = smooth(32., 41., a) * smooth(101., 110., y) * smooth(132., 124., y);
        p.z += z + outer * .72;
        return p;
    }
    void whites() {
        // Variable edge, so no spill at the corners of a raised or narrowed eye.
        poseGrid(
            detail, 42, 9,
            [&](double t, double v, const string &k) {
                double y = mix(rim(t, k, true), rim(t, k, false), v);
                V c = mix(rgb(0xfffcf9), rgb(0xe8cfca), .82 * pow(abs(2 * t - 1), 4));
                c = mix(c, rgb(0xb8b0bd), .64 * smooth(.35, .08, v));
                return Pt(pos(x(t), y, .26), c);
            },
            sign, keys);
    }
    void iris(int mat) {
        vector<string> gaze{"lookLeft", "lookRight", "lookDown",    "lookUp", "surprised",
                            "haa",      keys[0],     "smilingEyes", "bow"};
        poseGrid(
            mat, 52, 12,
            [&](double u, double v, const string &k) {
                double r = .0004 + .9996 * v, h = cos(tau * u) * r, w = sin(tau * u) * r;
                double dx = k == "lookLeft" ? 3.48 : k == "lookRight" ? -3.48 : 0;
                double dy = k == "lookDown" ? 2.21 : k == "lookUp" ? -2.14 : 0;
                double size = k == "surprised" ? .834 : k == "haa" ? choose(.8, .87, .93) : 1.;
                double a = choose(23.7, 24.78, 23.78) + choose(5.83, 7.09, 5.81) * h * size + sign * dx;
                double y = choose(117.3, 117.56, 116.66) + choose(6., 8.13, 5.95) * w * size + dy;
                V p = pos(a, y, shut(k) ? .35 : .628 + .03 * (1 - r * r));
                return Pt(p, palette(0xdddfeb, 0xfff3e2, 0xe1d7cc), .5 + .5 * sign * h, .5 + .5 * w);
            },
            -sign, gaze);
    }
    void lids() {
        for (bool top : {true, false})
            poseGrid(
                complexion, 46, 10,
                [&](double t, double v, const string &k) {
                    double y = mix(top ? 96. : 135., rim(t, k, top), v);
                    if (!top && shut(k))
                        y -= v * choose(12.2, 6., 5.) * pow(sin(pi * t), .76);
                    return faceUV(pos(x(t), y, mix(.16, 1., smooth(.03, .37, v))));
                },
                top ? sign : -sign, keys);
        // Pressure of the brush increases towards the outer corner.
        poseGrid(
            detail, 48, 4,
            [&](double t, double v, const string &k) {
                double w = .08 + pow(sin(pi * .896 * t), .71) * choose(1.69, 2.85, 1.95) +
                           choose(.18, .65, .26) * bell(t, .86, .135);
                w *= 1. - .62 * smooth(.95, 1., t);
                if (shut(k))
                    w *= .86;
                V c = mix(rgb(0x21171b), rgb(0x543331), .66 * bell(v, .16, .2));
                return Pt(pos(x(t), rim(t, k, true) + w * (v - .69), 1.29), c);
            },
            sign, keys);
        poseGrid(
            detail, 40, 2,
            [&](double t, double v, const string &k) {
                double w = .1 + .42 * t + choose(.82, 1.15, .72) * smooth(.81, .95, t);
                return Pt(pos(x(t), rim(t, k, false) + w * (v - .32), shut(k) ? .16 : 1.125),
                          mix(rgb(0xd99378), rgb(0x381f20), .23 + .77 * smooth(.43, .94, t)));
            },
            sign, keys);
        poseGrid(
            detail, 32, 2,
            [&](double u, double v, const string &k) {
                double t = .058 + .858 * u, arc = sin(pi * u);
                double y = rim(t, k, true) - (1.75 + choose(1.29, 2.67, 1.8) * sqrt(arc));
                return Pt(pos(x(t), y + choose(.67, .59, .79) * (v - .5) * arc, 1.177),
                          mix(rgb(0xde9c7e), rgb(0x713728), arc * .89));
            },
            sign, keys);
        if (driver == 2) {
            for (int i = 0; i < 4; i++)
                poseGrid(
                    detail, 14, 2,
                    [&](double u, double v, const string &k) {
                        double t = .932 - .062 * i;
                        double a = x(t) + (i ? 3.6 : 5.48) * u;
                        double y = rim(t, k, true) - .25 - (i ? 3. : 2.34) * u + .61 * sin(pi * u) +
                                   (v - .5) * (i ? 1.38 : 2.3) * (1 - u);
                        return Pt(pos(a, y, 1.31), rgb(0x2c191b));
                    },
                    sign, keys);
        }
    }
    void brow() {
        vector<string> moods{"happy", "angry",    "sad", "surprised", "relaxed",
                             "firm",  "troubled", "bow", "haa"};
        poseGrid(
            detail, 46, 7,
            [&](double t, double v, const string &k) {
                double a = mix(choose(7.6, 8.7, 5.6), choose(41.7, 43., 43.), t);
                double arch = sin(pi * pow(t, choose(.74, .99, 1.28)));
                double y = choose(104.18, 102.56, 107.6) - choose(2.3, 5.8, 3.42) * arch +
                           choose(-.41, -.96, -6.25) * t;
                if (k == "happy")
                    y -= 2.37 * arch;
                if (k == "surprised")
                    y -= 6.36 + 2.51 * arch;
                if (k == "angry" || k == "firm")
                    y += (k == "firm" ? .56 : 1.) * (7.45 - 12.25 * t);
                if (k == "sad" || k == "bow" || k == "troubled")
                    y += -6.1 + 12.38 * t + 2.1 * arch + (k == "troubled" ? sign * 1.8 : 0.);
                if (k == "relaxed")
                    y += .86 + 1.47 * t;
                if (k == "haa") {
                    a -= choose(.8, 1.51, 1.92) * (1. - t);
                    y += choose(2.5 - 11.8 * t - 2.85 * arch, 8.03 - 18.11 * t - 1.43 * arch + sign * .88,
                                6.31 - 9.35 * t);
                }
                double f = pow(max(0., sin(pi * pow(t, .65))), choose(.51, .78, .38));
                double w = .06 + choose(3.57, 3.92, 8.54) * f * (1.27 - .61 * t);
                if (k == "angry" || k == "haa")
                    w *= 1.09;
                if (driver == 3)
                    y += .55 * zig(9 * t) * smooth(.57, 1., t);
                V c = palette(0x302835, 0x522922, 0x47434a);
                c = mix(rgb(0x201621), c, .2 + .8 * smooth(.03, .3, min(v, 1. - v)));
                return Pt(pos(a, y + (v - .5) * w, 1.33), c);
            },
            sign, moods);
    }
};
void eyes() {
    const int mat = v2::irisAtlas();
    // Keep the two blinks independent, even at the ends of partial glances.
    for (int side : {1, -1}) {
        Gaze eye(side);
        part(side == 1 ? "20 / Left eye" : "26 / Right eye");
        eye.whites();
        eye.iris(mat);
        part(side == 1 ? "22 / Left lids" : "23 / Right lids");
        eye.lids();
    }
    part("24 / Brows");
    for (int s : {1, -1})
        Gaze(s).brow();
}
} // namespace atelier::drivers
