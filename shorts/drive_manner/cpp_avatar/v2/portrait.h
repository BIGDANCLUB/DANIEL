#pragma once
#include "face.h"
#include "features.h"
namespace atelier {
V gold(double t){
    return mix(rgb(0x995724),rgb(0xffdf88),.52+.38*cos(t*3+.4)+.095*sin(t*7))+white*(.24*pow(abs(sin(t*2+.4)),18));
}
void earrings(){
    part("03 / Sapphire drops");
    for(int s:{-1,1}){
        V h{.738*s,0,-.675},n{.675*s,0,.738};
        V center{44.41*s,147.18,-11.6};
        auto bead=[&](V mid,V radii){
            grid(metal,14,9,[&](double u,double v){
                double a=tau*u,t=.001+(pi-.002)*v;
                V local{sin(t)*sin(a),-cos(t),sin(t)*cos(a)};
                V off=mul(local,radii);
                V c=mix(rgb(0xab6334),rgb(0xffdf9a),.55+.36*cos(a+1.4)*sin(t)+.08*sin(t*4));
                c+=white*(.5*bell(t,1.14,.22)*bell(u,.93,.08));
                return Pt(mid+h*off.x+Y*off.y+n*off.z,c);
            },s,{.17,0x815131},true);
        };
        V stud{46.24*s,129.58,-6.8};
        bead(stud,{1.45,1.74,1.35});
        stroke({stud+Y*.93,center-Y*14.3+n*2.,center-Y*11.2,center-Y*9.1},rgb(0xad7233),.36,10);
        stroke({stud+Y*.93+n*.26,center-Y*14.3+n*2.34,center-Y*11.2+n*.33,center-Y*9.1+n*.3},rgb(0xffdc92),.13,10);
        bead(center-Y*10.03,{.78,.94,.81});
        V rim[]={-Y*8.89,h*5.41,Y*8.89,-h*5.41};
        for(int i=0;i<4;i++){
            auto p=rim[i],q=rim[(i+1)%4];
            sweep(metal,8,6,[&](double t){return center+mix(p,q,t);},[](double){return .52;},
              [&](V b,double t){return gold(dot(b,n)*1.3+t+i)+white*(.26*bell(t,.84,.13));},n,1,{.182,0x452b22});
        }
        const unsigned cols[]={0x1b7fca,0x063778,0x0756a0,0x5bcaff,0x349cdd,0x1b54a5,0x095ba2,0x75d9ff};
        for(int side:{-1,1})for(int i=0;i<4;i++){
            V a=rim[i],b=rim[(i+1)%4],c=n*(side*2.71);
            V p=a*.49+c*.77,q=b*.49+c*.77,m=(a+b)*.48+c*.18;
            auto gem=[&](V x,V y,V z,V col,double l){
                triMesh(metal,{{center+x,col*(l*.91)},{center+y,col*.845},{center+z,col*1.01}},
                  (side*s>0)?vector<unsigned>{0,1,2}:vector<unsigned>{0,2,1});
            };
            gem(a,m,p,rgb(cols[i]),.79);gem(m,b,q,rgb(cols[i])*.85,1.23);
            gem(p,m,q,rgb(cols[i+4]),1.29);gem(p,q,c,rgb(cols[4+(i+1)%4]),1.37);
        }
        for(double k:{-1.,1.}){
            ell(metal,center+n*2.36*k-h*1.-Y*1.9,{.64,.91,.56},rgb(0xe8fffe),9,5);
            ell(metal,center+n*2.62*k+h*.84-Y*1.31,{.35,.39,.35},rgb(0xccffff),8,4);
        }
    }
}
void makeEars(){
    part("02 / Ears");
    for(int s:{-1,1}){
        V center{47.49*s,115.91,-11.29},h{.589*s,0,-.808},n{.808*s,0,.589};
        auto ear=[&](double x,double y,double z){return center+h*x+Y*y+n*z;};
        auto point=[&](double a,double r){
            double y=(-16.96*cos(a)-.26)*r;
            double x=sin(a)*r*(12.16-.103*y)-.34*y;
            double z=4.18*bell(r,.806,.201)-.85*bell(r,.29,.314)+1.83*bell(y,11,5.34);
            return ear(x,y,z);
        };
        grid(skin,38,14,[&](double u,double v){
            double r=.002+.998*v,a=u*tau;
            V p=point(a,r);
            V col=mix(rgb(0xd58e77),rgb(0xffdec4),smooth(.4,.76,r));
            col=mix(col,rgb(0xffe9d3),smooth(120,130,p.y));
            col+=V{3,12,18}*bell(r,.82,.15)*bell(p.y,104,9.7);
            return Pt(p,col);
        },-s,{.46,0x704136},true);
        grid(skin,38,7,[&](double u,double v){
            V p=mix(point(u*tau,1),center-n*5.,.997*v);
            return Pt(p,mix(rgb(0xffdfc7),rgb(0xe8a28a),v));
        },-s,{.46,0x704136},true);
        auto ridge=[&](vector<V> q,double r,V c){
            for(auto& v:q)v=ear(v.x,v.y,v.z);
            stroke(q,c,r,22,.97,n,skin);
        };
        ridge({{-3,-7,2},{3,-11,2.54},{8.2,-8,2.94},{8.8,-2,2.5},{6,3,2},{-.7,7,2},{-4.8,8,2.6}},.51,rgb(0xb6735a));
        ridge({{-3.6,-5,2.4},{1.6,-3.7,1.7},{4.3,.2,1.27},{2.6,3.9,1.48},{-2.3,6.27,1.96}},1.53,rgb(0xf6b9a0));
        ridge({{-6,-4.3,2.66},{-.75,-4,2.84},{3,-1.98,2.7},{5,.92,2.27}},.47,rgb(0xb77161));
        ridge({{2,-11,2.26},{6,-10.45,3.45},{9,-7.,3.61}},.56,rgb(0xffecd6));
    }
    earrings();
}
} // namespace atelier
