#include "../../v5/finish.h"
#include "export.h"
#include "sculpt.h"
#include "eyes.h"
#include "mouth.h"
#include "ears.h"
#include "hair.h"

namespace atelier::face {
// Only the trial assembly calls this function. Leave the original v5
// shoulders, clothes, hands and shoes as they were. End the old neck
// inside the high collar, where the upper neck continues behind it.
void temporaryBody() {
    vector<Part> upper;
    upper.swap(parts);
    makeBody();
    makeClothes();
    makeBoots();
    v5::finish();
    v5::skinPalette();
    for (auto &p : parts) if (stoi(p.name)==8) {
        for (auto &[mat,m]:p.primitives){
            size_t k=0;
            for (size_t i=0;i<m.idx.size();i+=3) {
                bool remove=true;
                for (int j=0;j<3;j++) {
                    V q=m.pts[m.idx[i+j]].bind;
                    if(q.y>169.+5.55*cos(atan2(q.x,q.z+5.5)))remove=false;
                }
                if(!remove)for(int j=0;j<3;j++)m.idx[k++]=m.idx[i+j];
            }
            m.idx.resize(k);
        }
    }
    for(auto &section:upper)parts.push_back(move(section));
}
}
int main(int argc, char **argv) {
    using namespace atelier;
    face::haircut();
    face::paintSkin();
    face::makeFace();
    face::makeEyes();
    face::makeMouth();
    face::auricles();
    face::temporaryBody();
    sort(parts.begin(),parts.end(),[](auto &a,auto &b){return a.name<b.name;});
    face::Writer().saveFace(argc==2 && string(argv[1])=="--draft");
}
