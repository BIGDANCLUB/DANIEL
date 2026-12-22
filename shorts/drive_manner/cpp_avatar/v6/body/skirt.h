#pragma once
#include "tailoring.h"
namespace atelier::body {
struct Drape {
    // Ease measured against the seat and hips. The first and last bands
    // are narrower than a cone with the same hip circumference.
    Profile silhouette{
        {371,49.9,62.6,-25.2},{376,53.4,65.5,-27.9},{390,60.9,68.8,-36.8},
        {410,70.9,72.9,-49.1},{432,77.8,77.3,-60.1},{460,83.2,81.3,-67.5},
        {502,89.8,87.6,-73.8},{560,98.2,96.9,-82.7},{635,111.3,106.1,-95.3},
        {711,126.8,116.2,-109.4},{775,138.3,126.5,-123.1}};
    // Stations along the warp. At the lap, front and back move past
    // the thigh at different speeds. Below the knees both turn down.
    Curve frontY{{0,371},{.05,385.4},{.104,390.5},{.167,392.8},{.25,390.9},
        {.423,386.3},{.534,384.1},{.603,386.2},{.65,395.2},{.711,417.4},
        {.804,460.9},{.907,515.6},{1,563.4}};
    Curve frontZ{{0,62.6},{.04,68.1},{.094,80.8},{.164,112.8},{.27,165.6},
        {.454,243},{.54,272},{.61,296},{.674,316},{.764,338.1},{.876,362.2},{1,389}};
    Curve backY{{0,371},{.085,401},{.167,437},{.25,467},{.313,481.7},{.415,486.7},
        {.575,485.2},{.696,479},{.767,475.8},{.83,500},{.91,539},{1,577}};
    Curve backZ{{0,-25.2},{.09,-52.1},{.17,-61.7},{.233,-61.2},{.31,-43},
        {.414,6.5},{.56,103},{.672,181.6},{.755,220},{.835,238},{1,269}};
    Curve half{{0,49.9},{.07,64.1},{.14,78.8},{.211,89.9},{.345,97.1},{.53,101},
        {.66,103},{.812,113.4},{.925,121.3},{1,128}};
    static double phase(double a,double t){
        return 13*a/tau+.39+.078*sin(3*a+.8)+.044*sin(5*a-2*t)
            +.103*sin(a*2.+1.4*t-.7)*t+.029*sin(19*t+a*4)*bell(t,.33,.23);
    }
    struct Fold { double r,shade; };
    Fold fold(double a,double t)const{
        double h=phase(a,t);
        double u=h-floor(h+.5);
        double v=sin(u*pi),f=sin(tau*u);
        double pinch=bell(v,0,.34+.08*sin(3*a));
        double ridge=bell(u,.217,.152);
        double ease=.7+.225*sin(5*a+1.06)+.075*cos(2*a+7*t);
        double deep=smooth(.01,.67,t)*ease;
        double r=(2.8-11.3*pinch-2.45*cos(tau*u)+2.64*f+1.52*ridge)*deep;
        r-=2.15*bell(v,0,.235)*bell(t,.23,.16);
        r+=1.98*sin(5*a+.36+1.72*t)*smooth(.14,1,t);
        double shade=1.-.46*pinch*(.17+deep)-.185*bell(u,-.121,.105)*deep+.095*ridge*deep;
        return {r,shade};
    }
    V hang(double a,double v)const{
        double h=772.5+7.2*cos(2*a-.8)+2.15*cos(5*a+.45)+.98*sin(8*a+1.8)
                    -.96*cos(tau*phase(a,1));
        double y=mix(371.,h,v);
        auto f=fold(a,v);
        a+=v*(.0098*sin(6*a+2.32*v)+.012*sin(3*a+1.37*v));
        V p=silhouette.point(a,y);
        p+=V{sin(a),0,cos(a)}*f.r;
        return p;
    }
    V lap(double a,double v)const{
        double c=cos(a),s=sin(a);
        double hip=smooth(.025,.285,v),lower=smooth(.599,.936,v);
        double mid=hip*(1.-lower);
        double fore=smooth(-.06,.49,c),back=smooth(.04,-.4,c);
        double t=.5+.5*spow(c,1.-.545*mid-.18*lower);
        double x=half(v)*spow(s,1.-.114*mid);
        double y=mix(backY(v),frontY(v),t);
        double z=mix(backZ(v),frontZ(v),t);
        double k=bell(abs(x),45.4,22.1),hollow=bell(x,0.,23.5);
        double slope=v-.057*abs(s)-.025*sin(a*2.4);
        // Fabric stretches over two patellae but remains a single broad
        // panel. Compress the lengthwise folds and pick up diagonal creases.
        double creases=1.85*sin(83*slope+.72)*bell(slope,.174,.084)
            +2.21*sin(56*slope-1.17)*bell(slope,.566,.098);
        double pull=bell(v,.162+.10*abs(s),.14);
        auto f=fold(a+.011*mid*sin(4*a),v);
        double hem=smooth(.81,1.,v);
        double wave=4.8*cos(3*a+.55)+2.84*cos(5*a+1.65)+1.71*sin(8*a+.17);
        double ripples=(f.r*(.61-.47*mid+.23*lower)+2.34*mid*sin(14*a+8*v)*sq(s));
        double tassel=1.93*cos(8*a-7*v)*pull+.78*creases*sq(s);
        x+=s*(ripples+tassel);
        y+=fore*(mid*(5.1*hollow-7.5*k-.28*f.r)+creases-3.55*pull);
        y+=back*mid*(.13*f.r-.37);
        y+=smooth(.69,.99,abs(s))*(10.8*bell(v,.44,.184)+3.45*sin(10*a)*lower);
        z+=fore*(3.6*k*bell(v,.672,.089)-2.12*hollow*mid+.41*creases);
        z+=c*(ripples+lower*1.24*sin(23*v+6*a));
        y+=hem*wave;
        return mix(hang(a,v),V{x,y,z},smooth(.0,.073,v));
    }
    Pt point(double u,double t,bool seated,double inward=0)const{
        double a=u*tau;
        V p=seated?lap(a,t):hang(a,t);
        double tilt=seated?1.41*smooth(.028,.224,t)*smooth(.834,.579,t):0;
        V out{sin(a),-sin(tilt)*cos(a),cos(tilt)*cos(a)};
        p=p-out*inward-Y*(.325*inward);
        double light=.931+.066*sq(sin(a-.33))+.026*sin(3*a+.27)
            -.168*bell(t,.0,.071)-.058*bell(t,1.,.005);
        return Pt(p,white*(light*fold(a,t).shade),u,t);
    }
};
void makeSkirt(){
    part("16 / Pleated skirt");
    Drape shape;
    Bitmap fabric(2048,384);
    for(int j=0;j<fabric.h;j++)for(int i=0;i<fabric.w;i++){
        double u=(i+.5)/fabric.w,t=(j+.5)/fabric.h,a=tau*u;
        double q=Drape::phase(a,t),d=q-round(q);
        double side=smooth(.018,.71,t);
        double crease=bell(d,-.035,.105)*side;
        double narrow=bell(d,0,.013)*(.54+.46*cos(3*a))*smooth(.77,.06,t);
        double twill=.008*sin(tau*(151*u+51*t))+.006*cos(tau*(269*u-77*t));
        double shine=.038*bell(d,.302,.084)*side;
        V base=mix(rgb(0x302c4b),rgb(0x454365),.41+.17*cos(a*4.1-.49)+.11*sin(a*3));
        V color=mix(base,rgb(0x1c2035),.52*crease+.41*narrow);
        color*=.995+twill+shine-.154*bell(t,.991,.0028);
        fabric.set(i,j,color);
    }
    wool=paint("Minase | midnight twill",fabric);
    constexpr int n=208,rows=48;
    clothGrid(wool,n,rows,[&](double u,double v,bool sit){return shape.point(u,v,sit);},1);
    clothGrid(ends,n,16,[&](double u,double v,bool sit){
        auto p=shape.point(u,.42+.58*v,sit,1.11);p.c=rgb(0x15182a)*(.76+.23*v);return p;
    },-1);
    clothGrid(cloth,n,4,[&](double u,double v,bool sit){
        auto p=shape.point(u,1,sit,1.11*v);p.p.y+=.25*sin(pi*v);p.c=rgb(0x1a1b30);return p;
    },1);
}
} // namespace atelier::body
