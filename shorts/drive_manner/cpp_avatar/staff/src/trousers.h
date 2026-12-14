#pragma once
#include "shirt.h"
namespace atelier::trousers {
const Profile seat{
   {447,84,65,-57},{467,86,65,-61.8},{497,96,66,-65},{536,104,69,-74},
   {567,108,68,-77},{593,109,65,-75},{617,110,62,-68}
};
const Profile leg{
   {481,47,64,-56,47},{545,53,67,-73,53},{588,54,66,-72,54},{621,55,62,-66,55},
   {691,52,61,-51,61},{762,48.7,58,-43,66},{834,41.12,51,-39,73.5},
   {864,41.2,51,-37,76},{901,37.66,47,-36,80.1},{950,38.16,42,-42,83.2},
   {1021,36.3,39,-42,86.6},{1079,32.8,38,-36,89.4},{1096,33.4,43,-35,89.8},
   {1114,35.46,45,-37,91.8},{1133,31.05,42,-35,92.2},{1165,30.32,41,-33,94}
};
const Curve vertical{{0,449},{.16,568},{.24,627},{.445,813},{.52,859},{.58,899},{.707,1007},{.86,1093},{1,1161}};
V panel(double u,double y){
    double a=pi*u,b=tau*u-pi*.5,blend=smooth(537,621,y);
    V p=seat.point(a,y,.882),q=leg.point(b,y,.905);
    if(y<=621.)q.x=max(0.,q.x);
    V h=mix(p,q,blend);
    double t=sin(b),f=cos(b);
    double cr=2.25*bell(y,1101-14*t,5.71)-2.54*bell(y,1086-10*t,5.61)+
            2.04*bell(y,875-12*t,6.41)-2.01*bell(y,884-14*t,5.53)+
            1.62*bell(y,620+33*t,7.47);
    h+=V{t,0,f}*(cr*blend*smooth(555,666,y));
    h.z+=(1.73*bell(u,.245,.024)-1.46*bell(u,.751,.031))*smooth(544,681,y);
    h.y-=smooth(1110,1161,y)*(4.46+5.52*t-1.34*f);
    return h;
}
void pants(int s){
    grid(cloth,32,62,[&](double u,double v){
        double a=tau*u-pi*.5,front=cos(a),y=vertical(v);
        V p=panel(u,y);
        V c=mix(rgb(0x181821),rgb(0x3b383e),.63+.16*front+.14*sin(a)-.14*sin(a*3));
        c=mix(c,rgb(0x17131b),.62*bell(u,.032,.102)*smooth(567,724,y)*smooth(922,711,y));
        c=mix(c,rgb(0x191720),.88*smooth(836,801,y)*.61+.37*smooth(587,514,y));
        c=mix(c,rgb(0x242029),.72*smooth(1071,1118,y)*bell(y,1117-14*sin(a),12));
        c=mix(c,rgb(0x241f29),.52*bell(y,873-21*sin(a),11));
        c+=V{5,5,6}*bell(u,.281,.055)*bell(y,957,142);
        return Pt(reflectX(p,s),c);
    },s,{.89,0x1b141a});
    // Pressed centre seams and tapered folds drawn on the cloth itself.
    for(double u:{.249,.5,.75}){
        wire([&](double t){
            double y=mix(501.,1161.,t),a=tau*u-pi*.5;
            return reflectX(panel(u,y)+V{sin(a),0,cos(a)}*.53,s);
        },rgb(u==.5?0x2d252d:0x241b23),.61,72,.16,u==.5?X:Z);
    }
    auto fold=[&](double a,double b,double length,double rise,double width,unsigned color){
        grid(ends,16,3,[&](double u,double v){
            double t=a+length*u;
            double y=b+rise*u+width*(v-.5)*sin(pi*u);
            double rad=t*tau-pi*.5;
            V p=panel(t,y)+V{sin(rad),0,cos(rad)}*1.74;
            return Pt(reflectX(p,s),rgb(color));
        });
    };
    fold(.006,626,.192,-33,13,0x211c22);
    fold(.021,625,.19,65,19,0x241e25);
    fold(.094,649,.089,83,9.7,0x241f26);
    fold(.11,596,.105,-20,6,0x2a2229);
    fold(.298,846,.191,62,15,0x201b22);
    fold(.021,919,.096,-74,14,0x242028);
    fold(.364,984,.083,92,9,0x242027);
    fold(.334,1017,-.066,88,8,0x231d24);
    fold(.044,1128,.219,-45,19,0x211b23);
    fold(.249,1084,.224,21,13,0x241f23);
    fold(.64,886,.17,-47,13,0x271f26);
    fold(.727,1116,.197,-27,22,0x211a22);
    fold(.81,685,.15,46,19,0x211a22);
    wire([&](double t){return reflectX(panel(t,1161.),s);},rgb(0x19161c),.86,32,0,Y);
    grid(cloth,32,3,[&](double u,double v){
        V p=panel(u,1161),q={leg.c(1161),1140,10};
        return Pt(reflectX(mix(p,q,.33*v),s),rgb(0x161317));
    },s);
}
void make(){
    part("17 / Black pressed slacks");
    for(int s:{1,-1}){
        pants(s);
        for(double edge:{0.,1.})wire([&](double t){
            double x=22+42*t;
            V p=seat.point(pi-asin(pow(x/seat.w(523),1/.882)),523.+edge*3-.96*t,.882);
            return reflectX(p-Z*.96,s);
        },rgb(edge==0?0x130f18:0x3d3739),.86,12,.12);
    }
    wire([](double t){return panel(1,470+144*t)-Z*.65;},rgb(0x14131b),.56,30,.11);
}
} // namespace atelier::trousers
