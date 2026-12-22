#include "export.h"
#include "finish.h"
#include "face.h"
#include "eyes.h"
#include "mouth.h"
#include "hair.h"

using namespace atelier;
int main(int argc, char **argv) {
    bool vrm = argc == 2 && string(argv[1]) == "--vrm";
    if (argc != 1 && !vrm)
        throw runtime_error("Usage: minase_v5 [--vrm]");
    v5::hairAndInk();
    v5::headAndSkin();
    v5::eyes();
    v5::transferNormals();
    v5::mouth();
    v5::proportions();
    makeEars();
    makeBody();
    makeClothes();
    makeBoots();
    v5::finish();
    v5::neckShadow();
    v5::skinPalette();
    v5::variant();
    sort(parts.begin(), parts.end(), [](const Part &a, const Part &b) { return a.name < b.name; });
    v5::Writer().save(vrm, materials.at(complexion).texture);
}
