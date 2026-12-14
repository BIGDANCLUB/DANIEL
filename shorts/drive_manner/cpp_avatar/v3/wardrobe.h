#pragma once
#include "portrait.h"
#include "drape.h"
namespace atelier {
const V binding=rgb(0x2b3250),crimson=rgb(0xb43142);
const Profile bodice{
    {189,20.3,16.5,-29.8},{195,24.8,19.3,-32.5},{210,34.5,35,-36},{230,48,55,-40},
    {247,59.3,75,-43},{260,65,85,-44},{276,69,89.8,-43},{284,69,89.6,-42.1},
    {299,65,84.6,-39.2},{311,58.2,74.2,-36},{317,56,69.7,-34.3},
    {335,52.7,66.9,-30},{348,55.1,70.5,-32},{353,53.7,68,-31},
    {358,49.9,62.3,-26}
};
const Curve bindingFront{{189,6},{195,11},{204,18.5},{221,23},{239,24},{253,21},{265,16.5},{275,13.5},{284,11.5}};
const Curve bindingBack{{189,-24},{195,-28},{204,-31},{221,-36},{239,-40.4},{253,-38.2},{265,-32},{275,-22},{281,-6},{284,11.5}};
const Curve sideAt{{284,11.5},{295,10},{311,11},{325,14.4},{340,16.9},{358,18}};
double seam(double y,int s){
    if(y>=284)return sideAt(y);
    return s==1?bindingFront(y):bindingBack(y);
}
V knitPoint(double u,double y,int side){
    double a=pi*(u-.5),w=bodice.w(y),bound=seam(y,side);
    double x=sin(a)*w;
    double z=mix(bound,side>0?bodice.f(y):bodice.b(y),pow(max(0.,cos(a)),.92));
    double rib=sin(pi*14*u);
    double depth=(sq(rib)-.45)*(.36+.29*bell(y,342,21))*(.35+.65*cos(a));
    double wave=sin(12*a+.17*y)*bell(y,340,22);
    z+=side*(depth*cos(a)+wave*.85*cos(a)+bell(y,277,36)*sq(sin(2*a))*3);
    x+=depth*sin(a)+wave*sq(cos(a))*.68;
    return {x,y,z};
}
V knitShade(double u,double y,int side){
    double a=pi*(u-.5);
    double light=.94+.063*cos(2.6*a)+.04*bell(y,268,27)-.23*bell(y,311,26)
               -.18*bell(y,355,6.5)-.12*bell(y,195,5.5)-.04*bell(y,332,5);
    light+=.039*sin(12*a+.17*y)*bell(y,341,20);
    if(side<0)light*=.89;
    return mix(crimson*light,rgb(0x761d35),.22*smooth(.64,1.5,abs(a)));
}
void collar(){
    part("11 / High neck");
    const Curve neck{{0,22.6},{.15,22.5},{.6,23.1},{.8,24},{1,26.3}};
    auto ring=[&](double u,double v,double extra){
        double a=tau*u,r=neck(v)+extra;
        return V{r*spow(sin(a),1-.17*pow(v,4)),166.7+22*v+(5.7+1.3*v)*cos(a),-5.5+spow(cos(a),1-.22*pow(v,4))*(r+1)};
    };
    grid(cloth,56,7,[&](double u,double v){
        return Pt(ring(u,v,0),crimson*(.88+.12*cos(tau*u)-.07*bell(v,.91,.14)));
    },1,{.7,0x501325},true);
    for(int edge:{0,1}){
        grid(cloth,56,5,[&](double u,double v){
            double t=edge+(v-.5)*.234;
            V p=ring(u,t,.65+.6*sin(pi*v)+1.14*edge);
            return Pt(p,binding*(.84+.12*cos(tau*u)+.09*sin(pi*v)));
        },1,{.55,0x171933},true);
        grid(cloth,56,2,[&](double u,double v){
            double t=edge+(edge?.115:-.115);
            V p=ring(u,t,.72-6*v);
            return Pt(p,binding*(.86-.3*v));
        },edge?-1:1,{},true);
    }
}
void jersey(){
    part("12 / Rib knit");
    Bitmap map(1024,512);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double u=(i+.5)/map.w,v=(j+.5)/map.h;
        double f=14*u;
        double r=abs(f-round(f));
        double d=bell(r,0,.033);
        double yarn=sin(tau*(f*6+.11*zig(v*68)))*.013+.008*cos(tau*v*69);
        V c=white*(.97-.10*bell(r,0,.115)+.028*bell(r,.16,.09)+yarn);
        map.set(i,j,mix(c,V{174,134,150},d*.93));
    }
    int rib=paint("Minase | ribbed merino",map);
    const Curve knitHeight{{0,190},{.25,235},{.5,281},{.75,326},{.89,348},{1,358}};
    for(int side:{-1,1}){
        grid(rib,70,32,[&](double u,double v){
            double y=knitHeight(v);
            return Pt(knitPoint(u,y,side),knitShade(u,y,side),u,(y-190)/168);
        },side,{.63,0x511426});
    }
    part("13 / Armhole piping");
    // Shoulder skin behind the curved openings, joined under the bias tape.
    for(int s:{-1,1}){
        grid(skin,16,22,[&](double u,double v){
            double y=193+90.9*v,z=mix(seam(y,-1),seam(y,1),u);
            double x=bodice.w(y)-1.3+sin(pi*u)*3.3*sin(pi*v);
            V c=mix(porcelain,apricot,.62*smooth(222,270,y)+.17*sq(cos(pi*u)));
            return Pt({s*x,y,z},c);
        },-s);
    }
    for(int s:{1,-1}){
        auto path=[&](double t){
            double y=192.+91.96*sin(t*pi);
            int side=t<.5?1:-1;
            V p{(bodice.w(y)-.8)*s,y,seam(y,side)};
            p.z+=.89*side;
            return p;
        };
        sweep(cloth,12,48,path,[](double t){return 2.9+.47*sin(t*pi);},
            [&](V n,double t){return binding*(.94-.12*n.y+.07*n.x*s-.11*smooth(.46,.55,t));},X,.87,{.53,0x131629});
    }
    collar();
}
const Profile band{{354.9,49.7,63.1,-26.3},{356.6,51.4,64.9,-27},{360,51.5,65.4,-27},
    {371,51.4,65.2,-26.9},{374.3,51.3,65,-26.5},{375.1,50.6,64,-26}};
void belt(){
    part("14 / Black belt");
    grid(leather,72,10,[](double u,double v){
        double a=tau*u,y=mix(355.,375.,v);
        V p=band.point(a,y);
        V c=mix(rgb(0x11121e),rgb(0x242638),.71+.24*cos(4*a));
        c*=.82+.2*sin(v*pi)+.13*bell(v,.19,.09)-.21*bell(v,.04,.07);
        return Pt(p,c);
    },1,{.72,0x0e0e18},true);
    for(double a:{-.77,.77,2.12,-2.12}){
        grid(leather,12,8,[&](double u,double v){
            double w=(u-.5)*.13,y=354+22*v;
            V p=band.point(a+w,y);p.y=y;
            p+=V{sin(a+w),0,cos(a+w)}*(.9+sin(u*pi)*1.17-.84*pow(2*v-1,6));
            return Pt(p,rgb(0x2a2d41)*(.59+.4*sin(pi*pow(u,.6))));
        },1,{.45,0x111221});
    }
    for(double x:{-25.,-16.,16.,25.}){
        double a=asin(x/51.5);
        ell(leather,band.point(a,365)+Z*.19,{.85,1.02,.27},rgb(0x10101c),8,5,{},a);
    }
    part("15 / Buckle");
    // Rounded rectangle with a polished bevel, opening and separate tongue.
    vector<V> rim;
    for(int k=0;k<4;k++)for(int j=0;j<6;j++){
        double a=pi*.5*(k+j/5.);
        double x=(k==0||k==3?7.85:-7.85)+.9*cos(a),y=k<2?7.3:-7.3;
        rim.push_back({x,365.35+y+.9*sin(a),66.8});
    }
    grid(metal,rim.size(),10,[&](double u,double v){
        int i=lround(u*rim.size())%rim.size();
        V t=unit(rim[(i+1)%rim.size()]-rim[(i+rim.size()-1)%rim.size()]);
        V n=cross(t,Z);double w=tau*v;
        V p=rim[i]+n*spow(sin(w),.48)*1.27+Z*spow(cos(w),.48)*1.12;
        return Pt(p,gold(w+.28*n.y+.14*n.x+.23)*(.92+.13*bell(u,.59,.16)));
    },-1,{.24,0x39251c},true);
    stroke({{-8.6,365,67.9},{-6.1,365,67.9},{-4,365,67.4}},rgb(0xffd481),.63,6,0,Z,metal);
}
const Profile flare{{371,49.9,62,-26},{376,54.7,64.1,-27},{401,66.8,68.5,-41.5},{451,85.1,78,-59.5},
  {500,97.2,87.7,-73.3},{602,122.6,107.3,-96},{700,145.7,124.7,-119.4},{780,164.5,136.8,-137.5}};
void skirt(){
    part("16 / Pleated skirt");
    // Valley lines share a phase with the fabric geometry. A narrow, sharp
    // cel shadow grows from each pinch into the recessed face of the fold.
    constexpr int count=14;
    auto pleat=[](double u,double t){
        double a=tau*u;
        return count*u-.16+.06*sin(3*a+.6)+.038*sin(5*a-.76)*(t-.5);
    };
    Bitmap weave(4096,512);
    for(int j=0;j<weave.h;j++)for(int i=0;i<weave.w;i++){
        double u=(i+.5)/weave.w,t=(j+.5)/weave.h;
        double k=pleat(u,t),l=round(k),r=k-l,d=abs(r);
        double a=l*tau/count;
        double l0=.13+.14*sin(3*a+.21),r0=.23+.12*cos(5*a+1.7);
        double left=sat((t-l0)/(1-l0))*(.2+.032*cos(a*5+.2));
        double right=sat((t-r0)/(1-r0))*(.155+.028*cos(2*a));
        double margin=(r<0?left:right)-d;
        double crease=smooth(-.007,.002,margin)*smooth(.001,.052,left+right);
        double seam=bell(d,0,.011)*(.6+.4*cos(4*a+.48))*smooth(.47,.08,t);
        V base=rgb(0x343a56)*(.975+.028*cos(u*tau*3+.8)+.027*sin(a*4.));
        V shade=rgb(0x1e2339)*(.94+.1*cos(a*4.)+.065*sq(t));
        V c=mix(base,shade,.93*crease);
        c*=1.-.36*seam-.062*bell(d,0,.124)+.037*bell(d,.26,.14)*t;
        weave.set(i,j,c);
    }
    int wool=paint("Minase | midnight twill",weave);
    auto panel=[&](double u,double v){
        double t=pow(v,1.15),a=tau*u;
        double k=pleat(u,t),r=k-round(k),d=abs(r);
        double h=764+4*sq(cos(a))+1.44*cos(5*a)-5.64*bell(r,0,.14)+3.75*pow(sin(pi*d),.74);
        double y=mix(371.,h,t);
        double fold=bell(r,-.003,.098);
        double pinch=1.3*bell(t,0,.07)*bell(r,0,.065);
        double deep=(13.3+2.6*sin(a*3+.4))*pow(t,.86)*fold+pinch;
        double crown=1.45*sin(pi*d)*t+1.24*t*sin(4*a);
        double a2=a+.008*sin(tau*r)*t+.008*t*t*cos(2*a);
        V p=flare.point(a2,y);
        p+=V{sin(a2),0,cos(a2)}*(crown-deep);
        double l=1.-.035*sq(t)-.07*fold-.137*bell(y,374,6.5)-.027*smooth(761,775,y);
        return Pt(p,white*l,u,t);
    };
    auto shape=[&](double u,double v,bool sit){
        Pt a=panel(u,v);
        if(sit)a.p=seatedPanel(u,v,a.p);
        return a;
    };
    clothGrid(wool,224,54,shape,1,{.72,0x131625});
    // Tension lines gather towards the hip and turn over the patella.
    // Barycentric sampling follows the triangulation of the pleats. These
    // strips sit inside the standing cloth, and appear only with seatDrape.
    auto sample=[&](double u,double v,bool sit){
        double x=u*224.,y=v*54.;
        double i=floor(x),j=floor(y),f=x-i,g=y-j;
        auto p=[&](int a,int b){return shape((i+a)/224.,(j+b)/54.,sit).p;};
        if(f+g<1.)return p(0,0)*(1.-f-g)+p(1,0)*f+p(0,1)*g;
        return p(1,1)*(f+g-1)+p(0,1)*(1.-f)+p(1,0)*(1.-g);
    };
    for(int side:{1,-1}){
        struct Seam{double u,v,du,dv,sag,width;};
        for(auto [u0,v0,du,dv,sag,w]:vector<Seam>{
            {.007,.107,.128,.086,-.044,.014},{.056,.121,.131,.119,-.036,.007},
            {.028,.183,.117,.081,-.023,.004},{.177,.16,.079,.121,.024,.011},
            {.164,.21,.112,.123,.01,.006},{.07,.557,.138,.075,-.018,.009},
            {.134,.61,.115,.073,-.009,.0046},{.138,.719,.081,-.036,-.012,.0055},
            {.225,.312,.08,.177,.043,.023},{.24,.416,.076,.137,.033,.012}
        }){
            clothGrid(wool,36,4,[&](double t,double r,bool sit){
                double d=pow(.012+sin(pi*t),.81);
                double u=side*(u0+du*t)+.0021;
                if(u<0)u+=1;
                double v=v0+dv*t+sag*sin(pi*t)+w*d*(r-.5)+.005*side*sin(8*u);
                V p=sample(u,v,sit);
                double a=u*tau;
                double tilt=1.32*smooth(.01,.18,v)*smooth(.86,.51,v);
                V exterior{sin(a),-sin(tilt)*cos(a),cos(tilt)*cos(a)};
                p+=sit?exterior*.34:V{sin(a),0,cos(a)}*(-3.6);
                double c=1-.31*bell(r,.33,.31)*d+.085*bell(r,.99,.19)*d;
                return Pt(p,white*c,u,pow(v,1.15));
            },side);
        }
    }
    auto lining=[&](double u,double v,bool sit,double offset){
        auto a=shape(u,v,sit);
        double theta=tau*u;
        V inside{-sin(theta),0,-cos(theta)};
        if(sit){
            double tilt=1.41*smooth(0.,.24,v)*smooth(.876,.53,v);
            inside={-sin(theta),sin(tilt)*cos(theta),-cos(tilt)*cos(theta)};
        }
        a.p+=inside*offset;
        a.p.y-=offset*.245;
        return a;
    };
    clothGrid(ends,224,21,[&](double u,double v,bool sit){
        auto a=lining(u,.43+.57*v,sit,1.26);
        a.c=rgb(0x15182b)*(.8+.2*v);
        return a;
    },-1);
    clothGrid(cloth,224,3,[&](double u,double v,bool sit){
        auto a=lining(u,1.,sit,1.26*v);
        a.p.y+=.36*sin(pi*v);
        a.c=rgb(0x141629);return a;
    },-1);
}
void makeClothes(){jersey();belt();skirt();}
} // namespace atelier
