#pragma once
#include "mesh.h"
namespace atelier {
double rnd(int i){
    uint32_t n=i*2654435761U;n^=n>>16;n*=0x7feb352dU;n^=n>>15;
    return double(n&0xffff)/65535.;
}
double noise(double t){
    int j=int(floor(t));
    return mix(rnd(j),rnd(j+1),smooth(0,1,t-j));
}
void wire(Path path,V c,double r,int steps=12,double taper=0,V guide=Z,int mat=detail){
    sweep(mat,5,steps,path,[&](double t){return r*(1-taper*sq(2*t-1));},[&](V,double){return c;},guide);
}
V reflectX(V p,int s){p.x*=s;return p;}
} // namespace atelier
