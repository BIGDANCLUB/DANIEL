#pragma once
#include "paint.h"
namespace atelier {
// Rolled wire temples and translucent bevelled lenses, just below the eyes.
void makeGlasses(){
    part("04 / Low gold spectacles");
    int glass=paint("Amber tint",true);
    materials[glass].opacity=.414;
    int gleam=paint("Lens reflections",true);
    materials[gleam].opacity=.49;
    for(int s:{1,-1}){
        auto on=[&](double x,double y){
            double a=24.35+x+.13*y;
            return V{a*s,130.28+y-.053*x-.62*s,80.28-.298*x-.214*y-.005*sq(x)};
        };
        auto rim=[&](double t,double r){
            double a=t*tau;
            return on(16.75*r*spow(cos(a),.26),6.42*r*spow(sin(a),.32));
        };
        grid(glass,52,3,[&](double u,double v){
            double r=.0003+.9997*v;
            V p=rim(u,r);
            V c=mix(rgb(0x823506),rgb(0xd97d22),smooth(124,137,p.y));
            return Pt(p,c);
        },-s);
        // Sweep the wire using the tangent in lens space. The highlights
        // continue over the screws and the bowed bridge.
        grid(metal,8,72,[&](double u,double t){
            V a=unit(rim(t+.0001,1)-rim(t-.0001,1));
            V n=unit(cross(a,Z)),m=cross(n,a);
            V o=n*sin(tau*u)+m*cos(tau*u);
            return Pt(rim(t,1)+o*.54,honey(.17+.29*o.y+.19*o.z+.17*sin(tau*t*3.)));
        },1,{.106,0x814723},true);
        for(int k=0;k<2;k++){
            grid(gleam,2,1,[&](double t,double v){
                return Pt(on(-10.5+2*k+4.5*t,-1.28-3.*t+(v-.5)*(k?.49:1.01))+Z*.54,cream);
            },s);
        }
        V tip=on(16.71,-1.6);
        for(double j:{-1.,1.}){
            gilt([&](double t){
                return tip+V{7.38*t*s,j*.96+1.18*t-1.23*sin(t*pi),-3.46*t};
            },.71,Z,10,.142);
        }
        ell(metal,tip+Z*.19,{1.53,1.87,1.17},rgb(0xe2ac57),12,8,{.16,0x764022});
        ell(metal,tip+Z*1.3,{.71,.66,.38},cream,9,5);
        V joint=tip+V{7.38*s,1.16,-3.46};
        vector<V> bar={joint,{51.5*s,129.4,61.},{54.6*s,132.9,48.},{56.6*s,136.63,29.},
                       {57.87*s,139.2,12.6},{56.2*s,141.2,1.4},{53.78*s,146.5,-5.}};
        gilt([&](double t){return spline(bar,t);},1.03,Y,22,.205);
        for(double t:{.055,.092,.14}){
            V p=spline(bar,t);
            ell(metal,p,{1.24,1.39,1.08},rgb(0xb07935),9,6,{.13,0x613624});
        }
        V nose=on(-16.54,.24);
        ell(metal,nose,{1.3,1.75,.94},rgb(0xb37835),12,6,{.14,0x66371e});
        ell(metal,nose+Z*.79,{.82,.68,.32},cream,8,5);
        gilt([&](double t){return mix(nose,V{0,126.4,86.3},t)+V{-.38*s*sin(pi*t),-1.28*sin(pi*t),1.2*sin(pi*t)};},.714,Z,14,.169);
    }
}
} // namespace atelier
