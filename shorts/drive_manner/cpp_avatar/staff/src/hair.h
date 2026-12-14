#pragma once
#include "mesh.h"
#include "paint.h"
namespace atelier {
int locks;
constexpr int variants=16;
const V shadowHair=rgb(0x211f25);
double hairV(double y){ return y/192.; }
double hairU(int id,double u){return ((id%variants)+.013+.974*u)/variants;}
void silk(){
    // One atlas tile per bundle. The broken band has a wide penumbra, a few
    // bright, tapered fibres and dark comb lines. Width varies across locks.
    Bitmap map(variants*128,1024);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double v=(j+.5)/map.h,y=v*192.;
        int k=i/128;
        double u=sat(((i%128+.5)/128.-.013)/.974);
        double t=.783*u+1.27*k,e=min(u,1-u),ridge=sin(pi*u);
        double wave=.031*sin(.038*y+1.3*k)+.009*sin(.073*y+k);
        double strand=u+wave*ridge;
        double a=strand+k*1.89;
        double value=.78*sin(8.6*a)+.81*cos(28*a)+.39*sin(122*a)+.54*sin(97*a);
        double sheen=2.11*bell(y,52,26)-5.5*smooth(102,162,y);
        V c=rgb(0x353136)+V{1,1,1}*(1.45*value+sheen+1.95*ridge-5.92*pow(1-ridge,2));
        double split=u-.053*wave*cos(t*14.);
        c*=1.-.104*bell(split,.183+.087*sin(k*2.39),.011)*bell(y,92,94)
             -.107*bell(strand,.740-.117*cos(k*1.98),.006)*bell(y,293,126);
        double root=smooth(32,6,y);
        c=mix(c,rgb(0x17151b),(.93+.06*root)*bell(e,0,.033+.051*root));
        c+=V{8,8,9}*bell(u,.10,.036)*bell(y,68,78);
        double shards=zig(t*3.38+.23)+.54*zig(t*7.21)+.43*zig(t*15.1)+.24*zig(t*18.3);
        double cy=68.8+1.72*sin(t*3.4)+1.61*shards;
        double w=3.12+2.06*zig(t*3.99)+1.59*zig(t*5.71)+.91*zig(t*13.15)+1.12*sin(t*7.);
        double sharp=smooth(w+.16,w-.19,abs(y-cy))*smooth(.025,.32,ridge);
        double gleam=bell(y,cy,7)*(.45+.31*zig(t*4.21));
        double slivers=.30*bell(y,cy,3.9)*pow(sat(.7*zig(a*22)+.57),5);
        c+=V{43,42,46}*((sharp*(.83+.32*zig(t*9))+.21*gleam+slivers)*(.82+.29*cos(k*2.37)));
        c+=V{15,14,17}*(bell(y,31+3*zig(t*2.64),3.9)*bell(strand,.618,.158));
        map.set(i,j,c);
    }
    locks=paint("Graphite | combed strands",map);
}
// The cap is trimmed around the ears. The hairline at the part is laid
// against the forehead. The lower edge follows a shallow V at the nape.
const Profile scalp{
    {24,.12,1,.7},{27,20,25,-22},{35,34,41,-38},{46,46,54,-50},
    {60,54.5,61,-62},{72,59,66.6,-68},{92,60.3,65.2,-71},{111,57.2,62,-69},
    {125,53.6,56,-62.7},{142,45,41,-51.2},{162,33.4,26,-36.6},{176,25,11,-31}
};
double outline(double a){
    double d=abs(a);
    static const Curve trim{{0,72},{.17,71.4},{.32,72.8},{.54,80},{.82,96},{1.09,125},
         {1.23,133.6},{1.46,113.6},{1.71,121},{1.886,140.6},{2.2,156.2},{2.53,165.82},{pi,171.5}};
    return trim(d)+.87*sin(97*a)*smooth(.9,.31,d);
}
V cap(double a,double y){
    V p=scalp.point(a,y);
    p.z-=.024*max(0.,y-116);
    return p;
}
void lining(){
    part("04 / Nape and hairline");
    auto base=[](double u,double v){
        double a=tau*(u-.5),y=24.01+(outline(a)-24.01)*v*v;
        auto p=cap(a,y);
        p.x+=3*smooth(56,24,y);
        return p;
    };
    grid(hair,132,35,[&](double u,double v){
        V p=base(u,v);
        double rim=smooth(22,62,p.y)*smooth(157,89,p.y);
        return Pt(p,mix(rgb(0x2d282e),rgb(0x342f33),rim*.75));
    },1,{.38,0x17151c},true);
    grid(hair,132,3,[&](double u,double v){
        V p=base(u,1);
        p.z-=v*12*cos(tau*(u-.5));
        p.x*=1-v*.35;
        p.y-=v*7;
        return Pt(p,rgb(0x251f23));
    },1,{},true);
}
int strandId=0;
struct Strand {
    vector<V> knots;
    double width,depth;
    int id=++strandId;
    // Flatten the cross-section against the skull. A swept crescent in
    // front and a darker return meet on the fine edges of each lock.
    Pt section(double u,double t,bool back)const{
        V p=spline(knots,t);
        V tangent=unit(spline(knots,t+.0006)-spline(knots,t-.0006));
        V normal=unit({p.x*.93,(p.y-97)*.79,p.z*.85});
        V side=unit(cross(tangent,normal));
        normal=unit(cross(side,tangent));
        static Curve shape{{0,.1},{.12,.565},{.29,.91},{.54,1},{.67,.82},{.79,.494},{.92,.142},{1,.002}};
        double d=shape(t)*mix(1.,.66,smooth(.59,1.,t)*smooth(.2,.9,p.z/65.)),h=spow(2*u-1,.83),curve=pow(max(0.,1.-h*h),.867);
        double radius=depth*pow(d,.742);
        p+=side*(d*h*width);
        p+=normal*(radius*curve*(back?-.784:1.));
        double dark=(back?.716:1.)*(.95+.117*curve-.24*smooth(.84,1.,t)-.17*smooth(.22,.0,t));
        dark*=.96+.055*rnd(id*26)+.029*normal.y*(-1.);
        if(!back)dark+=.14*bell(t,.31+.065*sin(3.2*id),.071)*bell(u,.34,.145);
        double gleam=(knots.front().y>=51&&knots.back().y<80?p.y+20:p.y)+12.46*sq(p.x/65.)-1.9*cos(p.z*.057);
        return Pt(p,white*dark,hairU(id,u),hairV(gleam));
    }
    void build()const{
        bool fine=width<2.12;
        bool shortLock=knots.size()<=6&&width<7;
        int steps=fine?18:shortLock?19:26,cols=fine?4:shortLock?6:8;
        for(bool back:{false,true})grid(locks,back?3:cols,steps,[&](double u,double t){
            return section(u,t,back);
        },back?-1:1,back?Line{}:Line(fine?.12:.212,0x17141b));
    }
};
void bundle(vector<V> points,double w,double d){Strand{points,w,d}.build();}
void rear(){
    part("05 / Brushed crown and nape");
    for(int s:{-1,1}){
        // Short undercut behind the ears, with tapered, alternating tips.
        for(int i=0;i<15;i++){
            double a=1.745+.098*i,jitter=rnd(i*87+s);
            double y0=82+8*rnd(i+237*s),y1=outline(a)+1.+6.1*jitter;
            vector<V> points;
            for(int k=0;k<=5;k++){
                double t=k*.2;
                double b=(a-.17*sin(pi*t)+.113*t)*s,y=mix(y0,y1,t);
                V n{sin(b),0,cos(b)};
                points.push_back(cap(b,y)+n*(-3+4.7*sin(t*pi)+2.2*t));
            }
            bundle(points,4.37+1.7*jitter,2.1);
        }
        // A row of overlapping locks flows from the off-centre part
        // over the parietal ridge into the occipital layers.
        for(int i=0;i<13;i++){
            double f=i/12.,a=1.08+f*2.07,r=rnd(370+i*s);
            double start=28+6*(1-f),end=105+24*f+17.3*r;
            vector<V> path;
            for(int j=0;j<8;j++){
                double t=j/7.,y=start+(end-start)*pow(t,1.48);
                double b=s*(a+.164*t-.15*sin(t*pi)+.093*sin(4*t+3*i));
                V n{sin(b),0,cos(b)};
                V p=cap(b,y)+n*(-3.7+7.*sin(pi*t)+3.38*t+3.47*r*t*t);
                p.x=mix(16.,p.x,smooth(-.06,.31,t));
                p.y-=4.23*bell(t,.24,.2);
                p.z=mix(26.-59.*f,p.z,smooth(-.13,.25,t));
                path.push_back(p);
            }
            bundle(path,8.17+2.2*r,4.13);
        }
        for(int i=0;i<6;i++){
            double a=1.25+.312*i;
            vector<V> points;
            for(int k=0;k<=6;k++){
                double t=k/6.,b=(a+.334*t-.118*sin(pi*t))*s;
                double y=41+67*t+7*rnd(i)*t;
                V n{sin(b),0,cos(b)};
                V p=cap(b,y)+n*(-2+10.8*sin(pi*t)+3.42*t);
                points.push_back(p);
            }
            bundle(points,2.3+2.56*rnd(i),1.46);
        }
    }
}
void fringe(){
    part("06 / Asymmetric part and fringe");
    // Raked from the gentleman's left to his right. The part turns
    // gradually into the crown. The tips separate across the right brow.
    bundle({{17,64,59},{12,58,64},{3,57,66},{-11,64,66},{-24,79,60},{-34,96,55}},10,4.1);
    bundle({{18,66,61},{9,58,64},{2,63,68},{1,84,69},{3,104,70},{10,117,68}},4.23,2.43);
    bundle({{18,66,60},{25,60,60},{32,70,59},{35,89,56},{35,104,54},{32.2,116,54}},3.7,2.6);
    bundle({{18,61,60},{29,52,59},{42,65,54},{48,87,42},{45,111,38},{35,135,37}},8.7,4.4);
    bundle({{17,58,61},{15,50,70},{9,51,74},{4,60,72},{3,80,72},{5,101,68},{9,116,66}},3.32,2.17);
    bundle({{18,57,59},{20,52,66},{28,56,64},{34,73,60},{37,94,58},{34,111,55}},3.4,2.22);
    bundle({{17,58,59},{8,46,68},{-2,54,75},{-11,79,77},{-10,104,74},{-3,118,71},{5,127,69}},8.05,4.7);
    bundle({{17,52,54},{6,38,65},{-15,48,72},{-29,75,66},{-36,93,57},{-39,108,52}},10.1,4.);
    bundle({{18,53,59},{2,37,66},{-20,52,72},{-21,79,74},{-18,105,70},{-6,123.5,66}},2.55,2.1);
    bundle({{17,43,44},{-1,31,55},{-32,49,59},{-44,78,49},{-48,105,39},{-43,123,38},{-34,136,40}},10.72,5.28);
    bundle({{17,40,37},{-7,27,44},{-38,43,46},{-55,69,33},{-55,97,29},{-48,123,27},{-38,141,23}},10.6,4.2);
    bundle({{17,36,26},{-13,25,27},{-40,37,32},{-57,56,25},{-64,86,20},{-66,109,18}},9.4,4);
    bundle({{18,27,17},{-6,23,13},{-38,38,5},{-57,61,1},{-60,95,0},{-64,116,-16}},8.3,4.);
    bundle({{17,25,15},{-6,22,6},{-38,34,-6},{-56,61,-13},{-62,88,-16},{-60,105,-25}},6.8,3.);
    bundle({{18,54,63},{26,51,65},{35,58,60},{42,77,56},{46,98,45},{43,115,42},{35,135,40}},9.44,4.8);
    bundle({{17,53,51},{27,40,60},{43,55,53},{52,77,44},{53,101,36},{46,127,29},{36,141,25}},9.8,4.66);
    bundle({{17,43,42},{27,34,48},{44,47,47},{57,71,35},{57,94,25},{51,120,20},{42,136,18}},8.77,4.71);
    bundle({{17,37,28},{28,29,33},{47,44,33},{59,67,17},{65,94,9},{65,113,6}},9.7,4.7);
    bundle({{17,28,21},{29,28,23},{49,47,13},{62,69,1},{62,94,-5},{61,118,-13}},8.76,4.7);
    for(int s:{-1,1}){
        for(int i=0;i<3;i++){
            double x=1.*s;
            bundle({{51*x,77,24.-i*6},{54*x,98,19.-i*5},{51*x,119,16.-i},{(43.+i)*x,133.-i*3,18.-i*2}},
                     5.12-i*.72,2.9);
        }
    }
    // Stagger short hairs along both sides of the hairline.
    for(int s:{-1,1})for(int i=0;i<6;i++){
        double f=i/5.,x=16+f*15*s;
        bundle({{18,51+6*f,56},{x+2*s,58+f*3,61-1*s*f},{x+5*s,64+2*f,66-5*f*s-2*f-3*f},
           {x+4*s,69.5+f*2,66-5*f*s-2*f},{x,73.+1.8*f*s,66.-6*f*s-1.5*f}},2.87,1.62);
    }
    for(int s:{-1,1})for(int i=0;i<6;i++){
        double k=i/5.,a=1.*s,shift=13*k;
        double z=10.-34*k;
        bundle({{16,31.+k*4,z+2},{16+9*a,24+shift*.72,z-3},
            {15+(s<0?22.:18.)*a,23+shift*.83,z-8},
            {14+(s<0?39.:28.)*a,28+shift,z-11},{12+(s<0?55.:38.)*a,44+shift,z-13},
            {(s<0?54.:56.)*a,72.+shift,z-12}},8.14,3.52);
    }
    for(int i=0;i<5;i++){
        double d=i*6.;
        bundle({{16,31,2.-d},{10,24.6+.25*d,-3.-d},{-3,22.63+.22*d,-12.-d},
            {-15,27.25+.39*d,-24.-d},{-26,38.+.66*d,-34.-d},{-34,64.+.70*d,-42.-.7*d}},8.43,3.05);
    }
    part("07 / Flyaways");
    // Break the outer edge with a few fine swept strands.
    bundle({{-9,31,49},{-8,27,50},{9,29,53},{16,38,59},{21,53,62}},.84,.68);
    bundle({{-22,36,58},{-37,51,60},{-44,73,55},{-49,101,40},{-44,123,36},{-32,137,35}},1.43,1.12);
    bundle({{34,43,52},{44,62,57},{50,91,43},{46,120,37},{36,132,36}},1.67,1.3);
    bundle({{17,38,27},{14,24,28},{5,18.4,28},{-9,17.7,25},{-20,21,21},{-25,26,18}},1.25,1.04);
    bundle({{18,40,21},{19,30,29},{23,26.8,32},{29,28,31},{37,37,29}},.83,.82);
    bundle({{-9,28,35},{-28,36,39},{-44,48,38},{-58,57,34},{-73,59,27}},2.78,1.45);
    bundle({{-37,47,55},{-48,65,56},{-55,87,48},{-66,105,31},{-73,115,17}},3.15,1.81);
    bundle({{-40,43,24},{-58,56,27},{-68,76,21},{-72,94,22},{-71,103,22}},1.22,1.);
    bundle({{-49,63,28},{-64,84,23},{-65,112,10},{-59,123,1}},1.45,.85);
    bundle({{30,36,27},{49,44,35},{59,67,32},{65,83,24},{73,97,15}},3.72,1.66);
    bundle({{48,52,36},{62,64,38},{69,84,28},{68,102,16}},.93,.74);
    bundle({{50,72,28},{57,91,32},{57,111,21},{63,127,11}},1.42,1.);
    bundle({{-3,43,70},{-16,59,77},{-17,82,79},{-13.4,106,77},{-1,124,74}},1.25,1.1);
    bundle({{-22,63,71},{-30,82,69},{-33,104,64},{-34.7,119,58}},1.32,1.);
    bundle({{29,56,63},{36,78,62},{36,100,59},{32,117,54}},1.22,.93);
}
void makeHair(){silk();lining();rear();fringe();}
} // namespace atelier
