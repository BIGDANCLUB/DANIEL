#pragma once
#include "tailoring.h"
namespace atelier::body {
// Dorsal and palmar projection charts in the straight T. The thumb
// has an oblique plane of its own, perpendicular to its nail.
struct HandPaint {
    static constexpr int height=1024+416;
    static constexpr double elbowU=8.7,elbowV=54.6;
    // Parametrize the skin by distance along the arm and angle about it.
    // The crease wraps towards the biceps, with a softer secondary fold.
    V elbowColor(double dx,double angle)const{
        V n{0,-cos(angle),sin(angle)};
        V p=V{196.24+dx,227.36,-9.73}+n*15.68;
        V c=skinColor(p,n);
        double h=angle-.49;
        double d=dx-2.4*sin(1.74*h)+.86*sin(4.31*h)+.48;
        double w=bell(h,-.11,.565)*smooth(1.35,.96,abs(h));
        double r=bell(d,-.11,.338)+.43*bell(d,2.4+sin(h*2.2),.458);
        c=mix(c,rgb(0x914f48),.272*w*r);
        c=mix(c,rgb(0xc46a64),.163*w*bell(d,.33,2.8));
        c=mix(c,rgb(0xffedcf),.308*w*bell(d,-1.04,.482));
        double angle2=angle< -pi*.5?angle+tau:angle;
        c=mix(c,rgb(0xd48773),.198*bell(dx,1.42,9.)*bell(angle2,3.79,.72));
        c=mix(c,rgb(0xffedde),.397*bell(dx,1.13,4.52)*bell(angle2,3.64,.4));
        return c;
    }
    static constexpr double step=6.67;
    const V longAxis=unit(V{38,21,21}),sideAxis=unit(cross(Z,longAxis)),radial=cross(longAxis,sideAxis);
    struct Finger{double tip,z,pip,dip,width;};
    array<Finger,5> fingers{{
        {92.73,12.15,70.1,80.9,2.03},{99.0,1.96,70.6,87.4,2.02},
        {95.97,-8.68,69.97,83.7,1.92},{84.87,-17.32,65.4,74.86,1.69},
        {67.03,-1.13,35.,51.,2.54}
    }};
    V nail(V base,double x,double z,double w,double height)const{
        // x is distance from the free edge to the fingertip.
        double u=z/w,v=(x-.94-height*.5)/(height*.5);
        if(abs(v)>1.86||abs(u)>1.96)return base;
        double shape=pow(abs(u)/(.97-.065*v),2.64)+pow(abs(v),2.42);
        double d=pow(shape,.39);
        if(d>1.75)return base;
        V bed=mix(rgb(0xecae9e),rgb(0xf3c5b0),.55+.39*bell(v,.04,.73));
        bed=mix(bed,rgb(0xffebd6),.48*smooth(-.62,-.96,v));
        bed=mix(bed,rgb(0xffdfce),.45*bell(v,.82-.22*sq(u),.19));
        bed=mix(bed,rgb(0xfffae7),.68*bell(u,-.32+.062*v,.114)*bell(v,-.11,.6));
        bed=mix(bed,rgb(0xfff2df),.61*bell(v,.54,.12)*bell(u,.29,.21));
        V rim=mix(base,rgb(0xad5f50),.68*bell(d,1.012,.10));
        rim=mix(rim,rgb(0xb66a57),.12*bell(d,1.12,.26));
        return mix(rim,bed,smooth(1.026,.92,d));
    }
    V color(double x,double z,bool thumb,bool back)const{
        V c=rgb(0xf4d9cb);
        double spread=0;
        if(!thumb){
            double fade=smooth(-11,11,x);
            spread=fade*.13;
            // Extensor tendons fan towards the four metacarpal heads.
            if(back){
                for(int i=0;i<4;i++){
                    double a=(10.65-i*9.13)*(.41+.59*smooth(-8.,56.,x));
                    double v=z-a-.72*sin(.074*x+i*.48);
                    c=mix(c,rgb(0xd68c7d),.159*bell(v,-1.34,1.18)*bell(x,32,17));
                    c=mix(c,rgb(0xfff3e3),.42*bell(v,.21,1.69)*bell(x,35,19));
                    c=mix(c,rgb(0xf8b29c),.37*bell(v,0,3.66)*bell(x,49.5,4.7));
                    c=mix(c,rgb(0xffecda),.49*bell(v,0,1.84)*bell(x,48.,2.7));
                }
            }else{
                c=mix(c,rgb(0xffc0a8),.37*bell(x,24,14)*bell(z,8,6.1));
                auto crease=[&](double d,double fade,double opacity){
                    c=mix(c,rgb(0xc07463),opacity*fade*bell(d,0,.246));
                    c=mix(c,rgb(0xde8872),.28*fade*bell(d,-.38,1.57));
                    c=mix(c,rgb(0xffecda),.42*fade*bell(d,.86,.67));
                };
                crease(x-(35.2+.43*z+.014*sq(z)),bell(z,-.43,13),.39);
                crease(x-(43.1-.26*z+.011*sq(z)),bell(z,-6.6,9.25),.48);
                crease(z-(3.58+.021*sq(x-24.4)),bell(x,25.,13.),.47);
                crease(x-(4.8+.067*z-.013*sq(z)),bell(z,.8,9.),.22);
            }
        }
        for(int i=thumb?4:0;i<(thumb?5:4);i++){
            auto f=fingers[i];
            double t=f.tip-x;
            double center=f.z;
            if(i==0)center-=1.34*smooth(89,66,x);
            if(i==1)center-=.55*smooth(98,58,x);
            if(i==2)center+=.94*smooth(80,53,x);
            if(i==3)center+=1.67*smooth(82,56,x);
            double w=(z-center)/(1.84*f.width);
            if(abs(w)>1.5||t< -2.2||t>(thumb?46:53))continue;
            double k=bell(w,0.,.94);
            c=mix(c,rgb(0xf1a28f),.275*bell(t,4,9)*k);
            for(double hinge:{f.pip,f.dip}){
                double h=x-hinge-.38*sq(w)+.12*w;
                double r=bell(h,0,3.36)*k;
                c=mix(c,rgb(0xe9a28c),.335*r);
                double arc=h+.64*cos(2.5*w);
                double crease=bell(arc,-.68,.235)+.75*bell(arc,.36,.177);
                c=mix(c,rgb(0xb46953),(back?.4:.48)*crease*bell(w,0,.48));
                c=mix(c,rgb(0xffefda),.49*bell(h,1.41,.75)*bell(w,.15,.56));
            }
            c=mix(c,rgb(0xffebd7),.34*k*bell(w,.13,.48)*bell(t,17.,11.));
            if(!back)c=mix(c,rgb(0xc28169),.33*bell(x-52+.67*sq(w),0.,.31)*k);
            if(back)c=nail(c,t,z-center,f.width,f.width*3.58);
        }
        c=mix(c,rgb(0xeaab9e),spread*.42);
        if(!thumb){
            // The edge of the two wrist charts lies on uneven mesh loops.
            // Both charts meet in a neutral strip wider than a triangle.
            c=mix(rgb(0xf4d9cb),c,smooth(-3.0,8.,x));
            c=mix(c,rgb(0xe2a197),.119*bell(x,3.1,4.8)*smooth(-5.,0.,x));
        }
        return c;
    }
    void paint(Bitmap&atlas,int offset)const{
        for(int j=0;j<416;j++)for(int i=0;i<atlas.w;i++)
            atlas.set(i,offset+1024+j,elbowColor((i+.5-512)/elbowU,(j+.5-208)/elbowV));
        for(int row=0;row<2;row++)
            for(int j=0;j<512;j++)for(int i=0;i<atlas.w;i++){
                bool thumb=i>=810;
                double x=thumb?(j+.5-19)/step:(i+.5-101)/step;
                double z=thumb?(i+.5-910)/step:(j+.5-247)/step;
                V ink=color(x,z,thumb,row==0);
                if(!isfinite(ink.x+ink.y+ink.z))throw runtime_error("Bad hand texel");
                atlas.set(i,offset+row*512+j,ink);
            }
    }
    void mapHand(Mesh&m,int offset,int w,int h)const{
        Mesh next;
        map<pair<unsigned,int>,unsigned> index;
        V hand=pivot(side(1).hand);
        for(size_t k=0;k<m.idx.size();k+=3){
            auto p=[&](int i){return m.pts[m.idx[k+i]].p;};
            V v=(p(0)+p(1)+p(2))/3;
            int s=v.x<0?-1:1;
            V q=mirror(v,s)-hand;
            V n=mirror(unit(cross(p(1)-p(0),p(2)-p(0))),s);
            bool thumb=q.x>19&&q.x<59&&q.z>15.31&&q.y>8.;
            bool back=thumb?dot(n,radial)>0:n.y<0;
            int domain=q.x< -9?0:1+int(!back)+2*int(thumb);
            double angle=atan2(v.z+9.73,227.36-v.y);
            if(abs(abs(v.x)-196.24)<44.8)domain=angle<0?5:6;
            for(int j=0;j<3;j++){
                auto id=m.idx[k+j];
                auto [it,added]=index.emplace(make_pair(id,domain),next.pts.size());
                if(added){
                    auto a=m.pts[id];V t=mirror(a.p,s)-hand;
                    if(domain>4){
                        double phi=atan2(a.p.z+9.73,227.36-a.p.y);
                        phi+=tau*round((angle-phi)/tau);
                        a.u=(512.+elbowU*(abs(a.p.x)-196.24))/w;
                        a.v=(offset+1024+208+elbowV*phi)/h;
                    }else if(domain){
                        double x=thumb?dot(t,longAxis):t.x;
                        double z=thumb?dot(t,sideAxis):t.z;
                        a.u=(thumb?910+step*z:101+step*x)/w;
                        a.v=(offset+(back?0:512)+(thumb?19+step*x:247+step*z))/h;
                    }
                    next.pts.push_back(a);
                }
                next.idx.push_back(it->second);
            }
        }
        m=move(next);
    }
};
}
