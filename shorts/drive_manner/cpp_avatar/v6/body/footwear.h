#pragma once
#include "tailoring.h"
namespace atelier::body {
struct Last {
    // Last dimensions follow the foot markers. The heel is raised,
    // the tread stays flat at the ball, and the toe springs up again.
    int s;
    double toe;
    Curve ankle{{0,900},{.177,923},{.294,936},{.402,945},{.512,961},{.641,976},
        {.762,986.6},{.821,991.2},{.895,996.3},{.953,1002.4},{1,1008.1}};
    Curve r{{900,16.6},{920,15.07},{934,14.8},{940,15.43},{951,15.8},{964,16.36},
        {978,17.9},{991,18.45},{1008,20}};
    Curve front{{900,17.61},{919,16.2},{933,16.1},{941,18.2},{950,20.4},{964,28.3},
        {976,39.5},{984,48.7},{989,59.2},{994,68.6},{1000,74.2},{1008,75.6}};
    Curve rear{{900,-24.56},{920,-22.3},{936,-21.64},{948,-23.3},{967,-27.6},{984,-29.2},{1008,-29.4}};
    Curve sole{{-32,989.7},{-12,991.4},{-3,994.4},{9,1000.7},{22,1006.7},
        {36,1008.1},{50,1008.1},{62,1007.6},{76,1004.27}};
    Curve width{{-30,14.9},{-18,15.52},{-6,15.25},{8,14.4},{21,15.78},{41,20.63},
        {50,20.64},{61,18.31},{70,13.7},{75.6,0.01}};
    Last(int side,const Retarget&fit):s(side){
        auto tip=fit.src.joint("toe1-2.L",true);
        toe=(tip.z-fit.ankle.z)*49.1-1.5;
    }
    V local(double a,double h)const{
        double c=cos(a),w=sin(a),m=smooth(957,1005,h);
        double f=front(h)+(toe-75.6)*smooth(979,1007,h);
        double center=mix(-3.2,(f+rear(h))*.5,m);
        double z=mix(center,c>0?f:rear(h),abs(c));
        // Narrow heel, concave waist, slightly offset medial forefoot.
        double x=r(h)*w;
        double station=-29.4+105*sat((z-rear(h))/(f-rear(h)));
        double last=width(station);
        double heel=14.86*sqrt(max(0.,1.-sq((station+13.)/16.4)));
        double cap=17.25*sqrt(max(0.,1.-sq((station-54.)/21.6)));
        last=mix(heel,last,smooth(-24,-14,station));
        last=mix(last,cap,smooth(59,69,station));
        double bias=.91*bell(station,45,18)-1.14*bell(station,68,14);
        x=mix(x,(abs(w)<1.e-7?0:sgn(w)*last)+bias,m);
        double wrinkle=bell(h,941.+1.9*sin(3*a+.18),2.66)-.69*bell(h,946.4+2.27*sin(3*a+.44),2.17);
        double y=h+(sole(z)-1008.1)*pow(smooth(953,1008.1,h),1.07);
        y+=1.14*c*smooth(933,900,h);
        x+=w*wrinkle*.82;z+=c*wrinkle*.88;
        return {x,y,z};
    }
    V place(V p)const{
        double q=.052;
        return {s*(57.6+p.x*cos(q)+p.z*sin(q)),p.y,p.z*cos(q)-p.x*sin(q)};
    }
    V leatherColor(double a,double h)const{
        double c=cos(a),w=sin(a);
        V base=rgb(0x50312e)*(.97+.059*c+.041*cos(4*a)-.09*bell(h,902,3.6)
            -.12*bell(h,945+2.27*sin(3*a+.44),2.17)-.17*bell(h,1007.5,5.6));
        double shine=.51*bell(w,-.4,.12)*smooth(973.,925.,h)+.16*bell(w,.36,.092);
        shine+=.63*bell(w,-.44,.24)*bell(h,977,11)+.34*bell(w,-.22,.37)*bell(h,995,2.);
        shine+=.82*bell(w,-.18,.4)*bell(h,996.-3*sq(w),2.2)*smooth(.54,.98,c);
        shine+=.28*bell(w,.59,.2)*bell(h,992.,2.6);
        base+=V{50,37,34}*shine;
        base*=1.-.16*bell(c,0,.047)-.12*bell(w,0,.03)*smooth(0.,-1.,c);
        return base;
    }
    void make()const{
        part(s<0?"18 / Right boot":"19 / Left boot");
        Line trim(.42,0x28191a);
        constexpr int nu=64;
        grid(leather,nu,37,[&](double u,double t){
            double a=tau*u,h=ankle(t);
            return Pt(place(local(a,h)),leatherColor(a,h));
        },s,trim,true);
        grid(leather,nu,5,[&](double u,double v){
            V p=local(tau*u,900);
            p.x*=1-.24*v;p.z=mix(p.z,-3.,.28*v);p.y+=2.35*v-.66*sin(v*pi);
            return Pt(place(p),mix(rgb(0x795348),rgb(0x2b1919),smooth(.05,.56,v)));
        },s,{},true);
        // Folded top, a recessed centre seam, counter and double welt.
        for(double start:{0.,.49})grid(leather,nu,3,[&](double u,double v){
            double a=tau*u,h=(start?939.7:903.7)+v*1.38+(start?1.97*sin(a*3+.18):0.);
            V p=local(a,h)+V{sin(a),0,cos(a)}*.26;
            return Pt(place(p),leatherColor(a,h)*(.67+.47*v));
        },s,{},true);
        for(double a:{pi*.5,pi*1.5})sweep(leather,7,18,[&](double t){
            V p=local(a,mix(901.,979.,t));p.x+=.13*sin(a);
            return place(p);
        },[](double){return .39;},[](V,double){return rgb(0x341e1d);});
        for(double offset:{0.,1.49})
        sweep(leather,6,28,[&](double t){
            double a=(.5+t)*pi;
            V p=local(a,962-11*sq(cos(a))+offset);
            return place(p+V{sin(a),0,cos(a)}*.21);
        },[&](double){return offset?.17:.47;},[&](V,double){return rgb(offset?0x734b3c:0x311b1b);},Y);
        auto tread=[&](double u,double t){
            double a=u*tau;
            V p=local(a,1008.1);
            p+=V{sin(a),0,cos(a)}*(.2+.79*sin(pi*t));
            p.y+=-.39+6.8025*t;
            return p;
        };
        grid(leather,nu,9,[&](double u,double v){
            V c=rgb(0x392523)*(.91+.29*bell(v,.31,.091)-.27*bell(v,.57,.062)-.22*smooth(.74,1.,v));
            return Pt(place(tread(u,v)),c);
        },s,{},true);
        grid(leather,nu,3,[&](double u,double v){
            V p=tread(u,1.);
            p.x*=1-v;
            return Pt(place(p),rgb(0x291e1e));
        },s,{},true);
        auto block=[](double a,double v){
            double z=-15.61+spow(cos(a),.59)*(13.12-1.39*v);
            return V{spow(sin(a),.64)*(13.97-1.82*v),mix(994.9+.104*(z+16),1014.5125,v),z};
        };
        grid(leather,40,14,[&](double u,double v){
            V c=rgb(0x422925)*(.88+.084*cos(4*tau*u)+.041*cos(5*tau*u)+.032*sin(5*tau*v)
                -.24*smooth(.82,.91,v)-.23*bell(v,0,.12));
            return Pt(place(block(u*tau,v)),c);
        },s,{},true);
        grid(leather,40,1,[&](double u,double v){
            V p=block(u*tau,1);p.x*=1-v;
            return Pt(place(p),rgb(0x251b19));
        },s,{},true);
    }
};
} // namespace atelier::body
