#include "../../v5eye/finish.h"
#include "../../v5eye/face.h"
#include "../../v5eye/eyes.h"
#include "../../v5eye/mouth.h"
#include "../../v5eye/hair.h"
#include "export.h"
#include "junction.h"
#include "repairs.h"

using namespace atelier;
int main(int argc,char **argv) {
    // Recreate approved A. The other switches from the trial never apply here.
    for(auto key:{"CHIN","WIDE","FLAT","CENTRE"}) unsetenv(key);
    setenv("EYE","0.9",1);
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
    sort(parts.begin(),parts.end(),[](const Part &a,const Part &b){return a.name<b.name;});

    // Keep the approved geometry, UVs, lighting normals and morph bindings.
    // Corrections are local and can be inspected independently of generation.
    face_a::neckAndSkin();
    face_a::repairs();
    face_a::Writer().saveFace(argc==2 && string(argv[1])=="--draft");
}
