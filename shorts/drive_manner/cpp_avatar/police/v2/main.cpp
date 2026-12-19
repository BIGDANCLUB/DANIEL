#include "../src/glb.h"
#include "../src/ears.h"
#include "hands.h"
#include "../src/uniform.h"
#include "hair.h"
#include "face.h"
#include "eyes.h"
#include "mouth.h"

using namespace atelier;

int main(int argc, char **argv) {
    bool vrm = argc == 2 && string(argv[1]) == "--vrm";
    if (argc != 1 && !vrm)
        throw runtime_error("Usage: police [--vrm]");

    v2::crop();
    dress::cap();
    v2::face();
    v2::eyes();
    v2::transferNormals();
    makeEars();
    v2::mouth();
    v2::creases();
    tailor::shirt();
    tailor::sleeves();
    makeHands();
    trousers::make();
    oxford::make();
    dress::recolour();
    dress::vest();
    v2::paintHair();
    sort(parts.begin(), parts.end(), [](const Part &a, const Part &b) { return a.name < b.name; });
    GLB().write(vrm ? ".tmp/police.vrm" : ".tmp/police.glb", vrm);
}
