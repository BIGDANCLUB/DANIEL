#pragma once
#include "vrm.h"
namespace atelier {
// Work in the same right-handed arithmetic as the drawings. The final
// reflection to glTF's Y-up frame changes the signs of q.x and q.z.
constexpr double rad=pi/180.;
struct Q {
    double x=0,y=0,z=0,w=1;
    Q inverse()const{return {-x,-y,-z,w};}
    V operator*(V v)const{
        V r{x,y,z};
        V t=cross(r,v)*2;
        return v+t*w+cross(r,t);
    }
    Q operator*(Q b)const{
        return {w*b.x+x*b.w+y*b.z-z*b.y,w*b.y+y*b.w+z*b.x-x*b.z,
            w*b.z+z*b.w+x*b.y-y*b.x,w*b.w-x*b.x-y*b.y-z*b.z};
    }
    Q norm()const{
        double k=1./sqrt(sq(x)+sq(y)+sq(z)+sq(w));
        return {x*k,y*k,z*k,w*k};
    }
    static Q axis(V n,double d){
        V v=n*sin(d*rad*.5);
        return {v.x,v.y,v.z,cos(d*rad*.5)};
    }
    static Q align(V f,V t){
        V a=unit(f),b=unit(t),n=cross(a,b);
        if(dot(a,b)<-.999999)return axis(unit(cross(a,abs(a.z)>.7?X:Z)),180);
        return Q{n.x,n.y,n.z,1+dot(a,b)}.norm();
    }
    static Q frame(V x,V y){
        Q a=align(X,x);
        return align(a*Y,unit(y-x*dot(x,y)))*a;
    }
    array<float,4> gltf()const{return {float(-x),float(y),float(-z),float(w)};}
};
Q rot(double x=0,double y=0,double z=0){
    return Q::axis(Y,y)*Q::axis(X,x)*Q::axis(Z,z);
}
struct Pose {
    const Skeleton &rig;
    vector<Q> local,global;
    vector<V> pos;
    map<string,double> values;
    V shift{};
    Pose(const Skeleton& r):rig(r),local(r.joints.size()),global(local),pos(local.size()){
        for(int s:{1,-1}){
            auto& a=s>0?r.left:r.right;
            local[a.arm]=rot(1,0,81*s);
            local[a.elbow]=rot(0,-6*s,1.4*s);
            for(int j=0;j<4;j++){
                auto& f=a.fingers[j];
                local[f[0]]=rot(0,0,(8+j*1.7)*s);
                local[f[1]]=rot(0,0,(16+j)*s);
                local[f[2]]=rot(0,0,9*s);
            }
        }
    }
    V rest(int i)const{return rig.joints[i].p;}
    void fk(){
        for(int i=0;i<int(pos.size());i++){
            int p=rig.joints[i].parent;
            global[i]=p<0?local[i]:global[p]*local[i];
            pos[i]=p<0?rest(i)+shift:pos[p]+global[p]*(rest(i)-rest(p));
        }
    }
    void aimArm(int s,V wrist,V pole,Q hand){
        const auto& a=s>0?rig.left:rig.right;
        fk();
        V p=pos[a.arm]-shift,delta=wrist-p,u=unit(delta);
        double l=len(delta),h=len(rest(a.arm)-rest(a.elbow)),k=len(rest(a.elbow)-rest(a.hand));
        if(l>h+k+.1 || l<abs(k-h)-.1)throw runtime_error("wrist unreachable: "+to_string(l));
        double f=(h*h-k*k+l*l)/(2*l);
        V elbow=p+u*f+unit(pole-u*dot(pole,u))*sqrt(max(0.,h*h-f*f));
        V arm=unit(elbow-p)*s,forearm=unit(wrist-elbow)*s;
        // Distribute forearm pronation and keep the elbow crease on the inside.
        Q q=Q::frame(arm,elbow-wrist);
        Q lower=Q::frame(forearm,mix(q*Y,hand*Y,.62));
        local[a.arm]=global[a.shoulder].inverse()*q;
        local[a.elbow]=q.inverse()*lower;
        local[a.hand]=lower.inverse()*hand;
    }
};
} // namespace atelier
