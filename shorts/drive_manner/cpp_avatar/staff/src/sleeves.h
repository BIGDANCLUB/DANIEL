#pragma once
#include "shirt.h"
namespace atelier::tailor {
const Curve width{{84,37},{110,47.7},{132,46.65},{154,42.13},{198,37.68},{234,34.26},
        {249,35.8},{263,31.45},{273,33.49},{293,31.64},{325,32.3},
        {352,30.91},{369,28.9},{380,28.6},{396,23.8},{405,21.35}};
const Curve crease{{0,84},{.11,125},{.29,185},{.45,241},{.56,268},{.77,349},{.93,389},{1,405}};
V sleevePoint(double x,double a,double d=0){
    double f=cos(a),b=-sin(a);
    double r=width(x)+d,rise=1.7*bell(x,271,64);
    double diagonal=x-31*b;
    r+=2.94*bell(diagonal,194,9.)-2.34*bell(diagonal,208,9.4);
    r+=2.32*bell(x-14.5*b,255,6.4)-1.77*bell(x-13*b,265,4.4);
    r+=2.03*bell(x+19*b,374,8.3)-2.09*bell(x+19*b,384,5.3);
    r+=1.13*cos(6*a+.07*x)*bell(x,380,37);
    V p{x,axisY+rise+r*b,axisZ+f*r*(1.02-.068*smooth(133,244,x))};
    p.y-=1.45*sin((x-113)*pi/230.);
    return p;
}
void sleeve(int sign){
    auto place=[&](V p){return reflectX(p,sign);};
    grid(cloth,40,74,[&](double u,double v){
        double a=tau*u,x=crease(v),b=-sin(a);
        double l=bell(x-b*31,201,7)*.72+bell(x-b*13,264,4.2)*.76+bell(x+b*19,384,5.75)*.58;
        V c=mix(ivory,shade,.24+.23*b+.1*cos(a*4-.04*x));
        c=mix(c,rgb(0xc6bbc3),.42*smooth(.46,.97,b)+.41*l);
        c=mix(c,rgb(0xc0b6c0),.66*smooth(182,98,x)*smooth(.14,.96,b));
        return Pt(place(sleevePoint(x,a)),c);
    },sign,hem,true);
    // Sharp, tapered patches on both sides of the soft cotton creases.
    auto fold=[&](double x,double length,double a,double drift,double w,unsigned color){
        grid(ends,22,3,[&](double u,double v){
            double angle=a+drift*u+(v-.5)*w*sin(pi*u);
            V p=sleevePoint(x+length*u,angle,.89);
            return Pt(place(p),rgb(color));
        });
    };
    fold(127,51,4.92,1.74,.165,0xe0d9de);
    fold(140,56,-.28,1.56,.11,0xe3dce2);
    fold(164,74,-1.32,2.11,.153,0xd9d2d8);
    fold(203,48,-1.37,.81,.134,0xe6dfe4);
    fold(228,43,-1.23,1.45,.22,0xdad3da);
    fold(276,29,-1.22,1.26,.19,0xdad3d9);
    fold(321,66,-.52,.48,.18,0xe4dee2);
    fold(350,44,-.03,-.48,.18,0xded6dd);
    fold(309,66,2.22,1.95,.156,0xe5dfe2);
    fold(167,68,4.31,-2.15,.132,0xddd6da);
    fold(244,42,4.12,-1.3,.17,0xd7cfd4);
    wire([&](double t){return place(sleevePoint(115.5+4.14*cos(t*tau),t*tau,.82));},rgb(0xb6acb5),.53,60,0,X);
    auto cuff=[&](double t,double v){
        double a=t*tau;
        return place({393+31*v,axisY-(22.61-1.55*v)*spow(sin(a),.88),axisZ+(26.74-v)*spow(cos(a),.84)});
    };
    grid(ends,36,7,[&](double u,double v){
        V c=mix(ivory,rgb(0xd5cbd1),.46-.32*sin(tau*u)+.12*v);
        return Pt(cuff(u,v),c);
    },sign,{.56,0x695c66},true);
    for(double v:{0.,1.})wire([&](double t){return cuff(t,v);},rgb(0x8b808a),.52,48,0,X);
    grid(ends,36,4,[&](double u,double v){
        V p=cuff(u,1.);
        return Pt(mix(p,V{sign*422.,axisY,axisZ},.48*v),rgb(0xc7b9be));
    },sign);
    V p=cuff(.829,.555);
    ell(metal,p,{3.13,2.69,2.92},pearl,15,8,{.41,0x9e9399});
}
void sleeves(){
    part("11 / Sleeves and cuffs");
    for(int s:{1,-1})sleeve(s);
}
} // namespace atelier::tailor
