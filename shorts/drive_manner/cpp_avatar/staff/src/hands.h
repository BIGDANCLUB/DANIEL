#pragma once
#include "rig.h"
#include "paint.h"
namespace atelier {
V skinTone(V n){
    double light=.51+.28*n.z-.36*n.y;
    return mix(rgb(0xebac92),rgb(0xffe0cb),sat(light));
}
void palm(int s){
    static Curve thick{{429,16},{445,15.5},{461,15.41},{474,16.57},{489,17.3},{503,14.73},{517,11.46},{523,8.68},{526,3.1}};
    static Curve breadth{{429,21},{443,21.33},{461,21.88},{474,24.3},{490,28.2},{503,28.54},{515,27.33},{521,25.7},{526,21.2}};
    grid(skin,24,19,[&](double u,double v){
        double a=tau*u,b=cos(a);
        double x=429+97*v;
        double y=269.86+1.26*bell(x,488,19)-.8*smooth(492,519,x);
        V p{x,y-thick(x)*spow(sin(a),.68),axisZ+breadth(x)*spow(b,.83)};
        p.y+=.94*bell(p.z,5,14)*bell(x,505,18);
        p.x-=smooth(500,526,x)*(2.24+2.71*b*b-1.42*b+2*smooth(-.51,-1,b));
        V c=skinTone({0,-sin(a),b});
        c=mix(c,rgb(0xc37d65),.41*smooth(475,441,x));
        c=mix(c,rgb(0xeaa084),.38*bell(x,520,11));
        return Pt(reflectX(p,s),c);
    },s,{.66,0x734436},true);
    // Tuck the edge of the palm into the four finger roots.
    grid(skin,24,4,[&](double u,double v){
        double a=tau*u,b=cos(a);
        V p{526-(2.24+2.71*b*b-1.42*b+2*smooth(-.51,-1,b)),269.06-3.1*spow(sin(a),.68),axisZ+21.2*spow(b,.83)};
        return Pt(reflectX(mix(p,V{519.6,269,-8},.998*v),s),rgb(0xe8a186));
    },s,{},true);
    for(int k=0;k<5;k++){
        activeDigit=k;
        double r=array<double,5>{7.03,7.12,6.55,5.86,8.49}[k];
        V m=rawDigitPoint(k,0),a=rawDigitPoint(k,1),b=rawDigitPoint(k,2),tip=rawDigitPoint(k,3);
        V root=m-V{14,0,0};
        if(k==4)root={470,274,.5};
        vector<V> path={root,m,mix(m,a,.56),a,b,mix(b,tip,.69),tip};
        for(auto &p:path)p=reflectX(p,s);
        auto center=[&](double t){return spline(path,t);};
        auto radius=[&](double t){
            static Curve shape{{0,.78},{.16,1.06},{.3,.985},{.49,1.009},{.58,.913},{.67,.939},{.77,.861},{.86,.81},{.931,.61},{.985,.29},{1,.011}};
            return r*shape(t)*(1+(k==4?.34:.07)*bell(t,.224,.21));
        };
        sweep(skin,12,19,center,radius,[&](V n,double t){
            V c=skinTone(n);
            c=mix(c,rgb(0xe5997d),.27*bell(t,.48,.058)+.36*smooth(.67,1,t));
            return c;
        },Z,.952,{.468,0x794834});
        V outward=k==4?unit(V{0,-.202,.979}):-Y;
        grid(ends,16,4,[&](double u,double v){
            double arc=u*tau,t=.793+.107*v*spow(cos(arc),.68);
            V along=unit(center(t+.001)-center(t-.001));
            V q=unit(cross(outward,along)),n=unit(cross(along,q));
            double f=v*.57*spow(sin(arc),.76);
            V p=center(t)+(n*(1.042-.51*f*f)+q*f)*radius(t);
            V c=mix(rgb(0xffc3a4),rgb(0xffdfbf),.32+.62*smooth(.81,.94,t));
            return Pt(p,mix(c,rgb(0xbf7c67),.65*smooth(.79,.998,v)));
        });
        // A short line above the intermediate joint.
        wire([&](double t){
            double theta=.69*(t-.5);
            V p=center(.511-.018*sin(pi*t));
            return p+V{0,-cos(theta),sin(theta)}*(r+.19);
        },rgb(0xce8063),.34,8,.98,X);
        activeDigit=-1;
    }
}
void makeHands(){
    part("12 / Palms and fingers");
    for(int s:{1,-1})palm(s);
    for(auto& [mat,m]:parts.back().primitives)for(auto& v:m.pts){
        v.p=handPoint(v.p);
        v.bind=handPoint(v.bind);
    }
}
} // namespace atelier
