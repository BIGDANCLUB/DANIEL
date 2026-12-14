#include "glb.h"
#include "portrait.h"
#include "lips.h"
#include "hair.h"
#include "anatomy.h"
#include "wardrobe.h"
#include "boots.h"
using namespace atelier;

int main(int argc,char** argv){
    bool vrm=argc==2 && string(argv[1])=="--vrm";
    if(argc!=1&&!vrm)throw runtime_error("Usage: minase_v3 [--vrm]");
    makeHair();
    makeHead();
    makeEyes();
    makeMouth();
    makeEars();
    makeBody();
    makeClothes();
    makeBoots();
    sort(parts.begin(),parts.end(),[](const Part& a,const Part& b){return a.name<b.name;});
    GLB().write(vrm?"out/minase_v3.vrm":"out/minase_v3.glb",vrm);
}
