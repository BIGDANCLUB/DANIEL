#pragma once
#include "mesh.h"
namespace atelier {
int locks;
constexpr int variants=8;
double hairV(double y){return y<100?y*.006:.60+(y-100)*.00112;}
double hairU(int id,double u){return (id%variants+.014+.972*u)/variants;}
const V shadowHair=rgb(0x201d24);
void silk(){
    // A broken specular band, fibres and inked edges follow each curved lock.
    Bitmap map(variants*256,1024);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double v=(j+.5)/map.h,y=v<.60?v/.006:100+(v-.6)/.00112;
        int k=i/256;
        double u=sat(((i%256+.5)/256.-.014)/.972);
        double t=u+.67*k, e=min(u,1-u),ridge=sin(pi*u);
        double glint=zig(t*4.3+.33)+.62*zig(t*7.45)+.34*zig(t*13.1)+.24*zig(t*17.3);
        double tone=sin(12*t+sin(y*.018))*1.3+.56*cos(41*t)+.43*sin(121*t);
        double sheen=3*bell(y,46,24)+2*bell(y,245,95)-6*smooth(310,410,y);
        V c=rgb(0x302d33)+V{1,1,1}*(tone+sheen+1.5*ridge-6.8*pow(1-ridge,2));
        c=mix(c,rgb(0x16141a),.87*bell(e,0,.037));
        c+=V{1,1,1}*bell(u,.09,.03)*5.6*bell(y,62,54);
        c*=1.-.22*bell(e,.098,.008)*bell(y,104,41);
        double split=u+.02*sin(y*.053+k);
        c*=1.-.19*bell(split,.13+.04*zig(k*2.7),.006)*bell(y,81,58)
             -.11*bell(split,.77-.15*zig(k*1.4),.005)*bell(y,318,72);
        double cy=50.+3*sin(3.4*t)+glint*1.88;
        double r=3.2+1.72*zig(t*3.13)+1.65*zig(t*7.07)+.91*zig(t*13.4);
        double flake=smooth(r+.52,r-.25,abs(y-cy))*smooth(.02,.35,ridge);
        double shimmer=bell(y,cy,7)*(.5+.4*zig(4.5*t));
        c+=V{22,21,26}*(flake*(1+.25*zig(t*9))+.39*shimmer);
        map.set(i,j,c);
    }
    locks=paint("Minase | hair glints",map);
}
const Profile curtain{
    {94,64.7,-17,-78.5},{112,64.2,-28,-79},{143,63.8,-23,-80},
    {180,64.9,-21,-82},{202,66.5,-33,-83},{235,67.8,-35,-86.5},
    {267,68.5,-31,-90},{313,72.,-23,-94},{350,73,-16,-95.5},
    {375,70.5,-15,-94},{401,62,-13,-85},{418,50,-14,-69}
};
// Scalp and the long curtain at the nape share position and tangent at the crown.
V crown(double a,double y){
    double c=cos(a),s=sin(a);
    double f=sqrt(max(.0001,1-sq((94-y)/84.)));
    return {64.7*s*f,y,-7+(c<0?71.5:69)*c*f-10*smooth(73,94,y)*(1-abs(c))};
}
V cascade(double a,double y){
    if(y<94)return crown(a,y);
    return {curtain.w(y)*sin(a),y,curtain.f(y)+(curtain.f(y)-curtain.b(y))*cos(a)};
}
const Curve cascadeY{{0,10.01},{.1,14},{.2,29},{.35,70},{.49,125},{.68,265},{.84,356},{1,412}};
void backHair(){
    part("04 / Hair underlayer");
    ell(hair,{0,15,-7},{16,4.95,16},rgb(0x302d33),22,6);
    // A recessed hairline leaves the forehead visible in the narrow partings.
    grid(hair,42,15,[](double u,double v){
        double a=(u-.5)*pi;
        double y=10.015+(49+51*pow(sin(a),6))*v*v;
        V p=crown(a,y);
        p.z-=smooth(22,66,y)*(3+5*cos(a));
        return Pt(p,mix(rgb(0x333037),shadowHair,v));
    });
    grid(hair,48,30,[](double u,double v){
        double a=(u+.5)*pi;
        double y=cascadeY(v*.813)+14*v*sq(cos(a));
        V p=cascade(a,y);
        p.z+=(2+6*smooth(260,359,y))*max(0.,-cos(a));p.x*=1-.052*smooth(265,346,y);p.y+=1.1*smooth(42,15,y);
        return Pt(p,rgb(0x221f26));
    });
    // underside, partially curved inwards around both shoulders
    grid(hair,40,28,[](double u,double v){
        double a=(u+.5)*pi;
        double y=52+v*(284+19*sq(cos(a)));
        V p=cascade(a,y);
        p.x*=.95-.09*sq(cos(a));
        p.z+=(-cos(a))*(27+10*bell(y,184,39)+11*bell(y,294,56));
        return Pt(p,shadowHair*(.78+.32*abs(sin(a))+.06*cos(43*a)));
    },-1);
    part("05 / Hair lengths");
    constexpr int N=14;
    for(int i=0;i<N;i++){
        double mid=pi*.5+pi*(i+.5)/N;
        double bias=sin(5.7*i+.2);
        double top=413-21*sq(sin(mid))+3*bias;
        auto sheet=[&](double u,double v,int layer){
            double y=cascadeY(v)+(top-412)*smooth(.68,1,v);
            double t=smooth(341+8*bias,top,y),end=smooth(364+6*bias,top,y);
            double half=pi/N*(.592+.046*sin(i*2.2))*(1-.993*pow(t,2.74));
            double a=mid+(u*2-1)*half+.018*sin(.016*y+2*i)+.026*bias*t;
            a+=.26*sin(mid)*t*t*t;
            V p=cascade(a,y);
            V n{sin(a),0,cos(a)};
            double lift=smooth(10,68,y);
            double thick=lift*(.56+1.65*sin(pi*u)+.78*sin(1.62*i)+1.9*t)*(1-.93*pow(t,3));
            if(layer)thick-=(7+17*smooth(86,238,y))*(1-.998*pow(t,1.65))*sin(pi*u);
            p+=n*thick;
            double curl=pow(end,3.52)*sq(t);
            p.x=p.x*(1.-.43*curl)+sgn(p.x)*end*2.7*bias;
            p.z+=(13+6*cos(3.8*i))*end*end;
            p.y-=.82*sq(sin(a*7))*bell(y,14,9)*smooth(10,12,y);
            double light=.98-.12*bell(y,106,38)+.064*cos(i*1.63)-.16*t;
            return Pt(p,layer?shadowHair*(.98-.23*sin(u*pi)):white*light,hairU(i,u),hairV(y+2.5*sin(a*3)));
        };
        grid(locks,8,42,[&](double u,double v){return sheet(u,v,0);},1,{.45,0x16141a});
        grid(hair,6,28,[&](double u,double v){return sheet(u,v,1);},-1);
    }
    // Shorter layers beneath the long locks fill the centre of the
    // silhouette. Their tips turn towards the back of the waist.
    for(int k=-2;k<=2;k++){
        double a=pi+.38*k;
        double end=412.5-8.1*abs(k)+1.9*k;
        auto tip=[&](double u,double t,int underside){
            double y=mix(269.,end,t);
            double bend=pow(t,4);
            double width=(1.-.998*pow(t,5))*(.192-.026*abs(k));
            double theta=a-.051*k*bend+width*(u*2.-1.);
            V p=cascade(theta,y);
            V n{sin(theta),0,cos(theta)};
            double rise=mix(-9.,1.3,smooth(.08,.72,t));
            p+=n*(rise+(underside?-6.:1.6)*sin(u*pi)*(1-bend));
            p.z+=bend*(13.6+2.3*cos(k*1.98));
            p.x*=1.-.29*bend;
            return Pt(p,underside?shadowHair:white*(.92-.17*bend),hairU(k+4,u),hairV(y));
        };
        grid(locks,8,19,[&](double u,double t){return tip(u,t,0);},1,{.34,0x16131b});
        grid(hair,4,19,[&](double u,double t){return tip(u,t,1);},-1);
    }
}
struct Fibre {
    V p;
    double r;
    Fibre(double x=0,double y=0,double z=0,double r=0):p{x,y,z},r(r){}
    Fibre operator+(Fibre q)const{auto a=p+q.p;return {a.x,a.y,a.z,r+q.r};}
    Fibre operator-(Fibre q)const{auto a=p-q.p;return {a.x,a.y,a.z,r-q.r};}
    Fibre operator*(double v)const{return {p.x*v,p.y*v,p.z*v,r*v};}
};
// A swept, lenticular section gives each lock two curved sides and a sharp tip.
void lock(int id,vector<Fibre> path,double light=1,int mirror=1,double thickness=.34,double twist=0){
    int steps=(path.size()-1)*5;
    auto surface=[&](double u,double v,int inner){
        Fibre f=spline(path,v);
        V c=f.p;
        double angle=atan2(c.x,max(1.,c.z+6)*.84)+twist;
        V h{cos(angle),0,-sin(angle)};
        V d=unit(spline(path,min(1.,v+.001)).p-spline(path,max(0.,v-.001)).p);
        h=unit(h-d*dot(h,d));
        V n=unit(cross(h,d));
        double r=max(.018,f.r)*(.91+.09*smooth(.968,.86,v));
        V p=c+h*(r*(2*u-1))+n*((inner?-thickness*1.55:thickness)*r*4*u*(1-u));
        p.x*=mirror;
        double l=light*(1-.17*smooth(75.,122.,p.y)-.13*bell(v,.012,.17)+.046*cos(8*u+id));
        return Pt(p,inner?shadowHair*(.74+.23*sin(u*pi)):white*l,hairU(id,u),hairV(p.y+1.6*sin(id*2.3)+4*(.5-u)));
    };
    grid(locks,8,steps,[&](double u,double v){return surface(u,v,0);},mirror,{.38,0x141218});
    grid(hair,4,steps,[&](double u,double v){return surface(u,v,1);},-mirror);
    if(path.front().p.y<26 && path.back().p.y<140){
        // Tapered ink strand, inset slightly from the edge of the lock.
        grid(ends,1,24,[&](double u,double v){
            double t=.072+.89*v;
            double w=(.2*sin(v*pi)+.012)/max(.8,spline(path,t).r);
            Pt p=surface(.066+.08*sq(v)+(u-.5)*w,t,0);
            V n=unit(p.p-V{0,88,-7});
            return Pt(p.p+n*.14,rgb(0x1c1821));
        },mirror);
    }
}
void fringe(){
    part("06 / Hair frame");
    for(int s:{-1,1}){
        // Brushed-back temple sections and fine flyaways
        lock(3,{{1,10.2,1,.18},{19,13.8,6,7},{40,26,6,12},{55,47,3,14},{61.5,73,-5,15},
              {61,101,-28,8},{61,145,-33,10},{65,193,-29,6},{69,238,-33,1.1},{71,266,-28,.01}},.98,s,.37);
        lock(0,{{1.2,11.15,7,.2},{16,14,18,7},{35,25,27,12},{49,44,30,14},{55,65,24,15},
             {55,82,9,12},{53,92,-5,7},{50,96,-24,.06}},1.03,s,.4);
        lock(6,{{.5,14.5,19,.2},{14,16.5,29,6},{31,27,40,9},{43,47,43,11},{49,72,33,12},
              {49,89,16,8},{49,99,5,4},{49,106,1,.04}},.95,s,.4);
        lock(1,{{.3,15.7,25,.08},{12,17.4,34,2.4},{24,23.9,43,2.8},{39,40,52,3.3},
            {48,57,49,2.7},{51,74,39,1.3},{47,93,32,.03}},1.08,s,.44);
        lock(7,{{1,17.6,29,.2},{18,23,40,8},{37,38,50,9},{47,62,45,8.5},{49,85,34,6.7},
              {47,106,20,4.4},{43,124,20,2.15},{36,136,25,.02}},1.04,s,.42,-.13);
        lock(5,{{29,33,47,.2},{40,50,53,4.6},{43,73,46,4},{43,96,39,2.5},
             {41.4,113,34,1.27},{35.4,124.5,33,.03}},1.08,s,.46,-.16);
        lock(4,{{37,36,43,.2},{50,56,40,1.45},{54,80,28,1.6},{53,103,11,1.15},
              {51,130,10,.77},{42,147,20,.02}},.95,s,.42,-.18);
        lock(2,{{42,32,28,.1},{58,58,23,2.3},{67,89,5,1.25},{69,115,-24,1.08},{67,136,-28,.7},{62,152,-30,.02}},.98,s,.39);
        // Wisps at either side of the long silhouette
        lock(7,{{33,167,-64,.1},{49,219,-70,3.6},{59,270,-72,4.6},
          {67,317,-79,4.3},{67,351,-84,3.75},{63,378,-83,2.7},{51,397,-74,.025}},1.01,s,.76);
        lock(2,{{36,159,-53,.08},{51,220,-67,3.4},{64,277,-77,1.8},
          {71,323,-86,1.36},{70,363,-91,1.11},{67,382,-87,.8},{61,391,-80,.03}},1.04,s,.7);
        lock(4,{{60,70,-32,1},{65,117,-31,4.8},{63,180,-45,5.6},{68,259,-54,6.6},
          {74,319,-60,7},{74,363,-54,4},{71,384,-44,2.3},{63,398,-31,.03}},1.03,s,.67);
        lock(1,{{55,74,-48,.2},{61,113,-54,1.9},{63,177,-61,2.8},{72,262,-69,2.7},
          {79,327,-72,1.43},{77,371,-61,.79},{71,390,-48,.04}},1.04,s,.7);
    }
    part("07 / Fringe");
    lock(2,{{0,17,26,.1},{-14,21,40,6},{-27,37,53,10},{-32,58,60,9},{-34,79,57,6.4},
         {-37,96,49,3.5},{-38,107,38,.03}},.98);
    lock(1,{{1,17,27,.1},{-8,22,43,5.3},{-18,38,59,8.1},{-21,59,66,8.2},{-24,80,67,6.5},
         {-29,95,60,3.3},{-34,105,53,.04}},1.03);
    lock(4,{{2,18,33,.1},{-5,25,48,4.75},{-10,45,66,7.6},{-12,67,72,6},{-16,85,69,4.2},
         {-21,98,63,1.8},{-26,103,55,.02}},.96);
    lock(5,{{0,17,30,.1},{12,20,41,6},{24,34,56,8.9},{30,55,61,8.1},{35,78,56,5.6},
         {39,94,44,2.1},{38.5,101,38,.02}},.98);
    lock(7,{{1,17.6,31,.1},{9,24,50,5},{15,43,65,7},{18,68,69,4.6},{17,88,66,3.9},
         {13,100,61,1.7},{7,105.5,56,.02}},1.05);
    lock(0,{{1.2,18,33,.1},{6,26,51,5},{10,46,68,8},{11,66,73,7.5},{10,86,71,5.1},
         {6,100,65,2},{.5,107,57,.04}},.98);
    lock(3,{{1,18,34,.1},{1,24,49,4.7},{.4,41,67,6.6},{.5,63,73,8},{.7,83,71,7.1},
         {-1,99,68,4},{-7.4,108,60,.03}},1.04);
    lock(0,{{-12,22,39,.2},{-25,30,52,.97},{-41,52,57,1.03},{-51,77,47,.85},
        {-50,94,42,.52},{-47,108,33,.04}},1.08,1,.49);
    lock(6,{{1,22,44,.1},{-4,34,62,2.1},{-5.5,57,74,2.2},{-5.2,76,75,1.36},
         {-8,94,70,.74},{-13,104,62,.025}},1.09);
    lock(1,{{10,27,48,.1},{18,42,64,2.5},{21.3,61,66,1.6},{22,80,63,.79},{18.3,91,59,.025}},1.05);
}
void makeHair(){silk();backHair();fringe();}
} // namespace atelier
