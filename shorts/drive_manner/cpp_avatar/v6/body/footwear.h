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
    Curve r{{900,18.86},{920,16.27},{934,15.44},{940,15.43},{951,15.8},{964,16.36},
        {978,17.9},{991,18.45},{1008,20}};
    Curve front{{900,17.53},{919,16.22},{933,16.1},{941,18.2},{950,20.4},{964,28.3},
        {976,39.6},{984,50.2},{989,63.6},{994,72.4},{1000,75.2},{1008,75.6}};
    Curve rear{{900,-27.37},{920,-23.1},{936,-21.64},{948,-23.3},{967,-27.6},{984,-29.2},{1008,-29.4}};
    Curve sole{{-32,989.7},{-12,991.4},{-3,994.4},{9,1000.7},{22,1006.7},
        {36,1008.1},{59,1008.1},{71,1007.97},{85,1006.48}};
    Curve width{{-30,14.9},{-18,15.52},{-6,15.25},{8,14.4},{21,15.78},{41,20.63},
        {50,20.64},{61,18.31},{70,13.7},{75.6,0.01}};
    Last(int side,const Retarget&fit):s(side){
        auto tip=fit.src.joint("toe1-2.L",true);
        toe=(tip.z-fit.ankle.z)*49.1+7.9;
    }
    V local(double a,double h)const{
        double c=cos(a),w=sin(a),m=smooth(957,1005,h);
        double f=front(h)+(toe-75.6)*smooth(963,1006,h);
        double center=mix(-5.57,(f+rear(h))*.5,smooth(900.,947.,h));
        double z=mix(center,c>0?f:rear(h),abs(c));
        // Narrow heel, concave waist, slightly offset medial forefoot.
        double x=r(h)*w;
        double station=-29.4+105*sat((z-rear(h))/(f-rear(h)));
        double last=width(station);
        double heel=14.86*sqrt(max(0.,1.-sq((station+13.)/16.4)));
        double cap=17.98*sqrt(max(0.,1.-sq((station-54.)/21.6)));
        last=mix(heel,last,smooth(-24,-14,station));
        last=mix(last,cap,smooth(59,69,station));
        double bias=.91*bell(station,45,18)-1.14*bell(station,68,14);
        bias*=smooth(75.6,64.,station)*smooth(-29.,-14.,station);
        x=mix(x,(abs(w)<1.e-7?0:sgn(w)*last)+bias,m);
        x*=1.-.154*bell(h,984.,15.)*smooth(2.,43.,station);
        // Dome over the metatarsals. The curved upper meets a flat welt
        // lower down, leaving a rounded crown in the frontal silhouette.
        x*=1.-.021*bell(h,996.,7.)*smooth(26.,51.,station);
        double wrinkle=bell(h,941.+1.9*sin(3*a+.18),2.66)-.69*bell(h,946.4+2.27*sin(3*a+.44),2.17);
        double y=h+(sole(z)-1008.1)*pow(smooth(953,1008.1,h),1.07);
        y+=1.14*c*smooth(933,900,h);
        y+=sq(x/20.)*5.26*bell(h,989.4,10.)*smooth(17.,54.,station)*smooth(1007.,999.,h);
        x+=w*wrinkle*.69;z+=c*wrinkle*.82;
        x*=1.+.016*smooth(940.,903.,h)+.104*smooth(959.,1002.,h)*smooth(1.,49.,station);
        // Front view: let the toe turn down into the sole and carry the
        // round over the two shoulders of the last, below the cap seam.
        double roll=smooth(982.,1008.,h)*smooth(47.,74.,station);
        z+=1.06*bell(h,1002.1,5.61)*smooth(40.,75.,station);
        y+=.26*roll;
        y-=1.08*roll*sq(x/20.4);
        y-=1.18*sq(x/22.)*smooth(986.,1006.,h)*smooth(27.,58.,station);
        // Roll the outer quarters of the cap into the welt. The ball
        // of the foot remains flat, with an upturn under the toe.
        double toeBox=smooth(21.,61.,station)*smooth(970.,999.,h);
        x*=1.-.05*toeBox;
        z-=1.62*smooth(996.,1008.,h)*smooth(58.,75.,station);
        y-=(1.18*sq(x/22.)*smooth(14.,44.,station)+2.24*smooth(46.,78.,station))*smooth(985.,1007.,h);
        return {x,y,z};
    }
    V place(V p)const{
        double q=.052;
        return {s*(57.6+1.53*smooth(938.,900.,p.y)+p.x*cos(q)+p.z*sin(q)),p.y,p.z*cos(q)-p.x*sin(q)};
    }
    V leatherColor(double a,double h)const{
        double c=cos(a),w=sin(a);
        V base=rgb(0x603b33)*(.97+.059*c+.041*cos(4*a)-.09*bell(h,902,3.6)
            -.12*bell(h,945+2.27*sin(3*a+.44),2.17)-.17*bell(h,1007.5,5.6));
        double shine=.489*bell(w,-.4,.213)*smooth(973.,925.,h)+.16*bell(w,.36,.092);
        shine+=.63*bell(w,-.44,.24)*bell(h,977,11)+.34*bell(w,-.22,.37)*bell(h,995,2.);
        shine+=.82*bell(w,-.18,.4)*bell(h,996.-3*sq(w),2.2)*smooth(.54,.98,c);
        shine+=.28*bell(w,.59,.2)*bell(h,992.,2.6);
        V p=local(a,h);
        double cap=p.z+.021*sq(p.x)-53.;
        double shown=smooth(971.,987.,h)*smooth(1005.,998.,h);
        shine+=.83*bell(p.z,69.,11.3)*bell(h,993.,6.48)*shown;
        shine+=.97*bell(p.x,-1.6,5.8)*bell(h,996.2,2.13)*smooth(61.,71.,p.z);
        shine+=.26*bell(p.x,-.8,5.7)*smooth(970.,949.,h);
        shine+=.26*bell(p.z,43.,16.)*bell(h,985.,5.84);
        shine+=.415*bell(p.z,43.,15.)*bell(h,983.,5.88)*smooth(.21,.85,c);
        shine+=.299*bell(p.z,-2.,10.)*bell(h,934.,5.72);
        base*=1.-.095*bell(cap,0.,4.2)*shown;
        base+=V{62,46,39}*(shine+.163*bell(cap,3.5,3.51)*shown);
        base*=1.-.083*bell(w,0,.042)*smooth(0.,-1.,c);
        return base;
    }
    void make()const{
        part(s<0?"18 / Right boot":"19 / Left boot");
        Line trim(.42,0x28191a);
        constexpr int nu=64;
        grid(leather,nu,56,[&](double u,double t){
            double a=tau*u,h=ankle(t);
            return Pt(place(local(a,h)),leatherColor(a,h));
        },s,trim,true);
        grid(leather,nu,5,[&](double u,double v){
            V p=local(tau*u,900);
            p.x*=1-.118*v;p.z=mix(p.z,-5.6,.129*v);p.y+=2.35*v-.66*sin(v*pi);
            return Pt(place(p),mix(rgb(0x795348),rgb(0x2b1919),smooth(.05,.56,v)));
        },s,{},true);
        // Folded top, a recessed centre seam, counter and double welt.
        for(double start:{0.,.49})grid(leather,nu,3,[&](double u,double v){
            double a=tau*u,h=(start?939.7:903.7)+v*1.38+(start?1.97*sin(a*3+.18):0.);
            V p=local(a,h)+V{sin(a),0,cos(a)}*.26;
            return Pt(place(p),leatherColor(a,h)*(.67+.47*v));
        },s,{},true);
        // Continuous heel counter. A second, finer line catches the
        // studio light just above the stitching. Both run to the welt.
        for(double offset:{0.,1.21}){
            sweep(leather,7,76,[&](double t){
                double k=2*t-1.,u=abs(k);
                // Follow the counter to the inside curve of the arch.
                double a=pi+k*(1.161-.022*offset)*(1.+.726*(1.-u));
                double h=944.1+offset+12.61*u*u+(51.24-offset)*pow(u,7.);
                V p=local(a,h);
                return place(p+V{sin(a),0,cos(a)}*.134);
            },[&](double){return offset?.19:.34;},
            [&](V,double){return rgb(offset?0x825448:0x3b2421);},Y);
        }
        // Lay a thin cap seam on the curved vamp. Its height is solved
        // independently at each angle, ending just above the welt.
        auto capLine=[&](double a,double h,double dz){
            V p=local(a,h);
            return p.z+.021*sq(p.x)-53.-dz;
        };
        for(double dz:{0.,1.21}){
            auto at=[&](double t){
                double angle=t*1.54,lo=945.,hi=1007.8;
                for(int k=0;k<17;k++){
                    double h=.5*(lo+hi);
                    if(capLine(angle,h,dz)>0)hi=h;else lo=h;
                }
                if(lo>1007.75){
                    double l=0,r=abs(angle);
                    for(int k=0;k<18;k++){
                        double a=.5*(l+r);
                        if(capLine(sgn(t)*a,1007.8,dz)>0)l=a;else r=a;
                    }
                    angle=sgn(t)*r;
                }
                return local(angle,hi)+unit(V{sin(angle),-.48,cos(angle)})*.096;
            };
            // A fine emboss, with a highlight on its forward lip.
            sweep(leather,7,54,[&](double t){return place(at(t*1.82-.91));},
                [&](double){return dz?.152:.318;},
                [&](V,double){return rgb(dz?0x85574a:0x351f1c);},Y);
        }
        auto floorY=[&](V p){
            double arch=min(1014.5125,sole(p.z)+6.7);
            double edge=2.74*sq(smooth(14.2,23.,abs(p.x)))*smooth(9.,37.,p.z);
            return arch-edge-3.94*smooth(48.,81.,p.z);
        };
        auto tread=[&](double u,double t){
            double a=u*tau;
            V p=local(a,1008.1);
            p+=V{sin(a),0,cos(a)}*(.2+.79*sin(pi*t));
            // Flatten only the part of the outsole in contact with the floor.
            p.x*=1.-.038*smooth(.23,1.,t)*smooth(12.,37.,p.z);
            p.z-=1.08*smooth(.31,1.,t)*smooth(42.,71.,p.z);
            p.y=mix(p.y-.39,floorY(p),t);
            return p;
        };
        grid(leather,nu,9,[&](double u,double v){
            V c=rgb(0x432b28)*(.94+.37*bell(v,.31,.091)-.27*bell(v,.57,.062)-.22*smooth(.74,1.,v));
            return Pt(place(tread(u,v)),c);
        },s,{},true);
        grid(leather,nu,9,[&](double u,double v){
            V p=tread(u,1.);
            p.x*=1-v;
            // Set the bearing surface of the ball at heel level. The welt
            // stays slightly off the ground on the medial and lateral edges.
            p.y=floorY(p);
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
