#include "footwear.h"
#include "skirt.h"
#include "writer.h"
using namespace atelier;
int main(int argc,char**argv){
    bool temporary=argc==1;
    if(!temporary&&(argc!=2||string(argv[1])!="--lower-neck"))throw runtime_error("body [--lower-neck]");
    body::rest.init(body::skeleton,true);
    body::Source base;
    body::Retarget fit(base);
    body::Surface surface(base,fit);
    body::merinoMap();
    body::tailor(surface,temporary);
    body::waistband();
    body::makeSkirt();
    for(int s:{-1,1})body::Last(s,fit).make();
    body::atlas();
    body::Export().writeBody();
}
