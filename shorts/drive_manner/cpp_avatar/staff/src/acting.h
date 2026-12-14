#pragma once
#include "pose.h"
namespace atelier {
struct Take {string name,line;int frames;};
const vector<Take> takes={
    {"Stand","笑顔でお迎え",48},
    {"Window","あの、白線の上の黒いお車…",75},
    {"Bow","先に停め直しをお願いします",72},
    {"No","お取り置きは、できません",63},
    {"Carry","両手でプリンを運ぶ",60},
    {"Place","お待たせしました〜",75},
    {"Vowels","あ・い・う・え・お",75}
};
double bump(double a,double b,double c,double d,double t){
    return smooth(a,b,t)*smooth(d,c,t);
}
void blink(Pose& p,double t,double center){
    double v=bump(center-.097,center-.017,center+.021,center+.133,t);
    p.values["blinkLeft"]=p.values["blinkRight"]=v;
}
void look(Pose& p,double h,double v){
    p.values[h>0?"lookLeft":"lookRight"]=abs(h);
    p.values[v>0?"lookUp":"lookDown"]=abs(v);
}
struct Mora {double time;char vowel;double strength;};
void speech(Pose& p,double t,const vector<Mora>& notes){
    static const map<char,string> keys={{'a',"aa"},{'i',"ih"},{'u',"ou"},{'e',"ee"},{'o',"oh"},{'m',"press"}};
    for(auto [time,key,volume]:notes) {
        double v=volume*bump(time-.099,time-.014,time+.014,time+.088,t);
        if(v>0)p.values[keys.at(key)]+=v;
    }
}
void fingers(Pose& p,int s,double amount){
    auto& b=s>0?p.rig.left:p.rig.right;
    for(int i=0;i<4;i++){
        auto f=b.fingers[i];
        p.local[f[0]]=rot(0,(i-1.5)*1.32*s,(3.+1.14*i)*amount*s);
        p.local[f[1]]=rot(0,0,(6.55+i*2.63)*amount*s);
        p.local[f[2]]=rot(0,0,(3.97+i)*amount*s);
    }
    p.local[b.fingers[4][0]]=rot(-7,s*5.,s*12.1);
}
// The near hand covers the far one at the waist. Raise the right arm
// toward the window with an open palm; the other hand stays still.
void serviceHands(Pose& p,double window,double bow){
    for(int s:{1,-1}){
        double h=s<0?window:0.;
        V wrist={s*65.,475.-bow*13.,s>0?131.:171.};
        wrist.z+=bow*34.;
        V target=mix(wrist,V{-338,284,118},h);
        target.z+=62*sin(pi*h);
        target.y-=19*sin(pi*h);
        Q folded=Q::frame(unit({-.881,.469*s,-.025*s}),-Z);
        Q gesture=Q::frame(unit({.853,.311,-.416}),unit({-.18,-1,.52}));
        p.aimArm(s,target,mix(V{s*1.57,.65,-.38},V{.12,1.,-.88},h),blend(folded,gesture,h));
        fingers(p,s,1.-.62*h);
    }
}
void sayNo(Pose& p,double t){
    const auto& r=p.rig;
    static Curve shake{{0,0},{.28,0},{.49,12},{.84,-15},{1.18,16.3},{1.52,-10.4},{1.88,1.2},{2.1,0}};
    double g=shake(t),k=bump(.15,.54,1.65,2.02,t);
    p.local[r.chest]=rot(-.94,.078*g);
    p.local[r.neck]=rot(-1.,g*.31,-.04*g);
    p.local[r.head]=rot(-1.76-1.41*k,g*.69,.039*g+1.09*k);
    serviceHands(p,0,0);
    p.values["firm"]=.38+.62*k;
    blink(p,t,.28);
    look(p,-.026*g,.087);
    speech(p,t,{{.12,'o',.77},{.27,'o',.59},{.4,'i',.55},{.54,'o',.7},{.66,'i',.68},{.8,'a',.81},
        {1.16,'e',.75},{1.31,'i',.59},{1.41,'m',.82},{1.53,'a',.91},{1.71,'e',.94},{1.9,'m',.76}});
}
void bow(Pose& p,double t){
    const auto& r=p.rig;
    double b=bump(.85,1.68,1.88,2.39,t);
    double delay=bump(1.11,1.76,1.88,2.39,t);
    p.local[r.hips]=rot(-12*b);
    p.shift={0,b*4.,-29*b};
    for(int s:{1,-1})p.leg(s,p.rest(s>0?r.left.ankle:r.right.ankle));
    p.local[r.waist]=rot(-8.34*b);
    p.local[r.chest]=rot(-3.57*b);
    p.local[r.neck]=rot(-2.55*delay);
    p.local[r.head]=rot(-2.82*delay-.75*sin(4*t));
    p.values["bow"]=bump(.96,1.18,2.01,2.29,t);
    look(p,0.,-.39*b);
    speech(p,t,{{.09,'a',.64},{.2,'i',.6},{.34,'i',.47},{.49,'o',.66},{.6,'m',.75},{.68,'e',.64},
        {.81,'a',.76},{.93,'o',.69},{1.04,'i',.48},{1.19,'o',.65},{1.31,'o',.41},{1.44,'e',.53},{1.55,'a',.76},
        {1.67,'i',.43},{1.78,'i',.36},{1.86,'m',.79},{1.98,'a',.88},{2.15,'u',.46}});
    serviceHands(p,0,b);
    for(int s:{0,1})p.local[r.tie[s]]=rot(-1.73*b);
}
void window(Pose& p,double t){
    const auto& r=p.rig;
    double gesture=bump(.46,1.26,1.91,2.49,t),turn=bump(.32,.9,1.35,1.98,t);
    p.local[r.waist]=rot(-.78,-5*gesture);
    p.local[r.chest]=rot(0,-8*gesture);
    p.local[r.neck]=rot(-1,-6.1*turn);
    p.local[r.head]=rot(-2.+1.6*turn,-14.6*turn+9.5*gesture,2.-3.8*turn);
    p.values["troubled"]=.33+.65*bump(0,.16,.42,1.,t);
    blink(p,t,.57);
    look(p,-.69*bump(.23,.53,1.4,1.84,t)+.1*gesture,-.13);
    speech(p,t,{{.1,'a',.72},{.27,'o',.64},{.59,'a',.65},{.71,'u',.39},{.85,'e',.61},{1.,'m',.43},
        {1.11,'o',.47},{1.23,'u',.51},{1.38,'e',.56},{1.52,'o',.68},{1.65,'u',.35},{1.76,'o',.68},
        {1.87,'i',.54},{1.97,'o',.45},{2.1,'u',.44},{2.2,'u',.54},{2.28,'m',.6},{2.39,'a',.58}});
    serviceHands(p,gesture,0);
}
// The dish origin is the base of its foot. Dimensions of the rim are
// shared with the serving prop in cafe.mjs. Wrists remain in dish space
// until the foot rests on the tabletop.
constexpr double tableY=695;
void support(Pose& p,int s,double release,double withdraw){
    V wrist=p.plate+V{s*(130.668+59*release),-42.015-93.*withdraw,-51.694-83.*withdraw};
    V d=unit({-s*sin(32.663*rad),tan(19.196*rad),cos(32.663*rad)});
    Q hand=Q::axis(d,-48.951*s)*Q::frame(d*s,-Y);
    p.aimArm(s,wrist-p.shift,{.655*s,1,-.47},blend(hand,Q::frame(unit({-.43,.46*s,.75*s}),-Z),withdraw));
    auto& arm=s>0?p.rig.left:p.rig.right;
    for(int i=0;i<4;i++){
        auto c=arm.fingers[i];
        p.local[c[0]]=rot(0,0,array<double,4>{5.008,1.27,4.773,10.78}[i]*s);
        p.local[c[1]]=rot(0,0,14.025*s);
        p.local[c[2]]=rot(0,0,5*s);
    }
    auto q=arm.fingers[4];
    p.local[q[0]]=blend(rot(-24.123,41.913*s,18.89*s),rot(0,5*s,10*s),release);
    p.local[q[1]]=blend(rot(0,13.153*s,-13.86*s),{},release);
    p.local[q[2]]=rot(0,4*s,3*s);
}
void carry(Pose& p,double t){
    const auto& r=p.rig;
    double f=t*.5,arc=sin(f*pi),swing=sin(t*pi);
    p.shift={-13.*swing*arc,15.4*sq(arc),-191.*(1.-smooth(0.,1.,f))};
    p.local[r.hips]=rot(0,-3.4*arc,-swing);
    for(int s:{1,-1}){
        auto& leg=s>0?r.left:r.right;
        double stride=s>0?sat(t):sat(t-1.);
        V pos=p.rest(leg.ankle)+V{0,-23.*sq(sin(pi*stride)),191*(smooth(0.,1.,stride)-1.)};
        p.leg(s,pos);
        p.local[r.tie[s>0]]=rot(3.4*sin(t*tau)*arc,0,4.6*swing*arc);
    }
    p.local[r.waist]=rot(-2.4,4.35*arc,1.43*swing);
    p.local[r.neck]=rot(-2.11,-1.2*arc,-.5*swing);
    p.local[r.head]=rot(-2.27-.94*swing,1.42*swing);
    p.plate={-8*swing*arc,453.+6.14*arc-3.51*sq(swing),239.+p.shift.z};
    for(int s:{-1,1})support(p,s,0,0);
    p.values["happy"]=.37; blink(p,t,.85);
    look(p,0,-.28-.21*swing);
}
void place(Pose& p,double t){
    const auto& r=p.rig;
    double b=smooth(.16,1.54,t)-.335*smooth(2.07,2.5,t);
    double lower=smooth(.31,1.61,t),lift=smooth(1.7,2.04,t),back=smooth(1.93,2.5,t);
    p.shift={0,44.*b,-97.*b};
    p.local[r.hips]=rot(-28*b);
    p.local[r.waist]=rot(-2.4-21.6*b);
    p.local[r.chest]=rot(-7*b);
    p.local[r.neck]=rot(-2.11+12.5*b);
    p.local[r.head]=rot(-2.27+19.1*b+12.*back);
    p.plate={0,mix(453.,tableY,lower),239.+39.2*smooth(.11,1.42,t)};
    for(int s:{-1,1}){
        p.leg(s,p.rest(s>0?r.left.ankle:r.right.ankle));
        support(p,s,lift,back);
        p.local[r.tie[s>0]]=rot(-3.3*b);
    }
    p.values["happy"]=.37+.43*bump(.04,.45,1.51,2.1,t);
    p.values["smilingEyes"]=.96*bump(.36,.6,.84,1.1,t);
    look(p,0,-.28-.5*b);
    speech(p,t,{{.19,'o',.72},{.32,'m',.84},{.45,'a',.81},{.61,'a',.68},{.76,'e',.69},{.92,'i',.42},
        {1.01,'m',.81},{1.14,'a',.72},{1.32,'i',.51},{1.51,'a',.86},{1.65,'a',.59},{1.79,'a',.35}});
}
void act(Pose& p,const Take& take,double t){
    if(take.name=="Window")window(p,t);
    if(take.name=="Bow")bow(p,t);
    if(take.name=="No")sayNo(p,t);
    if(take.name=="Carry")carry(p,t);
    if(take.name=="Place")place(p,t);
    if(take.name=="Vowels"){
        int i=0;
        for(string key:{"aa","ih","ou","ee","oh"}){
            p.values[key]=bump(.02,.14,.36,.49,t-.5*i);
            i++;
        }
    }
    p.fk();
}
} // namespace atelier
