#pragma once
#include "acting.h"

namespace atelier {
void appendMorph(int id,int mat,const string& key,int index,V dp){
    auto& morph=expressions[id];
    auto it=find_if(morph.begin(),morph.end(),[&](auto& t){return key==t.name;});
    if(it==morph.end()){morph.push_back({key,{}});it=prev(morph.end());}
    if(len(dp)>1e-7)it->offsets[mat][index]=dp;
}
// Pre-distort only the contact patch of the palm and fingers. Inverse
// weighted skin transforms let the real finger joints follow the grip while
// the final skin retains round sections and does not enter the leather.
void gripKey(const Pose& drive,int mat,int index,const Pt& a,V bind,const Binding& b){
    int sign=a.bind.x>0?1:-1;
    Wheel w{sign};
    const auto& arm=sign==1?drive.rig.left:drive.rig.right;
    V target;
    if(a.digit<0){
        if(a.bind.y<468.)return;
        V v=bind-drive.rest(arm.hand);
        double l=v.x*sign,along=-46.4+l,perp=-v.y;
        double h=v.z*(1.+.078*smooth(12,31,l))+2.41*smooth(17,38,l);
        double r=18.4+perp*.802;
        double knuckle=smooth(12.,46.,l);
        r-=2.12*knuckle;
        r+=.006*sq(h);
        r=max(r,10.12-.023*sq(along));
        double grip=smooth(470,494,a.bind.y);
        target=mix(drive.deform(bind,b),w.point(r,along,h-26.3*(1.-smooth(-4.,47.,l))),grip);
    }else{
        target=w.digitPoint(a.digit,a.aux.x,a.aux.y,a.aux.z);
    }
    appendMorph(8,mat,"wheelGrip",index,drive.corrective(bind,target,b));
}
// The thumb lies over a narrow spoon handle. The contact patch is in
// a wrist-local frame, so the same corrective also follows the lift.
void spoonKey(const Pose& eating,int mat,int index,const Pt& a,V bind,const Binding& b){
    if(a.bind.x>=0||a.digit!=4)return;
    static const vector<V> pts{{-87,313,198},{-79.3,303.4,205.1},{-72.8,296.1,208.4},
        {-65.72,293.45,211.38},{-57.45,295.69,216.04},{-51.78,300.76,219.93}};
    double t=a.aux.x;
    V d=unit(spline(pts,t+.0002)-spline(pts,t-.0002)),east=unit(cross(d,Z)),north=cross(east,d);
    V target=spline(pts,t)+east*a.aux.y+north*a.aux.z;
    target=mix(eating.deform(bind,b),target,smooth(0.,.245,t));
    appendMorph(8,mat,"spoonHold",index,eating.corrective(bind,target,b));
}
// Keep the patella round through the bend. The contact shape wraps from
// the top of the thigh to the shin; preserve the calf below the joint.
void kneeKey(const Pose& sit,int mat,int index,const Pt& a,V bind,const Binding& b){
    int sign=a.bind.x>0?1:-1;
    const auto& leg=sign==1?sit.rig.left:sit.rig.right;
    double y=a.bind.y;
    if(y<658.){
        V v=sit.deform(bind,b);
        if(v.y>464){
            V c=v;
            c.y=464.+15.4*tanh((c.y-464)/15.4);
            appendMorph(17,mat,"seatDrape",index,sit.corrective(bind,c,b));
        }
        return;
    }
    if(y>779.)return;
    V axis=sit.pos[leg.knee]-sit.shift;
    Q q0=sit.global[leg.thigh],q1=sit.global[leg.knee];
    double dy=y-sit.rest(leg.knee).y;
    // Round the axis as a quadratic fillet, not a ball over the joint.
    // All longitudinal slices share one rotating transverse frame. A short
    // extension at the front keeps the kneecap from flattening.
    constexpr double length=35.6;
    double f=sat(.5+.5*dy/length);
    V center=q0*Y*(-length*sq(1.-f))+q1*Y*(length*sq(f));
    if(dy<-length)center=q0*Y*dy;
    if(dy> length)center=q1*Y*dy;
    V section=bind-sit.rest(leg.knee)-Y*dy;
    section.z+=7.3*bell(dy,-2.,21.)*smooth(3.,27.,section.z);
    section.z+=1.3*bell(dy,0,17.)*smooth(-3.,-21.,section.z);
    V target=axis+center+blend(q0,q1,f)*section;
    appendMorph(17,mat,"seatDrape",index,sit.corrective(bind,target,b));
}
}
