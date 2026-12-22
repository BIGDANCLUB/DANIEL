#pragma once
#include "tailoring.h"

namespace atelier::body {
// Local replay of the hand part of reach() in DM-006. This only defines
// a corrective in the bind frame. It does not move a wrist or a finger bone.
// All dimensions of the prop and the four contact paths below are mm.
struct Handset {
    const double mm=1680./1006.;
    V wrist{-54,-46,-22};
    V x=unit({1,.22,-.032}),y=unit(cross(x,{-.25,1,.19})),z=cross(y,x);
    V root=pivot(side(1).hand);
    Pose hand{skeleton,rest};
    Handset(){
        for(auto &q:hand.local)q=Q{};
        auto &digits=side(1).fingers;
        for(int i=0;i<4;i++)for(int j=0;j<3;j++)
            hand.local[digits[i][j]]=rot(0,0,.68*array<double,3>{.7,1.3,.64}[j]/rad);
        hand.fk();
    }
    V local(V p)const{
        V q=(p-root)*mm;
        return wrist+x*q.x+y*q.y+z*q.z;
    }
    V world(V p)const{
        V q=(p-wrist)/mm;
        return root+V{dot(q,x),dot(q,y),dot(q,z)};
    }
    // Coordinates of the finger centres on the CC0 mesh, prior to bending.
    // Five paths follow the shape of the hand and the rounded phone edges.
    V curl(V v,int i)const{
        double l=v.x;
        double t=sat((l-47.)/(array<double,4>{92.79,99.05,96.1,84.95}[i]-47.));
        double h=smooth(.48,1.,t);
        double baseY=array<double,4>{6.1,4.6,4.17,5.6}[i];
        double endY=array<double,4>{3.09,-.49,-1.9,.13}[i];
        double midY=array<double,4>{5.48,2.79,.72,1.9}[i];
        double cy=mix(mix(baseY,midY,smooth(0,.53,t)),endY,h);
        double cz=mix(array<double,4>{10.75,1.3,-7.8,-15.1}[i],
                      array<double,4>{12.45,2.,-8.64,-17.31}[i],smooth(.08,.93,t));
        // A sloping row of metacarpals. The long index runs up the
        // device. The shorter little finger hooks at the bottom corner.
        double level=array<double,4>{7.4,-7.1,-21.3,-34.7}[i];
        double arc=array<double,4>{18.1,10.5,7.9,5.1}[i];
        double stop=array<double,4>{32.1,25.9,27.5,35.5}[i];
        vector<V> path{{6.+2.4*i,0,-18.85},{17.1+i*2.,0,-16.8},{28.5+i*1.6,0,-14.27},
            {39.6+i*.48,0,-12.88},{47.,0,-6.6},{48.4,0,3.2},{44.4,0,11.6},{stop,0,11.8}};
        if(i==1){path[5].x+=.71;path[6].x-=4.5;path[6].z+=2.7;path[7].z+=.5;}
        if(i==2){path[6].x-=2.8;path[6].z+=1.5;path[7].z-=.06;}
        if(i==3){path[4].x-=.7;path[5].x-=1.12;path[6].z+=.12;}
        if(i==0){path[5].x+=.79;path[6].x+=.4;path[6].z+=.6;}
        V d=unit(spline(path,t+.0001)-spline(path,t-.0001));
        V point=spline(path,t)+V{-d.z,0,d.x}*((v.y-cy)*1.58)+Y*((v.z-cz)*1.56);
        double tip=array<double,4>{3.2,4.,5.7,9.7}[i];
        point.y+=level+arc*(1-sq(1.-min(1.,1.76*t)))-tip*smooth(.53,1.,t);
        if(point.x<43.){
            if(t>.57)point.z=max(point.z,7.39);
            if(t<.55)point.z=min(point.z,-9.55);
        }
        return point;
    }
    V oppose(V v)const{
        const V axis=unit({38,21,21}),across=unit(cross(Z,axis)),n=cross(axis,across);
        double l=dot(v,axis);
        const static vector<V> path{{-44,-30,-16.5},{-47.5,-16.,-12.3},{-48.8,-2,-7.4},
            {-48.8,10.6,-.5},{-46.1,21.4,9.1},{-38.6,28.7,14.7},{-28.6,34.1,12.5}};
        double t=sat((l-12)/55.35);
        V d=unit(spline(path,t+.0001)-spline(path,t-.0001));
        V out=unit(cross(d,Y+X*.14));
        V lateral=cross(d,out);
        double acrossCenter=mix(-3.9,-1.2,smooth(29,50,l));
        double zCenter=mix(.85,2.47,smooth(29,48,l));
        return spline(path,t)+lateral*((dot(v,across)-acrossCenter)*1.61)+out*((dot(v,n)-zCenter)*1.66);
    }
    // Interpolate the thenar web in developed coordinates around the left
    // edge, so the bridge from palm to thumb goes around the handset.
    V roll(V back,V thumb,double t)const{
        double center=-35.4,scale=11.8;
        V flat{center-back.x,back.y,max(9.82,-back.z)};
        V turn{};
        double dx=thumb.x-center;
        if(dx>=0)turn={thumb.z>0?pi*scale+dx:-dx,thumb.y,abs(thumb.z)};
        else turn={atan2(-dx,-thumb.z)*scale,thumb.y,hypot(dx,thumb.z)};
        V uv=mix(flat,turn,t);
        double r=uv.z;
        r=max(r,8.3+4.18*smooth(-8.,4.,uv.x)*smooth(45.,32.,uv.x));
        if(uv.x<0)return {center-uv.x,uv.y,-r};
        if(uv.x>scale*pi)return {center+uv.x-scale*pi,uv.y,r};
        double a=uv.x/scale;
        V wrapped{center-r*sin(a),uv.y,-r*cos(a)};
        return mix(wrapped,back,smooth(0.,-11.,back.x-center)*smooth(.53,.0,t));
    }
    V delta(V p,const Binding &b,int digit,double influence)const{
        V v=p-root;
        if(v.x<.02)return {};
        V current=local(hand.deform(p,b));
        V desired=local(p);
        // Distribute the compression over the thenar pad and distal palm.
        double sweep=smooth(-4.,50.,v.x);
        desired.x-=(13.8+.11*v.z)*sweep;
        desired.y+=19.9*sweep+1.45*bell(v.x,35.,18.);
        double arch=bell(v.x,30.,18.)*bell(v.z,.0,14.8);
        desired.z-=7.4*smooth(1.,22.,v.x)*(.42+.57*smooth(-15.,10.,v.z));
        desired.z-=4.92*arch+1.7*bell(v.x,49.,4.)*cos(v.z*.66);
        desired.z=min(desired.z,-9.51);
        double pull=smooth(0,13,v.x);
        if(digit==4){
            V axis=unit({38,21,21});
            double along=dot(v,axis);
            double t=sat(influence*1.068)*smooth(5,31,along);
            desired=roll(desired,oppose(v),t);
        }else if(digit>=0){
            double t=smooth(40.,58.,v.x)*smooth(.01,.81,influence);
            desired=mix(desired,curl(v,digit),t);
        }
        if(digit!=4&&desired.x< -21.)desired=roll(desired,desired,0);
        if(v.x<48&&desired.z<0&&desired.x> -43.)desired.z=min(-9.81,desired.z);
        desired=mix(current,desired,pull);
        return hand.corrective(p,world(desired),b);
    }
};
}
