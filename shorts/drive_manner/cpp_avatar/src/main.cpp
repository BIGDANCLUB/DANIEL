#include "glb.h"
#include "portrait.h"
#include "hair.h"
#include "anatomy.h"
#include "wardrobe.h"
#include "boots.h"
using namespace atelier;

int main(){
    makeHair();
    makeHead();
    makeEars();
    makeBody();
    makeClothes();
    makeBoots();
    sort(parts.begin(),parts.end(),[](const Part& a,const Part& b){return a.name<b.name;});
    GLB().write("out/minase_v1.glb");
}
