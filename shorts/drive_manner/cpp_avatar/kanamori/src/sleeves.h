#pragma once
#include "jacket.h"
namespace atelier::tailoring {
const Curve height{{89,2},{106,34},{128,55},{146,61},{161,60.7},{179,57},{191,54.3},
    {224,48},{261,44},{289,43},{302,44},{313,41.67},{327,42.1},{378,39.17},{436,37.5}};
const Curve depth{{89,2},{116,44},{145,66},{158,66},{191,61},{237,52},{288,46},{306,43.51},
    {322,45.1},{368,43.3},{437,40.1}};
V sleeveAt(double a,double x,double offset=0){
    double t=sin(a),f=cos(a);
    double r=1.82*bell(x,185-9*t,5.1)+1.92*bell(x,226-17*t,6.6)-2.17*bell(x,223-17*t,4.2)
           +1.91*bell(x,289-10*t,7.8)-2.71*bell(x,298-9*t,5.2)+1.87*bell(x,314-16*t,7.5);
    double y0=274+3.85*bell(x,187,54)-4*smooth(301,431,x);
    V p{x,y0-(height(x)+r+offset)*spow(t,.925),axisZ+(depth(x)+r+offset)*spow(f,.925)};
    p.x+=2.51*t*smooth(406,436,x);
    return p;
}
void sleeve(int s){
    grid(ruby,28,51,[&](double u,double v){
        double x=mix(89.,433.,v),a=u*tau-pi*.5;
        V p=sleeveAt(a,x);
        double t=sin(a);
        double w=x-13*t;
        double l=.64+.23*t+.095*cos(4*a)-.23*smooth(213,125,x);
        l-=.43*bell(x,181-9*t,4.2)+.32*bell(x,218-17*t,5.4)+.31*bell(x,297-9*t,5.6)
             +.25*bell(w,345,7.4)*smooth(.34,-.67,t);
        l-=.52*bell(x,201-22*t,4.8)+.48*bell(x,267-31*t,5.8)*smooth(.83,-.42,t)
           +.36*bell(x,316+21*t,5.)*.5;
        double spec=1.12*bell(t,.39+.07*sin(.04*x),.192)*(.74*bell(x,276,51)+.92*bell(x,388,61)+.39*bell(x,193,21))
               +.53*bell(t,.9,.078)+.23*sq(sin(.051*w+3*a));
        double circumference=2*pi*(.5*(height(x)+depth(x)))*1.022;
        return Pt(reflectX(p,s),sheen(l,spec),p.x/89.,(u-.5)*circumference/105.);
    },s,piping);
    auto contour=[&](double x,double r,unsigned col){
        wire([&](double t){return reflectX(sleeveAt(t*tau,x,.37),s);},rgb(col),r,40,0,X);
    };
    contour(155,1.04,0x37121a);
    contour(159,.53,0xd24450);
    contour(432,1.25,0x27121a);
    contour(425,.62,0x5b1620);
    for(int i=0;i<3;i++){
        V p=sleeveAt(-.561,389+i*13.44,1.3);
        button(reflectX(p,s),5.62,s);
    }
    // Close the sleeve and finish the visible shirt cuff with a turned edge.
    grid(cloth,22,6,[&](double u,double v){
        double a=u*tau;
        V p=sleeveAt(a,433);
        V d=p-V{433,axisY,axisZ};
        double taper=1-.06*smooth(.29,.43,v);
        V q=V{mix(419.,440.,v),axisY,axisZ}+d*(.825*taper);
        return Pt(reflectX(q,s),mix(rgb(0x17131a),rgb(0x3a3237),.56+.37*sin(a)));
    },s,jet,true);
    for(bool cuff:{false,true}){
        grid(cloth,28,2,[&](double u,double v){
            V p=sleeveAt(u*tau,433);
            V q=p-V{433,axisY,axisZ};
            V c={cuff?440.:433.,axisY,axisZ};
            return Pt(reflectX(c+q*((cuff?.775:1.)*(1-v*.998)),s),rgb(0x23151b));
        },s,{},true);
    }
}
void sleeves(){
    part("11 / Tailored sleeves and shirt cuffs");
    for(int s:{1,-1})sleeve(s);
}
} // namespace atelier::tailoring
