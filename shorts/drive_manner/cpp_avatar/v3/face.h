#pragma once
#include "mesh.h"
#include "shadow.h"
#include "morph.h"
namespace atelier {
const V porcelain=rgb(0xffdecc), apricot=rgb(0xe9ac96), rose=rgb(0xffb397);
const Line sepia(.64,0x664139);
const Profile head{
    {18,1,0,-2},{24,23,25,-30},{42,43.2,48,-51},{66,50.3,55.85,-60},{85,50.65,54.15,-61},
    {98,49.9,52.7,-59},{106,48.9,52.3,-55},{115,46.1,52.65,-49},
    {123,43.42,54.1,-39.1},{132,39.7,54.25,-27},{141,35.35,54.6,-12.4},
    {148,29.42,52.1,-2},{154,20.8,49.7,10},{160,10.1,48.38,26},{163,4.28,47.3,35},{164,.24,45.6,44.75}
};
const Curve nose{{106,0},{112,.67},{116,2.9},{120,7.1},{122.2,10.04},{123.4,10.31},{125,9.52},
                 {130,5.96},{134,3.69},{138,3.76},{140.3,3.49},{142,2.11},{144,.71},{147,1.09},{151,.3},{154,0}};
double eyeField(double a,double y){
    // The socket recedes at the outer canthus. A nearly tubular corneal
    // surface keeps the iris upright when viewed in profile.
    static const Curve depth{{0,52.32},{5,51.92},{9,51.64},{12,49.97},{15.6,45.71},
         {19,43.72},{24,41.95},{29.25,40.14},{32.7,36.42},{36,30.71},{39,25.36},{42,21.65},{46,14}};
    // The small forward pitch and taper keep the iris vertical and
    // slightly narrower toward the lower lid in the side view.
    double lid=smooth(13.,19.,a)*smooth(35.,30.,a);
    return depth(a)-.017*(y-106.8)-.002*sq(y-107)+lid*(.103*(y-106.)+.016*(a-24.)*(y-107.));
}
double lipPlane(double x,double y){
    double a=abs(x);
    static const Curve lip{{133,58.29},{136,58.16},{139.5,58.19},{141,57.46},{142.8,55.39},{143.6,54.27},
         {144.66,54.12},{146.27,54.03},{148.73,52.56},{151.4,51.33},{155,49.7}};
    return lip(y)-.101*sq(a)/(1+.0126*sq(a));
}
V facePoint(double x,double y){
    double w=head.w(y),q=clamp(x/w,-1.,1.),c=sqrt(max(0.,1-q*q));
    double f=head.f(y),b=head.b(y);
    double mid=mix(b,f,.49+.035*bell(y,124,22));
    double z=mix(mid,f,c);
    double a=abs(x);
    z+=(1.08*bell(a,21,15)*bell(y,124,10)-1.18*bell(a,25,17)*bell(y,96,8))*c;
    z+=nose(y)*bell(x,0,6.55+4.6*smooth(129,139,y))*c;
    z-=1.26*bell(a,12,6)*bell(y,140,8)*c;
    double contact=smooth(85.4,96.5,y)*smooth(128.3,117.95,y)*smooth(4.3,11.4,a)*smooth(max(37.75,min(44.9,w-.1)),37.5,a);
    z=mix(z,eyeField(a,y),contact*smooth(37.9,41.4,w));
    double lips=smooth(135.15,139.3,y)*smooth(153,149.2,y)*smooth(22.,11.5,a);
    z=mix(z,lipPlane(a,y),lips);
    return {x,y,z};
}
int complexion=-1;
Pt faceUV(V p){
    return Pt(p,white,.5+p.x/108.,(p.y-63)/108.);
}
V facePaint(const Bitmap& ref,double x,double y){
    double a=abs(x),edge=a/head.w(y);
    V c=mix(rgb(0xffe6d3),rgb(0xffdecb),bell(y,115,29));
    c=mix(c,rgb(0xf6baa6),.38*smooth(.65,1.,edge));
    c=mix(c,rgb(0xf8b598),.34*smooth(97.,72.,y-13*sq(a/44.)));
    c=mix(c,rgb(0xff9a8c),.274*bell(a,30.6,11.6)*bell(y,123.4,6.85));
    c=mix(c,rgb(0xdd8d7a),.24*bell(a,24,12)*bell(y,99.3,3.2));
    c=mix(c,rgb(0xfff6e4),.84*bell(x,-1.1,1.25)*bell(y,123.1,1.85));
    c=mix(c,rgb(0xec947e),.34*bell(x,1.14,1.9)*bell(y,129.2,2.18));
    c=mix(c,rgb(0xff9d91),.22*bell(x,0,6.75)*bell(y,144,1.92));
    c=mix(c,rgb(0xd1826f),.37*bell(x,0,2.55)*bell(y,147.65,.98));
    c=mix(c,rgb(0xfffbea),.79*bell(x,-.73,1.45)*bell(y,144.87,.255));
    if(a<3 && y>127 && y<133){
        V p=ref.sample(627+(x-.26)*9.35,792+(y-129.91)*8.27);
        c=mix(c,rgb(0x93574a),.91*(1-p.y/255.));
    }
    // Reflected light and the faint lower lid catchlight.
    c+=V{1,9,11}*bell(a,23,7.6)*bell(y,116.26,.65);
    c+=V{2,12,14}*bell(a,30,2.9)*bell(y,120.22,.57);
    c=mix(c,rgb(0xf6bea3),.39*bell(a,15,3.7)*bell(y,108,3));
    c=mix(c,rgb(0xf9ceb6),smooth(.886,1.,edge));
    return c;
}
map<string,double> mapJaw(){
    return {{"aa",2.02},{"ih",.43},{"ou",.69},{"ee",1.03},{"oh",1.66},{"surprised",1.49}};
}
void makeHead(){
    part("01 / Face");
    FringeShadow cast;
    Bitmap ref("../art/minase3d/face.png"),map(1024,1024);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double x=(i+.5)*108/map.w-54,y=63+(j+.5)*108/map.h;
        V c=facePaint(ref,x,y);
        if(y<138 && abs(x)<head.w(y)){
            double strength=cast.sample(facePoint(x,y))*smooth(139,115,y);
            double eye=bell(abs(x),23,14.5)*bell(y,108,8);
            c=mul(c,V{1,1,1}-V{.017,.096,.097}*(strength*(1-.43*eye)));
        }
        map.set(i,j,c);
    }
    complexion=paint("Minase | complexion",map);
    auto height=[](double t){
        static Curve ys{{0,18},{.105,66},{.2,87},{.286,98},{.43,116},{.53,126},
            {.62,136},{.78,147},{.89,156},{.95,161},{1,164}};
        return ys(t);
    };
    // Spend more samples where the bridge meets the inner eye. This keeps
    // the skin between the eye and brow below the sclera in profile.
    grid(complexion,96,82,[&](double u,double v){
        double y=height(v);
        double angle=(u-.5)*pi;
        angle-=.228*sin(2.*angle);
        return faceUV(facePoint(sin(angle)*head.w(y),y));
    },1,{.57,0x663e36});
    grid(skin,18,82,[&](double u,double v){
        double a=(u+.5)*pi,y=height(v);
        double m=mix(head.b(y),head.f(y),.49+.035*bell(y,124,22));
        V p{head.w(y)*sin(a),y,m+(m-head.b(y))*cos(a)};
        V c=mix(rgb(0xe4947d),rgb(0xf9ceb6),smooth(.87,0.,-cos(a)));
        double under=smooth(-15.,-22.,p.z)*smooth(122.,115.,p.y);
        return Pt(p,mix(c,rgb(0x251f26),under));
    },1,{.57,0x663e36});
    // The chin and underside of the jaw follow the aperture. Keep the
    // skin immediately behind the painted lips fixed to avoid clipping.
    for(auto [name,amount]:mapJaw()){
        Morph jaw{name,{}};
        for(auto& [mat,mesh]:parts.back().primitives){
            for(int i=0;i<int(mesh.pts.size());i++){
                V p=mesh.pts[i].bind;
                double l=amount*smooth(146.,163.,p.y)*smooth(-8.,39.,p.z);
                if(l>.00001)jaw.offsets[mat][i]={0,l,-l*.214};
            }
        }
        expressions[1].push_back(move(jaw));
    }
}
} // atelier
