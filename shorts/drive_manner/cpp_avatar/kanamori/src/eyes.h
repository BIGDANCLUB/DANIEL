#pragma once
#include "face.h"
namespace atelier {
int irisPaint(){
    Bitmap iris(512,512);
    for(int j=0;j<iris.h;j++)for(int i=0;i<iris.w;i++){
        double x=(i+.5)/256.-1,y=(j+.5)/256.-1,r=hypot(x,y),a=atan2(y,x);
        V c=mix(rgb(0x21151b),rgb(0x9b5532),smooth(-.09,.88,y));
        c+=V{19,18,12}*(sin(38*a)+.72*sin(83*a+5*r))*smooth(.41,.72,r)*smooth(1,.78,r);
        c=mix(c,rgb(0x17121a),smooth(.83,.96,r));
        c=mix(c,rgb(0x1c1015),smooth(.53,.44,r));
        c=mix(c,rgb(0xffbd6e),.45*bell(r,.694,.151)*bell(x,.16,.54)*smooth(.5,.7,y));
        c=mix(c,white,.29*bell(y,-.235-.17*x*x,.154));
        c=mix(c,white,smooth(.257,.189,hypot(x+.395,y+.192)));
        c=mix(c,rgb(0xffe7c8),smooth(.136,.083,hypot(x-.47,y-.008)));
        iris.set(i,j,c);
    }
    return paint("Kanamori | dark amber irises",iris);
}
const vector<string> feelings={"happy","angry","sad","surprised","relaxed"};
struct Eye{
    int s;
    vector<string> lids;
    Eye(int sign):s(sign),lids(feelings){lids.push_back("lookUp");lids.push_back("lookDown");lids.push_back(s>0?"blinkLeft":"blinkRight");}
    double base(double t,const string& key)const{
        double k=sin(pi*t);
        double h=123.1-3.1*t-.73*s-.45*k;
        if(key=="lookUp")h-=1.5*k;
        if(key=="lookDown")h+=1.45*k;
        if(key=="surprised")h=122.2+.38*t-.6*k;
        if(key=="sad")h=121.24+3.86*t+1.79*k;
        if(key=="angry")h=125.37-6.57*t;
        if(key=="happy")h=122.7-2.63*t-1.26*s-1.45*k;
        if(key=="relaxed")h=123.28-2.13*t+.13*s;
        if(key.find("blink")==0)h=123.35-3.1*t-.73*s+2.72*k;
        return h;
    }
    double gap(double t,bool up,const string& key)const{
        double a=pow(max(0.,sin(pi*t)),.59);
        if(key.find("blink")==0)return up?.125:-.125;
        if(key=="surprised")return (up?-10.42:9.31)*a;
        if(key=="happy")return (up?-1.23:2.01)*a;
        if(key=="relaxed")return (up?-.53:1.25)*a;
        if(key=="sad")return (up?-.93:3.72)*a;
        if(key=="angry")return (up?-1.85:4.35)*a;
        return (up?-1.34:3.81)*a;
    }
    double edgeY(double t,bool up,const string& key)const{return base(t,key)+gap(t,up,key);}
    double ax(double t)const{return 10.87+27.42*t;}
    V point(double t,double y,double d)const{
        double a=ax(t);
        return facePoint(s*a,y)+Z*d;
    }
    void whiteEye(){
        grid(detail,36,12,[&](double t,double v){
            double y=mix(109.6,133.36,v);
            V c=mix(rgb(0xfffaf0),rgb(0x9b746b),.69*smooth(124,112,y));
            c=mix(c,rgb(0xf9c6b2),.68*pow(abs(2*t-1),4));
            return Pt(point(.016+.968*t,y,.18),c);
        },s);
    }
    void iris(int mat){
        vector<string> keys={"lookLeft","lookRight","lookUp","lookDown","surprised","sad","angry","happy"};
        poseGrid(mat,44,9,[&](double u,double v,const string& key){
            double a=u*tau,r=.0005+.9995*v,x=r*cos(a),y=r*sin(a);
            double dx=key=="lookLeft"?6.36:key=="lookRight"?-6.36:0;
            double dy=key=="lookDown"?4.68:key=="lookUp"?-4.54:0;
            double k=key=="surprised"?.632:1;
            double x0=22.26+dx*s+(key=="surprised"?1.3:0);
            double y0=121.87-.68*s+dy;
            if(key=="sad")y0=126.57+dy;
            if(key=="happy")y0-=.74;
            if(key=="angry")y0+=1.3;
            if(key=="surprised")y0=122.18;
            V p=facePoint(s*(x0+4.78*k*x),y0+5.47*k*y)+Z*(.407+.13*(1-r*r));
            return Pt(p,white,.5+.5*x*s,.5+.5*y);
        },-s,keys);
    }
    void eyelids(){
        for(bool up:{false,true}){
            poseGrid(complexion,36,9,[&](double t,double v,const string& key){
                double y=mix(up?108.:134.1,edgeY(t,up,key),v);
                double h=(.41+.34*smooth(.0,.28,v))*(.36+.64*smooth(0.,.035,min(t,1.-t)));
                Pt p=faceUV(point(t,y,h));
                p.c=white-(up?V{14,32,35}:V{2,11,14})*pow(v,4.2);
                return p;
            },up?s:-s,lids);
            poseGrid(detail,36,3,[&](double t,double v,const string& key){
                double w=up?.98+.92*sqrt(sin(pi*t))+.35*t:.18+.68*sqrt(sin(pi*t));
                if(key.find("blink")==0)w*=up?.88:.19;
                double y=edgeY(t,up,key)+w*(v-(up?.673:.343));
                V c=up?mix(rgb(0x21151c),rgb(0x512b23),.52*bell(v,.12,.25)):
                    mix(rgb(0x462323),rgb(0x9a553a),.74*(1-t));
                return Pt(point(t,y,1.02),c);
            },s,lids);
            poseGrid(detail,32,1,[&](double u,double v,const string& key){
                double t=.04+.92*u;
                double y=edgeY(t,up,key)+(up?-1.:1.)*(1+.47*u+2.36*sin(pi*u))+.58*(v-.5)*sin(pi*u);
                V c=mix(rgb(0xeeb294),rgb(0x794631),(.62+.26*up)*sin(pi*u));
                return Pt(point(t,y,.986),c);
            },s,lids);
        }
        for(int side:{0,1}){
            poseGrid(detail,8,1,[&](double t,double v,const string& key){
                double y=base(side,key)+(side?-1.95:1.25)*t+(v-.64)*(side?2.1:1.38)*(1-.99*t);
                return Pt(point(side+(side?.156:-.061)*t,y,.96),rgb(0x2b191c));
            },side?s:-s,lids);
        }
    }
    void brows(){
        auto at=[&](double t,const string& key){
            static Curve arch{{0,113.15},{.12,112.53},{.45,106.66},{.72,99.3},{.801,98.54},{.95,101.36},{1,103.9}};
            double y=arch(t)-.68*s;
            if(key=="happy")y-=2.22+3.81*s*bell(t,.55,.47);
            if(key=="angry")y+=4.49-6.3*t;
            if(key=="sad")y=105.5+10.58*t-2.67*bell(t,.05,.157)-.92*s;
            if(key=="surprised")y=103.6-12.1*sin(pi*t*.91)+.62*s;
            if(key=="relaxed")y+=1.45;
            return y;
        };
        auto width=[](double t){return .04+7.1*pow(sin(pi*pow(t,.61)),.44)*(1.39-.94*t);};
        poseGrid(detail,36,5,[&](double t,double v,const string& key){
            double x=5.1+36.5*t;
            double y=at(t,key)+width(t)*(v-.5);
            V c=mix(rgb(0x21181b),rgb(0x46312a),.97*bell(v,.38,.28));
            c+=V{13,9,8}*bell(t,.77,.11)*bell(v,.25,.2);
            return Pt(facePoint(s*x,y)+Z*(1.24+.4*sin(v*pi)),c);
        },s,feelings);
        for(int i=0;i<10;i++){
            double m=.018+i*.038;
            poseGrid(detail,8,1,[&](double t,double v,const string& key){
                double q=m+t*.096;
                double y=at(q,key)-width(q)*(.28+.31*t)+.74*(v-.5)*(1-.994*t);
                if(i<2)y-=t*(2.27-i);
                return Pt(facePoint(s*(5.12+36.5*q),y)+Z*1.78,rgb(i%3==1?0x412723:0x281c1d));
            },s,feelings);
        }
        for(int i:{0,1}){
            poseGrid(detail,20,1,[&](double t,double v,const string& key){
                double y=at(.01,key)+(i?3:4)-t*(i?9:16);
                double x=key=="sad"?5.32+.75*sin(t*pi)-2*t:3.9-1.6*sin(t*pi)+2.78*sq(t);
                x+=(v-.5)*(.851+.39*i)*sin(pi*t);
                if(i)x+=2.45;
                return Pt(facePoint(s*x,y)+Z*.9,mix(rgb(0xefaf8a),rgb(0x8a462b),sin(pi*t)));
            },s,feelings);
        }
    }
};
void makeEyes(){
    int mat=irisPaint();
    part("20 / Sclera");
    for(int s:{-1,1})Eye(s).whiteEye();
    part("21 / Irises");
    for(int s:{-1,1})Eye(s).iris(mat);
    for(int s:{-1,1}){
        part(s>0?"22 / Left lids":"23 / Right lids");
        Eye(s).eyelids();
    }
    part("24 / Eyebrows");
    for(int s:{-1,1})Eye(s).brows();
}
} // namespace atelier
