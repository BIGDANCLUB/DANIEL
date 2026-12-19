// Keep v1's rig, uniform, poses, animation samplers and binary writer.
#include "../src/glb.h"
#include "../src/ears.h"
#include "../src/hands.h"
#include "../src/sleeves.h"
#include "../src/shoes.h"
#include "../src/trousers.h"
#include "../src/apron.h"
#include "hair.h"
#include "face.h"
#include "eyes.h"
#include "mouth.h"

using namespace atelier;
int main(int argc, char** argv) {
    bool vrm = argc == 2 && string(argv[1]) == "--vrm";
    if (argc != 1 && !vrm) throw runtime_error("Usage: staff_v2 [--vrm]");
    v2::hairAndInk();
    v2::headAndSkin();
    makeEars();
    v2::eyes();
    v2::transferNormals();
    v2::mouth();
    tailor::shirt();
    tailor::sleeves();
    makeHands();
    trousers::make();
    apron::make();
    oxford::make();
    sort(parts.begin(), parts.end(), [](const Part& a, const Part& b) { return a.name < b.name; });
    GLB().write(vrm ? ".tmp/base.vrm" : ".tmp/base.glb", vrm);
}
