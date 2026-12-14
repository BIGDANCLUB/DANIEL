#pragma once
#include "paint.h"
namespace atelier::oxford {
const Profile last{
    {1110,23,23,-14},{1150,29,44,-17},{1167,31.7,59,-29.3},{1184,33.36,77,-32.7},
    {1196,35.28,98,-35.45},{1203,36.9,118,-35.75},{1209,37.52,139,-35.91},
    {1216,37.76,147,-36.5},{1224,38,148,-36.7},{1234,38,149,-37}
};
struct Shoe{
    int s;
    V place(V a){
        double si=.122,c=sqrt(1.-si*si);
        return {s*(94.+c*a.x+si*a.z),a.y,c*a.z-si*a.x-6};
    }
    V local(double a,double y,double r=0){
        V p=last.point(a,y,.823);
        double toe=smooth(63,147,p.z);
        double taper=smooth(1194,1220,y);
        p.z+=toe*taper*8.14;
        p.z-=(3.5*taper*toe)*sq(p.x/31.);
        p.x*=1-.19*toe*taper;
        p.x*=1-.15*toe;
        p.x*=.94-.146*smooth(1183,1143,y);
        p.z-=5.18*smooth(1184,1147,y);
        p.x+=r*sin(a);p.z+=r*cos(a);
        p.y-=(smooth(1200,1227,y))*(6.7*toe+8.7*bell(p.z,26,26));
        return p;
    }
    void upper(){
        grid(leather,36,29,[&](double u,double v){
            double y=1119+105*v,a=u*tau;
            V q=local(a,y);
            double shine=bell(sin(a),-.77,.115)*smooth(1158,1174,y)*smooth(1221,1209,y);
            double toe=bell(y,1207-3.71*sin(a),2.57)*smooth(.286,.77,cos(a));
            V c=mix(rgb(0x331d1d),rgb(0x82503b),.56+.23*cos(a)+.18*sin(3*a));
            c+=V{69,61,51}*(shine+.69*toe+.52*bell(sin(a),.93,.09)*smooth(1204,1178,y));
            c=mix(c,rgb(0x402927),.86*smooth(1176,1140,y));
            c+=V{126,119,115}*bell(y,1216,4)*bell(a,5.87,.093);
            return Pt(place(q),c);
        },s,{.86,0x120f14},true);
        for(int k:{-1,1}){
            auto seam=[&](double t){
                double a=k*(.264+2.59*t),y=1171+28*sin(pi*t*.7);
                return place(local(a,y,1.03));
            };
            wire(seam,rgb(0x331c18),.91,28,0,Y);
            wire([&](double t){
                double a=k*(.24+.47*t),y=1152+43*t;
                return place(local(a,y,1.08));
            },rgb(0x130f14),.86,16,0,Y);
        }
        wire([&](double t){return place(local(1.8*(t-.5),1199+5.83*sq(2*t-1),.9));},
                rgb(0x45251d),.81,27,.2,Y);
        for(int d:{1,-1}){
            wire([&](double t){
                double a=d*(.24+.58*t),y=1216-10*t+1.6*sq(t);
                return place(local(a,y,1.23));
            },rgb(d<0?0xbc8d6a:0x855946),1.14,15,.99,Y);
        }
        for(int side:{-1,1}){
            auto lace=[&](double t){
                double a=side*(.08+.75*sin(pi*t)*(.74+.26*t));
                return place(local(a,1159.+22.3*t-12.4*sin(pi*t),3.28+3.4*sin(pi*t)));
            };
            wire(lace,rgb(0x321d1c),1.55,30,0,Y);
            wire([&](double t){
                return place(local(side*(.06+.28*t),1158.+23.8*t,4.02+1.17*sin(pi*t)));
            },rgb(0x1d1316),1.35,15,0,Y);
        }
        ell(leather,place(local(0,1160,3.9)),{4.,3.,4.},rgb(0x321d1c));
        for(double y:{1158.,1166.,1174.,1182.}){
            double end=.226+.0115*(y-1154);
            for(int d:{-1,1}){
                V p=place(local(end*d,y,1.25));
                ell(leather,p,{2.1,1.85,1.06},rgb(0x171316),9,5,{.16,0x72655a});
            }
            wire([&](double u){return place(local(end*(2*u-1),y+1.51*sin(pi*u),1.7));},rgb(0x1c141a),1.09,11,0,Y);
        }
    }
    void soleAndHeel(){
        grid(leather,36,6,[&](double u,double v){
            V p=local(tau*u,1223+10.8*v,1.73+.65*sin(v*pi));
            p.y-=7.02*smooth(59,3,p.z);
            V c=mix(rgb(0x171318),rgb(0x594d4d),.32+.19*cos(tau*u)+.38*bell(v,.226,.082));
            return Pt(place(p),c);
        },s,{.73,0x0f0c11},true);
        grid(leather,36,4,[&](double u,double v){
            V p=local(u*tau,1233.8,1.73);
            p.y-=7.02*smooth(59,3,p.z);
            p=mix(p,V{0,1233.85,76},v);
            return Pt(place(p),rgb(0x181419));
        },s);
        auto heel=[](double u,double y){
            return V{28.32*spow(sin(tau*u),.59),y,-9+24.94*spow(cos(tau*u),.48)};
        };
        grid(leather,24,6,[&](double u,double v){
            V c=mix(rgb(0x1b1719),rgb(0x40363d),.52+.33*cos(tau*u)-.32*smooth(.82,.97,v));
            return Pt(place(heel(u,1212+21.36*v)),c);
        },s,{.64,0x110d12},true);
        grid(leather,24,4,[&](double u,double v){
            V p=mix(heel(u,1233.36),V{0,1233.36,-9},v);
            return Pt(place(p),rgb(0x1d1519));
        },s);
    }
};
void make(){
    part("18 / Chestnut Oxfords");
    for(int s:{1,-1}){
        Shoe shoe{s};
        shoe.upper();
        shoe.soleAndHeel();
    }
}
} // namespace atelier::oxford
