#pragma once
#include "portrait.h"
namespace atelier {
const Profile shoulders{
    {136,18,19,-21},{152,19,18,-21.5},{170,19.5,17,-25},{186,21,17,-27},{192,30,16,-29.5},
    {198,52,15,-31.5},{202,68,14,-32.4},{206,78,14,-34},{215,86.1,16,-36.7},
    {229,91.8,19,-38},{246,94,19,-39},{254,94.5,18,-39}
};
const Profile limb{
    {208,19,12,-33,62},{227,21,15,-36,70.2},{249,21.4,14,-36,73},
    {270,20.4,11,-31,75.2},{296,18.5,10,-26,79.8},{330,15.8,10,-21,88},
    {349,14.3,10.2,-20.1,93.1},{358,14.8,12.5,-19,95.5},
    {379,18.1,15.7,-18,103},{394,18.1,17,-16.8,108.8},
    {432,14.3,19.7,-6.9,122.4},{460,11.1,22.9,.1,132.1},{478,10.15,24.9,2,137.9},
    {485,10.1,26,1.6,139.2},{501,12.1,31,-.5,143.2},{518,12.9,35,-1,148.8},
    {525,11.5,34,-.2,149.4},{533,8.6,30,2.5,149.6},{536,3.2,24,9,149.4}
};
V skinShade(double nx,double nz,double y,int s){
    double t=.5+.4*nx-.28*s*nx-.12*nz;
    V base=mix(rgb(0xffe5d0),rgb(0xffdac6),t);
    base=mix(base,rgb(0xe8aa90),.27*smooth(-.63,-1.,nx));
    base=mix(base,rgb(0xffb99e),.29*bell(y,354,19)+.19*bell(y,479,14));
    return base;
}
void torsoArms(){
    part("08 / Neck shoulders and arms");
    const Curve bodyY{{0,136},{.125,185},{.23,203},{.33,227},{.41,251},{.58,337},{.68,377},{.77,461},{.81,478},{.90,512},{1,536}};
    for(int s:{-1,1}){
        grid(skin,36,92,[&](double u,double v){
            double y=bodyY(v),a=pi*u,b=2*a-pi/2;
            V neck=shoulders.point(a,y,1.);
            double m=(shoulders.f(y)+shoulders.b(y))*.5;
            neck.z=m+(shoulders.f(y)-m)*mix(cos(a),spow(cos(a),.68),smooth(190,217,y));
            V arm=limb.point(b,y,1-.17*bell(y,522,14));
            double transition=smooth(214,249,y);
            V p=mix(neck,arm,transition);p.x*=s;
            double nx=mix(sin(a),sin(b),transition),nz=mix(cos(a),cos(b),transition);
            V c=skinShade(nx,nz,y,s);
            double inside=.41*smooth(-.54,-1.,nx)*bell(y,266,61);
            double occluded=.85*smooth(178,153,y-3*cos(a))+.3*smooth(193,201,y)*smooth(221,199,y)*smooth(72,18,abs(p.x));
            c=mix(c,apricot,sat(inside+occluded+.17*smooth(-.35,-1.,nz)));
            if(y<182){
                double edge=155+19.8*cos(a)-3.1*sin(a);
                V jaw=mix(rgb(0xe4a08b),rgb(0xffdfcb),smooth(edge-7.2,edge+6.,y));
                c=mix(c,jaw,smooth(182,175,y)*.73);
            }
            c=mix(c,rgb(0xfff0df),.51*bell(y,215,21)*bell(nx,.65,.26));
            c=mix(c,apricot,.22*bell(y,530,8));
            c=mix(c,rgb(0xde9f87),.55*bell(y,204-.045*(abs(p.x)-30),3.0)*bell(abs(p.x),33,17)*smooth(.23,.88,nz));
            c=mix(c,rgb(0xc38374),.21*bell(abs(p.x),64,5)*bell(y,246,12)*smooth(.5,.86,nz));
            return Pt(p,c);
        },s,sepia);
        // Fade the palm contour into the finger roots.
        auto& silhouette=parts.back().primitives[ink];
        for(auto& a:silhouette.pts)if(a.p.y>523. && a.p.x*s>0.){
            double fade=smooth(523.,535.,a.p.y);
            a.p=mix(a.p,a.bind,.91*fade);
            a.c=mix(a.c,rgb(0xc48c74),fade);
        }
        // Front deltoid crease. Find the corresponding skin position in
        // the rising part of the shoulder cross section.
        grid(ends,2,14,[&](double u,double v){
            double y=232+25*v,bl=smooth(214,249,y);
            double x=68.5-6.3*v+(u-.5)*1.31*sin(pi*v);
            double low=0,high=pi*.5;
            for(int j=0;j<14;j++){
                double a=(low+high)*.5;
                double pos=mix(shoulders.w(y)*sin(a),limb.c(y)-limb.w(y)*cos(2*a),bl);
                if(pos<x)low=a;else high=a;
            }
            double a=(low+high)*.5;
            double zc=(shoulders.f(y)+shoulders.b(y))*.5;
            double z=mix(zc+(shoulders.f(y)-zc)*spow(cos(a),.68),limb.point(2*a-pi/2,y).z,bl);
            return Pt({s*x,y,z+.38},mix(rgb(0xffdac5),rgb(0xb77766),smooth(.04,.74,v)));
        },s);
        // Thin collarbone shadow following the neck-to-shoulder patch.
        grid(ends,2,12,[&](double u,double v){
            double x=28+29*v,y=204.9-3.16*v+(u-.5)*1.36*sin(v*pi);
            double zc=(shoulders.f(y)+shoulders.b(y))*.5;
            double a=asin(x/shoulders.w(y));
            double z=zc+(shoulders.f(y)-zc)*mix(cos(a),spow(cos(a),.68),smooth(190,217,y));
            return Pt({s*x,y,z+.23},mix(rgb(0xf8c6af),rgb(0xd18e7c),.55*sin(v*pi)));
        },-s);
    }
}
void hands(){
    for(int s:{-1,1}){
        part(s<0?"09 / Right hand":"10 / Left hand");
        for(int i=0;i<5;i++){
            activeDigit=i;
            double r=vector<double>{4.26,4.32,4.04,3.56,4.59}[i];
            double y=vector<double>{566.,572.5,569.,561.,549.}[i];
            double z=29.7-8.18*i;
            double x=vector<double>{149.7,154.8,157.3,156.35,134.7}[i];
            vector<V> bones={{x-1.5-(i==3?2.9:0),518,z+(i==3?1.9:-.7)},{x,532,z},{x-.28,546.-(i==3?3:0),z+.51},
                {x-4.95,y-10.3,z+.8+(.8*i)},{x-8.7,y-3.4,z+.8+(1.13*i)},{x-9.6,y,z+.9+(1.28*i)}};
            if(i==4)bones={{138.6,490,15},{138.7,509,21.45},{137.1,524,27},{136.7,536.8,30.1},
                            {137.2,545,30.7},{138.3,549,30.6}};
            for(auto &b:bones)b.x*=s;
            auto path=[&](double t){return spline(bones,t);};
            auto radius=[&](double t){
                static Curve f{{0,.81},{.16,1.08},{.37,.97},{.48,1},{.72,.82},{.81,.79},{.91,.62},{.98,.31},{1,.03}};
                return r*f(t)*(.008+.992*smooth(0.,.081,t))*(i==4?1.+.52*bell(t,.193,.161):1.);
            };
            sweep(skin,12,24,path,radius,[&](V n,double t){
                double l=dot(n,V{.6*s,0,.8});
                V c=mix(rgb(0xedac97),rgb(0xffdcc5),sat(.69+l*.51));
                if(i==4)c=mix(rgb(0xffd9c2),c,smooth(.04,.42,t));
                return mix(c,rgb(0xf7ad99),.31*smooth(.72,1,t));
            },Z,.92,{.4,0x774736});
            if(i==4){
                auto& outline=parts.back().primitives[ink].pts;
                for(auto& p:outline)if(p.digit==4){
                    double fade=smooth(525.,503.,p.bind.y);
                    p.p=mix(p.p,p.bind,fade*.996);
                    p.c=mix(p.c,rgb(0xf2b79a),fade);
                }
            }
            // Nail beds on the outside of the curved distal phalanges.
            V out=i==4?V{-.3*s,0,.95}:V{.96*s,0,.28};
            grid(skin,8,5,[&](double u,double v){
                double t=.787+.108*cos(tau*u)*(.01+.99*v);
                V d=unit(path(t+.01)-path(t-.01));
                V b=unit(cross(d,out)),n=cross(b,d);
                double w=.51*v*sin(tau*u);
                V p=path(t)+(n*(.99-.48*w*w)+b*w)*radius(t);
                return Pt(p,mix(rgb(0xffc5b5),rgb(0xffead8),v*.6));
            });
            // Keep the sweep coordinates of the skin, nails and outline.
            // In a driving pose the same samples are swept around the rim.
            for(int material:{skin,ink}){
                int k=0;
                for(auto& p:parts.back().primitives[material].pts)if(p.digit==i){
                    int bodyCount=13*25;
                    int j=k-bodyCount;
                    double t=j<0?(k/13)/24.:.787+.108*cos(tau*(j%9)/8.)*(.01+.99*(j/9)/5.);
                    V d=unit(path(t+.0001)-path(t-.0001)),east=unit(cross(d,Z)),north=cross(east,d);
                    V off=p.p-path(t);
                    p.aux={t,dot(east,off),dot(north,off)};
                    k++;
                }
            }
            activeDigit=-1;
        }
    }
}
const Profile shin{
    {433,31,41,-32,33},{506,34.6,45,-42,39},{609,31.6,43,-40,47.6},
    {677,26,39,-32,51.8},{722,22.1,34.5,-25,54.5},{751,20.5,29,-27,55.2},
    {791,22.5,22.4,-30,56.4},{804,22.2,21.6,-30,56.7},{834,19,18.8,-25,57.5},
    {871,14.3,15.6,-20,58},{903,12.7,14.3,-19.7,58.2},{933,12.1,14,-19,58.2}
};
void legs(){
    part("17 / Legs");
    for(int s:{-1,1}){
        grid(skin,32,52,[&](double u,double v){
            double a=tau*u;
            static Curve high{{0,433},{.253,671},{.391,712},{.528,766},{.61,793},{.69,809},{1,933}};
            double y=high(v);
            V p=shin.point(a,y);p.x*=s;
            double cast=1-smooth(789,799,y+7*sin(a)+6*cos(a));
            V c=skinShade(sin(a)*.72,cos(a),y,s);
            c=mix(c,rgb(0xdf9982),.47*cast+.09*bell(y,896,10));
            c*=1-.117*smooth(789,742,y)+.081*bell(y,716,31)*smooth(.0,.82,cos(a));
            return Pt(p,c);
        },s,sepia,true);
    }
}
void makeBody(){torsoArms();hands();legs();}
} // namespace atelier
