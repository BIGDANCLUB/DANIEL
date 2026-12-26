#include "props.h"
#include "effects.h"
#include "export.h"
#include "eyes.h"
#include "lips.h"
#include "hair.h"
#include "body.h"
#include "sleeves.h"
using namespace atelier;
using namespace atelier::tokuda;
int main() {
    materials[hair].name = "Chestnut perm";
    materials[leather].name = "Slip-ons";
    face();
    eyes();
    mouth();
    skinNormals();
    ears();
    effects();
    perm();
    top();
    Sleeves().make();
    hands();
    trousers();
    shoes();
    goods();
    Model().save();
}
