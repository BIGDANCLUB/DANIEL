#include "../../kanamori/src/glb.h"
#include "hair.h"
#include "glasses.h"
#include "suit.h"

namespace atelier::driver {
// Change proportions in bind space, preserving the 52 humanoid pivots. Retain
// the original drafting coordinates for the sleeve and trouser blend zones.
V fit(V p) {
    double a = abs(p.x), s = sgn(p.x);
    double arm = smooth(95, 185, a) * smooth(396, 320, p.y);
    double width = mix(1.128, 1.062, smooth(318, 510, p.y));
    double body = mix(a * width, 187 + (a - 146) * 1.099, arm);
    return {s * body, sole - (sole - p.y) * 1.095, p.z * 1.072};
}
V faceFit(V p) {
    V q = fit(p);
    q.x = p.x * (1.139 + .094 * bell(p.y, 183, 19));
    q.z -= 6.02 * smooth(144, 192, p.y);
    return q;
}
void finish(GLB &glb) {
    glb.rig.joints.resize(glb.rig.necklace);
    for (auto &b : glb.rig.joints)
        b.p = fit(b.p);
    materials[metal].name = "Steel";
    for (auto &part : parts) {
        int id = stoi(part.name);
        bool head = id <= 7 || id >= 20;
        auto mapPoint = head ? faceFit : fit;
        for (auto &[m, mesh] : part.primitives) {
            for (auto &key : expressions[id]) {
                for (auto &[i, d] : key.offsets[m]) {
                    V p = mesh.pts.at(i).p;
                    d = mapPoint(p + d) - mapPoint(p);
                }
            }
            for (auto &pt : mesh.pts) {
                pt.p = mapPoint(pt.p);
                if (id == 12 && pt.digit >= 0)
                    pt.bind.x = pt.p.x;
                if (id == 3 || id == 8 || id == 12)
                    pt.c = mul(pt.c, {.979, .955, .94});
                if (id == 17 || id == 18) {
                    double t = dot(pt.c, {.29, .52, .19});
                    pt.c = mix(rgb(0x090b14), rgb(0x575e71), sat((t - 12.) / 83.));
                }
            }
        }
        auto &keys = expressions[id];
        keys.erase(remove_if(keys.begin(), keys.end(),
                             [](const Morph &key) {
                                 return key.name == "surprised" || key.name == "happy" || key.name == "sad" ||
                                        key.name == "relaxed";
                             }),
                   keys.end());
    }
}
} // namespace atelier::driver
int main() {
    using namespace atelier;
    driver::features();
    driver::Voice voice;
    voice.cheeks();
    voice.inside();
    v2::transferNormals();
    driver::shades();
    driver::sweepBack();
    driver::tailor();
    driver::sleeves();
    sort(parts.begin(), parts.end(), [](auto &a, auto &b) { return a.name < b.name; });
    GLB base;
    driver::finish(base);
    base.write(".tmp/base.glb");
}
