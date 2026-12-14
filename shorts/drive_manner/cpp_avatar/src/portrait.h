#pragma once
#include "mesh.h"
#include "shadow.h"
namespace atelier {
const V porcelain=rgb(0xffdecc), apricot=rgb(0xe9ac96), rose=rgb(0xffb397);
const Line sepia(.64,0x664139);
const Profile head{
    {18,1,0,-2},{24,24,26,-30},{42,44,48,-51},{66,51,56,-60},{85,51.2,55,-61},
    {98,50.5,53.4,-59},{106,49.7,52.5,-55},{115,47.4,53,-48},
    {123,44,54,-40},{132,40,54,-30},{141,35.8,54,-19},
    {148,29.8,53,-8},{154,21,50,7},{160,10,48.5,24},{163,4,47,35},{164,.16,44.8,44.4}
};
const Curve nose{{106,0},{112,.65},{117,3.5},{121,8},{123,10.15},{125,9.1},{130,5.2},{134,3.5},
    {139,3.6},{141,3.1},{143,1.3},{144,.75},{147,1},{150,.25},{154,0}};
V facePoint(double x,double y){
    double w=head.w(y),q=clamp(x/w,-1.,1.),c=sqrt(max(0.,1-q*q));
    double f=head.f(y),b=head.b(y);
    double mid=mix(b,f,.49+.035*bell(y,124,22));
    double z=mix(mid,f,c);
    double a=abs(x);
    double socket=bell(a,23.2,10.8)*bell(y,106,9);
    z+=(-1.65*socket+1.4*bell(a,23,13)*bell(y,124,11)-1.0*bell(a,25,18)*bell(y,96,7))*c;
    z-=.245*(y-106)*bell(y,108,10.1)*bell(a,22,15.3)*c;
    z+=nose(y)*bell(x,0,6.5+5*smooth(129,139,y))*c;
    z-=1.55*bell(a,14,5)*bell(y,139,8)*c;
    z-=2.44*bell(a,12,5.66)*bell(y,143.4,4.2)*c;
    return {x,y,z};
}
// The source art has a white background. Reconstruct the sclera between the
// lash contours, preserve the illustrated iris and shade the cheeks below it.
V facePaint(const Bitmap& src,double x,double y){
    double a=abs(x),edge=a/head.w(y);
    V c=mix(rgb(0xffe5d2),rgb(0xffddc9),bell(y,114,30));
    c=mix(c,rgb(0xf6b79d),.48*smooth(.73,1.,edge));
    c=mix(c,rgb(0xeeab96),.65*smooth(98.,74.,y-13*sq(a/44.)));
    c=mix(c,rgb(0xf8a38e),.323*bell(a,30,12.5)*bell(y,123,7.2));
    c=mix(c,rgb(0xe38c7a),.24*bell(a,22,13)*bell(y,99,3.8));
    c=mix(c,rgb(0xfff4e0),.62*bell(x,-1.45,1)*bell(y,122,1.5));
    c=mix(c,rgb(0xe9917c),.44*bell(x,.6,2)*bell(y,129,2));
    c=mix(c,rgb(0xf99583),.24*bell(x,0,7)*bell(y,144,2));
    c=mix(c,rgb(0xd1826f),.36*bell(x,0,3)*bell(y,147,1));
    c=mix(c,rgb(0xfffcf0),.6*bell(x,-.9,1.5)*bell(y,144.5,.38));
    auto transfer=[&](double sx,double sy,double whiteMask,double opacity){
        V p=src.sample(sx,sy);
        double alpha=max(whiteMask,sat((255.-min({p.x,p.y,p.z}))/210.));
        // Remove the paper tone at antialiased edges.
        V painted=p-(white-c)*(1.-alpha);
        c=mix(c,painted,opacity);
    };
    if(y>82 && y<119 && a>6){
        double sx=x*11.55,sy=0;
        if(y<95){
            sy=(y-88.35)*9.65+358;
            transfer(627+sx*1.10,sy,0,.95);
        }else {
            sy=(y-100.57)*12.41+490;
            double rx=abs(sx);
            static Curve upper{{122,589},{164,556},{219,528},{288,511},{370,523},{398,562},{407,602}};
            static Curve lower{{122,589},{163,619},{205,644},{266,655},{341,650},{371,633},{407,602}};
            double wh=smooth(118,142,rx)*smooth(413,390,rx)*smooth(upper(rx)-5,upper(rx)+3,sy)*smooth(lower(rx)+3,lower(rx)-4,sy);
            transfer(627+sx,sy,wh,1);
        }
    }
    if(a<3 && y>127 && y<133)transfer(627+x*8.5,792+(y-129.7)*9,0,.62);
    if(a<10.4 && y>140 && y<146.6){
        double sy=(y-143.4-.052*a)*10.55+936;
        transfer(627+x*9,sy,0,.98);
        double inkY=143.37-.58*sq(x/9.);
        c=mix(c,rgb(0x743f38),.65*bell(y,inkY,.295)*smooth(9.6,6.,a));
    }
    c=mix(c,rgb(0xf8c7ad),smooth(.9,1.,edge));
    return c;
}
void makeHead(){
    part("01 / Face");
    FringeShadow fringeShadow;
    Bitmap src("../art/minase3d/face.png"),map(2048,2048);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double x=(i+.5)*108/map.w-54,y=63+(j+.5)*108/map.h;
        V c=facePaint(src,x,y);
        if(y<137 && abs(x)<head.w(y)){
            double amount=fringeShadow.sample(facePoint(x,y))*smooth(139,117,y);
            double eye=bell(abs(x),23,14.5)*bell(y,108,8);
            c=mul(c,V{1,1,1}-V{.024,.121,.127}*(amount*(1-.6*eye)));
        }
        map.set(i,j,c);
    }
    int portrait=paint("Minase | eyes and complexion",map);
    auto height=[](double t){
        static Curve ys{{0,18},{.15,66},{.34,99},{.52,116},{.63,126},{.8,144},{.95,161},{1,164}};
        return ys(t);
    };
    grid(portrait,72,64,[&](double u,double v){
        double a=(u-.5)*pi,y=height(v);
        V p=facePoint(sin(a)*head.w(y),y);
        return Pt(p,white,.5+p.x/108.,(y-63)/108.);
    },1,sepia);
    grid(skin,24,64,[&](double u,double v){
        double a=(u+.5)*pi,y=height(v);
        double m=mix(head.b(y),head.f(y),.49+.035*bell(y,124,22));
        V p{head.w(y)*sin(a),y,m+(m-head.b(y))*cos(a)};
        return Pt(p,mix(rgb(0xf8b199),rgb(0xf8c7ad),smooth(1.,0.,-cos(a))));
    },1,sepia);
}
V gold(double t){
    return mix(rgb(0x995724),rgb(0xffdf88),.52+.38*cos(t*3+.4)+.095*sin(t*7))+white*(.24*pow(abs(sin(t*2+.4)),18));
}
void earrings(){
    part("03 / Sapphire drops");
    for(int s:{-1,1}){
        V center{46.3*s,146.55,-6.5},h{.76*s,0,-.65},n{.65*s,0,.76};
        ell(metal,center-Y*17.5+n*4.3,{1.65,1.88,1.75},rgb(0xe7b275),10,6,{.24,0x683f27});
        stroke({center-Y*16.+n*3.9,center-Y*14.+n*2.4,center-Y*12.,center-Y*9.},rgb(0xc59254),.43,5);
        ell(metal,center-Y*11.,{.89,1.1,.93},rgb(0xffd993),8,6);
        vector<V> rim={-Y*9.1,h*5.,Y*9.1,-h*5.};
        for(int i=0;i<4;i++){
            auto p=rim[i],q=rim[(i+1)%4];
            sweep(metal,8,2,[&](double t){return center+mix(p,q,t);},[](double){return .53;},
              [&](V b,double t){return gold(dot(b,n)*1.3+t+i);},n,1,{.2,0x452b22});
        }
        const unsigned cols[]={0x1376b0,0x063779,0x0b4b99,0x469fe2,0x358fd4,0x245ea7,0x3074c1,0x88ddff};
        for(int side:{-1,1})for(int i=0;i<4;i++){
            V a=rim[i],b=rim[(i+1)%4],c=n*(side*2.65);
            V p=a*.46+c*.79,q=b*.46+c*.79;
            auto gem=[&](V x,V y,V z,V col){
                triMesh(metal,{{center+x,col},{center+y,col*.86},{center+z,col*1.1}},
                  (side*s>0)?vector<unsigned>{0,1,2}:vector<unsigned>{0,2,1});
            };
            gem(a,b,p,rgb(cols[i]));gem(p,b,q,rgb(cols[i+4]));gem(p,q,c,rgb(cols[4+(i+1)%4]));
        }
        ell(metal,center+n*2.4-h*.86-Y*1.5,{.75,1.1,.62},rgb(0xe8fffe),8,4);
    }
}
void makeEars(){
    part("02 / Ears");
    for(int s:{-1,1}){
        V center{49.1*s,115.8,-10.2},h{.5*s,0,-.866},n{.866*s,0,.5};
        auto point=[&](double a,double r){
            double y=-17.2*cos(a)*r,x=sin(a)*r*(11.8-.13*y)-.31*y;
            double z=3.2*bell(r,.79,.19)-1.72*bell(r,.37,.31)+1.6*bell(y,10,6);
            return center+h*x+Y*y+n*z;
        };
        grid(skin,32,10,[&](double u,double v){
            double r=.004+.996*v,a=u*tau;
            V p=point(a,r);
            V col=mix(rgb(0xda927e),rgb(0xffe1c9),smooth(.45,.85,r));
            col=mix(col,rgb(0xffe3cc),smooth(121,130,p.y));
            return Pt(p,col);
        },-s,{.55,0x764133},true);
        grid(skin,32,5,[&](double u,double v){
            V p=mix(point(u*tau,1),center-n*5.,.995*v);
            return Pt(p,mix(porcelain,apricot,v));
        },-s,{},true);
        auto e=[&](double x,double y,double z){return center+h*x+Y*y+n*z;};
        stroke({e(-6,-6,.1),e(-1,-11,1),e(5,-9,1.3),e(6,-1,1.6),e(3,4,1.4),e(-2,7,1.1)},rgb(0xbd7766),.52,16,.85,n);
        stroke({e(-6,-4,.8),e(-1,-3,1),e(2,1,.92),e(1,4,1.2),e(-2,7,1.1)},rgb(0xfcc5ab),1.38,12,.8,n);
        stroke({e(-6,-4,2),e(-1,-2,2.2),e(2,.6,2.4)},rgb(0xb46a58),.4,9,.9,n);
    }
    earrings();
}
} // namespace atelier
