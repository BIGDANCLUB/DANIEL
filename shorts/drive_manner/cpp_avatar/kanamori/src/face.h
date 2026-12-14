#pragma once
#include "paint.h"
#include "morph.h"
namespace atelier {
// The skull sits forward of the atlas. Keep a flat plane on each cheek,
// a recessed orbital rim, a pronounced bridge and a wide mandibular angle.
const Profile head{
    {46,.55,4,3},{53,29,42,-33},{69,47,62,-53},{84,54,71,-59},
    {102,55.3,74,-61},{112,54.9,75,-60},{122,53.9,72.4,-58},{131,53.3,73.2,-55},
    {139,52.5,75,-50},{151,50.4,76.8,-41},{164,48.4,77.6,-27},{176,46.3,77.2,-10},
    {183,44.6,78.7,1.5},{188,41.9,80.5,12},{193,34,81.2,26},{199,23,82,42},
    {204,13,79,56},{206.6,6.4,75,64},{207.3,.2,70,69.1}
};
const Curve bridge{{99,0},{109,1.5},{114,4.7},{120,6.2},{125,9.3},{131,13.5},{136.5,22.4},
     {138.8,23},{141,21.3},{143.1,18.7},{145.8,10.2},{148,4.3},{152,0}};
const Curve muzzle{{138,0},{146,6.8},{151,11},{155,12.5},{159,11.7},{164,8.7},{170,9.4},
     {173.5,11.1},{177.3,5.9},{181,4.8},{187,6.3},{194,7.45},{199,7.8},{204,6.45},{207.3,0}};
double skullCenter(double y){return mix(head.b(y),head.f(y),.48);}
double orbital(double x,double y){
    return 67.52-.0116*x*x+.021*(x-21)-.003*sq(y-122)
        +6.65*smooth(121,104,y)+6.31*smooth(124,141,y);
}
V facePoint(double x,double y){
    double w=head.w(y),a=abs(x),q=clamp(a/w,0.,1.),c=sqrt(max(0.,1-q*q));
    double z=mix(skullCenter(y),head.f(y),pow(c,.79+.23*smooth(177,206,y)));
    double temple=bell(a,30,16);
    z+=c*(1.7*temple*bell(y,138,9)+2.2*temple*bell(y,107-.13*a,9));
    z+=bridge(y)*bell(a,0,6.7+2.6*bell(y,137,8))*c;
    z+=6.2*bell(a,8.6,4.3)*bell(y,141,4.1);
    z+=muzzle(y)*bell(x,0,21+2*bell(y,163,12))*c;
    z+=1.85*bell(a,25,8)*bell(y,151,9)*c;
    double contact=smooth(99,108,y)*smooth(143,134,y)*smooth(4.2,10.25,a)*smooth(48,32.5,a);
    z=mix(z,orbital(a,y),contact);
    return {x,y,z};
}
int complexion;
Pt faceUV(V p,V light=white){return Pt(p,light,.5+p.x/120.,(p.y-41)/172.);}
V shadeFace(double x,double y){
    double a=abs(x),edge=a/max(1.,head.w(y)),s=sgn(x);
    V c=mix(rgb(0xffdcc0),rgb(0xf6c4a4),.42+.24*smooth(-34,47,x));
    c=mix(c,rgb(0xe39e82),.34*smooth(.59,1,edge));
    c=mix(c,rgb(0xffe0bd),.56*bell(edge,.973,.016)*smooth(144,168,y));
    c=mix(c,rgb(0xc47d60),.52*smooth(93,76,y-2*bell(x,0,12)-15*smooth(29,51,a)));
    c=mix(c,rgb(0xffead0),.47*bell(x,-12,18)*bell(y,95,7.5));
    c=mix(c,rgb(0xe98971),.27*bell(a,34,9)*bell(y,137,6.9));
    c=mix(c,rgb(0xd18167),.38*bell(a,23,15)*bell(y,118,9));
    c=mix(c,rgb(0xa65640),.22*bell(a,9,3.4)*bell(y,118,11));
    c=mix(c,rgb(0x87402e),.19*bell(a,5.9,2.3)*bell(y,132,7.5));
    c=mix(c,rgb(0xcb7855),.31*bell(x,1,7)*bell(y,143,4.3));
    c=mix(c,rgb(0xb86346),.61*bell(x,0,3.8)*bell(y,146.4,1.65));
    c=mix(c,rgb(0xffe9ce),.61*bell(x,-1.5,4.7)*bell(y,126,6.3));
    c=mix(c,rgb(0xffefd9),.82*bell(x,-2,3.9)*bell(y,138.1,1.57));
    c=mix(c,white,.88*bell(x,-3.22,1.28)*bell(y,137.6,.76));
    c=mix(c,rgb(0xb46249),.34*bell(a,18,12)*bell(y,130.4+.077*a,2.1));
    c=mix(c,rgb(0xbe7158),.21*bell(a,29,8.3)*bell(y,152-.43*(a-29),6.5));
    c=mix(c,rgb(0xc18569),.36*bell(x,1.6,9.3)*bell(y,176.7,2.4));
    c=mix(c,rgb(0xffdbc1),.62*bell(x,-5,13)*bell(y,188,6));
    // The short, squared beard wraps under the chin. A separate set of
    // tapering hairs breaks the upper edge without a painted sticker seam.
    double root=193.1+3.42*smooth(9,22,a)-6.4*bell(x,1.6,3.7)-3.7*smooth(15,31,a);
    double strand=x+.06*s*(y-196)+.009*s*sq(y-196);
    double v=noise(2.72*strand)+.58*noise(1.2*strand+10);
    double hairline=root+4.3*(v-.831);
    double chin=smooth(hairline-2.4,hairline+1.3,y)*smooth(27,14,a);
    double tuft=bell(x,1.32,2.52-v*.87)*smooth(174.7,178,y);
    double t=bell(y,176.3-.022*x,1.15)*bell(x,1.29,6.78);
    V beard=mix(rgb(0x352327),rgb(0x19151b),smooth(191,207,y));
    beard+=V{32,28,23}*(.17+.54*v+.24*sin(strand*9.4))*smooth(209,196,y);
    c=mix(c,beard,max({chin,.75*t,.91*tuft*(.62+.28*noise(4*x+.65*y))}));
    return c;
}
void makeHead(){
    part("01 / Face and jaw");
    Bitmap map(1024,1024);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++)
        map.set(i,j,shadeFace((i+.5)*120/map.w-60,41+(j+.5)*172/map.h));
    complexion=paint("Kanamori | skin and goatee",map);
    // The moving perioral surfaces bridge this rectangular opening. Its
    // boundary vertices coincide 1:1 with the edge rows on the head.
    auto level=[](double v){
        static Curve ys{{0,46},{12,92},{22,110},{41,135},{52,148},{76,184},{86,197},{96,207.3}};
        double k=v*96;
        return k>=52&&k<=76?148+1.5*(k-52):ys(k);
    };
    grid(complexion,96,96,[&](double u,double v){
        double y=level(v),w=head.w(y),b=min(w*.831,34.),t=2*u-1;
        double q=abs(t)*48;
        double x=q<=32?b*q/32:mix(b,w,sin((q-32)*pi/32));
        return faceUV(facePoint(sgn(t)*x,y));
    },1,{.69,0x5b3026});
    for(auto& [mat,m]:parts.back().primitives){
        size_t n=0;
        for(int j=0;j<96;j++)for(int i=0;i<96;i++){
            if(j>=52&&j<76&&i>=16&&i<80)continue;
            for(int k=0;k<6;k++)m.idx[n++]=m.idx[6*(96*j+i)+k];
        }
        m.idx.resize(n);
    }
    grid(skin,20,96,[&](double u,double v){
        double a=(.5+u)*pi,y=level(v),cz=skullCenter(y);
        V p{head.w(y)*sin(a),y,cz+(cz-head.b(y))*cos(a)};
        V c=mix(rgb(0xecaf8c),rgb(0xca856d),smooth(0,-.63,cos(a)));
        c=mix(c,rgb(0x342328),smooth(186,202,y+cos(a)*7)*smooth(31,17,abs(p.x)));
        return Pt(p,c);
    },1,{.69,0x5b3026});
    part("02 / Nose and cheek creases");
    for(int s:{-1,1}){
        auto line=[&](vector<V> points,unsigned color,double width,double lift=.29){
            wire([&](double t){
                auto p=spline(points,t);
                return facePoint(p.x*s,p.y)+Z*lift;
            },rgb(color),width,18,.998);
        };
        line({{3.3,144.3},{5.3,143.25},{7.4,142.99},{9.86,143.95}},0x542e27,.72,.39);
        line({{4.4,143.2},{6,142.5},{8,142.6},{9.7,143.2}},0xb2684d,.39);
        line({{9.27,137.7},{11.3,139},{12.45,142.2},{11.77,144.26}},0x955439,.41);
        line({{3.7,126.6},{4.7,130.18},{5.21,132.9}},0xb97758,.36);
        line({{30.6,132.3},{34,131.5},{37.6,129.3}},0xbe8166,.22);
    }
}
} // namespace atelier
