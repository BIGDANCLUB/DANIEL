#pragma once
#include "rig.h"
#include "paint.h"
namespace atelier {
V skinTone(V n){
    double light=.51+.28*n.z-.36*n.y;
    return mix(rgb(0xd89374),rgb(0xffd8b8),sat(light));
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
    },s,{.66,0x764230},true);
    // Tuck the edge of the palm into the four finger roots.
    grid(skin,24,4,[&](double u,double v){
        double a=tau*u,b=cos(a);
        V p{526-(2.24+2.71*b*b-1.42*b+2*smooth(-.51,-1,b)),269.06-3.1*spow(sin(a),.68),axisZ+21.2*spow(b,.83)};
        return Pt(reflectX(mix(p,V{519.6,269,-8},.998*v),s),rgb(0xe8a186));
    },s,{},true);
    for(int k=0;k<5;k++){
        activeDigit=k;
        double r=array<double,5>{7.03,7.12,6.55,5.86,8.49}[k];
        V m=digitPoint(k,0),a=digitPoint(k,1),b=digitPoint(k,2),tip=digitPoint(k,3);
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
void watch(){
    part("13 / Left wrist gold chronograph");
    V center{461.75,axisY,axisZ};
    // Bracelet links sit between the cuff and the articulated hand.
    auto point=[&](double x,double a,double r){
        return center+V{x,-(18.44+r)*cos(a),(24.16+r)*sin(a)};
    };
    grid(metal,40,6,[&](double u,double v){
        return Pt(point((v-.5)*20.,tau*u,1.52),rgb(0x724621));
    },-1,{.44,0x38201b},true);
    for(int i=0;i<20;i++)for(int j=-1;j<=1;j++){
        grid(metal,5,4,[&](double u,double v){
            double a=(i+(j?.5:0)+.91*u)*tau/20;
            double x=(v-.5)*(j?5.41:8.21)+j*7.21;
            double k=sin(pi*u)*sin(pi*v);
            double r=1.45+1.42*pow(max(k,0.),.37)+(j?0:.6);
            V c=honey(.08*cos(a)+.37*u+.36*v+.074*sin(a*6)+(j?.25:0));
            return Pt(point(x,a,r),c*(.79+.39*sqrt(k)));
        },-1);
    }
    const double incline=.638;
    V n{0,-cos(incline),sin(incline)},y{0,sin(incline),cos(incline)};
    V origin=center+n*23.46;
    auto dial=[&](double angle,double r,double z){
        return origin+X*(r*cos(angle))+y*(r*sin(angle))+n*z;
    };
    grid(metal,46,11,[&](double u,double v){
        static Curve bezel{{0,13.5},{.09,16.1},{.24,17.9},{.31,17.36},{.71,17.54},{.8,18.11},{.97,16.1},{1,14.7}};
        double a=tau*u;
        return Pt(dial(a,bezel(v),-4.5+11*v),honey(a*.785+v*.54+.22*bell(v,.77,.13)));
    },1,{.427,0x58301b},true);
    grid(ends,48,5,[&](double u,double v){
        return Pt(dial(tau*u,15.07*v,6.39),mix(rgb(0x433c42),rgb(0x131725),.63+.36*cos(tau*u-.5)*v));
    });
    gilt([&](double t){return dial(tau*t,14.74,6.58);},.71,n,48,.174);
    for(int i=0;i<12;i++){
        wire([&](double t){return dial(tau*i/12.,13.34-(i%3?2.01:3.6)*t,6.63);},
                rgb(0xffe29d),i%3?.48:.72,3,0,n,metal);
    }
    for(int i=0;i<3;i++){
        wire([&](double t){return dial(array<double,3>{3.82,-.91,1.94}[i],array<double,3>{7.99,11.74,12.05}[i]*t,6.89+.29*i);},
             i==2?rgb(0xda5531):cream,i==2?.241:.664,6,.36,n,metal);
    }
    ell(metal,origin+n*7.7,{1.43,1.53,1.48},cream,10,6);
    ell(metal,origin+X*18.3,{2.08,2.74,2.64},rgb(0xdba144),12,6,{.46,0x774018});
}
void makeHands(){
    part("12 / Palms and fingers");
    for(int s:{1,-1})palm(s);
    watch();
}
} // namespace atelier
