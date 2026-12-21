#pragma once
#include "../../kanamori/src/glb.h"
#include "../../kanamori/src/paint.h"

namespace atelier::kirara {
// body/000.png is the elevation, body/090.png the depth guide. The floor
// is row 1830. Work in their pixels until the last conversion to metres.
constexpr double px = 1.60 / 1740, floorY = 1830, shoulderX = 154, armY = 540, armZ = -14, elbowX = 385,
                 handX = 606;
const V tanSkin = rgb(0xffc392), warm = rgb(0xce7951), liner = rgb(0x231526);
const V rose = rgb(0xffc2db), petal = rgb(0xc77b9c), denim = rgb(0x5074a1), blueInk = rgb(0x18263f),
        milk = rgb(0xfffaff);
const Line outline(1.55, 0x29202d), outlineSkin(1.32, 0x532c20), stitch(.85, 0x42283a);
V cel(V n, V base, V dark, double shift = 0) {
    double l = dot(n, unit({-.48, -.85, .57})) + shift;
    return mix(dark, base, smooth(-.28, -.19, l)) + V{4, 3, 1} * l;
}
double oval(double x, double y, double cx, double cy, double w, double h) {
    return sq((x - cx) / w) + sq((y - cy) / h);
}
V sheen(V n, double phase = 0) {
    double t = dot(n, unit({-.39, -.68, .8})) + .13 * sin(phase * 11);
    V c = mix(rgb(0x9c5009), rgb(0xffbc16), smooth(-.59, -.31, t));
    c = mix(c, rgb(0xffe779), smooth(.42, .75, t));
    return mix(c, white, smooth(.75, .91, t) + .68 * bell(t, -.42, .08));
}
void chain(Path p, double r, V guide, int n = 36, double line = .6) {
    sweep(metal, 12, n, p, [&](double) { return r; }, sheen, guide, 1, {line, 0x502406});
}
V handPoint(V p) {
    return {sgn(p.x) * (handX + 1.205 * (abs(p.x) - wrist)), armY + (p.y - axisY) * 1.09,
            armZ + (p.z - axisZ) * 1.29};
}
} // namespace atelier::kirara
