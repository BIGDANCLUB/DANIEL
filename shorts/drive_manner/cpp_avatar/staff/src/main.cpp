#include "glb.h"
#include "hair.h"
#include "features.h"
#include "lips.h"
#include "ears.h"
#include "hands.h"
#include "sleeves.h"
#include "shoes.h"
#include "trousers.h"
#include "apron.h"
using namespace atelier;
int main(int argc,char **argv){
    bool vrm=argc==2 && string(argv[1])=="--vrm";
    if(argc!=1&&!vrm)throw runtime_error("Usage: staff [--vrm]");
    makeHair();
    makeHead();
    makeEars();
    makeEyes();
    makeMouth();
    tailor::shirt();
    tailor::sleeves();
    makeHands();
    trousers::make();
    apron::make();
    oxford::make();
    sort(parts.begin(),parts.end(),[](const Part& a,const Part& b){return a.name<b.name;});
    GLB().write(vrm?"out/staff_v1.vrm":"out/staff_v1.glb",vrm);
}
