// Rebuild staff v2 with a new garment so the apron and shirt never enter the skin.
#include "../staff/src/glb.h"
#include "../staff/src/ears.h"
#include "../staff/src/hands.h"
#include "../staff/src/sleeves.h"
#include "../staff/src/shoes.h"
#include "../staff/src/trousers.h"
#include "../staff/v2/hair.h"
#include "../staff/v2/face.h"
#include "../staff/v2/eyes.h"
#include "../staff/v2/mouth.h"

namespace atelier::hoodie {
const Line edge(.72, 0x33333e);
const V mainGray = rgb(0x909199), light = rgb(0xacadb3), dark = rgb(0x626470);
const Profile sweater{{193, 33, 34, -37},  {203, 58, 44, -51},  {215, 108, 55, -58}, {228, 135, 60, -64},
                      {254, 137, 72, -78}, {285, 133, 79, -81}, {322, 125, 84, -83}, {355, 118, 85, -77},
                      {402, 110, 84, -72}, {429, 112, 86, -75}, {451, 114, 84, -75}, {466, 109, 79, -74},
                      {470, 103, 76, -72}, {490, 104, 77, -73}, {501, 103, 75, -73}};
V torso(double a, double y) {
    V q = sweater.point(a, y, .908);
    double x = abs(q.x);
    double fold = 3.7 * bell(y, 437 - .35 * x, 12) - 2.6 * bell(y, 442 - .35 * x, 5.8) +
                  2.6 * bell(y, 452 + .04 * x, 7) - 2.7 * bell(y, 467, 4) +
                  1.2 * sin(a * 14 + .018 * y) * bell(y, 361, 95);
    return q + V{sin(a), 0, cos(a)} * fold;
}
V front(double x, double y) { return torso(asin(spow(x / sweater.w(y), 1 / .908)), y); }
void pullover() {
    part("10 / Heather grey pullover");
    grid(
        cloth, 80, 78,
        [&](double u, double v) {
            double a = tau * u, y = 193 + 308 * v;
            V p = torso(a, y);
            double h = .5 + .18 * cos(a + .3) + .084 * sin(a * 12 + .015 * y) + .037 * sin(a * 21 - .03 * y);
            V c = mix(dark, light, h);
            c = mix(c, dark,
                    .79 * bell(y, 262 - abs(p.x) * .42, 25) + .48 * bell(y, 440 - .35 * abs(p.x), 6));
            if (y > 468) c = mix(mainGray, dark, .44 + .06 * sin(a * 112));
            return Pt(p, c);
        },
        1, edge, true);
    for (double y : {469., 497.})
        wire([&](double t) { return torso(t * tau, y) + V{sin(t * tau), 0, cos(t * tau)} * .7; }, dark, .8,
             90, 0, Y);
    // Front pouch, tapered side openings, double-needle seams.
    auto pocket = [](double u, double t) {
        double y = 364 + 94 * t;
        double x = (u * 2 - 1) * (52 + 36 * smooth(.02, .74, t));
        return front(x, y) + Z * (2.6 + 3.65 * sin(pi * u) * sin(pi * t));
    };
    grid(ends, 42, 28, [&](double u, double v) {
        return Pt(pocket(u, v), mix(mainGray, dark, .16 + .18 * sq(2 * u - 1) + .14 * sin(v * 12)));
    });
    for (double v : {0., 1.}) wire([&](double t) { return pocket(t, v); }, dark, .69, 40);
    for (double u : {0., 1.}) {
        wire([&](double t) { return pocket(u, t); }, dark, 1.35, 28);
        wire([&](double t) { return pocket(.03 + .94 * u, t); }, light, .59, 28);
    }
}
void hood() {
    part("09 / Folded hood and draw cords");
    // Collapsed hood lying on the upper back. Gather the opening across the collarbones.
    grid(
        ends, 64, 32,
        [&](double u, double v) {
            double a = (u - .5) * pi, h = cos(a);
            V p{(87. + 10 * v) * sin(a) * (1. - .2 * v * v), mix(190. + 16 * h, 234. + 77 * h, v),
                -h * (69 + 28 * sin(pi * v) + 18 * v) - 28 - 3 * sin(a * 12 + v * 4)};
            return Pt(p, mix(dark, light, .68 - .32 * v + .125 * sin(a * 7 - v * 5)));
        },
        -1, edge);
    auto band = [](double t, double a) {
        double f = cos(t), x = sin(t);
        double y = 203 + 28 * f - 11 * x * x + 8 * cos(3 * t);
        double r = 24 + 5 * f + 3 * sin(3 * t + .7);
        return V{(66 - 22 * f + r * cos(a)) * x, y + (19 + 2 * f) * sin(a) + 4 * cos(2 * a + t),
                 (67 + r * cos(a)) * f - 7 + 12 * smooth(.7, 1., f)};
    };
    grid(
        cloth, 36, 100,
        [&](double u, double v) {
            double a = tau * u, t = tau * v;
            return Pt(band(t, a), mix(dark, light, .52 + .26 * cos(a) - .25 * sin(a) + .08 * sin(7 * t)));
        },
        -1, edge, true);
    wire([&](double t) { return band(tau * t, -.79); }, rgb(0x767784), .95, 92, 0, Y);
    for (double s : {-1., 1.}) {
        V p = band(.48 * s, 0.) + Z * .35;
        ell(metal, p, {5., 5., 2.9}, rgb(0x50525d), 16, 8);
        ell(metal, p + Z * 1.45, {3.5, 3.5, 2.8}, rgb(0xd5d5d5), 16, 8);
        double h = 332 + 9 * s;
        vector<V> cord{p + Z * 4, V{s * 34, 249, 95}, V{s * 30, 274, 93}, V{s * 31, 304, 89},
                       V{s * 28, h, 89}};
        stroke(cord, rgb(0x54555f), 2.6, 42);
        for (auto& a : cord) a += Z * 1.3;
        stroke(cord, rgb(0xc3c4cc), 1.93, 42);
        stroke({cord.back() - Y * 5, cord.back() + Y * 6}, rgb(0x565764), 2.48, 10);
    }
}
void sleeves() {
    part("11 / Relaxed sleeves and ribbed cuffs");
    for (int s : {-1, 1}) {
        grid(
            cloth, 48, 81,
            [&](double u, double v) {
                double a = tau * u, x = tailor::crease(v), b = -sin(a);
                double crease =
                    bell(x - b * 31, 204, 9) + bell(x - b * 13, 265, 6) + bell(x + b * 19, 384, 6);
                V c = mix(mainGray, light, .18 - .31 * b + .22 * cos(a * 4 - .04 * x));
                c = mix(c, dark, .45 * smooth(.32, .94, b) + .52 * crease + .21 * bell(x, 394, 8));
                V p = tailor::sleevePoint(x, a, 4.75 + 2 * sin(5 * a + v * 8));
                return Pt(reflectX(p, s), c);
            },
            s, edge, true);
        auto cuff = [&](double t, double v) {
            double a = tau * t, r = 22. + 8 * (1 - smooth(0, .29, v)) + .64 * cos(24 * a);
            return V{(397. + v * 27) * s, axisY - r * sin(a), axisZ + (r + 2) * cos(a)};
        };
        grid(
            ends, 72, 9,
            [&](double u, double v) {
                return Pt(cuff(u, v), mix(mainGray, dark, .36 - .25 * sin(tau * u) + .1 * cos(tau * 24 * u)));
            },
            s, edge, true);
        for (double v : {.11, .93}) wire([&](double t) { return cuff(t, v); }, dark, .71, 60, 0, X);
        grid(
            ends, 42, 4,
            [&](double u, double v) { return Pt(mix(cuff(u, 1), V{s * 422., axisY, axisZ}, .55 * v), dark); },
            s);
    }
}
}  // namespace atelier::hoodie

using namespace atelier;
int main() {
    v2::hairAndInk();
    v2::headAndSkin();
    makeEars();
    v2::eyes();
    v2::transferNormals();
    v2::mouth();
    tailor::neck();
    hoodie::pullover();
    hoodie::hood();
    hoodie::sleeves();
    makeHands();
    trousers::make();
    oxford::make();
    sort(parts.begin(), parts.end(), [](const Part& a, const Part& b) { return a.name < b.name; });
    GLB().write(".tmp/base.vrm", true);
}
