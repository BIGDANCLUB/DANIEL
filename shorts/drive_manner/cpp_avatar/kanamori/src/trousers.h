#pragma once
#include "shirt.h"
namespace atelier::trousers {
const Profile seat{
    {532,135,126,-54},{548,137,129,-56},{565,140,129,-58},{594,150,126,-60},
    {625,156,121,-58},{657,156,114,-51},{685,156,109,-47},{695,155,106,-43}
};
const Profile leg{
    {562,73,129,-56,73},{628,78,121,-55,78},{677,78,109,-46,78},{695,77.5,107,-43,77.5},
    {743,70,97,-35,82},{796,60.5,87,-33,86},{832,53,82,-31,91},
    {849,55.3,83,-35,94},{861,55.7,80,-34,94.3},{879,49.9,74,-31,96.96},
    {897,51.6,70,-35,100.7},{948,50.64,67,-40,104},{982,48.9,63,-39,105.6},
    {1033,44.45,60,-36,108.6},{1083,40,55,-33,110.4},{1099,44.38,58,-36,111.63},
    {1113,42.5,57,-34,113.1},{1131,39.88,55,-34,114.31},{1158,39.56,56,-33,115.3}
};
const Curve vertical{{0,544},{.16,625},{.294,696},{.426,813},{.52,859},{.58,899},{.707,1007},{.86,1093},{1,1155}};
// Shorten the waistband under each overlapping forepart, including
// the return of the belt. This gives the thigh space as the hip bends.
V waist(V p){
    p.z-=18.5*smooth(47,99,abs(p.x))*smooth(16,77,p.z)*smooth(655,571,p.y);
    return p;
}
V panel(double u,double y){
    double a=pi*u,b=tau*u-pi*.5,blend=smooth(582,695,y);
    V p=seat.point(a,y,.882),q=leg.point(b,y,.905);
    if(y<=695.)q.x=max(0.,q.x);
    V h=mix(p,q,blend);
    double t=sin(b),f=cos(b);
    double cr=2.25*bell(y,1101-14*t,5.71)-2.54*bell(y,1086-10*t,5.61)+
            2.04*bell(y,875-12*t,6.41)-2.01*bell(y,884-14*t,5.53)+
            1.62*bell(y,683+33*t,7.47);
    h+=V{t,0,f}*(cr*blend*smooth(620,721,y));
    h.z+=(1.73*bell(u,.245,.024)-1.46*bell(u,.751,.031))*smooth(602,750,y);
    h.y-=smooth(1110,1155,y)*(4.46+5.52*t-1.34*f);
    return waist(h);
}
void pants(int s){
    grid(cloth,32,62,[&](double u,double v){
        double a=tau*u-pi*.5,front=cos(a),y=vertical(v);
        V p=panel(u,y);
        V c=mix(rgb(0x2a242b),rgb(0x4a4248),.63+.16*front+.14*sin(a)-.14*sin(a*3));
        c=mix(c,rgb(0x17131b),.62*bell(u,.032,.102)*smooth(567,724,y)*smooth(922,711,y));
        c=mix(c,rgb(0x211b22),.88*smooth(662,652,y)*smooth(85,96,p.x)+.4*smooth(611,555,y));
        c=mix(c,rgb(0x242029),.72*smooth(1071,1118,y)*bell(y,1117-14*sin(a),12));
        c=mix(c,rgb(0x241f29),.52*bell(y,873-21*sin(a),11));
        c+=V{7,6,7}*bell(u,.281,.055)*bell(y,957,142);
        return Pt(reflectX(p,s),c);
    },s,{.89,0x1b141a});
    // Pressed centre seams and tapered folds drawn on the cloth itself.
    for(double u:{.249,.5,.75}){
        wire([&](double t){
            double y=mix(568.,1155.,t),a=tau*u-pi*.5;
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
    fold(.006,673,.192,-33,13,0x211c22);
    fold(.021,676,.19,65,19,0x241e25);
    fold(.094,718,.089,83,9.7,0x241f26);
    fold(.11,630,.105,-20,6,0x2a2229);
    fold(.298,846,.191,62,15,0x201b22);
    fold(.021,919,.096,-74,14,0x242028);
    fold(.364,984,.083,92,9,0x242027);
    fold(.334,1017,-.066,88,8,0x231d24);
    fold(.044,1128,.219,-45,19,0x211b23);
    fold(.249,1084,.224,21,13,0x241f23);
    fold(.64,886,.17,-47,13,0x271f26);
    fold(.727,1116,.197,-27,22,0x211a22);
    fold(.81,685,.15,46,19,0x211a22);
    wire([&](double t){return reflectX(panel(t,1155.),s);},rgb(0x19161c),.86,32,0,Y);
    grid(cloth,32,3,[&](double u,double v){
        V p=panel(u,1155),q={leg.c(1155),1140,10};
        return Pt(reflectX(mix(p,q,.33*v),s),rgb(0x161317));
    },s);
}
void belt(){
    part("16 / Leather belt and brass buckle");
    auto ring=[&](double a,double v){
        double y=539+31*v-2.2*sq(sin(a));
        V p=seat.point(a,y,.882)+V{sin(a),0,cos(a)}*(4.54+1.6*sin(pi*v));
        return waist(p);
    };
    grid(leather,48,7,[&](double u,double v){
        V p=ring(tau*u,v);
        V c=mix(rgb(0x19151a),rgb(0x40363c),.27+.21*cos(u*tau)+.26*bell(v,.13,.11)-.14*bell(v,.86,.16));
        return Pt(p,c);
    },1,{1.,0x110f12},true);
    for(double v:{.02,.127,.93}){
        wire([&](double t){return ring(tau*t,v)+V{sin(tau*t),0,cos(tau*t)}*.76;},
            rgb(v==.127?0x65585a:0x140d14),.63,62,0,Y);
    }
    for(int s:{1,-1}){
        grid(leather,5,7,[&](double u,double v){
            double a=.42+(u-.5)*.075;
            V p=ring(a,v);
            p+=V{sin(a),0,cos(a)}*(2+1.41*sin(pi*u));
            p.y+=6*(v-.5);
            return Pt(reflectX(p,s),mix(rgb(0x211a22),rgb(0x453c42),.86*bell(u,.36,.22)));
        },s,jet);
    }
    // Rounded rectangular brass frame with a darker inner bevel.
    grid(metal,56,9,[&](double u,double v){
        double a=tau*u,b=tau*v;
        double x=spow(cos(a),.173),y=spow(sin(a),.23);
        V p={x*(22.25+2.87*cos(b)),555.3+y*(14.08+2.57*cos(b)),139+2.3*sin(b)};
        V c=mix(rgb(0x90531e),rgb(0xffdd84),.58-.28*x-.17*y);
        c+=V{88,87,68}*(bell(x,-.58,.12)+.26)*bell(sin(b),.93,.273);
        c*=.71+.31*sin(b);
        return Pt(p,c);
    },1,{.46,0x442115},true);
    gilt([](double t){return V{-24+15*t,555.5,141.7+1.07*sin(pi*t)};},1.94,Z,9,.38);
    for(double x:{9.,35.,51.})
        ell(leather,onFront(seat,x,559,.882)+Z*6.08,{1.74,1.23,.59},rgb(0x100c11),10,5);
}
void make(){
    belt();
    part("17 / Pleated charcoal trousers");
    for(int s:{1,-1})pants(s);
    wire([](double t){return panel(0,575+118*t)+Z*.37;},rgb(0x221c24),.67,27,.25);
    wire([](double t){return panel(.041*(1-smooth(.84,1,t)),575+94*t)+Z*.73;},rgb(0x241e24),.6,24,.78);
}
} // namespace atelier::trousers
