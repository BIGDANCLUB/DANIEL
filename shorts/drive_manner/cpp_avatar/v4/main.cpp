#include "export.h"
#include "../v3/anatomy.h"
#include "../v3/wardrobe.h"
#include "../v3/boots.h"
#include "face.h"
#include "eyes.h"
#include "mouth.h"
#include "hair.h"

using namespace atelier;
int main(int argc, char** argv) {
    bool vrm = argc == 2 && string(argv[1]) == "--vrm";
    if (argc != 1 && !vrm)
        throw runtime_error("Usage: minase_v4 [--vrm]");
    v4::hairAndInk();
    v4::headAndSkin();
    v4::eyes();
    v4::transferNormals();
    v4::mouth();
    makeEars();
    makeBody();
    makeClothes();
    makeBoots();
    v4::neckShadow();
    sort(parts.begin(), parts.end(), [](const Part& a, const Part& b) { return a.name < b.name; });
    v4::Writer().save(vrm, materials.at(complexion).texture);
}
