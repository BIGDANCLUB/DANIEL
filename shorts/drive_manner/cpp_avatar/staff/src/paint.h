#pragma once
#include "mesh.h"
namespace atelier {
const V soot=rgb(0x241a21), bronze=rgb(0x683927), cream=rgb(0xffedcd);
const Line cocoa(.78,0x593229), edge(1.05,0x20151d);
double rnd(int i){
    uint32_t n=i*2654435761U;n^=n>>16;n*=0x7feb352dU;n^=n>>15;
    return double(n&0xffff)/65535.;
}
double noise(double t){
    int j=int(floor(t));
    return mix(rnd(j),rnd(j+1),smooth(0,1,t-j));
}
V honey(double k){
    static vector<V> c{rgb(0x744021),rgb(0xb9732e),rgb(0xffdc7d),rgb(0xfff4bf),rgb(0xd69647),
        rgb(0x804822),rgb(0xffcf69),rgb(0xfff6cc),rgb(0xbb803d),rgb(0x744021)};
    return spline(c,k-floor(k));
}
V gild(V n,double t=0){
    return honey(.21+.32*n.x-.265*n.y+.095*n.z+.16*sin(4*t))+white*(.17*pow(abs(dot(n,unit({-.3,-1,.6}))),16));
}
void gilt(Path line,double r,V normal=Z,int segments=20,double rim=.16){
    sweep(metal,8,segments,line,[&](double){return r;},[](V n,double t){return gild(n,t);},normal,1,{rim,0x643822});
}
void wire(Path path,V c,double r,int steps=12,double taper=0,V guide=Z,int mat=detail){
    sweep(mat,5,steps,path,[&](double t){return r*(1-taper*sq(2*t-1));},[&](V,double){return c;},guide);
}
V reflectX(V p,int s){p.x*=s;return p;}
} // namespace atelier
