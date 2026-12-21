#include "export.h"
#include "eyes.h"
#include "lips.h"
#include "hair.h"
#include "shades.h"
#include "top.h"
#include "hoodie.h"
#include "sleeves.h"
#include "denim.h"
#include "shoes.h"
#include "phone.h"
using namespace atelier;
using namespace atelier::kirara;
int main() {
    materials[hair].name = "Milk tea";
    materials[leather].name = "Platform sole";
    face();
    eyes();
    mouth();
    skinNormals();
    ears();
    Comb comb;
    comb.roots();
    comb.bun();
    comb.curls();
    shades();
    top();
    Jacket().make();
    Sleeves().make();
    hands();
    phone();
    Summer denimShorts;
    denimShorts.belt();
    denimShorts.pair();
    footwear();
    Model().save();
}
