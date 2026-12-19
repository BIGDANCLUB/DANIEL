#include "../src/glb.h"
#include "eyes.h"
#include "mouth.h"
#include "hair.h"
#include "../src/ears.h"
#include "../src/glasses.h"
#include "../src/jacket.h"
#include "../src/sleeves.h"
#include "../src/hands.h"
#include "../src/trousers.h"
#include "../src/shoes.h"
#include "export.h"

int main(int argc, char** argv) {
    using namespace atelier;
    bool vrm = argc == 2 && string(argv[1]) == "--vrm";
    if (argc != 1 && !vrm)
        throw runtime_error("Usage: kanamori_v2 [--vrm]");
    v2::face();
    v2::eyes();
    v2::mouth();
    v2::transferNormals();
    makeEars();
    makeGlasses();
    v2::hairAndInk();
    makeShirt();
    tailoring::jacket();
    tailoring::sleeves();
    makeHands();
    trousers::make();
    oxford::make();
    sort(parts.begin(), parts.end(), [](const Part& a, const Part& b) { return a.name < b.name; });
    v2::Writer().save(vrm);
}
