#pragma once
#include "face.h"
namespace atelier {
struct Speech{double width,shift,y,rise,skew,height,round,teeth,lower;};
const map<string,Speech> shapes={
    {"",        {25,3.45,161.75,3.07,5.84,10.1,.712,.532,.396}},
    {"happy",   {27.4,3.22,163.32,5.6,5.72,19.9,.673,.316,.19}},
    {"surprised",{17,0,164.96,0,0,28.25,.45,.19,.149}},
    {"angry",   {21.7,.43,163.97,-3.6,1,7.54,.67,.492,.445}},
    {"sad",     {19.26,.54,166.16,-5.32,-.61,.18,.73,.24,.16}},
    {"relaxed", {20.7,1.58,163.35,3.85,3.67,.19,.7,.3,.2}},
    {"aa",      {19.1,.12,164.55,1.6,.55,22.87,.607,.185,.137}},
    {"ih",      {24,1.7,162.62,1.45,1.8,6.1,.734,.387,.307}},
    {"ou",      {8.35,0,162.99,.53,0,7.39,.45,.102,.077}},
    {"ee",      {22.1,1.2,163.31,1.52,1.06,12.35,.55,.29,.14}},
    {"oh",      {11.3,0,164.26,.18,0,17.9,.483,.123,.055}}
};
struct Mouth{
    vector<string> keys;
    Mouth(){for(auto &[k,f]:shapes)if(!k.empty())keys.push_back(k);}
    V lip(double t,double v,const string& key)const{
        auto &m=shapes.at(key);
        double x=m.shift+t*m.width;
        double d=pow(max(0.,1-t*t),m.round);
        double y=m.y-m.rise*t*t-m.skew*t+(v-.436)*m.height*d;
        V p=facePoint(x,y);
        p.z+=d*(2.6+(key=="ou"||key=="oh"?3.:.6));
        p.z-=.97*pow(abs(t),4);
        return p;
    }
    void skinAround(){
        part("25 / Cheeks and lips");
        for(int side:{-1,1}){
            bool upper=side<0;
            poseGrid(complexion,64,12,[&](double u,double v,const string& key){
                double t=u*2-1;
                V p=lip(t,!upper,key);
                double x=mix(p.x,34*t,v);
                double y=mix(p.y,upper?148.:184.,v);
                V a=facePoint(x,y);
                a.z+=sq(1-v)*(p.z-facePoint(p.x,p.y).z);
                double f=smooth(.38,0,v)*(.45+.55*sqrt(sin(pi*u)));
                V c=white-(upper?V{29,57,53}:V{8,32,33})*(f*smooth(1,.72,abs(t)));
                if(!upper)c+=V{0,16,22}*bell(t,.02,.352)*bell(v,.17,.071);
                return faceUV(a,c);
            },side,keys);
            // Each corner connects to the vertical boundary of the cavity.
            poseGrid(complexion,12,24,[&](double u,double v,const string& key){
                V p=lip(side,0,key);
                double x=mix(p.x,side*34.,u),y=mix(p.y,148+36*v,u);
                V a=facePoint(x,y);
                a.z-=.97*sq(1-u);
                return faceUV(a,white-V{25,47,45}*((.12+.88*sin(pi*v))*sq(1-u)));
            },side,keys);
            poseGrid(detail,64,3,[&](double u,double v,const string& key){
                double t=2*u-1;
                V p=lip(t,!upper,key);
                double w=(upper?1.26:.87)*(.83+.44*abs(t))*(.4+.6*pow(sin(pi*u),.18));
                p.y+=w*(v-.49);
                p.z+=.49;
                return Pt(p,mix(rgb(0x361a1b),rgb(upper?0x713327:0xa6543f),bell(t,0,.49)));
            },1,keys);
            poseGrid(detail,20,1,[&](double u,double v,const string& key){
                V p=lip(side,.5,key);
                double a=(u-.56)*pi*.84;
                double x=p.x+side*(1.52+1.93*cos(a)+(v-.5)*1.05*sin(pi*u));
                double y=p.y+4.71*sin(a)-.41;
                if(side>0)x-=(1-u)*2.22;
                auto q=facePoint(x,y);q.z+=.8;
                return Pt(q,mix(rgb(0xe9ac8c),rgb(0x79412c),sin(pi*u)));
            },-side,keys);
            // A swept pencil moustache that rises with each lip corner.
            for(int i=0;i<16;i++){
                poseGrid(detail,5,1,[&](double t,double v,const string& key){
                    double f=(i+.68)/17.;
                    auto &m=shapes.at(key);
                    double dist=.29+.21*(1-t)+.12*f+.041*noise(i*12)-.096*(v-.5)*sin(t*pi);
                    double x=side*(2.36+17.71*f+2.1*t);
                    double q=clamp((x-m.shift*(1-dist))/mix(m.width,34.,dist),-.988,.988);
                    V p=lip(q,0,key);
                    double y=mix(p.y,148.,dist);
                    x=mix(p.x,34*q,dist);
                    V a=facePoint(x,y);
                    a.z+=sq(1-dist)*(p.z-facePoint(p.x,p.y).z)+.37;
                    return Pt(a,mix(rgb(0x603e32),rgb(0x91614d),rnd(i*side)*.72));
                },side,keys);
            }
        }
    }
    void cavity(){
        part("26 / Smile teeth and tongue");
        // A curved inner gum line holds two individually segmented rows.
        auto at=[&](double t,double v,const string& key,double depth){
            V p=lip(t,v,key);
            p.z-=depth*sqrt(max(0.,1-t*t));
            return p;
        };
        poseGrid(detail,64,16,[&](double u,double v,const string& key){
            double t=2*u-1;
            V c=mix(rgb(0x2a1017),rgb(0x62232a),v);
            c=mix(c,rgb(0xe47a70),smooth(.585+.46*sq(t),.64+.46*sq(t),v));
            c+=V{18,18,19}*bell(t,.095,.42)*bell(v,.823,.094);
            c*=1-.22*bell(t,.058,.018)*bell(v,.697,.063);
            return Pt(at(t,v,key,5.36*pow(sin(pi*v),.46)),c);
        },1,keys);
        for(bool top:{true,false}){
            for(int i=0;i<8;i++){
                static const double cuts[]={-.938,-.781,-.553,-.302,0,.302,.553,.781,.938};
                poseGrid(detail,8,5,[&](double u,double v,const string& key){
                    auto &m=shapes.at(key);
                    double inset=.002+(.004+.011*pow(v,5))*pow(abs(u*2-1),6);
                    double t=mix(cuts[i],cuts[i+1],u)+(1-2*u)*inset;
                    double arch=.99-.118*pow(abs(u*2-1),6);
                    double fill=(top?m.teeth:m.lower)*arch*min(1.,3.9*(1-abs(t)));
                    double a=.015+(fill-.015)*v;
                    V c=mix(rgb(0xc7a8a0),rgb(0xfff9ec),smooth(-.08,.62,v));
                    c*=1-.193*pow(abs(t),3)-.075*pow(abs(u*2-1),6);
                    return Pt(at(t,top?a:1-a,key,.39+.425*v+.37*sq(u*2-1)),c);
                },top?1:-1,keys);
            }
            poseGrid(detail,64,3,[&](double u,double v,const string& key){
                double t=2*u-1;
                return Pt(at(t,top?.013*v:1.-.013*v,key,.97*v),rgb(0x3c151b));
            },top?1:-1,keys);
        }
    }
};
void makeMouth(){Mouth m;m.skinAround();m.cavity();}
} // namespace atelier
