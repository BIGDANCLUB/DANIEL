#include "../kanamori/src/glb.h"
#include "../kanamori/v2/eyes.h"
#include "../kanamori/v2/mouth.h"
#include "../kanamori/v2/hair.h"
#include "../kanamori/src/ears.h"
#include "../kanamori/src/glasses.h"
#include "../kanamori/src/jacket.h"
#include "../kanamori/src/sleeves.h"
#include "../kanamori/src/hands.h"
#include "../kanamori/src/trousers.h"
#include "../kanamori/src/shoes.h"
#include ".tmp/export.h"
#include "detail.h"
#include "portrait.h"
#include "groom.h"
#include "tailor.h"

int main() {
    using namespace atelier;
    v2::face();
    beard();
    v2::eyes();
    v2::mouth();
    makeEars();
    makeGlasses();
    neck();
    neckFolds();
    portrait();
    expressionPaint();
    groom();
    shirtBody();
    chain();
    tailoring::jacket();
    tailoringDetails(parts.back());
    tailoring::sleeves();
    makeHands();
    trousers::make();
    oxford::make();
    tailor();
    sort(parts.begin(), parts.end(), [](auto &a, auto &b) { return a.name < b.name; });
    v2::Writer().save(true);
}
