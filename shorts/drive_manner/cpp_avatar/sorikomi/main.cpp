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
    int irisMaterial = v2::eyes();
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
        // Helix and concha on the visible side of the sculpted ear.
        auto earLine = [&](vector<V> path, double width, unsigned color) {
            for (auto &p : path)
                p = V{52.45 * s, 157.6, 9.7} + V{.602 * s, 0, -.799} * (1.21 * p.x) + Y * (1.15 * p.y) +
                    V{.799 * s, 0, .602} * p.z;
            stroke(path, rgb(color), width, 28, .91, V{.799 * s, 0, .602});
        };
        earLine({{10, -6, 4.4},
                 {8, -11, 4.2},
                 {4, -12.2, 3.9},
                 {-2, -9.7, 4.3},
                 {-5, -5.1, 4.4},
                 {-2, -3.1, 3.6},
                 {1, .3, 2.6},
                 {.5, 5, 3.1},
                 {-4.6, 8.2, 4.3}},
                .55, 0x60352e);
        earLine({{-4.6, -5.1, 4.3}, {.7, -4.9, 3.1}, {5.5, -1.6, 2.8}, {5, 4.9, 3.5}, {2.8, 7.3, 4.5}}, .43,
                0x975a44);
        wire(ear, rgb(0x422b2b), .67, 48, 0, V{.799 * s, 0, .602});
    }
    portrait();
    // Keep the dark iris painting from eyes.h when transferring the
    // shared lid and mouth colours.
    int irisTexture = materials.at(irisMaterial).texture;
    auto irises = move(imgs.at(irisTexture).second);
    expressionPaint();
    imgs.at(irisTexture).second = move(irises);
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
