#include "glb.h"
#include "features.h"
#include "ears.h"
#include "lips.h"
#include "hands.h"
#include "uniform.h"
using namespace atelier;
int main(int argc, char **argv) {
    bool vrm = argc == 2 && string(argv[1]) == "--vrm";
    if (argc != 1 && !vrm)
        throw runtime_error("Usage: police [--vrm]");
    dress::crop();
    dress::cap();
    makeHead();
    makeEyes();
    makeEars();
    makeMouth();
    dress::ageLines();
    tailor::shirt();
    tailor::sleeves();
    makeHands();
    trousers::make();
    oxford::make();
    dress::recolour();
    dress::vest();
    sort(parts.begin(), parts.end(), [](const Part &a, const Part &b) { return a.name < b.name; });
    GLB().write(vrm ? "out/police_v1.vrm" : "out/police_v1.glb", vrm);
}
