#include "glb.h"
#include "eyes.h"
#include "mouth.h"
#include "ears.h"
#include "glasses.h"
#include "hair.h"
#include "jacket.h"
#include "sleeves.h"
#include "hands.h"
#include "trousers.h"
#include "shoes.h"
using namespace atelier;
int main(int argc,char **argv){
    bool vrm=argc==2 && string(argv[1])=="--vrm";
    if(argc!=1&&!vrm)throw runtime_error("Usage: kanamori [--vrm]");
    makeHead();
    makeEyes();
    makeMouth();
    makeEars();
    makeGlasses();
    makeHair();
    makeShirt();
    tailoring::jacket();
    tailoring::sleeves();
    makeHands();
    trousers::make();
    oxford::make();
    sort(parts.begin(),parts.end(),[](const Part& a,const Part& b){return a.name<b.name;});
    GLB().write(vrm?"out/kanamori_v1.vrm":"out/kanamori_v1.glb",vrm);
}
