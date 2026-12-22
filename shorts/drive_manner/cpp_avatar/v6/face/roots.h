#pragma once
#include "../../v3/hair.h"
namespace atelier::face {
// A curved scalp line in the sagittal direction. The roots turn over
// the part and fan out to the temples, progressively sinking into the
// wider locks. The two banks meet at the same point, with no ink caps
// on the short ends of individual strands.
void rootFlow(int sheer){
    static const Curve meridian{
        {-17.,12.34},{-11.,10.92},{-4.,10.46},{4.,10.26},{10.,11.38},
        {15.,12.67},{21.,13.97},{27.,15.83},{33.,18.52},{39.,21.05},
        {45.,24.42},{50.,28.51},{54.,33.44},{57.,37.61},{60.,44.8}};
    const double marks[]={-17.,-9.,1.4,11.4,19.2,26.3,33.7,40.8,47.6,53.4,59.9};
    for(int side:{-1,1}){
        const double s=side;
        for(int j=0;j<10;j++){
            const int tile=(j*3+6+2*side)%variants;
            const double shift=.42*sin(3.6*j+side);
            auto surface=[&](double u,double v) {
                double root=mix(marks[j],marks[j+1],v);
                double part=.26-.036*root+.47*sin(.123*root-.67);
                double dist=u*35.8;
                double twist=(.67*sin(.162*root)+.64*s)*sin(pi*u);
                double drape=.064*sq(dist)*exp(-dist/15.)*smooth(-13.,16.,root)*smooth(60.,45.,root);
                double z=root+twist+drape;
                double curve=.0051*dist*dist+.0041*dist*dist*smooth(18.,39.,dist);
                double loft=1.7+.22*sin(.154*root+s);
                double rise=loft*(1.-exp(-dist/2.41));
                double roll=(.32+.24*sin(j*2.26+s))*sin(pi*v)*smooth(0.,5.,dist);
                double y=meridian(z)+curve-rise-roll;
                y+=2.37*smooth(6.4,18.5,dist)*smooth(31.,6.,root);
                y+=.33*smooth(0.,9.,dist)*sin(root*.237+s)+.31*sq(u)*s;
                y+=1.3*smooth(48.,59.,root)*smooth(.39,.06,u);
                y+=1.99*smooth(50.,60.,root)*smooth(.17,.78,u);
                return V{part+s*dist,y,z};
            };
            grid(sheer,22,7,[&](double u,double v){
                V p=surface(u,v);
                double r=mix(marks[j],marks[j+1],v);
                double fade=max(smooth(-4.,-16.8,r),smooth(31.,54.,r));
                double end=smooth(3.21,23.4+2.4*shift,u*35.8);
                double f=1.-(1.-fade)*(1.-end);
                return Pt(p,white,hairU(tile,.03+.94*v),(1.1+8.5*f)/120.);
            },side);
            // Fine taper inside the curved lock accentuates the split
            // in grazing light. Each glint ends before the next one starts.
            if(j>=2&&j<=7){
                grid(ends,20,3,[&](double t,double w){
                    double u=.016+(.223+.129*shift)*t;
                    double width=(.009+.096*pow(sin(t*pi),.57))*(1.23-.68*t);
                    double v=.224+.19*t+.042*sin(t*3.91+j)+(w-.5)*width;
                    V p=surface(u,v);
                    V du=surface(u+.0002,v)-surface(u-.0002,v);
                    V dv=surface(u,v+.0002)-surface(u,v-.0002);
                    p+=unit(cross(du,dv))*(s*.073);
                    V color=mix(rgb(0x242133),rgb(0x866660),(.248+.128*cos(4.1*j+s)+.09*s)*sin(t*pi)*sin(w*pi));
                    return Pt(p,color);
                },side);
            }
        }
    }
}
}
