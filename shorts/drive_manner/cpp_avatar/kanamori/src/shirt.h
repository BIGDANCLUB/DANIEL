#pragma once
#include "paint.h"
namespace atelier {
const Profile throat{
    {141,39,34,-37},{160,44.6,43,-42},{188,45.1,53.6,-41},{210,45.86,54.1,-40},
    {223,47,55.4,-41},{235,54,57.6,-43},{253,68,62,-43},{272,75,69,-39},
    {293,78,77.5,-39},{318,81,87.4,-38},{340,85,91,-38}
};
double fromX(const Profile& body,double x,double y,double e){
    return asin(spow(clamp(x/body.w(y),-1.,1.),1/e));
}
V onFront(const Profile& body,double x,double y,double e=1){
    return body.point(fromX(body,x,y,e),y,e);
}
void neck(){
    part("08 / Neck chest and clavicles");
    grid(skin,44,25,[&](double u,double v){
        double a=tau*u,y=145+189*v;
        V p=throat.point(a,y,.91);
        double x=abs(p.x),nz=cos(a);
        double tend=bell(x,43-.486*(y-183),4.81)*smooth(172,204,y)*smooth(261,248,y);
        double edge=222-.7*x-.49*(54-p.z);
        V c=mix(rgb(0xf9c8a8),rgb(0xeaa988),smooth(.94,.25,nz));
        c=mix(c,rgb(0xb87058),.83*smooth(edge+4,edge-1,y));
        c=mix(c,rgb(0xc58163),.54*tend);
        c=mix(c,rgb(0xffdeba),.32*bell(x,.6,12)*bell(y,236,13));
        c=mix(c,rgb(0xe89978),.32*smooth(258,309,y));
        c=mix(c,rgb(0xc67b60),.43*bell(x,0,5)*bell(y,256,5));
        double collar=smooth(24,46,x)*smooth(196,253,y);
        c=mix(c,rgb(0x995448),.51*collar);
        c=mix(c,rgb(0xd38866),.48*bell(y,286-.013*x*x,4.1));
        return Pt(p,c);
    },1,{.79,0x623125},true);
    for(int s:{-1,1}){
        auto taper=[&](vector<V> q,unsigned color,double width){
            grid(ends,18,1,[&](double t,double v){
                V a=spline(q,t);
                auto d=unit(spline(q,t+.002)-spline(q,t-.002));
                a+=cross(Z,d)*((v-.5)*width*sin(pi*t));
                return Pt(onFront(throat,a.x*s,a.y,.91)+Z*.58,rgb(color));
            },s);
        };
        taper({{38.7,193},{29,211.6},{19.33,233},{9,252.3},{3,257.54}},0xa96850,1.38);
        taper({{4,258.2},{16,251.7},{29,249.8},{41,246}},0xb7765a,1.32);
        taper({{14,253.6},{23,251.7},{32,251.3}},0xffdeb6,1.71);
        taper({{2,229},{4.66,225},{9,219}},0xbc7f62,.91);
    }
    wire([](double t){return onFront(throat,1.6*(1-t),269+47*t,.91)+Z*.33;},rgb(0xb37658),.74,16,.99);
}
const Profile shirt{
    {211,54,55,-43},{226,79,63,-49},{247,108,70,-53},{270,121,77,-56},
    {295,134,86,-56},{321,143,99,-54},{345,144,109,-52},{380,141,118,-49},
    {414,136,130,-45},{450,134,139,-48},{479,135,142,-51},{503,137,140,-52},
    {517,138,137,-53},{527,137,135,-54},{535,136,135.5,-53},{545,135,130,-53},{562,135,123,-53}
};
const Curve placket{{218,42},{231,32},{251,30.7},{263,32.4},{279,28.9},{296,19.3},{312,7.25},{324,0},{548,0}};
const Line jet(.81,0x181219);
V shirtPoint(double a,double y){
    V p=shirt.point(a,y,.88);
    double x=abs(p.x);
    double crease=1.71*bell(y,360+.0028*x*x,4.3)-2.4*bell(y,369+.0027*x*x,3.21)
        +1.33*bell(y,496-.37*x,4.9)+1.75*bell(y,518-.12*x,6.91)-1.4*bell(y,525-.13*x,3.74);
    p.z+=crease*cos(a);
    p.z-=18.5*smooth(47,99,x)*smooth(16,77,p.z)*smooth(487,542,y);
    return p;
}
V shirtAt(double x,double y){return shirtPoint(fromX(shirt,x,y,.88),y);}
void button(V p,double r,int s=1){
    ell(cloth,p,{r,r*1.033,1.67},rgb(0x211c22),10,6,{.64,0x130d12});
    ell(cloth,p+Z*1.38,{r*.803,r*.829,1.13},rgb(0x443940),10,5);
    for(int side:{-1,1})
        ell(cloth,p+V{side*r*.237,side*r*.145,2.48},{r*.146,r*.17,.26},rgb(0x191318),6,3);
    wire([&](double t){
        double a=2.88+t*1.754;
        return p+V{r*.716*cos(a)*s,r*.716*sin(a),2.073};
    },rgb(0x76666a),.41,10,.72);
}
void shirtBody(){
    part("10 / Open black silk shirt");
    for(int s:{-1,1}){
        grid(cloth,24,45,[&](double u,double v){
            double y=mix(220.,554.,v);
            double a=mix(fromX(shirt,placket(y),y,.88),pi,u);
            V p=reflectX(shirtPoint(a,y),s);
            double x=abs(p.x);
            double y0=360+.0026*x*x;
            double low=smooth(515,550,y+.22*x);
            double l=.47+.39*bell(x,49,50)*bell(y,331,49)+.17*bell(x,20,46)*bell(y,443,86);
            V c=mix(rgb(0x261f25),rgb(0x484046),l);
            c=mix(c,rgb(0x1d171e),.83*smooth(39,91,x-14*smooth(315,489,y))+.16*smooth(404,475,y));
            c=mix(c,rgb(0x19151b),.68*low);
            c=mix(c,rgb(0x1b151c),.78*bell(y,y0,4.5+.05*x)*smooth(4,38,x));
            c=mix(c,rgb(0x1b161d),.83*bell(y,474-.003*x*x,5.7)*smooth(16,72,x));
            c=mix(c,rgb(0x51444a),.43*bell(y,532-.12*x,4.1));
            c=mix(c,rgb(0x191219),.91*bell(x,placket(y)+6,6.1)*smooth(344,295,y));
            return Pt(p,c);
        },s,jet);
        auto crease=[&](vector<V> points,double w,unsigned color){
            grid(ends,19,3,[&](double t,double v){
                V b=spline(points,t);
                return Pt(shirtAt(s*b.x,b.y+w*(v-.5)*sin(t*pi))+Z*1.36,rgb(color));
            },s);
        };
        crease({{6,358},{37,364},{65,380},{88,390}},13,0x20191f);
        crease({{6,391},{28,385},{54,390},{74,400}},9.1,0x211b22);
        crease({{29,500},{61,490},{83,459}},13,0x20191f);
        crease({{40,530},{62,515},{85,501}},9,0x211a20);
        crease({{16,539},{35,535},{69,515}},5,0x393038);
        if(s<0)crease({{14,520},{39,514},{61,499}},11,0x211b21);
        wire([&](double t){double y=mix(222.,324.,t);return shirtAt(placket(y)*s,y)+Z*.68;},rgb(0x151017),.9,24);
        // Turned-back shirt collar. The rear band is higher than the
        // leaf at the throat and follows the shoulder into the lapels.
        grid(cloth,30,8,[&](double u,double v){
            double a=pi*(.204+.796*u);
            double y=mix(210.+18*cos(a),249.+8*cos(a),v);
            V p=throat.point(a,y,.91)+V{sin(a),0,cos(a)}*(5+5*v);
            if(u<.17)p.z+=8.36*(1-u/.17);
            return Pt(reflectX(p,s),mix(rgb(0x41383b),rgb(0x1d171d),v));
        },s,jet);
        vector<V> inner={{39,212,53},{33,225,62},{31,244,67},{37.8,263,74},{41,287,85}};
        vector<V> outer={{50,201,9},{55,216,37},{60,232,57},{62,250,70},{63,266,79}};
        grid(ends,10,19,[&](double u,double v){
            V p=mix(spline(inner,v),spline(outer,v),u);
            p.z=max(p.z,shirtAt(p.x,p.y).z+2.6)+2.7*sin(pi*u);
            V c=mix(rgb(0x211a21),rgb(0x433940),bell(u,.24,.32));
            return Pt(reflectX(p,s),c);
        },s,jet);
        button(reflectX({37,239,71},s),3.9,s);
    }
    wire([](double t){return shirtAt(-4.8+.61*sin(8*t),324+t*220)+Z*.44;},rgb(0x171217),.62,44);
    wire([](double t){return shirtAt(-3.62+.61*sin(8*t),324+t*220)+Z*.45;},rgb(0x4d4045),.37,44);
    for(double y:{345.,397.,453.,513.})button(shirtAt(4+.012*(y-345),y)+Z*1.74,5.51);
    button(shirtAt(-28.8,284)+Z*2.27,4.11);
}
void chain(){
    part("09 / Gold curb chain");
    auto point=[](double u){
        double x=45.*u,y=280.2-25.11*u*u;
        return onFront(throat,x,y,.91)+Z*5.62;
    };
    wire([&](double t){return point(2*t-1);},rgb(0x593220),2.92,32);
    for(int i=-10;i<=10;i++){
        double u=.098*i;
        V center=point(u),along=unit(point(u+.02)-point(u-.02));
        V side=unit(cross(Z,along)),n=cross(along,side);
        double rot=i%2?.772:-.75;
        V q=side*cos(rot)+n*sin(rot);
        auto ring=[&](double t){double a=t*tau;return center+along*(4.23*cos(a))+q*(2.95*sin(a))+n*(.78*sin(2*a));};
        gilt(ring,1.19,cross(along,q),13,.17);
    }
}
void makeShirt(){neck();shirtBody();chain();}
} // namespace atelier
