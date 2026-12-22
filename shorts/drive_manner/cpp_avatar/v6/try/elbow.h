#pragma once
#include "tailoring.h"
namespace atelier::body {
// Bend the longitudinal samples around a rounded olecranon. Swing follows
// the tangent to a quadratic fillet. Pronation is spread along the radius
// instead of collapsing the transverse section at the hinge.
V flexion(const Pose&pose,V p,Binding skin){
    int sign=p.x>0?1:-1;
    auto &arm=side(sign);
    V straight=X*sign,base=pose.rest(arm.elbow);
    V original=pose.deform(p,skin);
    double x=dot(p-base,straight);
    if(abs(x)>41)return original;
    V center=pose.pos[arm.elbow]-pose.shift;
    Q a=pose.global[arm.arm],b=pose.global[arm.elbow];
    V in=a*straight,out=b*straight;
    V normal=unit(cross(in,out));
    if(len(normal)<.5)return original;
    Q untwisted=Q::align(out,in)*b;
    V section=p-base-straight*x;
    Q axial=blend(a,untwisted,smooth(-19.,38.,x));
    V crossSection=axial*section;
    double front=dot(crossSection,cross(normal,in));
    double side=dot(crossSection,normal);
    double inner=smooth(-9.,13.7,front);
    double radius=mix(12.3,25.2,inner);
    double u=sat(.5+.5*x/radius);
    V axis=center+in*(-radius*sq(1-u))+out*(radius*sq(u));
    if(x< -radius)axis=center+in*x;
    if(x> radius)axis=center+out*x;
    V dir=unit(mix(in,out,u));
    double fold=bell(x,.34*side-1.1,3.05)*smooth(8.,16.,front);
    double bone=bell(x,-2.2,7.8)*smooth(-3.,-14.,front)*bell(side,1.,11.);
    double pad=bell(x,-4.8,8.)*smooth(8.,16.,abs(side));
    crossSection+=cross(normal,in)*(-1.84*bone-.73*fold);
    crossSection+=normal*(sgn(side)*1.32*pad);
    V goal=axis+Q::align(in,dir)*crossSection;
    return mix(original,goal,smooth(41.,27.,abs(x)));
}
}
