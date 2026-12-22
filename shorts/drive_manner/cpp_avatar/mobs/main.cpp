// One process per driver. All dimensions before export are in staff drawing units.
#include "../staff/src/glb.h"
#include "../staff/src/ears.h"
#include "../staff/src/hands.h"
#include "../staff/src/sleeves.h"
#include "../staff/src/shoes.h"
#include "../staff/src/trousers.h"
#include "../staff/src/hair.h"
#include "../staff/v2/eyes.h"
#include "../staff/v2/mouth.h"

namespace atelier::drivers {
int driver;
double choose(double one, double two, double three) {
    return driver == 1 ? one : driver == 2 ? two : three;
}
V palette(unsigned a, unsigned b, unsigned c) {
    return rgb(driver == 1 ? a : driver == 2 ? b : c);
}
} // namespace atelier::drivers
#include "cut.h"
#include "eyes.h"
#include "portrait.h"
#include "clothes.h"

using namespace atelier;
int main(int argc, char** argv) {
    if (argc != 2 || (drivers::driver = stoi(argv[1])) < 1 || drivers::driver > 3)
        throw runtime_error("Choose a driver 1, 2 or 3");
    drivers::haircut();
    v2::headAndSkin();
    makeEars();
    drivers::eyes();
    v2::transferNormals();
    drivers::lips();
    drivers::accents();
    drivers::sculpt();
    drivers::clothes();
    makeHands();
    trousers::make();
    oxford::make();
    drivers::finishBody();
    sort(parts.begin(), parts.end(), [](const Part& a,const Part& b){return a.name < b.name;});
    GLB().write(".tmp/base.vrm",true);
}
