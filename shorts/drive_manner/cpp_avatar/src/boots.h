#pragma once
#include "mesh.h"
namespace atelier {
namespace Boot {
const Curve front{{900,21.6},{913,21.5},{934,21.9},{941,22.7},{944,24.5},{948,23.6},
 {955,28.2},{968,37.1},{980,47.5},{984,53.1},{988,64.9},{992,75.2},{995,79.6},{999,81.6},{1006,82}};
const Curve rear{{900,-26.3},{922,-25.5},{936,-24.6},{941,-26.1},{945,-25.4},{953,-26.9},
 {977,-31.9},{993,-34.1},{1006,-33.2}};
const Curve radius{{900,18.1},{925,16.8},{936,16.5},{943,17.8},{951,17.2},{965,18.6},{983,20.2},
 {994,22.2},{1001,23.7},{1006,24.2}};
const Curve arch{{-38,981.3},{-29,983},{-10,986.9},{0,991.7},{10,999.3},{18,1006.1},
   {27,1008},{56,1008},{72,1007.3},{85,1004.35}};
const Curve sampleY{{0,900},{.25,936},{.43,949},{.61,978},{.72,987},{.88,995},{1,1006}};
V shoe(double a,double h){
    double f=cos(a),w=sin(a),t=smooth(951,1006,h);
    double z=f>0?mix(-2.,front(h),spow(f,1.0-.18*t)):mix(-2.,rear(h),spow(-f,.93));
    double x=spow(w,.89-.35*t)*radius(h)*(1-.27*t*smooth(39,-5,z));
    double y=h+(arch(z)-1006)*t+1.56*f*smooth(929.,900.,h);
    double q=bell(h,943+3*sin(a*4),2.6)-.82*bell(h,948+1.4*sin(a*4),2.8);
    x+=q*w*.68;z+=q*f*.92;
    return {x,y,z};
}
V place(V p,int side){
    double turn=.049;
    return {(p.x*cos(turn)+p.z*sin(turn)+58.1)*side,p.y,p.z*cos(turn)-p.x*sin(turn)};
}
V calfskin(double a,double y){
    double x=sin(a),z=cos(a);
    V c=rgb(0x553a31)*(.96+.062*cos(a)+.043*cos(5*a));
    c*=1-.12*bell(y,901,3)-.07*bell(y,948+2*cos(4*a),3)-.14*bell(y,1006,4);
    double light=.86*bell(x,-.35,.12)*smooth(977,957,y)+.16*bell(x,.39,.057);
    double counter=bell(y,948.-7.5*sq(z),1.66)*smooth(.3,-.5,z);
    double glossy=bell(x,-.22-.25*sin(.25*y),.18)*bell(y,982,19);
    double toe=bell(y,995+3*sq(x),2.7)*bell(x,-.33,.43)*smooth(.5,.98,z);
    c+=V{32,28,27}*(light+glossy*.57+toe*1.04+.14*bell(y,941,5));
    c+=V{23,19,19}*bell(x,.49,.086)*smooth(-.1,.24,z)*bell(y,962,24);
    c+=V{19,17,17}*bell(x,.5,.38)*bell(y,991.4,1.68)*smooth(.52,.98,z);
    c*=1-.26*counter-.24*bell(z,0,.046)-.19*bell(x,.0,.035);
    return c;
}
void boot(int s){
    part(s<0?"18 / Right boot":"19 / Left boot");
    Line edge(.62,0x291b1a);
    grid(leather,56,33,[&](double u,double v){
        double a=tau*u,y=sampleY(v);
        return Pt(place(shoe(a,y),s),calfskin(a,y));
    },s,edge,true);
    grid(leather,48,4,[&](double u,double v){
        double a=tau*u;
        V p=shoe(a,900);
        p.x*=1-v*.32;p.z*=1-v*.31;p.y+=v*2.3-.76*sin(v*pi);
        return Pt(place(p,s),mix(rgb(0x65483d),rgb(0x2b1a18),smooth(0,.61,v)));
    },s,{},true);
    // Shaft seam continues through the vamp.
    for(double a:{pi/2,pi*1.5}){
        sweep(leather,6,21,[&](double t){
            V p=shoe(a,sampleY(t));p.x+=.08*sin(a);
            return place(p,s);
        },[](double){return .34;},[](V n,double){return rgb(0x35211e)*(1-.12*n.x);});
    }
    // A curved counter seam, running from the heel to the shaft.
    sweep(leather,6,26,[&](double t){
        double a=pi*(.501+.998*t);
        V p=shoe(a,952.-12.3*sq(cos(a))+.98*sin(t*pi*2.));
        return place(p+V{sin(a),0,cos(a)}*.26,s);
    },[](double t){return .43+.19*sin(pi*t);},[](V,double){return rgb(0x39221c);},Y);
    // Welt, stacked leather sole, then the underside.
    grid(leather,56,7,[&](double u,double v){
        double a=tau*u;
        V p=shoe(a,1006);
        p+=V{sin(a),0,cos(a)}*(.2+1.07*sin(pi*v));
        p.y+=-.74+v*(5.6+1.64*smooth(9,22,p.z));
        V c=rgb(0x402b26)*(.91+.16*bell(v,.4,.1)-.14*bell(v,.87,.19));
        return Pt(place(p,s),c);
    },s,edge,true);
    grid(leather,56,6,[&](double u,double v){
        V p=shoe(u*tau,1006);
        p.x*=1-.999*v;
        p.y+=4.81+1.64*smooth(9,22,p.z);
        return Pt(place(p,s),rgb(0x2e211f));
    },s,{},true);
    grid(leather,32,10,[&](double u,double v){
        double a=tau*u;
        double x=spow(sin(a),.53)*(15.3-1.65*v),
               z=-17.3+spow(cos(a),.5)*(14.87-1.17*v);
        double y=mix(arch(z)+3.85,1014.34,v);
        V c=rgb(0x472e26)*(.94+.094*cos(3*a)+.08*cos(5*a)+.025*sin(tau*v*4));
        c*=1-.24*pow(v,8)-.19*bell(v,.06,.09);
        return Pt(place({x,y,z},s),c);
    },s,edge,true);
    grid(leather,32,1,[&](double u,double v){
        double a=tau*u;
        V p{spow(sin(a),.53)*13.65*(1-.999*v),1014.35,-17.3+spow(cos(a),.5)*13.7*(1-.999*v)};
        return Pt(place(p,s),rgb(0x23181a));
    },s,{},true);
}
} // Boot
void makeBoots(){Boot::boot(-1);Boot::boot(1);}
} // namespace atelier
