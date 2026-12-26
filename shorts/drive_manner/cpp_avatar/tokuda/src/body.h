#pragma once
#include "common.h"
namespace atelier::tokuda {
const Profile neck{{300,49,69,-41},{371,52,68,-49},{405,51,62,-51},{430,71,74,-67},{455,129,91,-79},{512,126,91,-84}};
const Profile shirt{{412,66,68,-66},{426,105,85,-80},{450,161,102,-94},{487,187,126,-106},{545,181,157,-118},{618,172,188,-122},{668,165,182,-120},{743,166,175,-120},{858,187,187,-138},{983,201,193,-150},{1120,203,197,-152}};
V hem(double a,double t){
 double b=cos(a),start=416+45*pow(max(0.,b),2.3);
 double y=mix(start,1091+17*b+5*sin(6*a)+3*sin(11*a),t);
 V p=shirt.point(a,y,.94);
 double w=abs(p.x);
 double d=(6*sin(9*a+.004*y)+4*sin(14*a-.003*y))*smooth(725,1100,y)
 -10*bell(y,788-1.04*w,19)*bell(w,125,63)-7*bell(y,930-1.2*w,17)*bell(w,150,59);
 p+=V{sin(a),0,b}*d;
 return p;
}
void top(){
 part("08 / Neck");
 grid(skin,64,28,[](double u,double v){
  double a=tau*u;V p=neck.point(a,300+212*v);
  double line=382-abs(p.x)*.39+14*cos(a);
  V c=mix(warm,tanSkin,smooth(line,line+4,p.y)*smooth(-.6,.1,cos(a)));
  return Pt(p,c);
 },1,outlineSkin,true);
 part("14 / Round neck tunic");
 grid(cloth,112,90,[](double u,double t){
  double a=tau*u,b=cos(a);V p=hem(a,t); double x=abs(p.x),y=p.y;
  double shade=smooth(.15,-.6,b)*.18+smooth(.48,.02,abs(b))*.48;
  if(b>0){
   double h=y-610;
   shade=max(shade,smooth(0,3,min({h+8-.006*sq(x-110), x-58-.93*h,174-x-.08*h,134-h})));
   shade=max(shade,smooth(0,4,17*(1-sq((y-789)/85))-abs(x-(888-y)*.78-48)));
  }
  double f=sin(8*a+.003*y)+.31*sin(12*a-.002*y);
  shade=max(shade,smooth(.01,.12,f-.59-(1100-y)*.0019)*smooth(776,880,y));
  return Pt(p,mix(sage,moss,sat(shade)));
 },1,outline,true);
 grid(ends,112,5,[](double u,double v){
  V p=hem(tau*u,1);return Pt(p-unit(V{p.x,0,p.z})*v*6-Y*v*13,moss);
 },1,{},true);
 wire([](double u){return hem(tau*u,1);},rgb(0x362b24),1.5,112,0,Y);
 auto band=[](double u,double v){
   double a=u*tau;return hem(a,.024*v)+V{sin(a),-1,cos(a)}*2;
 };
 grid(cloth,88,5,[&](double u,double v){return Pt(band(u,v),sage*.96);},1,outline,true);
 for(double v:{0.,1.}) wire([&](double u){return band(u,v);},rgb(0x443c2d),1.,88,0,Y);
}
void trousers(){
 part("17 / Loose trousers");
 static Profile leg{{882,60,100,-93,76},{966,88,138,-122,85},{1100,94,135,-118,90},{1200,87,122,-102,91},{1340,80,109,-93,85},{1460,76,102,-97,86},{1620,71,98,-103,85},{1692,76,100,-102,85},{1750,69,101,-93,86}};
 for(int s:{-1,1}){
 auto at=[&](double a,double t){
  double y=mix(882.,1746-12*cos(a)+4*sin(3*a),t);V p=leg.point(a,y,.911);
  double f=sin(a),b=cos(a);
  double d=4*sin(5*a+y*.006)-7*bell(y,1659+43*f,15)+6*bell(y,1688-36*f,17)-4*bell(y,1353+105*f,24);
  return reflectX(p+V{f,0,b}*d,s);
 };
 grid(cloth,64,74,[&](double u,double v){
  double a=tau*u;V p=at(a,v);
  double y=p.y,f=sin(a),b=cos(a);
  double sh=max(smooth(-.29,-.89,f)*.74,smooth(1163-41*f,1124-41*f,y));
  sh=max(sh,smooth(0,6,24-abs(y-1671-53*abs(f+.2)))*smooth(.99,.34,abs(f)));
  sh=max(sh,smooth(0,.11,.21*(1-sq((y-1433)/187))-abs(f+.35-.003*(y-1433))));
  sh=max(sh,smooth(.22,-.22,b)*.44);
  return Pt(p,mix(coffee,dark,sh));
 },s,outline,true);
 wire([&](double u){return at(tau*u,1);},dark,1.6,64,0,Y);
 }
}
void shoes(){
 part("18 / Grey slip ons");
 for(int s:{-1,1}){
 auto at=[&](double a,double v,bool sole){
   double b=spow(cos(a),.77),k=sin(a);
   double z=55+145*b,base=1829-5*pow(b,6),rim=1805-5*b*b;
   double y=sole?mix(rim,base,v):mix(1697.,rim,v);
   double c=sole?1+.015*sin(pi*v):.57+.41*pow(sin(v*pi*.5),.64);
   if(!sole){z=mix(7+77*b,z,smooth(.23,.78,v));y+=56*smooth(.25,.88,b)*sin(v*pi);}
   return V{s*(89+z*.095+c*spow(k,.83)*(66+5*b)),y,z};
 };
 for(bool sole:{false,true}){
 grid(leather,56,24,[&](double u,double v){
  double a=tau*u;V p=at(a,v,sole);
  V c=sole?mix(rgb(0xdfd0c0),rgb(0xb9a393),smooth(.81,1.,v)):mix(rgb(0x817671),rgb(0x615651),smooth(.4,-.2,cos(a))+.17*sin(a));
  return Pt(p,c);
 },s,outline,true);
 }
 grid(ends,56,3,[&](double u,double v){return Pt(mix(at(u*tau,1,true),V{89.*s,1830,55},v*.999),rgb(0xae9984));},s,{},true);
 wire([&](double u){return at(tau*u,0,true);},dark,1.1,56,0,Y);
 }
}
}
