#include "export.h"
#include "eyes.h"
#include "lips.h"
#include "shades.h"
#include "top.h"
#include "hoodie.h"
#include "sleeves.h"
#include "groom.h"
#include "portrait.h"
#include "detail.h"
#include "tailor.h"

using namespace atelier;
using namespace atelier::kirara;
int main() {
    materials[hair].name = "Milk tea";
    materials[leather].name = "Platform sole";
    face();
    eyes();
    mouth();
    ears();
    Comb comb;
    comb.roots();
    comb.parting();
    comb.bun();
    comb.curls();
    shades();
    top();
    Jacket().make();
    Sleeves().make();
    hands();
    portrait();
    cosmetics();
    sewing();
    Model().save();
}
