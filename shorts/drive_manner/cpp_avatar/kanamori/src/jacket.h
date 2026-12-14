#pragma once
#include "shirt.h"
namespace atelier {
namespace tailoring {
int ruby;
const Line piping(1.06,0x2b121c);
const unsigned weltColor=0x451420;
// One tile is 12 x 12 pairs of embossed scales. All cells use the same
// edge, ridge, hue and spacing. Broad highlights belong to the cloth,
// so its red pattern remains regular on the sleeves and reverse.
void scales(){
    Bitmap tile(512,512);
    for(int y=0;y<tile.h;y++)for(int x=0;x<tile.w;x++){
        double a=(x+.5)/42.66666666667,b=(y+.5)/42.66666666667;
        double u=a+b,v=a-b;
        u-=floor(u)+.5;v-=floor(v)+.5;
        double r=pow(pow(2*abs(u),6)+pow(2*abs(v),6),1./6.);
        double edge=.81*u+.42*v;
        double gleam=bell(r,.738,.165)*smooth(.17,-.41,edge);
        double center=bell(u,-.04,.38)*bell(v,.13,.52);
        V c=mix(rgb(0xb14254),rgb(0xe85564),.77-.23*(u-v)+.21*center);
        c=mix(c,rgb(0x67182a),smooth(.65,.99,r)*.77);
        c=mix(c,rgb(0x431322),smooth(.817,.985,r)*.91);
        c+=V{91,106,91}*(gleam+.125*bell(u-v,.34,.15));
        c=mix(c,rgb(0x8b2438),smooth(1.05,1.11,r)*.68);
        tile.set(x,y,c);
    }
    ruby=paint("Kanamori | ruby snakeskin",tile,true);
}
V sheen(double l,double spec){
    V c=mix(rgb(0x561833),rgb(0xef93a2),sat(l));
    c+=V{116,421,395}*spec;
    return c;
}
const Profile shell{
    {200,62,52,-48},{210,86,60,-53},{220,153,68,-63},{233,166,76,-71},{254,171,83,-76},
    {282,173,93,-79},{307,173,103,-78},{331,171,113,-73},{366,165,124,-69},
    {390,160,130,-64},{422,156,139,-60},{442,156,144,-61},{462,159,149,-64},
    {482,164.5,153,-69},{508,171,154,-73},{536,178,154,-79},{565,184,152,-84},
    {594,191,150,-91},{625,197.5,148,-97},{650,200,147,-101}
};
const Curve innerX{{211,54},{222,58},{242,60},{270,64},{326,68.8},{381,72},{420,76},
        {466,81.4},{501,83.6},{548,89},{597,94},{632,97},{643,101},{649,111}};
constexpr double power=.86;
double start(double y){return fromX(shell,innerX(y),y,power);}
V outer(double a,double y){
    V p=shell.point(a,y,power);
    double x=abs(p.x),back=smooth(0.,-.65,cos(a));
    double pleat=3.7*bell(y,395-.21*x,10.)-2.1*bell(y,382-.24*x,6.4)+
        2.03*bell(y,466-.25*x,9.)+2.2*bell(y,368-.36*x,7.3);
    double ribs=2.35*cos(12*a+.011*y)*smooth(449,627,y);
    p.z+=cos(a)*(ribs+pleat*back+1.32*bell(a,1.02,.13));
    p.z+=11.5*bell(y,591,74)*bell(x,114,49)*smooth(5,97,p.z);
    p.y-=10*bell(a,1.51,.48)*smooth(251,220,y);
    return p;
}
V frontAt(double x,double y,double z=0){
    return outer(fromX(shell,abs(x),y,power),y)+Z*z;
}
V leatherLight(double a,double y){
    double direct=cos(a);
    double arm=.84*bell(y,307,85)*bell(a,1.49,.56);
    double back=smooth(0.,-.57,direct);
    double x=shell.w(y)*abs(spow(sin(a),power));
    double l=.73+.16*abs(direct)-.3*sq(sin(a*3.7+.0068*y))-.16*bell(y,433,85)-arm;
    l-=.37*smooth(.26,.0,a-start(y))*smooth(493,347,y);
    double fold=y+.0018*x*x;
    l-=back*(.7*bell(fold,390,7.)+.47*bell(fold,455,7.1)+.18*bell(x,0,4)
             +.6*bell(y,390-.66*x,6.2)*smooth(.34,.81,sin(a))
             +.53*bell(y,482-.4*x,7.6)*smooth(.36,.9,sin(a)));
    l-=.41*bell(a,1.04,.052)*bell(y,458,93);
    double spec=.99*bell(a,1.01+.09*cos(y*.019),.084)*bell(y,562,64)
      +.62*bell(a,1.24,.14)*bell(y,261,56)
      +.76*bell(a,2.25+.045*sin(y*.053),.134)*(bell(y,532,81)+bell(y,267,58))
      +.39*bell(a,2.59,.089)*bell(y,594,82)
      +.66*back*bell(fold,401.,6.6)*bell(a,2.59,.46)+.32*back*bell(fold,464.,5.1)*bell(a,2.35,.35)
      +.29*pow(abs(cos(7*a+.004*y)),10);
    return sheen(l,spec);
}
double hem(double a){
    return 628+21*pow(abs(cos(a)),2.87)+3.31*bell(a,2.95,.32);
}
V panel(double u,double v,double &a,double &y){
    y=mix(224.,649.,v);
    a=mix(start(y),pi,u);
    for(int i=0;i<3;i++){
        y=mix(224.,hem(a),v);
        a=mix(start(y),pi,u);
    }
    return outer(a,y);
}
// Interpolate the length around the coat from the back seam, preserving
// the density at the narrower waist and the flared hem.
double across(double a,double y){
    double w=shell.w(y),b=(shell.f(y)-shell.b(y))*.5;
    return ((pi-a)*(w+b)*.522-(w-b)*.236*sin(2*a));
}
void panels(int s){
    grid(ruby,42,54,[&](double u,double v){
        double a,y;
        V p=panel(u,v,a,y);
        return Pt(reflectX(p,s),leatherLight(a,y),s*across(a,y)/89.,y/105.);
    },s,piping);
    auto faceEdge=[&](double t){double a,y;return reflectX(panel(0,t,a,y),s);};
    auto bottom=[&](double t){double a,y;return reflectX(panel(t,1,a,y),s);};
    wire(faceEdge,soot,1.39,69);
    wire(bottom,soot,1.14,54,0,Y);
    wire([&](double t){
        double y=451+190*t;
        return reflectX(frontAt(innerX(y)+3.,y,.69),s);
    },rgb(0xce5058),.49,35,0);
    wire([&](double t){
        return reflectX(outer(1.66,241+382*t)+X*.64,s);
    },rgb(weltColor),.65,28,0,X);
    // Flat shoulder facing between the front panel, sleeve head and back.
    grid(ruby,20,10,[&](double u,double v){
        double t=start(224.)+(pi*.5-start(224.))*u;
        V p=mix(outer(t,224),outer(pi-t,224),v);
        p.y-=sin(pi*v)*(7+2*sin(3*pi*u))*(1-u*u*u);
        return Pt(reflectX(p,s),sheen(.69,.21),p.x/89.,p.z/105.);
    },s,{.51,0x35151f});
}
void lapels(int s){
    // Two cut edges meet in a V notch. The upper edge also folds around
    // the back of the neck, making a raised collar visible from behind.
    auto collar=[&](double u,double v){
        double angle=pi*.298+pi*.702*u;
        V p{sin(angle)*(57+12*v),195+34*v+7*cos(angle),cos(angle)*(53+10*v)-2};
        p.y+=5.4*(1-smooth(0,.6,u));
        return reflectX(p,s);
    };
    grid(ruby,30,6,[&](double u,double v){
        V p=collar(u,v);
        return Pt(p,sheen(.73,.16*bell(v,.3,.15)),u*1.6,v*.322);
    },s,piping);
    grid(ruby,24,6,[&](double u,double v){
        V a=collar(u,1),b={a.x*1.24,226.,a.z*.82};
        return Pt(mix(a,b,v),sheen(.36,0),u*1.94,v*.17);
    },s);
    wire([&](double t){return collar(t,0);},soot,.93,28,0,Y);
    wire([&](double t){return collar(t,1);},soot,1.14,28,0,Y);
    auto leaf=[&](double u,double v,bool upper){
        V inner,outerPt;
        if(upper){
            inner=mix(V{49,205,25},V{62.5,246,76.4},v);
            outerPt=mix(V{116,250,47},V{93,260,75},v);
        }else{
            inner=mix(V{62,245,74},V{81.1,469,143},v);
            outerPt=mix(V{126,272,71},V{83.13,468,143},v);
        }
        V p=mix(inner,outerPt,u);
        double z=frontAt(p.x,p.y).z;
        p.z=max(p.z,z+3.4+4.45*sin(pi*u))+(upper?2:1.5);
        if(upper&&p.y<220)p.z=mix(p.z,29+21*v,smooth(220,205,p.y));
        return reflectX(p,s);
    };
    grid(ruby,13,5,[&](double u,double v){
        V p=leaf(u,0,true),q=reflectX({52+91*u,225,15+22*u},s);
        return Pt(mix(p,q,v),sheen(.5,.06),p.x/85.,v*.26);
    },s);
    for(bool upper:{true,false}){
        int n=upper?9:29;
        grid(ruby,14,n,[&](double u,double v){
            V p=leaf(u,v,upper);
            double spec=upper?.71*bell(u,.61,.176)*bell(v,.6,.6):.96*bell(u,.83-.17*v,.18)*bell(v,.29,.31);
            V c=sheen(.89-.33*sq(u-.68)-.28*smooth(.55,.95,v),spec);
            return Pt(p,c,p.x/84.,p.y/99.);
        },s,{.96,0x32121d});
        for(int i=0;i<4;i++){
            auto edge=[&](double t,double d){return leaf(i==0?d:i==1?1-d:t,i==2?d:i==3?1-d:t,upper);};
            wire([&](double t){return edge(t,0);},rgb(0x28131c),1.04,upper?9:18);
            if(i==1||i==2)wire([&](double t){
                return edge(t,i==1?.035:upper?.135:.012)+Z*.49;
            },rgb(0xf37573),.73,25,.66);
        }
    }
    if(s<0)button(reflectX(frontAt(90,468,3.13),s),6.1);
}
void pocket(int s,bool top){
    auto at=[&](double u,double v){
        double a=top?.679+.32*u:.808+.484*u;
        double y=top?324.-6.*u+14.2*v:485.-5.4*u+30.1*v;
        a+=(top?.009:.028)*v;
        V p=outer(a,y)+V{sin(a),0,cos(a)}*(2.4+1.82*v);
        return reflectX(p,s);
    };
    grid(ruby,12,5,[&](double u,double v){
        V p=at(u,v);
        return Pt(p,sheen(.945-.27*v,.31*bell(v,.15,.24)),u*(top?.496:.65),v*(top?.134:.279));
    },s,{.97,0x231116});
    for(int i=0;i<4;i++){
        wire([&](double t){return at(i==0?0:i==1?1:t,i==2?0:i==3?1:t);},rgb(0x2c141d),.94,14);
    }
    wire([&](double t){return at(t,.107)+Z*.73;},rgb(0xe45e66),.58,14,.25);
}
void jacket(){
    scales();
    part("14 / Ruby jacket and vents");
    for(int s:{1,-1}){
        panels(s);
        pocket(s,false);
        if(s>0)pocket(s,true);
    }
    wire([](double t){return outer(pi,218+428*t)-Z*.72;},rgb(weltColor),.73,46);
    part("15 / Lapels and collar");
    for(int s:{1,-1})lapels(s);
}
} // namespace tailoring
} // namespace atelier
