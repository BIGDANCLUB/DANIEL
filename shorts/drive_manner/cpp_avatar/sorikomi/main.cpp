#include "../kanamori/src/glb.h"
#include "eyes.h"
#include "mouth.h"
#include "../kanamori/src/ears.h"
#include "../kanamori/src/hands.h"
#include "../kanamori/src/trousers.h"
#include ".tmp/export.h"
#include "../kanamori_v3/detail.h"
#include "portrait.h"
#include "scalp.h"
#include "tracksuit.h"
#include "sandals.h"
#include "hands.h"

int main() {
    using namespace atelier;
    v2::face();
    v2::eyes();
    v2::mouth();
    makeEars();
    for (int s : {-1, 1}) {
        auto ear = [&](double t) {
            double a = t * tau;
            double y = -16.96 * cos(a) - .26;
            double x = sin(a) * (12.16 - .103 * y) - .34 * y;
            return V{52.45 * s, 157.6, 9.7} + V{.602 * s, 0, -.799} * (x * 1.21) + Y * (y * 1.15) +
                   V{.799 * s, 0, .602} * (1.45 + 1.83 * bell(y, 11, 5.34));
        };
        wire(ear, rgb(0x422b2b), .67, 48, 0, V{.799 * s, 0, .602});
    }
    portrait();
    expressionPaint();
    effects();
    // Build the shared scalp after the moving facial features.
    shapeHead();
    crop();
    tracksuit();
    makePalms();
    sandals();
    sort(parts.begin(), parts.end(), [](auto &a, auto &b) { return a.name < b.name; });
    v2::Writer().save(true);
}
