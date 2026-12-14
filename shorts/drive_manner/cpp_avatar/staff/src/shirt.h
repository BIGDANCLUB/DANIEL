#pragma once
#include "paint.h"
namespace atelier::tailor {
const Profile torso{
    {196,28,31,-32},{204,46,36,-40},{211,74,43,-48},{217,117,48,-52},
    {227,124,53,-56},{255,127,62,-66},{289,123,70,-71},{320,116,75,-72},
    {344,110,76,-68},{381,99,73,-63},{400,94,71,-59},{415,94,70,-60},
    {425,93,71,-61},{445,87,67,-59},{480,82,64,-57}
};
const Profile throat{
    {108,22,15,-24},{135,30,25,-28},{165,30.5,31,-32},{182,30.6,32,-32},
    {200,31.1,35,-31},{211,35,42,-30},{226,39,52,-31},{242,46,54,-35},{260,57,53,-36}
};
const Line hem(.67,0x51434a);
const V gray=rgb(0x978b92),pearl=rgb(0xf9f5f5),ivory=rgb(0xfdfbfb),shade=rgb(0xd3cbd0);
V on(const Profile& profile,double x,double y,int s=1,double exp=.91){
    double a=asin(spow(clamp(x/profile.w(y),-1.,1.),1/exp));
    return profile.point(s>0?a:pi-a,y,exp);
}
const Curve open{{195,19},{210,15.2},{219,9.16},{228,6.2},{242,0},{250,0}};
V shirtPoint(double x,double y,int s=1){
    V p=on(torso,x,y,s);
    double base=p.z;
    double b=abs(x),f=s==1?1:0;
    p.z+=s*(.91*bell(b,99,5)*bell(y,304,39)-1.24*bell(b,82,4)*bell(y,363,77));
    p.z+=f*1.12*bell(b,open(y)+6,7)*smooth(286,259,y);
    p.z+=s*(1.8*bell(y,426.-.23*b,6)-1.2*bell(y,435.-.26*b,5))*smooth(50,80,b);
    p.z=mix(base,p.z,smooth(1.,.946,b/torso.w(y)));
    return p;
}
V shirtColor(double x,double y,int s){
    double a=abs(x),q=a/torso.w(y);
    V c=mix(ivory,rgb(0xe7e1e4),.29+.33*q+.17*sin(.09*x)*sin(y*.046));
    c=mix(c,rgb(0xc4bbc0),.66*smooth(.84,1,q)*bell(y,317,57));
    c=mix(c,rgb(0xd4cdd2),.72*bell(a,97.-.17*(y-321),6)*bell(y,331,84));
    c=mix(c,rgb(0xc2b7bf),.55*bell(y,435-.26*a,5));
    if(s>0){
        c=mix(c,shade,.88*smooth(53,43,a)*smooth(256,228,y-4*(q-.5)));
        c=mix(c,shade,.88*bell(a,65+7*smooth(212,290,y),13));
        c=mix(c,rgb(0xd0c8ce),.66*bell(a,(251-y)*1.25,4)*bell(y,231,14));
    }else{
        c=mix(c,shade,.93*bell(a,abs(.475*(y-335)),13));
        c=mix(c,rgb(0xd7cfd4),.74*bell(a,8,3.2)*bell(y,280,38));
    }
    return c;
}
void neck(){
    part("08 / Neck");
    Bitmap tex(768,512);
    for(int j=0;j<tex.h;j++)for(int i=0;i<tex.w;i++){
        V p=throat.point(tau*(i+.5)/tex.w,111+149*(j+.5)/tex.h);
        double y=p.y,x=abs(p.x);
        double cut=200.-.59*x-.018*sq(x)-1.3*bell(x,0,3);
        V c=mix(rgb(0xffdfca),rgb(0xf5bfa4),.44*smooth(12,35,x));
        c=mix(c,rgb(0xd78b72),.57*smooth(cut+.77,cut-.74,y));
        c=mix(c,rgb(0xd78264),.47*bell(x,26-.301*(y-180),1.41)*bell(y,198,15));
        c=mix(c,rgb(0xc2745a),.47*smooth(0,-29,p.z));
        tex.set(i,j,c);
    }
    int neckMap=paint("Neck | under-chin shade",tex);
    grid(neckMap,56,36,[&](double u,double v){
        return Pt(throat.point(tau*u,111+149*v),white,u,v);
    },1,{.55,0x654034},true);
}
void button(V p,double r){
    ell(metal,p,{r,r,.87},rgb(0xd3cbd0),16,9,{.24,0x84737a});
    ell(metal,p+Z*.68,{.83*r,.83*r,.76},rgb(0xfffbf8),16,8);
    for(int j:{-1,1})for(int i:{-1,1})
        ell(detail,p+V{j*r*.212,i*r*.212,1.38},{.341,.341,.21},rgb(0x82787e),7,5);
}
void body(){
    part("10 / White cotton shirt");
    for(int s:{1,-1}){
        for(int side:{-1,1})grid(cloth,34,54,[&](double u,double v){
            double y=204+264*v;
            double t=side*u,a=(s>0?open(y)+12*smooth(215,203,y):0.);
            double x=side*mix(a,torso.w(y),sin(abs(t)*pi*.5));
            return Pt(shirtPoint(x,y,s),shirtColor(x,y,s));
        },side*s,hem);
    }
    // The open collar exposes the throat above the crossing plackets.
    for(int s:{-1,1}){
        auto strip=[&](double u,double v){
            double y=mix(219.,s>0?294.:250.,v);
            double f=smooth(230,251,y);
            double x=s*(open(y)+14*u-7*f);
            return shirtPoint(x,y)+Z*(1.31+.38*sin(pi*u)+(s>0?.47:0));
        };
        grid(ends,9,28,[&](double u,double v){
            V p=strip(u,v);
            return Pt(p,mix(pearl,shade,.6*smooth(247,213,p.y)));
        });
        for(double u:{0.,1.})wire([&](double t){return strip(u,t);},gray,.29,38,0);
    }
    button(shirtPoint(.2,253)+Z*2.45,3.22);
    // Shoulder yoke and two pressed seams on the rear.
    wire([&](double t){
        double x=231*(t-.5);
        return shirtPoint(x,272-4*sq(x/115.),-1)-Z*.61;
    },rgb(0xc0b3bb),.5,52,.28);
    for(double x:{-7.55,7.55})wire([&](double t){
        return shirtPoint(x,272+102*t,-1)-Z*.54;
    },rgb(0xccc2c9),.38,30,.92);
}
void collar(){
    part("09 / Open collar");
    const Line piping(.52,0x776970);
    for(int s:{1,-1}){
        auto band=[&](double u,double v){
            double a=mix(.214,pi,u);
            double x=(33.2+6.77*v)*sin(a);
            double y=184.15+19.55*v+(26.2-3.68*v)*smooth(-.36,1,cos(a));
            V p={s*x,y,(37.+10.3*v)*cos(a)};
            if(cos(a)>.15)p.z=mix(p.z,max(p.z,shirtPoint(x,y).z+4.13),smooth(.15,.8,cos(a)));
            return p;
        };
        grid(ends,48,12,[&](double u,double v){
            V p=band(u,v);
            V c=mix(pearl,rgb(0xccc2c9),.54*bell(u,.18,.124)+.24*pow(v,3));
            return Pt(p,c);
        },s,piping);
        for(double v:{0.,1.})wire([&](double t){return band(t,v);},gray,.35,58);
        wire([&](double t){return band(0,t);},gray,.33,12);
        grid(ends,44,5,[&](double u,double v){
            V p=band(u,1.);
            V q=p;
            q.x*=.78;q.y+=12;q.z*=.72;
            return Pt(mix(p,q,v),shade);
        });
        auto leaf=[&](double u,double v){
            V top=band(.073+.581*u,.022);
            top.x+=s*.75; top.z+=2.53;
            V tip=spline(vector<V>{{s*43.3,237,59.2},{s*46.35,211.,48.1},{s*43.,205.,16.4},{s*42.,203.,-12.},{s*38.,203.,-19.}},u);
            V p=mix(top,tip,v);
            p.x+=s*2.5*sin(pi*v)*sin(pi*u);
            p.z+=4.25*sin(pi*v);
            if(p.z>0) p.z=mix(p.z,max(p.z,shirtPoint(p.x,p.y).z+6.52),smooth(8,38,p.z));
            return p;
        };
        grid(ends,29,16,[&](double u,double v){
            V c=mix(ivory,rgb(0xe1dbdf),.26+.22*v+.39*sin(pi*u)*sin(pi*v));
            return Pt(leaf(u,v),c);
        },s);
        for(double u:{0.,1.})wire([&](double v){return leaf(u,v);},rgb(0x6c5e64),.487,22);
        for(double v:{0.,1.})wire([&](double u){return leaf(u,v);},rgb(0x82737c),.48,36);
        if(s<0)button(band(.039,.56)+Z*1.27,2.87);
        else wire([&](double t){return band(.025+.067*t,.624-.218*t)+Z*.76;},gray,.44,10,.93);
    }
}
void shirt(){neck();body();collar();}
} // namespace atelier::tailor
