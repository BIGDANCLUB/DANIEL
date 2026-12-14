#pragma once
#include "mesh.h"
#include "comb.h"
namespace atelier {
int locks;
constexpr int variants=16;
const V shadowHair=rgb(0x211f25);
double hairV(double y){ return y<100?y*.0058:.58+(y-100)*.00121; }
double hairU(int id,double u){return ((id%variants)+.013+.974*u)/variants;}
void silk(){
    // One atlas tile per bundle. The broken band has a wide penumbra, a few
    // bright, tapered fibres and dark comb lines. Width varies across locks.
    Bitmap map(variants*128,1024);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double v=(j+.5)/map.h,y=v<.58?v/.0058:100+(v-.58)/.00121;
        int k=i/128;
        double u=sat(((i%128+.5)/128.-.013)/.974);
        double t=.783*u+1.27*k,e=min(u,1-u),ridge=sin(pi*u);
        double wave=.031*sin(.038*y+1.3*k)+.009*sin(.073*y+k);
        double strand=u+wave*ridge;
        double a=strand+k*1.89;
        double value=.78*sin(8.6*a)+.81*cos(28*a)+.39*sin(122*a)+.54*sin(97*a);
        double sheen=1.7*bell(y,49,25)+.96*bell(y,210,99)-4.3*smooth(323,409,y);
        V c=rgb(0x343138)+V{1,1,1}*(value+sheen+1.35*ridge-4.32*pow(1-ridge,2));
        double split=u-.053*wave*cos(t*14.);
        c*=1.-.104*bell(split,.183+.087*sin(k*2.39),.011)*bell(y,92,94)
             -.107*bell(strand,.740-.117*cos(k*1.98),.006)*bell(y,293,126);
        double root=smooth(32,6,y);
        c=mix(c,rgb(0x17151b),(.93+.06*root)*bell(e,0,.033+.051*root));
        c+=V{5,5,6}*bell(u,.10,.036)*bell(y,68,78);
        double shards=zig(t*3.38+.23)+.54*zig(t*7.21)+.43*zig(t*15.1)+.24*zig(t*18.3);
        double cy=49.45+1.72*sin(t*3.4)+1.61*shards;
        double w=3.12+2.06*zig(t*3.99)+1.59*zig(t*5.71)+.91*zig(t*13.15)+1.12*sin(t*7.);
        double sharp=smooth(w+.16,w-.19,abs(y-cy))*smooth(.025,.32,ridge);
        double gleam=bell(y,cy,7)*(.45+.31*zig(t*4.21));
        double slivers=.30*bell(y,cy,3.9)*pow(sat(.7*zig(a*22)+.57),5);
        c+=V{29,28,32}*((sharp*(.83+.32*zig(t*9))+.21*gleam+slivers)*(.82+.29*cos(k*2.37)));
        // Irregular lower reflected strands, most visible on the trailing ends.
        c+=V{6,5,8}*(bell(y,349+12*zig(t*1.64),34)*bell(strand,.618,.114));
        c*=1.-.31*smooth(293+36*sin(3*t),403,y)*sq(1-ridge);
        map.set(i,j,c);
    }
    locks=paint("Minase | raven satin",map);
}
const Curve skullW{{9,.24},{9.5,10},{12,20.17},{15,27.6},{21,36.5},{31,45.4},{45,54.1},
  {60,59.48},{77,62.57},{96,63.4},{132,63.6},{159,64.3},{188,65}};
const Curve skullZ{{9,-7.6},{10,-23},{12,-30},{18,-42.74},{25,-51.15},{36,-61.12},{46,-66.84},
 {60,-72.15},{77,-75.62},{95,-77.26},{140,-78.1},{169,-78.86},{212,-81.45},
 {270,-87.6},{321,-92.64},{359,-94.2},{383,-93.88},{427,-86.3}};
const Curve frontZ{{9,-7.38},{10,7},{15,23},{20,34},{27,44},{42,56},{60,61},{90,64},{110,58}};
const Curve headY{{0,9.017},{.077,10.77},{.21,22},{.41,55},{.6,94},{.78,128},{1,181}};
V crown(double a,double y){
    double r=skullW(y);
    double c=cos(a);
    double z=-7.5+(c<0?(-skullZ(y)-7.5):frontZ(y)+7.5)*c;
    return {r*sin(a),y,z};
}
// The centre fall is tucked behind the ears. Its outer edge is independent
// of the two side falls, which allows a real opening around the ear.
const Curve fallWidth{{60,44},{80,48},{94,51.1},{103,50.9},{114,49.52},{127,45.59},{138,40.13},
   {154,40.4},{178,46.25},{207,47.9},{252,50.5},{310,54.3},{350,56.93},{391,55.9},{425,45.7}};
const Curve fallEdge{{75,-48},{98,-51.46},{117,-52.2},{140,-51.3},{173,-49.35},{206,-48.95},
   {236,-49.78},{287,-47.4},{339,-42.36},{381,-43.6},{423,-47}};
V fallPoint(double t,double y){
    V cap=crown(pi-1.022*t,y);
    double w=fallWidth(y),x=w*t*(1+.105*(1.-t*t));
    double z=mix(skullZ(y),fallEdge(y),sq(t)*(.85+.15*sq(t)));
    return mix(cap,V{x,y,z},smooth(56,101,y));
}
const Curve sMin{{60,49.3},{84,46.1},{96,48.8},{102,53.1},{112,54.9},{124,53.24},{134,52.17},{148,51.41},{164,45.27},
  {200,45.5},{221,46.1},{240,48.75},{267,50.39},{308,53.21},{370,53.84},{420,49.6}};
const Curve sMax{{85,63.59},{122,63.44},{160,63.85},{187,65.28},{208,66.3},{241,66.77},{291,69.62},
   {353,73.1},{383,71.35},{405,65.2},{421,52}};
const Curve sNear{{78,-14},{96,-20.1},{109,-28.13},{121,-27.31},{134,-24.44},{147,-22.12},{163,-20.69},{178,-23.8},
  {202,-31.59},{231,-39.46},{263,-39.8},{302,-32.44},{367,-25.43},{420,-31.6}};
const Curve sFar{{78,-49},{106,-51},{132,-48.5},{162,-49},{202,-52.5},{245,-55.36},{300,-62.4},{364,-67.5},{420,-54.3}};
V sidePoint(double t,double y){
    V cap=crown(pi-1.001-t*.718,y);
    double x=mix(sMin(y),sMax(y),sin(t*1.89));
    double z=mix(sFar(y),sNear(y),t*(.67+.33*t));
    return mix(cap,V{x,y,z},smooth(56,102,y));
}
const Curve lengthY{{0,9.013},{.072,12.83},{.173,31.54},{.296,69},{.394,108},{.492,152},{.58,204},{.705,284},{.85,364},{1,414}};
void backHair(){
    part("04 / Hair underlayer");
    ell(hair,{0,14.35,-7.45},{16.1,5.18,19.4},rgb(0x302c34),26,9);
    grid(hair,36,18,[](double u,double v){
        double a=(u-.5)*pi,y=9.03+(40+49*pow(sin(a),6))*v*v;
        V p=crown(a,y);
        p.y+=.38*smooth(34,9,y);
        p.x*=1.-.092*smooth(59.,95.,y);
        p.z-=smooth(18,55,y)*(4.42+5.61*cos(a));
        return Pt(p,mix(rgb(0x332f36),shadowHair,v));
    });
    // The lining is recessed from the visible bundles on both sides.
    for(int side:{-1,0,1}){
        auto lining=[&](double u,double v,bool inner){
            double y=lengthY(v*.803);
            V p=side?sidePoint(u,y):fallPoint(2*u-1,y);
            double l=smooth(68,122,y),t=smooth(270,351,y);
            p.y+=.51*smooth(29,9,y);
            V n=unit({p.x,0,p.z+7});
            p-=n*(.87+3.1*t)*smooth(10,43,y);
            if(inner){
                p.z+=((side?5.5:16.3)+8*t)*l;
                p.x*=1.-.058*l;
            }
            if(side)p.x*=side;
            V c=inner?rgb(0x201d24)*(.93+.073*cos((side?16:34)*u)):rgb(0x1e1c22);
            return Pt(p,mix(rgb(0x302c34),c,smooth(10,29,y)));
        };
        int w=side?9:23;
        for(int i=0;i<=1;i++)grid(hair,w,25,[&](double u,double v){return lining(u,v,i);},(side?side:1)*(i?1:-1));
    }
    // Dark hairline inset between the temple bundles and the upper helix.
    for(int s:{-1,1})grid(ends,22,16,[&](double u,double v){
        static Curve line{{-36.,127},{-25.,119},{-16.,110},{-13,104.21},{-6.,105},{.49,109},{6.,101.51},{16.,87.}};
        double z=mix(14.,-38.,u),y=mix(69.,line(z),v);
        double x=52.48-.0053*sq(z+3.7)-3.3*smooth(96.,111.,y);
        return Pt({x*s,y,z},mix(rgb(0x302c33),rgb(0x1a181e),smooth(75,106,y)));
    },s);
    // The deep lining spans the parting below the earlobes.
    for(int s:{-1,1})grid(hair,8,15,[&](double u,double v){
        double y=155+v*197;
        V p=mix(fallPoint(.79,y),sidePoint(.52,y),u);
        p.z+=9.+sin(pi*u)*7.;
        p.x*=s;
        return Pt(p,shadowHair*.86);
    },-s);
    // Shorter, dark inner lengths nest inside the gaps at the back.
    // These also give the tips depth from a three-quarter angle.
    for(int s:{-1,1}){
        for(int k=0;k<4;++k){
            auto inner=[&](double u,double v,bool underside){
                double t=v*v;
                double edge=k==0?407:k==1?403:k==2?396:389;
                double y=mix(246.,edge,v);
                double b=k==0?.133:k==1?.443:k==2?.747:.966;
                double w=.189*(1.-.997*pow(t,2.7));
                V p=fallPoint(b+(2*u-1)*w,y);
                double curl=pow(t,2.54);
                p.x*=s*(1.-(.39+.08*k)*curl);
                p.z+=11.55+14.*curl;
                p.z+=(underside?9.33:-5.8)*sin(pi*u)*(1-curl);
                V c=mix(rgb(0x100f15),rgb(0x222026),sin(pi*u));
                return Pt(p,c*(1.-v*.082));
            };
            for(int j=0;j<2;j++)grid(hair,6,14,[&](double u,double v){return inner(u,v,j);},s*(j?1:-1));
        }
    }
    // A curved strip behind the head covers the nape in profile.
    for(int s:{-1,1})grid(ends,7,18,[&](double u,double v){
        double y=113.+82.*v;
        double near=-8.71-16.8*smooth(132,185,y);
        double z=mix(-50.,near,u);
        V p{(35.54+3.78*sin(pi*u)+5.04*cos(v*pi*.7))*s,y,z};
        return Pt(p,mix(rgb(0x1d1c22),shadowHair,sin(u*pi)));
    },s);
    part("05 / Hair lengths");
    for(int side:{0,-1,1}){
        const int count=side?5:11;
        for(int i=0;i<count;i++){
            int seed=side?i+8+(side>0?0:3):i;
            double center=(i+.5)/count;
            double t0=side?center:2.*center-1;
            double bias=sin(seed*3.72+.53);
            double bottom=side?(404.-20.7*t0+7.1*bias):(413.74-26.04*sq(t0)+5.11*bias);
            double start=side?313.5+10*bias:307.3+16*bias;
            auto surface=[&](double u,double v,bool inside){
                double y=lengthY(v)+(bottom-414)*smooth(.706,1,v);
                double t=sat((y-start)/(bottom-start)),late=pow(t,2.05);
                double half=(side?.672:1.172)/count*(1-.998*pow(t,4.02));
                double k=t0+half*(2*u-1)+(.014*sin(.021*y+.91*seed)+.012*bias*t)*smooth(13,220,y);
                V p=side?sidePoint(k,y):fallPoint(k,y);
                V n=unit({p.x,0,p.z+7.5});
                if(side)n=unit(mix(n,V{.35+1.05*k,0,-1.+1.45*k},smooth(70,125,y)));
                double ridge=sin(pi*u);
                double relief=.12+ridge*(1.27+.48*bell(y,66,54))+.54*sin(seed*1.58);
                double thick=(side?6.42:12.1)*(.26+.74*smooth(84,178,y))*ridge;
                double amp=smooth(9.1,32,y)*(1-pow(t,4.));
                p+=n*((relief-(inside?thick:0))*amp);
                double curl=pow(t,3.21);
                if(side){
                    p.x-=curl*(17.7+9.5*sin(2.*seed));
                    p.z+=curl*(4.4+3.*cos(seed));
                    p.x*=side;
                }else{
                    p.x+=-(.643+.174*cos(seed*4))*p.x*curl+2.6*bias*late;
                    p.z+=(28.81+11.1*cos(4.29*seed))*curl;
                }
                p.y+=.28*bell(p.x,0,3.16)*bell(y,11,3.31);
                double lighting=1.018-.034*bell(y,117,36)+.051*cos(2.74*seed)-.143*late;
                double band=y-3.72+9.88*pow(abs(p.x)/67.,1.82)+1.12*cos(3.*seed);
                return Pt(p,inside?shadowHair*(.86+.097*cos(7.*u)):white*lighting,hairU(seed,u),hairV(band));
            };
            int sign=side?side:1;
            grid(locks,7,48,[&](double u,double v){return surface(u,v,false);},-sign,{.386,0x17161d});
            grid(hair,4,32,[&](double u,double v){return surface(u,v,true);},sign);
        }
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
    double widest=0;
    for(const auto &key:path)widest=max(widest,key.r);
    int segments=widest<1.9?4:widest<5?6:8;
    int steps=(path.size()-1)*(widest<2.7?4:5);
    auto surface=[&](double u,double v,int inner){
        Fibre f=spline(path,v);
        V c=f.p;
        double angle=atan2(c.x,max(1.,c.z+6)*.84)+twist;
        V h{cos(angle),0,-sin(angle)};
        V d=unit(spline(path,min(1.,v+.001)).p-spline(path,max(0.,v-.001)).p);
        h=unit(h-d*dot(h,d));
        V n=unit(cross(h,d));
        double r=max(.018,f.r)*(.82+.18*smooth(.994,.89,v));
        V p=c+h*(r*(2*u-1))+n*((inner?-thickness*1.55:thickness)*r*4*u*(1-u));
        p.x*=mirror;
        double l=light*(1-.115*smooth(75.,122.,p.y)-.14*bell(v,.012,.117)+.031*cos(8*u+id));
        double band=p.y-6.23+10.1*sq(p.x/61.)+1.6*sin(id*1.75)+4.4*(.5-u);
        return Pt(p,inner?shadowHair*(.74+.23*sin(u*pi)):white*l,hairU(id,u),hairV(band));
    };
    grid(locks,segments,steps,[&](double u,double v){return surface(u,v,0);},mirror,{widest<1.?0.:.36,0x141218});
    grid(hair,segments<6?2:4,steps,[&](double u,double v){return surface(u,v,1);},-mirror);
    if(path.front().p.y<26 && path.back().p.y<140 && path[2].r>3.1){
        // Tapered ink strand, inset slightly from the edge of the lock.
        grid(ends,1,24,[&](double u,double v){
            double t=.028+.936*v;
            double w=(.399*pow(sin(v*pi),.74)+.014)/max(.8,spline(path,t).r);
            Pt p=surface(.103+.044*sq(v)+(u-.5)*w,t,0);
            V n=unit(p.p-V{0,88,-7});
            return Pt(p.p+n*.17,rgb(0x18161c));
        },mirror);
    }
}
void fringe(){
    part("06 / Hair frame");
    for(int s:{-1,1}){
        // Layers fan out from a curved centre part and tuck behind the ear.
        lock(5,{{.5,10.06,-5.1,.2},{12,10.98,-3.3,5},{27,17.36,-1,9},{43,30.36,-2.3,12},
             {56,49.71,-5,13},{61.5,74,-13,13},{62,96,-26.65,7.1},{61,117,-34,5.4},{62,150,-35,1.3},{63,175,-31,.02}},1,s,.25);
        lock(10,{{.45,10.32,1.1,.1},{10.4,11.24,8.,5},{29,18.76,11.6,9.32},{46,32,10,13},
             {57.45,55.5,7,14},{60.7,80,-2.22,13.5},{59.98,96,-19.,9.69},{57.8,106,-32.,5.21},{54.4,118,-37,.03}},1.037,s,.304);
        lock(13,{{.24,11.07,7.23,.14},{13,13.98,18.2,6.52},{28.8,21.92,24.95,10.26},
             {46.2,36,25.14,13.22},{53.64,57.57,22.65,12.97},{55.05,79,12.9,13.57},
             {54.69,86.21,-.9,11.6},{52.54,91.76,-12.93,8.61},{52.3,99.78,-23.2,.07}},.982,s,.37);
        lock(3,{{.2,12.61,15,.2},{13.4,15.6,25.3,5.56},{29,24.53,34.7,9.26},
             {43.44,41.06,37.86,11.66},{50,61.1,34.2,13.5},{53.23,80,23.62,10.61},
             {51.58,91.7,11.17,9.14},{50.73,98.88,.48,6.4},{51.16,98.32,-15.13,.025}},.959,s,.354);
        // A temple fan follows the hairline towards the upper rim of the ear.
        lock(7,{{35.7,42.48,41.29,.24},{45.67,63.26,35.3,5.5},{49.75,81.78,23.58,7.66},
             {50.56,91.87,14.33,7.22},{50.32,100.86,3.38,4.87},{48.99,109.26,2.71,.03}},.84,s,.46,-.012);
        lock(2,{{40,51,39,.1},{50.35,73.2,32.14,2.31},{53.89,86.27,16.6,3.32},
             {53.9,90,2.6,2.73},{51.21,97.2,-12.46,.02}},.922,s,.36);
        lock(12,{{49.6,81.17,22.3,.54},{52.23,94.15,10.49,2.19},
            {50.55,100.3,5.56,1.47},{48.76,104.1,3.28,.025}},.82,s,.47,-.13);
        lock(3,{{52.6,95.35,8.74,.25},{50.8,101.41,3.12,1.59},
            {48.11,106.73,1.25,1.23},{47.17,112.3,1.66,.03}},.773,s,.44,-.086);
        // Soft, tapered cheek pieces. The narrow rear one hangs below the jaw.
        lock(s==1?11:14,{{.5,15.57,23,.23},{12,18.39,34.9,5.21},{28.96,29.08,44.36,8.24},
             {40.27,47.21,47.08,9.74},{45.1,69,40.5,9.56},{45.23,90.86,31.48,7.69},
             {44.7,110.37,21.7,4.78},{42.13,125.44,20.49,1.69},{36.21,136.91,26.21,.025}},1.014,s,.46,-.187);
        lock(4,{{21,24.3,40.2,.16},{34.09,37.46,49.93,3.2},{42.1,58.55,47.18,5.13},
             {43.3,82.11,38.56,3.93},{45.4,103.47,25.3,.99},{41.67,118.01,24.31,.63},{36.8,125.16,31.16,.02}},1.031,s,.43,-.15);
        lock(9,{{33.12,47.35,49.1,.1},{46.61,68.55,37.89,1.44},{51.64,94.4,19.2,1.35},
             {49.42,119.9,10.98,.56},{41.6,137.53,15.3,.42},{31.03,148.39,21.12,.023}},.96,s,.478,-.26);
        lock(8,{{44.1,36,18,.12},{58.89,57.4,13.13,1.37},{65.44,84.69,-7.7,.94},{67.14,111.62,-32.49,.69},
             {66.51,132.9,-31.2,.51},{61.53,150.28,-32.89,.02}},1.08,s,.44);
        // Strands behind the pendant and near the sides of the nape.
        lock(12,{{56.4,94.1,-26,.13},{55.63,113.07,-25.23,1.96},{52.59,128.36,-20.84,3.85},
            {49.36,137.74,-17.78,3.87},{52.3,147.37,-20.1,3.61},{48.12,157.94,-22.5,5.36},
            {47.79,174.66,-26.04,7.71},{49.9,194.05,-38.18,4.68},{55.2,214.41,-40.7,.023}},.843,s,.335,-1.14);
        lock(14,{{39.3,117.38,-16.61,.06},{40.22,134.03,-13.04,4.363},
             {39.93,147.04,-15.41,2.3},{41.3,157.26,-18.67,4.67},{46.46,174.1,-28.29,6.1},
             {50.1,191.42,-34.3,2.32},{51.3,200.41,-39.1,.021}},.76,s,.46,-1.);
        lock(9,{{61.73,106.55,-37,.08},{63.42,151.74,-36.91,1.4},{66.6,188.96,-37.8,1.52},
          {69.54,221.44,-45.63,.68},{69.63,259.4,-47.59,.32},{69.11,286.7,-46.28,.028}},1.11,s,.52);
        lock(7,{{55,191,-49,.1},{59,230.75,-62.44,2.96},{64,275.54,-66.12,4.29},
          {65.52,333.41,-69.42,4.23},{64.25,372.98,-69.39,3.91},{53.1,397.16,-62.46,.03}},1.095,s,.81);
        lock(14,{{58.34,117.14,-36,.1},{61.31,166.54,-41.68,3.23},{64.61,211.58,-48.8,3.71},
          {70.28,269.41,-58.04,3.32},{75.74,324.06,-64.87,2.62},{75.52,362.48,-63.38,2.27},{69.48,386.36,-56.54,1.41},{59.71,398.26,-47.99,.03}},1.04,s,.898);
        lock(3,{{59,159.23,-37.4,.2},{65.7,212.86,-43.36,1.01},{68.4,269.14,-55.1,1.21},
          {77.24,320,-71,.89},{78.65,365.06,-75.24,.88},{73.73,385.94,-68.12,.49},{63.43,395.31,-61.34,.012}},1.14,s,.897);
    }
    // Fine outer strands sweep into the larger locks behind the waist.
    for(int s:{-1,1}){
        lock(11,{{57,181,-55,.02},{62.1,237.75,-64.44,2.66},{66.82,288.17,-68.1,3.71},
           {71.33,342.38,-70.96,3.82},{72.81,373.18,-65.55,3.15},{63.21,390.51,-57.39,1.45},{51.4,398.13,-48.31,.013}},1.12,s,.88);
        lock(9,{{62.46,197.9,-42,.06},{65.67,237.8,-53.86,1.78},{71.32,290.81,-65.83,2.93},
           {78.32,331.47,-73.42,2.81},{80.75,363.39,-76.19,1.93},{78.8,382.61,-68.38,.91},{73.84,391.27,-58.15,.02}},.947,s,.87);
        lock(7,{{65.37,223.36,-44.8,.01},{71.34,290.75,-55.49,.61},{78.26,332.08,-73.67,.85},
           {84.56,352.95,-76.94,.691},{86.45,371.87,-72.26,.59},{83.37,391.94,-54.67,.02}},1.1,s,.83);
    }
    // A narrow outer arc leaves air between the ends as the hair turns in.
    for(int s:{1,-1}){
        lock(6,{{23.8,233,-79,.02},{25.69,303.9,-87.4,2.52},{26.61,352.36,-90.09,5.14},
           {25.38,380.41,-88.96,5.36},{15.81,398.85,-81.75,3.52},{.81,413.61,-63.83,.018}},.86,s,.76,-1.27);
        lock(9,{{57.2,243.79,-65.22,.03},{61.8,290.19,-77.71,1.32},{58.69,350.57,-88.82,1.75},
           {54.7,381.22,-88.6,1.47},{44.08,401.76,-79.31,1.04},{33.49,403.66,-67.11,.016}},1.02,s,.7,-.88);
    }
    // Broken silhouette: fine ribbons break away from the broad central
    // fall, each following its own tangent and inward return.
    for(int s:{-1,1}){
        lock(11,{{49.1,255,-68.7,.04},{53.5,304,-80.9,1.61},{55.1,355.5,-90.2,2.9},
              {53.3,381.9,-87.4,2.6},{44.34,399.7,-73.4,1.4},{33.5,405.9,-60.8,.02}},.96,s,.75,-1.07);
        lock(9,{{65.12,277,-60.4,.03},{71.11,323.3,-66.7,2.91},{77.46,362.04,-66.26,2.06},
              {75.26,381.1,-60.42,1.21},{61.84,396.24,-48.72,.016}},1.08,s,.76,-.39);
        lock(10,{{18.7,267,-83.6,.04},{22.76,319,-95.6,3.71},{27.73,367.2,-96.71,4.64},
              {19.4,399.6,-81.4,2.83},{9.9,411.2,-61.26,.02}},.903,s,.66,-1.37);
    }
    for(int s:{-1,1}){
        lock(5,{{36,236,-77.3,.05},{37.4,307.5,-88.8,4.43},{37.1,353,-91.3,6.74},
            {32.9,376.35,-89.6,6.8},{23.4,397.7,-82.3,3.95},{8.1,410.31,-65.4,.015}},1.019,s,.72,-.92);
        lock(9,{{60.3,266,-57,.02},{59,325,-78.6,2.85},{55.4,369.2,-87.1,5.4},
            {46.2,388.72,-79.04,3.84},{33.51,401.4,-67.61,2.13},{24.3,406.51,-54.01,.012}},.98,s,.69,-1.2);
        lock(12,{{66,298,-60,.04},{69.7,354,-73.5,2.34},{62.1,380.92,-72.54,2.05},
            {46.46,394.06,-62.7,.94},{36.73,399.07,-43.07,.018}},1.095,s,.82,-1.2);
    }
    part("07 / Fringe");
    // Each swept lock uses its own guide. The narrow splits over the two
    // eyebrows are deliberately asymmetric, including the central cowlick.
    lock(0,{{-1,17.5,29.3,.12},{-12.74,21.06,40.92,5.6},{-26.64,33.02,53.33,8.12},
         {-34.41,52.42,56.11,7.62},{-37.21,75.18,51.94,5.41},{-38.34,96.92,39.83,2.75},{-39.11,108.59,33.77,.03}},1.007);
    lock(6,{{.2,18.15,31.17,.14},{-8.32,21.47,43.18,4.57},{-21.86,34.82,56.35,7.68},
         {-27.07,56.28,62.58,7.8},{-30.43,79.49,60.83,5.6},{-32.12,95.96,53.91,2.39},{-34.26,104.98,43.85,.022}},1.061);
    lock(1,{{-.8,18.4,32.44,.08},{-7.18,23.7,46.65,4.62},{-16.95,40.4,61.73,6.06},
         {-20.57,61.7,67.65,5.71},{-23.34,82.43,65.97,3.02},{-27.7,95.03,59.52,1.66},{-31.31,100.91,51.9,.02}},.936);
    lock(12,{{-.4,19.2,34.42,.09},{-5.75,27.05,51.41,3.683},{-11.69,44.58,66.1,5.81},
         {-14.04,65.36,69.52,5.04},{-16.64,84.4,68.14,3.14},{-20.68,94.21,63.41,1.41},{-25.43,100.7,55.12,.023}},1.049);
    lock(2,{{-1.3,19.38,34.4,.06},{-4.92,28.2,52.62,3.16},{-8.14,47.18,65.16,4.24},
        {-8.65,67.79,68.76,3.54},{-10.08,86.5,65.93,2.71},{-13.95,98.67,59.22,1.32},{-16.43,103.96,53.06,.024}},.907);
    lock(14,{{.06,18.48,32.54,.12},{11.53,21.76,44.56,6.76},{24.29,33.95,55.01,7.54},
        {31.66,53.43,58.71,7.25},{35.54,76.64,52.77,4.61},{37.94,91.13,44.28,2.36},{38.47,107.64,35.65,.018}},1.);
    lock(13,{{3.29,20.9,36.89,.19},{14.77,29.68,53.08,3.03},{19.3,44.3,62.3,4.6},
        {22.61,56.65,64.45,2.79},{22.11,72.27,63.74,.64},{19.66,84.97,58.87,.02}},1.026);
    lock(4,{{5.08,21.15,38.55,.09},{15.61,33.07,56.21,3.2},{24.88,49.29,63.21,2.25},
        {29.56,69.08,60.21,1.26},{31.54,91.75,52.16,.76},{30.84,101.53,44.48,.02}},1.063);
    lock(7,{{1.21,18.9,32.7,.08},{9.5,23.96,48.12,4.25},{15.45,42.55,63.51,6.1},
        {18.49,64.4,68.65,4.97},{17.94,84.16,65.28,3.12},{14.07,97.55,61.82,1.78},{5.31,107.29,56.4,.024}},1.042);
    lock(10,{{1.43,18.77,34.15,.13},{6.68,26.22,50.18,4.87},{11.37,46.43,66.57,6.04},
        {11.82,66.18,71.47,5.62},{10.41,86.58,69.81,3.21},{6.71,98.08,65.31,2.03},{-.9,107.7,57.6,.03}},.991);
    lock(3,{{.32,19.77,35.06,.12},{.63,25.98,51.0,3.76},{1.17,43.81,67.41,6.5},
        {1.88,66.62,72.34,7.95},{1.14,86.82,70.21,5.71},{-1.97,99.19,65.41,3.71},{-9.83,108.23,56.31,.024}},1.029);
    lock(5,{{-.2,22,40.32,.07},{-2.88,37.65,61.74,2.27},{-5.27,61.34,72.99,1.77},
        {-5.2,82.31,71.97,1.11},{-8.48,99.7,65.12,.63},{-12.27,106.73,56.04,.02}},1.09);
    lock(11,{{-13.4,21.66,40.3,.02},{-26.25,31.67,51.21,1.1},{-42.76,52.17,55.9,.99},
        {-50.8,77.64,47.77,.75},{-51.22,94.01,37.26,.43},{-47.72,109.5,30.3,.02}},1.074,1,.56);
    lock(9,{{2.06,21.32,38.77,.08},{6.52,32.61,57.44,1.34},{11.49,60.4,72.7,1.02},
        {11.86,83.23,72.68,.75},{8.34,99.34,67.2,.37},{2.2,106.27,58.04,.02}},1.16);
    // Tighter, fine hairs along the large central arc.
    lock(8,{{3.11,21.8,39.23,.02},{5.61,32.2,57.91,1.39},{6.8,57.58,72.47,1.18},
       {6.75,79.92,72.61,.75},{3.76,98.71,66.6,.36},{-3.31,107.04,58.19,.017}},.98);
    lock(4,{{-10.51,29.66,51.51,.04},{-17.9,49.82,64.83,.98},{-22.04,73.26,67.23,.67},
       {-25.14,93.33,62.07,.37},{-29.54,103.13,52.33,.019}},1.15);
    // Air between the foremost flyaway and the outer arc in profile.
    lock(15,{{-1.45,19.03,34.26,.062},{-6.41,23.69,49.91,.71},{-12.02,38.17,65.29,.59},
         {-17.66,56.41,76.14,.61},{-20.61,73.22,79.72,.55},{-21.74,86.14,77.76,.33},{-22.74,94.73,73.93,.019}},1.13,1,.43);
}
// Apply the same subtle asymmetry to both surfaces, fine strokes and ink.
V coiffure(V p){
    double y=p.y,t=bell(y,33.,23.6),forward=smooth(-46,47,p.z);
    p.x*=1.-.076*t-.016*bell(y,66,23.);
    p.x-=mix(-.52,2.84,forward)*t+.32*forward*bell(y,89,37);
    p.z-=(5.12*bell(y,22,18.44)+1.77*bell(y,40.9,13.7))*smooth(-9,27,p.z);
    p.z+=2.24*bell(abs(p.x),38.,10.)*bell(y,71.,21.)*smooth(22.,43.,p.z);
    double tuck=smooth(40.,54.,abs(p.x))*bell(y,104.,21.)*bell(p.z,-17.25,12.91);
    p.y-=7.8*tuck;
    p.z-=4.86*tuck;
    if(y>271.){
        double q=smooth(300.,401.,y);
        p.z+=q*(bell(abs(p.x),6.,33.)*3.64-5.3+1.8*sin(p.x*.171));
        p.x*=1.-.112*q*q;
    }
    // Leave room behind the shoulders and skirt for movement. Compress
    // just the inside of a bundle, with a soft minimum across its thickness.
    if(y>146.){
        double front=-9.7-28*smooth(146,190,y)-13.41*smooth(190,218,y)
            +5.8*smooth(291,352,y)-7.9*smooth(363,407,y);
        double g=smooth(146.,198.,y);
        p.z-=g*.5*(p.z-front+sqrt(sq(p.z-front)+33.4));
    }
    p.y+=1.18*bell(p.x+.34,0,3.82)*bell(y,10,5.28);
    return p;
}
void makeHair(){
    silk();backHair();fringe();applyInk(locks);
    for(auto& part:parts)if(stoi(part.name)>=4&&stoi(part.name)<=7)for(auto& [material,mesh]:part.primitives)
        for(auto& v:mesh.pts){
            V a=unit(cross(v.n,abs(v.n.z)>.72?Y:Z)),b=cross(v.n,a);
            V p=coiffure(v.p);
            v.n=unit(cross(coiffure(v.p+a*.001)-p,coiffure(v.p+b*.001)-p));
            v.p=p;v.bind=coiffure(v.bind);
        }
}
} // namespace atelier
