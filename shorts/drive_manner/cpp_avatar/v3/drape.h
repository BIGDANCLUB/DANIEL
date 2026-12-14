#pragma once
#include "morph.h"

namespace atelier {
// Seated cloth is cut from the same UV panels. Front and back advance at
// different rates over the lap. Side fabric gathers near the cushion edge.
V seatedPanel(double u,double v,V hanging){
    static const Curve frontY{{0,371},{.042,384.8},{.097,396},{.15,396.3},{.25,390.4},{.42,382.1},
        {.54,381.3},{.63,387.3},{.71,409.1},{.80,454.6},{.902,509.6},{1,558.1}};
    static const Curve frontZ{{0,63.1},{.042,68.3},{.097,80.4},{.15,101},{.25,143},{.42,220},
        {.54,267.1},{.63,299.3},{.71,316.4},{.80,337.5},{.902,363.6},{1,391.2}};
    static const Curve backY{{0,371},{.091,404.1},{.151,430.2},{.231,458.7},{.301,480.3},{.409,487.39},
        {.579,487.4},{.685,481.4},{.751,471.6},{.818,486.3},{.908,535.7},{1,574.6}};
    static const Curve backZ{{0,-26},{.091,-50.2},{.151,-59.9},{.231,-62.6},{.301,-51.1},{.409,4.4},
        {.579,116},{.685,186.9},{.751,220.5},{.818,238.5},{.908,257.8},{1,270.8}};
    static const Curve width{{0,50.7},{.073,67.4},{.161,84.4},{.231,93.3},{.38,102.4},
        {.578,108.6},{.693,111.4},{.837,118.5},{1,122.8}};
    double a=tau*u,c=cos(a),s=sin(a);
    double lower=smooth(.63,.974,v),lap=smooth(.05,.19,v)*smooth(.87,.67,v);
    double r=spow(c,1.-.54*smooth(.064,.275,v)+.185*lower);
    double t=.5+.5*r;
    double f=14*u-.16+.06*sin(3*a+.6)+.038*sin(5*a-.76)*(v-.5);
    double valley=f-round(f);
    double flute=bell(valley,0,.102),crest=1.6-6.1*flute;
    double b=bell(abs(s),.453,.207);
    double pinch=1.46*sin(3*a+v*42.)*bell(v,.16,.10);
    double x=width(v)*spow(s,1-.078*lap)+s*crest*(.84+lower*.52)+s*pinch;
    double z=mix(backZ(v),frontZ(v),t);
    double y=mix(backY(v),frontY(v),t);
    double front=smooth(-.03,.66,c),back=smooth(.1,-.62,c);
    double slope=v-.069*abs(s)-.017*sin(2.*a);
    double wrinkle=2.36*sin(77*slope+1.28)*bell(slope,.164,.067)
                  +1.77*sin(57*slope-.7)*bell(slope,.59,.091);
    double knee=v-.552-.18*sq(abs(s)-.45);
    y-=front*6.65*bell(v,.147,.128);
    y+=front*(wrinkle+lap*(2.44*bell(s,0,.19)-b*3.6-.74*crest));
    y+=back*lap*(crest*.125-.42);
    y+=smooth(.65,1,abs(s))*(bell(v,.37,.19)*8.4+4.6*sin(9.8*a)*lower);
    x+=s*(.6*wrinkle-2.5*bell(knee,.067,.023)*sq(s));
    z+=c*(crest*(.49+.93*lower)+.53*wrinkle);
    // A few broad folds stretch across the kneecaps before dropping into flutes.
    z+=front*(2.1*b*bell(v,.68,.085)-1.26*bell(s,0,.17)*lap+sin(34*slope)*bell(v,.837,.10));
    y+=smooth(.82,1,v)*(4.9*cos(6*a+.37)+4.11*cos(3*a-.78)-3.41*flute);
    return mix(hanging,V{x,y,z},smooth(.005,.066,v));
}
// Sample the two surfaces with identical topology including the return edge,
// lining and inverted ink hull. Export the difference as one shared key.
void clothGrid(int mat,int nu,int nv,function<Pt(double,double,bool)> sample,int winding,Line line={}){
    map<int,int> start;
    for(auto& [m,g]:parts.back().primitives)start[m]=g.pts.size();
    grid(mat,nu,nv,[&](double u,double v){return sample(u,v,false);},winding,line,true);
    part("seat sample");
    grid(mat,nu,nv,[&](double u,double v){return sample(u,v,true);},winding,line,true);
    Part target=move(parts.back());parts.pop_back();
    auto& keys=expressions[16];
    if(keys.empty())keys.push_back({"seatDrape",{}});
    for(auto& [m,g]:target.primitives){
        auto& pts=parts.back().primitives[m].pts;
        for(int i=0;i<int(g.pts.size());i++){
            int j=start[m]+i;
            V d=g.pts[i].p-pts[j].p;
            if(len(d)>.00001)keys.front().offsets[m][j]=d;
        }
    }
}
}
