#pragma once
#include "surface.h"
#include "../../v3/wardrobe.h"
namespace atelier::body {
// Pt::digit is otherwise unused in our reskinned meshes. Keep a per-sample
// binding through the shared geometry tools, including replicated outlines.
vector<Binding> weights;
Pt attach(Pt p,const Weights& w){
    p.digit=-2-int(weights.size());
    weights.push_back(pack(w));
    return p;
}
Binding bindingOf(int id,const Pt&p){
    if(p.digit<=-2)return weights.at(-p.digit-2);
    return skeleton.weights(id,p).pack();
}
int rib,wool;
constexpr double joinY=164.115+.020*1006/1.68;
V neckRing(double a){return {19.5*sin(a),joinY+5.55*cos(a),-5.5+21*cos(a)};}
double neckAngle(V p){return atan2(p.x/19.5,(p.z+5.5)/21);}
Weights collarWeights(double y){
    return blended({{skeleton.neck,1}},{{skeleton.upper,1}},smooth(joinY+5.55,207,y));
}
double opening(V p){
    // Signed distance across the binding. Close the armhole around the
    // axillary fold rather than at a single crease on the chest.
    double x=abs(p.x),y=p.y;
    if(x>109)return -50;
    static const Curve edge{{160,43.2},{185,45.},{198,47.6},{214,48.62},
        {227,51.05},{238,55.54},{248,61.73},{263,68.9}};
    double r=sqrt(sq(p.z+3.)+16.);
    double cheek=edge(y)-x+.13*(r-19.)-2.6*smooth(-8.,-39.,p.z);
    double underarm=(y-260.)+.10*r;
    return .45*(cheek+underarm+sqrt(sq(cheek-underarm)+sq(9.8)));
}
V skinColor(V p,V n){
    double x=abs(p.x),y=p.y,z=p.z;
    double light=0,rose=0;
    if(y<400){
        if(x<115){
            double front=smooth(-9,7,z);
            double ridge=212.8-.151*x+1.7*cos(x*.11);
            double hollow=bell(y,220,14)*bell(x,55,17)*front;
            light+=.23*bell(y,ridge-3.,3.54)*bell(x,39,21)*front;
            light-=.57*bell(y,ridge+1.7,2.71)*bell(x,42,19)*front;
            light-=.135*hollow;
            double pit=bell(x,75,16)*bell(y,246,18);
            light-=.28*pit+.34*bell(opening(p),.5,4.4);
            rose+=.20*pit+.12*hollow;
            light+=.33*bell(y,207,9)*bell(x,77,15);
        }
        double elbow=bell(x,196,16), wrist=bell(x,333,11);
        rose+=.36*elbow+.19*wrist;
        light-=.15*elbow*smooth(-18,4,z)+.1*wrist;
        light+=.093*bell(x,216,21)*smooth(230,212,y);
        double palm=smooth(328,362,x);
        rose+=palm*(.114+.11*bell(x,383,6)+.25*smooth(403,429,x));
        light+=palm*(.087*bell(x,381,4)-.138*bell(x,400,1.75));
    }else{
        double knee=bell(y,719,26);
        rose+=.35*knee+.13*bell(y,908,15);
        light-=.42*smooth(808.,766.,y)+.21*bell(y,901,5);
        light+=.093*bell(y,816,56)*smooth(-16,8,z);
    }
    light+=.105*dot(n,unit({sgn(p.x)*.29,-.75,.65}));
    return rgb(0xf4d9cb)+V{28,54,57}*light+V{3,-53,-44}*rose;
}
void neckExtension(){
    // Independent upper strip for the temporary v5 head only.
    grid(skin,64,13,[](double u,double t){
        V r=neckRing(tau*u),p=mix(V{18.45*sin(tau*u),133,-2+20.3*cos(tau*u)},r,t);
        double cast=smooth(5.,-6.,p.y-151-.51*p.z+.1*abs(p.x));
        V tint=mix(rgb(0xf4d9cb),rgb(0xdfa898),.84*cast);
        return attach(Pt(p,tint),{{skeleton.head,smooth(168,136,p.y)},{skeleton.neck,smooth(136,168,p.y)}});
    },1,{.30,0x985f55},true);
}
struct Corner {
    Sample point;
    V normal;
    double d,top;
    Corner between(const Corner&b,double f)const{
        return {blendSample(point,b.point,f),unit(mix(normal,b.normal,f)),mix(d,b.d,f),mix(top,b.top,f)};
    }
};
using Patch=vector<Corner>;
template<class F> Patch trim(const Patch &face,F distance){
    Patch out;
    if(face.empty())return out;
    auto *prev=&face.back();
    double before=distance(*prev);
    for(auto &p:face){
        double after=distance(p);
        if((before<0)!=(after<0))out.push_back(prev->between(p,before/(before-after)));
        if(after>=0)out.push_back(p);
        prev=&p;before=after;
    }
    return out;
}
struct Builder{
    Mesh mesh;
    map<array<long long,5>,int> ids;
    int add(Pt p,const Weights &w){
        array<long long,5> key{};
        int i=0;for(double v:{p.p.x,p.p.y,p.p.z,p.u,p.v}) key[i++]=llround(v*1.e6);
        auto [it,added]=ids.emplace(key,int(mesh.pts.size()));
        if(added)mesh.pts.push_back(attach(p,w));
        return it->second;
    }
    void triangle(int a,int b,int c){
        if(a==b||b==c||a==c)return;
        mesh.idx.insert(mesh.idx.end(),{unsigned(a),unsigned(b),unsigned(c)});
    }
    template<class F>void fan(const Patch &face,F fn){
        if(face.size()<3)return;
        int first=-1,prev=-1;
        for(auto &corner:face){
            int i=add(fn(corner),corner.point.w);
            if(first<0)first=i;
            else if(prev>=0)triangle(first,prev,i);
            prev=i;
        }
    }
    void publish(int mat,Line line={}){
        if(mesh.pts.empty())throw runtime_error("empty surface");
        for(auto &a:mesh.pts)if(len(a.n)<.1)a.n={};
        for(size_t k=0;k<mesh.idx.size();k+=3){
            auto &a=mesh.pts[mesh.idx[k]],&b=mesh.pts[mesh.idx[k+1]],&c=mesh.pts[mesh.idx[k+2]];
            V n=unit(cross(b.p-a.p,c.p-a.p));
            a.n+=n;b.n+=n;c.n+=n;
        }
        for(auto &a:mesh.pts)a.n=len(a.n)<1.e-6?Z:unit(a.n);
        auto &dst=parts.back().primitives[mat];
        unsigned start=dst.pts.size();
        dst.pts.insert(dst.pts.end(),mesh.pts.begin(),mesh.pts.end());
        for(auto i:mesh.idx)dst.idx.push_back(i+start);
        if(line.r<=0)return;
        auto &contour=parts.back().primitives[ink];start=contour.pts.size();
        for(auto a:mesh.pts){
            double r=line.r;
            if(mat==skin){
                if(a.p.y<400){
                    r*=1.-.32*smooth(336,398,abs(a.p.x));
                    r*=1.-.92*bell(opening(a.p),0,3);
                }
            }
            a.p+=a.n*r;a.n=-a.n;a.c=line.c;
            contour.pts.push_back(a);
        }
        for(auto i=mesh.idx.rbegin();i!=mesh.idx.rend();++i)contour.idx.push_back(*i+start);
    }
};
// Stretch-knit eases over the chest instead of tracing the centre depression.
// Fit the cross sections of the garment to the smoothed body and roll the
// final centimetre of ease under the waistband.
Pt garment(const Corner &c,bool tape){
    V p=c.point.p; double x=abs(p.x),y=p.y;
    static const Profile envelope{
        {182,24,19,-30},{197,32,22,-35},{219,48,36,-39},{236,55,54,-42},
        {252,62.3,73.6,-44.3},{269,64.75,87.5,-43.2},{279,65.1,90.15,-41.4},
        {293,63.2,86.5,-38.3},{305,58.35,77.3,-35.6},{316,56.2,69.1,-32.5},
        {329,52.6,65.7,-30.1},{338,52.5,65.25,-29.7},{346,53.4,66.6,-29.6},
        {352,52.15,65.8,-27.4},{357,49.35,63.3,-25.9},{364,49.3,62.8,-25.5}};
    static const Curve origin{{175,-6},{199,-10},{216,-8},{232,-4},{248,2},{262,9},{278,13},{300,14},{327,16},{357,18}};
    double a=atan2(p.x,(p.z-origin(y))*1.04);
    V drape=envelope.point(a,y);
    double front=smooth(-.14,.56,cos(a));
    double cup=3.44*sq(sin(a*2))*bell(y,275,29)*front;
    drape.z+=cup;
    double gathered=bell(y,346-2.6*cos(4.2*a),10);
    double fold=sin(12*a+.19*y+.3*sin(4*a))*gathered*.69;
    double amt=smooth(204,269,y);
    double distance=1.92+1.13*bell(y,223,27)+.3*cos(a);
    V n=unit({sin(a),0,cos(a)});
    double contact=smooth(0,14,c.d);
    V q=mix(p+c.normal*distance,drape,amt*smooth(-19,11,c.d));
    double phase=abs(a)/pi;
    double radius=fold+.15*cos(28*a)*contact+.18*bell(y,345-3*cos(2*a),2.5);
    double ridge=210.4-.14*x+1.51*cos(.127*x);
    double clavicle=bell(y,ridge,3.01)*bell(x,31.,19.)*front;
    q+=n*radius+Z*(1.6*clavicle);
    double hem=348.1+1.79*sin(3*a+.39)+.95*sin(7*a);
    double crease=bell(y,hem,2.22)*front;
    q+=n*(.87*crease-.46*bell(y,hem-4.1,2.06)*front);
    double u=phase+.0043*gathered*sin(4.7*a+.156*y);
    double shade=.93+.081*cos(a)+.034*cos(4.5*a)*front-.084*bell(y,192,6)
        -.27*bell(y,311-3.1*sq(sin(a*2)),19)*front-.11*bell(y,354.,4.)
        +.049*fold-.063*bell(c.d,5.,4.);
    shade+=.077*bell(y,266,16)*front*bell(x,34,20);
    shade+=.063*clavicle-.093*bell(y,ridge+2.9,2.4)*front*bell(x,34,23);
    shade+=.064*crease-.087*bell(y,hem+3.1,2.3)*front;
    V color=mix(rgb(0xa52b3d),rgb(0x781931),.23*smooth(.59,1.44,abs(a)))*shade;
    if(tape){
        double v=sat(c.d/4.3);
        q+=unit(mix(c.normal,n,amt))*(.47+.59*sin(pi*v));
        color=rgb(0x292f4b)*(.85+.145*sin(pi*v)+.122*bell(v,.28,.09)-.19*bell(v,.0,.09));
    }
    return Pt(q,color,u,sat((y-177)/183.));
}
void merinoMap(){
    Bitmap map(1024,512);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double u=(i+.5)/map.w,v=(j+.5)/map.h;
        double r=14*u,d=abs(r-round(r));
        double yarn=.012*sin(tau*(r*6.+.117*zig(v*73)))+.007*cos(tau*71*v);
        V c=white*(.974-.125*bell(d,0,.087)+.034*bell(d,.126,.066)+yarn);
        map.set(i,j,mix(c,V{165,125,141},.91*bell(d,0,.028)));
    }
    rib=paint("Minase | ribbed merino",map);
}
void highNeck(){
    part("11 / High neck");
    auto ring=[](double u,double v,double extra){
        double a=tau*u,r=22.55+3.89*pow(sat(v),2.6)+extra;
        return V{r*sin(a),164.115+28.14*v+(5.55+1.4*v)*cos(a),-5.5+(r+1.2)*cos(a)};
    };
    grid(rib,64,10,[&](double u,double v){
        return attach(Pt(ring(u,v,0),rgb(0xa0253c)*(.94+.1*cos(tau*u)-.09*bell(v,.88,.25)),
                    1-abs(2*u-1),.15*v),collarWeights(ring(u,v,0).y));
    },1,{.42,0x53172a},true);
    for(int edge:{0,1}){
        grid(cloth,64,8,[&](double u,double v){
            double h=edge?.807+.196*v:.107*v;
            V p=ring(u,h,.43+.88*sin(pi*v)+.54*edge);
            V tint=edge?rgb(0x7d192e)*(.91+.26*sin(pi*v)-.27*bell(v,.87,.15)):binding;
            return attach(Pt(p,tint*(.86+.1*cos(tau*u)+.086*sin(pi*v))),collarWeights(p.y));
        },1,{.42,0x201b32},true);
        grid(cloth,64,3,[&](double u,double v){
            V p=ring(u,edge?1.003:0,.44+.54*edge-(edge?6.3:4.55)*v);
            p.y+=.4*v;
            return attach(Pt(p,(edge?rgb(0x60142a):binding)*(.95-.42*v)),collarWeights(p.y));
        },edge?-1:1,{},true);
    }
}
void tailor(const Surface&mesh,bool withHead){
    Builder arms,legs,knit,tape,returnEdge;
    auto skinPoint=[](const Corner&c){
        V p=c.point.p;
        if(c.d> -19 && p.y<370 && abs(p.x)<110){
            double amt=smooth(204,269,p.y)*smooth(-19,11,c.d);
            V q=garment(c,false).p;
            p=q-c.normal*(1.92*(1.-amt)+1.28*amt);
        }
        Pt t(p,skinColor(c.point.p,c.normal));t.n=c.normal*3;
        return t;
    };
    for(auto &face:mesh.faces){
        Patch poly;
        double averageY=0;
        for(int i:face){
            auto &v=mesh.points[i];V p=v.p;
            double top=p.y-neckRing(neckAngle(p)).y;
            averageY+=p.y*.25;
            poly.push_back({v,mesh.normals[i],opening(p),top});
        }
        if(averageY>490){
            poly=trim(poly,[](auto&v){return v.point.p.y-643.;});
            poly=trim(poly,[](auto&v){return 918.-v.point.p.y;});
            legs.fan(poly,skinPoint);
            continue;
        }
        poly=trim(poly,[](auto&v){return v.top;});
        poly=trim(poly,[](auto&v){return 362.-v.point.p.y;});
        if(poly.empty())continue;
        for(auto &v:poly)if(v.top<32){
            double a=neckAngle(v.point.p),f=smooth(0.,31.,v.top);
            V ring=neckRing(a)+Y*v.top;
            v.point.p=mix(ring,v.point.p,f);
            v.point.w=blended(collarWeights(ring.y),v.point.w,f);
            v.d=opening(v.point.p);
        }
        auto exposed=trim(poly,[](auto&v){return -v.d;});
        arms.fan(exposed,skinPoint);
        auto band=trim(poly,[](auto&v){return v.d;});
        if(band.empty())continue;
        auto panel=trim(band,[](auto&v){return v.d-4.3;});
        knit.fan(panel,[](auto &v){return garment(v,false);});
        band=trim(band,[](auto&v){return 4.3-v.d;});
        tape.fan(band,[](auto&v){return garment(v,true);});
        // Both edges of the piping have a rolled return. Its four corners
        // are evaluated on the very same clipped edges, with the same weights.
        for(size_t i=0;i<band.size();++i){
            auto &a=band[i],&b=band[(i+1)%band.size()];
            if(abs(a.d-b.d)>1.e-6||min(abs(a.d),abs(a.d-4.3))>1.e-6)continue;
            int prevL=0,prevR=0;
            for(int k=0;k<=3;k++){
                double t=k/3.;
                auto rolled=[&](const Corner&v){
                    V outer=garment(v,true).p;
                    V inner=v.d<1?skinPoint(v).p:garment(v,false).p;
                    V pos=mix(outer,inner,t)+v.normal*(.23*sin(pi*t));
                    return returnEdge.add(Pt(pos,binding*(.89-.36*t)),v.point.w);
                };
                int l=rolled(a),r=rolled(b);
                if(k){returnEdge.triangle(prevR,prevL,l);returnEdge.triangle(prevR,l,r);}
                prevL=l;prevR=r;
            }
        }
    }
    part("08 / Neck shoulders arms and hands");
    arms.publish(skin,{.35,0x93594e});
    if(withHead)neckExtension();
    highNeck();
    part("12 / Rib knit");knit.publish(rib,{.39,0x501829});
    part("13 / Armhole piping");tape.publish(cloth);returnEdge.publish(ends);
    part("17 / Legs");legs.publish(skin,{.38,0x995f54});
}
} // namespace atelier::body
