#pragma once
#include "../../kanamori/src/glb.h"
#include "../../kanamori/src/paint.h"
namespace atelier::tokuda {
// Drawing units from spin/body/000. +Y down until export, +Z forward.
constexpr double px = 1.55 / 1740, floorY = 1830, shoulderX = 169, armY = 491, armZ = -2, elbowX = 414,
                 handX = 646;
const V tanSkin = rgb(0xffd9b9), warm = rgb(0xd79a7b), liner = rgb(0x35221f);
const V sage = rgb(0x939267), moss = rgb(0x676747), coffee = rgb(0x5f463e), dark = rgb(0x392825);
const Line outline(1.75, 0x332a27), outlineSkin(1.15, 0x68392b);
double oval(double x, double y, double cx, double cy, double w, double h) {
    return sq((x - cx) / w) + sq((y - cy) / h);
}
V handPoint(V p) {
    return {sgn(p.x) * (handX + 1.33 * (abs(p.x) - wrist)), armY + (p.y - axisY) * 1.29,
            armZ + (p.z - axisZ) * 1.29};
}
} // namespace atelier::tokuda
