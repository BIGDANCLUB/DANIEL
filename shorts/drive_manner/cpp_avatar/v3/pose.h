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
struct Basis {
    V x{},y{},z{};
    V invert(V p)const{
        double det=dot(x,cross(y,z));
        if(abs(det)<.014)throw runtime_error("singular corrective");
        return V{dot(p,cross(y,z)),dot(p,cross(z,x)),dot(p,cross(x,y))}/det;
    }
};
struct Wheel{
    int s;
    V center{0,259,248};
    double radius=103.,tube=9.35,angle=11.*rad;
    V up=unit({0,-1,.358}),forward=unit({0,.358,1});
    V rim(double h=0)const{return X*(s*cos(angle+h/radius))+up*sin(angle+h/radius);}
    V across()const{return up*cos(angle)-X*(s*sin(angle));}
    V point(double r,double forwardOffset,double h)const{
        return center+rim(h)*(radius+r)+forward*forwardOffset;
    }
    V wrist()const{return point(18.4,-46.4,-26.3);}
    // The surface of each finger follows the torus. Arc length varies with
    // phalanx and digit, and the thumb crosses behind the inner edge.
    V path(int digit,double t)const{
        if(digit==4){
            static const vector<V> p{{17.7,-33.6,-17.3},{10.5,-29.6,-4.2},{1.6,-21.7,8.3},
                {-8.6,-14.9,14.7},{-15.8,-10.9,16.7},{-18.9,-4.6,17.9}};
            auto v=spline(p,t);
            return point(v.x,v.y,v.z);
        }
        static const Curve bend{{0,-34},{.17,9},{.39,65},{.61,110},{.81,147},{1,172}};
        double a=(bend(t)-array<double,4>{2,-3,2,15}[digit]*smooth(.26,1,t))*rad;
        double radiusHere=14.23+3.37*sq(smooth(.28,0.,t))-.82*smooth(.7,.96,t);
        if(digit==3)radiusHere-=.47;
        double h=13.35-8.89*digit-.35*t;
        h=mix(6.17-5.94*digit,h,smooth(0.,.21,t));
        return point(radiusHere*cos(a),radiusHere*sin(a),h);
    }
    V digitPoint(int i,double t,double a,double b)const{
        V d=unit(path(i,t+.0003)-path(i,t-.0003));
        if(t<=0)d=unit(path(i,.0007)-path(i,0));
        if(t>=1)d=unit(path(i,1)-path(i,.9993));
        V east=unit(cross(d,across())),north=cross(east,d);
        return path(i,t)+east*a+north*b;
    }
};
struct Pose {
    const Skeleton &rig;
    const RestPose &bind;
    vector<Q> local,global;
    vector<V> pos;
    map<string,double> values;
    V shift{};
    Pose(const Skeleton& r,const RestPose& b):rig(r),bind(b),local(r.joints.size()),global(local),pos(local.size()){
        for(int s:{1,-1}){
            auto& a=s>0?r.left:r.right;
            local[a.arm]=rot(1,0,79*s);
            local[a.elbow]=rot(0,-5*s,-7.2*s);
            for(int j=0;j<4;j++){
                auto& f=a.fingers[j];
                local[f[0]]=rot(0,0,(8+j*1.7)*s);
                local[f[1]]=rot(0,0,(16+j)*s);
                local[f[2]]=rot(0,0,9*s);
            }
        }
    }
    V rest(int i)const{return bind.frame[i].newPivot;}
    void fk(){
        for(int i=0;i<int(pos.size());i++){
            int p=rig.joints[i].parent;
            global[i]=p<0?local[i]:global[p]*local[i];
            pos[i]=p<0?rest(i)+shift:pos[p]+global[p]*(rest(i)-rest(p));
        }
    }
    V deform(V p,const Binding& skin)const{
        V result{};
        for(int k=0;k<4;k++)if(skin.weight[k]){
            int i=skin.joint[k];
            result+=(pos[i]+global[i]*(p-rest(i)))*(skin.weight[k]/65535.);
        }
        return result-shift;
    }
    V corrective(V p,V desired,const Binding& skin)const{
        Basis m;
        for(int k=0;k<4;k++)if(skin.weight[k]){
            Q q=global[skin.joint[k]];
            double w=skin.weight[k]/65535.;
            m.x+=q*X*w;m.y+=q*Y*w;m.z+=q*Z*w;
        }
        return m.invert(desired-deform(p,skin));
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
    void seatedLegs(){
        shift={0,336,0};
        values["seatDrape"]=1;
        for(int s:{-1,1}){
            const auto& a=s>0?rig.left:rig.right;
            double pitch=93.62,lower=(s==1?24.7:25.2);
            local[a.thigh]=rot(pitch,0,1.53*s);
            local[a.knee]=local[a.thigh].inverse()*rot(lower,0,1.15*s);
            local[a.ankle]=rot(-lower,0,-1.15*s);
        }
    }
    void drive(){
        seatedLegs();
        values["wheelGrip"]=1;
        for(int s:{-1,1}){
            Wheel w{s};
            auto& a=s>0?rig.left:rig.right;
            Q hand=Q::frame(w.forward*s,-w.rim());
            aimArm(s,w.wrist(),{s*.36,1,-.13},hand);
            for(int j=0;j<5;j++){
                auto& chain=a.fingers[j];
                Q prev=hand;
                for(int k=0;k<3;k++){
                    double t=(j==4?.123:.16)+k*.25;
                    V direction=unit(w.path(j,t+.234)-w.path(j,t));
                    Q target=Q::frame(direction*s,-unit(cross(direction,w.across()))*s);
                    local[chain[k]]=prev.inverse()*target;
                    prev=target;
                }
            }
        }
        fk();
    }
    void value(const string& key,double x){values[key]=sat(x);}
};
} // namespace atelier
