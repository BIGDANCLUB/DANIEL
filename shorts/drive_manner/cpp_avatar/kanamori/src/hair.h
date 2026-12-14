#pragma once
#include "face.h"

namespace atelier {
namespace pompadour {
// The U coordinate follows the elliptical section of a lock, V follows
// its centreline. Lobes and fine streaks share the same curved envelope.
int auburn,undercut;
void pigments(){
    Bitmap lacquer(1024,1024),espresso(1024,512);
    for(int i=0;i<1024;i++)for(int j=0;j<1024;j++){
        double u=(i+.5)/1024,v=(j+.5)/1024;
        double p=u+.005*sin(tau*(v+2*u))+.004*cos(tau*(2*v-u));
        double fiber=noise(429*p)*.44+.35*noise(171*p+2.4)+.21*noise(p*71+v);
        double group=noise(39*p+v*.84)*.54+noise(19*p-1.2*v)*.46;
        V c=mix(rgb(0x9a301d),rgb(0xd65c35),.66*fiber+.51*group-.104);
        double streak=smooth(.32,.93,noise(p*47+v*1.1))*smooth(.26,.76,noise(p*117-1.7*v));
        double q=v+.021*(fiber-.44)+.014*sin(tau*(7*p+.3))+.02*(group-.5);
        double flare=bell(q,.310,.064)+.79*bell(q,.655,.067);
        double ridge=bell(q,.319,.02)+.77*bell(q,.667,.026);
        c+=V{71,80,63}*(flare*(.18+streak+.41*fiber)+ridge*(.29+.58*streak));
        double cut=smooth(.28,.06,noise(181*p+1.8*v))*smooth(.21,.82,noise(77*p));
        c*=1-.34*cut;
        c+=V{11,20,17}*(.5+.5*sin(233*tau*p))*flare;
        lacquer.set(i,j,c);
        if(j<512){
            V b=mix(rgb(0x261e22),rgb(0x5a4948),.48*fiber+.57*group);
            b+=V{22,18,15}*bell(v,.244,.052)*streak;
            espresso.set(i,j,b*(1-.28*cut));
        }
    }
    auburn=paint("Kanamori | combed copper",lacquer);
    undercut=paint("Kanamori | dark taper fade",espresso);
}
// Sideburns are cut around the ears. The central point at the nape is
// kept on the skull when the head turns independently of the collar.
const Profile skull{
  {39,20,37,-30},{56,47,56,-52},{76,57,69,-64},{93,61.5,69,-71},
  {112,61,70,-73},{127,57.3,68,-71},{141,54.4,63,-67},{156,51.2,60,-60},
  {167,48.3,56,-53},{179,43,52,-44},{187,39,48,-40}
};
double fringe(double a){
    static Curve lower{{0,82.3},{.27,79.8},{.51,80.3},{.733,86.25},
     {.828,96},{.881,103},{.946,110},{1.066,161.7},{1.098,163.8},{1.19,156.3},
     {1.35,143},{1.51,138.3},{1.73,145},{2.03,163},{2.39,173},{3.142,181.4}};
    return lower(a);
}
V cap(double a,double y){
    double x=sin(a),z=cos(a);
    V p=skull.point(a,y,.91);
    double w=head.w(y);
    if(a<1.57){
        double yFade=smooth(118,155,y);
        double q=mix(w*min(1.,x*1.04),w*.946,yFade*smooth(1.47,1.14,a));
        V front=facePoint(q,y);
        double t=smooth(.897,1.475,a);
        p.x=mix(q,p.x,t);
        p.z=mix(front.z+.72,p.z,t);
        if(p.x<w)p.z=max(p.z,facePoint(p.x,y).z+1.06);
    }
    p+=V{x,0,z}*(.26+.22*sq(sin(a*25-.093*y))+.16*sin(a*42-.22*y));
    return p;
}
void fade(){
    part("05 / Taper and sideburns");
    for(int s:{-1,1}){
        grid(undercut,120,23,[&](double u,double v){
            double a=pi*u;
            double bottom=fringe(a)+(.05+1.24*rnd(round(u*120)))*smooth(2.,.48,a)
                    +smooth(1.84,2.46,a)*(2.4*rnd(round(u*120))-1.);
            double y=mix(46.,bottom,v);
            auto p=reflectX(cap(a,y),s);
            double l=.92+.19*bell(y,115,13)+.23*bell(a,1.23,.22)-.15*smooth(126,155,y);
            l*=1-.49*smooth(114,79,y);
            return Pt(p,white*l,a*.605-.0068*y,v*.86+.04);
        },s,{.51,0x241a1d});
        // Small pointed clumps break up the cut along the nape.
        for(int i=0;i<21;i++){
            double end=1.89+(i+.12*rnd(7*i))*.0601;
            double width=.021+.057*rnd(41+i);
            double y1=fringe(end)+1.18+2.11*rnd(66+i);
            grid(ends,3,5,[&](double u,double t){
                double a=end-.17*(1-t)+width*(1-t)*(u-.5);
                double y=y1-(17.+8*rnd(43+i))*(1-t);
                V p=cap(a,y)+V{sin(a),0,cos(a)}*(.63-.24*t);
                V c=mix(rgb(0x231b20),rgb(0x3b2c31),sin(pi*u)*(.89-.46*t));
                return Pt(reflectX(p,s),c);
            },s);
        }
        // Taper strands toward the occipital ridge, staying inside
        // their local hairline instead of cutting across the cheek.
        for(int i=0;i<35;i++){
            double start=.81+1.65*rnd(23*i+5);
            double top=80+(fringe(start)-80)*(.24+.56*rnd(17*i));
            double length=min(pi-start,.31+.73*rnd(i*8));
            grid(ends,16,1,[&](double t,double v){
                double a=start+length*t;
                double y=min(fringe(a)-3.,top+length*(26*t+5*t*t));
                y+=(v-.5)*(.28+1.04*rnd(i+8))*sin(pi*t);
                V p=cap(a,y)+V{sin(a),0,cos(a)}*.31;
                return Pt(reflectX(p,s),rgb(i%4?0x2f2325:0x493637));
            },s);
        }
    }
}
struct Lock{
    vector<V> path;
    vector<double> radius;
    V guide;
    double ratio,value,seed;
    V point(double a,double t,V *normal=nullptr){
        auto pos=[&](double k){return spline(path,k);};
        V tangent=unit(pos(t+.0002)-pos(t-.0002));
        V w=unit(cross(tangent,guide)),d=cross(w,tangent);
        V off=w*sin(a)+d*(ratio*cos(a));
        if(normal)*normal=unit(w*sin(a)+d*(cos(a)/ratio));
        double r=max(.025,spline(radius,t));
        return pos(t)+off*r;
    }
};
int nextLock=0;
void curl(vector<V> p,vector<double> width,V guide,double ratio=1,double value=1,double line=.53,int n=26,int sides=16){
    Lock h{p,width,guide,ratio,value,rnd(++nextLock)};
    double phase=h.seed;
    grid(auburn,sides,n,[&](double u,double t){
        V normal;
        V q=h.point(u*tau,t,&normal);
        double light=dot(normal,unit({-.45,-.868,.43}));
        double l=.76+.21*light+.125*tanh(4*(light+.23));
        double rim=smooth(.68,1.,light)*.12;
        // A narrow reflected light describes the folds at the back.
        double rear=smooth(-22,-69,q.z);
        rim+=rear*(.27*bell(q.y,58+.24*q.x,11.)+.33*bell(q.y,85-.37*abs(q.x),4.));
        rim+=.081*bell(abs(q.x),62,6)*bell(q.y,67,21);
        l+=rim;
        l*=.57+.43*pow(max(0.,sin(t*pi)),.49);
        l*=.55+.45*smooth(88,52,q.y-31*smooth(25,-71,q.z));
        l*=1-.16*smooth(1.,.08,cos(tau*u));
        V c=white*(l*value);
        c+=V{6,12,30}*(1-sat(l));
        return Pt(q,c,u+phase,.022+.94*t+.034*sin(2*pi*u+6*phase));
    },1,{line,0x31191a},true);
    // Thin dry brush lines run along the curved cross sections.
    int count=width[width.size()/2]>6?6:2;
    for(int j=0;j<count;j++){
        double a=-1.4+2.8*(j+.6*rnd(j+nextLock))/count;
        double start=.02+.28*rnd(j*12+3+nextLock);
        double finish=.73+.24*rnd(17*j+nextLock);
        double da=.009+.021*rnd(j+nextLock+31);
        grid(ends,1,16,[&](double u,double v){
            double t=mix(start,finish,v);
            double q=a+(u-.5)*da*pow(sin(pi*v),.72)+.045*sin(pi*v);
            V normal;
            V p=h.point(q,t,&normal);
            V c=rgb(j%4==1?0xf88a50:0x5b251c)*(.58+.48*sin(pi*t));
            return Pt(p+normal*.075,c*value);
        });
    }
}
void crest(){
    part("06 / Rolled forelock and combed ends");
    // Dark interior of the curl followed by the ribbon that loops over
    // it. Parting slightly to his left keeps the profile asymmetric.
    curl({{0,82,68},{7,70,74},{14,56,78},{15,41,72},{7,37,54}},
         {.36,12,17,12,.32},Z,.88,.43,.37);
    curl({{.3,82.7,72},{1,69,85},{9,54,91},{20,50,88},{28,59,82},{23,73,69},{12,78,58}},
         {.31,3.9,5.8,6.4,6,4,.26},Z,.84,.63,.39);
    curl({{.3,83,71},{-9,70,85},{-9,49,87},{3,34,85},{22,33,79},{35,46,69},{33,63,61},{22,76,55},{6,81,59}},
         {.25,8.2,13.7,15.4,13.3,10.3,7.6,3.2,.32},Z,.95,1.09,.61,46,26);
    curl({{-1,81.3,66},{-17,68,71},{-26,46,64},{-17,26,56},{1,20,49},{23,25,48},{37,45,54},{33,60,58}},
         {.34,7,13,12.2,8.8,9,6,.3},Z,1.21,1,.52,39,24);
    curl({{-5,81,62},{-25,68,65},{-39,50,55},{-38,32,47},{-29,18.4,46},{-14,13.3,46},{-5,18,41}},
         {.33,4,7.2,6.1,4.1,1.6,.09},Z,1.2,1.12,.48);
    curl({{10,78,59},{30,52,57},{31,29,50},{22,16.3,43},{9,11.9,36},{-3,17,38}},
         {.4,5.6,6.9,5.3,1.64,.11},Z,1.04,1.13,.43);
    curl({{-6,80,72},{-21,72,82},{-28,58,83},{-26,41,79},{-17,30,75}},
         {.17,1.16,1.51,1.22,.055},Z,.92,1.1,.33,24,10);
}
void sides(){
    part("07 / Swept sides and crown");
    // Fill the interior under the large overlapping combed locks.
    Profile bulk{{22,21,47,-27},{30,43,68,-53},{53,59,74,-68},{69,63,68,-69},
      {76,63,61,-69},{82,61,45,-69},{96,52,5,-67},{111,37,-37,-67},{120,27,-57,-64}};
    grid(hair,36,16,[&](double u,double v){
        V p=bulk.point(u*tau,22+98*v);
        return Pt(p,mix(rgb(0x83341f),rgb(0x32191a),smooth(39,94,p.y)));
    },1,{.54,0x2c1719},true);
    for(int s:{-1,1}){
        auto side=[&](vector<V> p,vector<double> r,V guide,double l,double aspect=1,double line=.48){
            for(auto &q:p){
                if(s<0){q.y+=2.8*sin((q.z+q.x)*.091+1)*smooth(15,65,q.x);q.x*=.992;}
                q.x*=s;
            }
            curl(p,r,reflectX(guide,s),aspect,l,line,27,14);
        };
        side({{4,77,61},{25,51,45},{18,29,36},{10,26,15},{9,26,-15},{14,33,-42},{15,62,-64},{10,91,-73},{0,111,-69}},
            {.25,11,16,12,14,14.8,11,6,.28},X,.92);
        side({{11,79,65},{32,65,64},{45,45,52},{45,28,29},{34,24,1},{32,34,-34},{34,58,-59},{26,85,-69},{2,107,-69}},
            {.22,8.5,11.5,10.7,10.6,14.3,13.2,6.6,.34},{.62,0,.91},1.05);
        side({{14,79,64},{32,69,59},{54,48,48},{56,34,40},{53,25,31},{46,23,27}},
            {.31,4.5,6.4,4.8,2.53,.09},Z,1.07,.87,.45);
        side({{19,80,56},{39,68,54},{57,51,33},{55,38,13},{45,36,-12},{48,55,-41},{46,75,-55},{30,99,-66},{4,110,-68}},
            {.21,7.6,9.2,8.43,11.4,12.9,10.3,5.9,.3},{.63,-.59,.54},.95);
        side({{25,81,57},{46,73,46},{64,62,25},{63,51,16},{56,44,1},{48,37,-17},{45,41,-28}},
            {.21,5,6.61,5.52,4.25,3.46,.11},{.81,-.25,.52},1.16,.86,.38);
        side({{27,81,54},{49,72,45},{59,62,22},{55,57,1},{56,64,-24},{56,79,-44},{45,96,-55},{20,106,-68}},
            {.11,7,9.45,10.17,10.3,7.3,5.33,.13},X,1.0);
        side({{32,80,51},{49,78,40},{60,72,20},{65,72,0},{64,82,-23},{58,98,-38},{43,110,-53}},
            {.15,5.4,8.2,7.7,6.23,4.11,.071},X,.91);
        side({{40,83,43},{52,83,27},{62,85,10},{65,93,-11},{60,106,-28},{42,114,-46}},
            {.19,4.04,5.37,5.45,2.73,.11},X,.93,.98,.41);
        side({{43,81,42},{59,77,24},{67,85,9},{70,96,7},{67,104,4}},
            {.18,3.89,4.3,2.5,.12},Z,1.08,.86,.42);
        side({{46,76,43},{62,65,39},{70,66,30},{73,73,19},{71,80,14}},
            {.13,3.73,3.04,1.82,.06},Z,1.11,1.03,.37);
        side({{34,40,-16},{47,39,-35},{50,48,-44},{46,65,-51},{33,81,-65}},
            {.15,3.77,4.33,3.56,.11},{.7,-.1,-.93},1.12);
        side({{12,25,11},{26,18,-8},{34,23,-22},{31,32,-39},{23,44,-57}},
            {.1,3.25,5,4,.1},X,1.08);
    }
    // A few narrow, free ends lift away from the pomade.
    curl({{-27,78,50},{-52,71,40},{-68,60,30},{-67,50,22},{-59,42,20}},
         {.08,2.67,2.13,1.71,.08},Z,.93,1.07,.38,28,12);
    curl({{-38,86,32},{-61,95,30},{-72,91,22},{-74,82,11},{-70,74,7}},
         {.061,2.44,2.17,.92,.05},Z,.92,1.13,.3,24,10);
    curl({{-10,77,53},{-35,60,46},{-47,46,48},{-49,32,48},{-43,22,46},{-36,20,42}},
         {.072,1.41,2.16,2.1,1.15,.084},Z,1.03,1.06,.33,28,12);
    curl({{41,79,46},{62,69,34},{72,60,27},{71,48,20},{64,41,19}},
         {.061,1.81,1.92,1.07,.037},Z,1.04,1.15,.34,26,10);
    curl({{35,51,0},{31,28,-7},{17,14,-17},{5,12,-19},{-7,19,-21}},
         {.061,3.22,2.68,1.16,.04},Z,.93,1.03,.4,27,12);
    curl({{-33,62,51},{-38,42,53},{-36,25,48},{-25,14.8,43},{-15,13,39},{-8,16.4,38}},
         {.1,2.7,2.3,1.72,1.09,.1},Z,.92,1.03,.42,26,12);
    curl({{14,73,61},{40,55,57},{43,30,52},{35,17.4,51},{25,12.7,53},{17,16,58}},
         {.11,2.5,3.1,2.3,1.24,.11},Z,1.,1.14,.44,30,12);
    curl({{9,47,6},{-4,25,19},{-19,23,-4},{-22,35,-25},{-27,46,-28}},
         {.21,5.8,6,3,.3},X,1,1.04,.52,30,14);
    curl({{-2,18,28},{-15,22,1},{-17,28,-32},{-9,39,-57},{3,56,-67},{7,76,-72},{.4,112,-74}},
         {.31,6,9.3,12.5,13.88,9.17,.2},X,1.02,.91,.57,36,20);
}
void combBack(){
    // Keep the teeth staggered as they meet over the dark taper.
    for(int s:{-1,1}){
        auto lock=[&](vector<V> path,vector<double> widths,double val,double thickness){
            for(auto& v:path){
                v.x*=s;
                if(s>0){v.y+=3.6; v.z+=1.29*cos(.064*v.y);}
            }
            curl(path,widths,{.28*s,0,-1},thickness,val,.36,22,10);
        };
        lock({{1,30,-48},{17,41,-64},{23,57,-73},{17,78,-80},{9,92,-78},{1,107,-74}},
             {.08,3.4,6.12,5.6,2.5,.065},1.06,.8);
        lock({{25,32,-46},{36,43,-55},{39,61,-66},{31,80,-74},{17,95,-76},{5,112,-74}},
             {.08,3.07,5.76,5.31,3.66,.09},1.12,.97);
        lock({{48,59,-43},{46,72,-60},{38,86,-67},{23,101,-72},{12,114,-71}},
             {.09,4.27,4.6,3.28,.14},1.19,.81);
        lock({{55,58,-28},{57,79,-41},{50,94,-54},{38,104,-62},{29,114,-66}},
             {.09,3.9,4.18,2.62,.08},1.21,.82);
        lock({{48,37,-24},{55,44,-39},{59,57,-47},{55,72,-52},{47,83,-53}},
             {.07,2.12,2.94,1.93,.07},1.22,.92);
        lock({{20,100,-72},{35,91,-71},{45,83,-65},{51,72,-59},{53,59,-51}},
             {.058,1.22,1.55,1.16,.055},1.12,.9);
    }
    curl({{14,25,-30},{3,25,-55},{-13,38,-68},{-12,52,-78},{-3,66,-85},{.3,77,-84},{0,93,-79},{.4,109,-75}},
        {.03,3.4,6.8,9.36,8.8,7.7,3.88,.11},X,1.12,.94,.45,31,14);
    curl({{-7,47,-62},{6,32,-60},{18,42,-70},{18,54,-76},{10,66,-84},{6,83,-85},{-.3,107,-74}},
        {.12,3.97,5.79,6.08,6.32,3.87,.06},X,1.,1.07,.38,29,14);
    curl({{5,40,-68},{-6,36,-69},{-12,42,-78},{-11,56,-85},{-4,67,-93},{-4,84,-89},{-2.2,96,-79}},
        {.05,1.25,2.22,2.88,1.49,.97,.05},X,1.,1.09,.31,27,10);
}
} // namespace pompadour
void makeHair(){
    using namespace pompadour;
    pigments();fade();sides();crest();combBack();
}
} // namespace atelier
