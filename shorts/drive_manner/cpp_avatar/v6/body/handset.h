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
        double level=array<double,4>{6.7,-7.9,-22.2,-35.2}[i];
        double arc=array<double,4>{26.1,17.1,11.9,7.4}[i];
        double stop=array<double,4>{32.1,24.4,25.9,34.1}[i];
        // Develop the phone cross section into a straight strip, then
        // rewrap it by distance. A minimum turning radius leaves space
        // on the inside of the bent knuckle for the fingertip volume.
        double begin=5.3+2.3*i,cx=39.5,cz0=4.38;
        double rad=array<double,4>{9.58,9.79,9.38,8.64}[i];
        double span=(cx-begin)+pi*rad+2*cz0+(cx-stop);
        double s=t*span-(cx-begin);
        double radius=rad-(v.y-cy)*1.55;
        V point{};
        if(s<0){
            double f=-s/(cx-begin);
            point={cx+s,0,-cz0-radius-4.78*f*f};
        }else if(s<pi*.5*rad){
            double a=s/rad;
            point={cx+radius*sin(a),0,-cz0-radius*cos(a)};
        }else if(s<pi*.5*rad+2*cz0){
            point={cx+radius,0,-cz0+s-pi*.5*rad};
        }else if(s<pi*rad+2*cz0){
            double a=(s-2*cz0)/rad;
            point={cx+radius*sin(a),0,cz0-radius*cos(a)};
        }else{
            double f=s-pi*rad-2*cz0;
            point={cx-f,0,cz0+radius-1.65*smooth(0.,cx-stop,f)};
        }
        double tip=array<double,4>{4.5,5.6,6.8,10.4}[i];
        point.y=(v.z-cz)*1.59+level+arc*(1-sq(1.-min(1.,1.56*t)))-tip*smooth(.59,1.,t);
        // Leave room for the slightly raised rear camera surround.
        double offset=9.22+point.z;
        point.z-=.5*(offset+hypot(offset,.53))*smooth(45.,40.,point.x)*smooth(-1.,-5.,point.z);
        return point;
    }
    V oppose(V v)const{
        const V axis=unit({38,21,21}),across=unit(cross(Z,axis)),n=cross(axis,across);
        double l=dot(v,axis);
        const static vector<V> path{{-43.2,-29.4,-16.8},{-47.1,-12.,-12.9},{-48.6,5.,-8.1},
            {-48.7,19.4,-2.4},{-46.65,30.8,7.3},{-40.9,37.4,14.7},{-30.7,41.8,13.8}};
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
        desired.y+=18.1*sweep+1.45*bell(v.x,35.,18.);
        double arch=bell(v.x,30.,18.)*bell(v.z,.0,14.8);
        desired.z-=7.4*smooth(1.,22.,v.x)*(.42+.57*smooth(-15.,10.,v.z));
        desired.z-=4.92*arch+1.7*bell(v.x,49.,4.)*cos(v.z*.66);
        desired.z=min(desired.z,-9.51);
        double pull=smooth(0,13,v.x);
        if(digit==4){
            V axis=unit({38,21,21});
            double along=dot(v,axis);
            double ridge=v.z+.34*(v.y-11)-.38*(v.x-36.);
            double web=smooth(9.8,22.,ridge);
            double t=mix(sat(influence*1.068),web,.92*bell(v.x,34,19))*smooth(5,31,along);
            t*=smooth(.0,.32,influence);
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
