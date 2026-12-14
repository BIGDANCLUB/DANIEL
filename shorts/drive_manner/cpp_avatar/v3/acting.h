#pragma once
#include "pose.h"
namespace atelier {
struct Take { string name;int frames;string line; };
const vector<Take> takes{
    {"Drive",90,"運転席"},
    {"Notice",63,"そこ、２台分ですよ！"},
    {"Waiting",60,"もう一台、待ってますよ。"},
    {"StepBack",39,"一歩引く"},
    {"CallStaff",60,"お店の人、呼びますね。"},
    {"Itadakimasu",60,"いただきます。"},
    {"Turn",66,"横を向く"},
    {"RaiseHand",66,"手を上げる"},
    {"Walk",36,"歩く・その場"},
    {"WalkToCafe",108,"店へ歩く"},
    {"Vowels",75,"あいうえお"}
};
Q blend(Q a,Q b,double t){
    if(a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w<0)b={-b.x,-b.y,-b.z,-b.w};
    return Q{mix(a.x,b.x,t),mix(a.y,b.y,t),mix(a.z,b.z,t),mix(a.w,b.w,t)}.norm();
}
// The score is in seconds relative to each script cue. Blend into the next
// vowel early, but close the lips all the way at /m/, /b/ and pauses.
struct Cue { double sec;char kana;double strength;};
const map<string,vector<Cue>> score{
    {"Notice",{{0,'-',0},{.085,'o',.76},{.167,'o',.49},{.267,'o',.99},{.39,'-',0},{.50,'-',0},
               {.604,'i',.85},{.748,'a',1},{.858,'i',.82},{.938,'m',.88},{1.041,'u',.94},{1.156,'-',0},
               {1.294,'e',.895},{1.413,'u',.41},{1.52,'i',.33},{1.67,'o',1},{1.802,'o',.66},
               {1.921,'-',0},{2.1,'-',0}}},
    {"Waiting",{{0,'m',.6},{.14,'o',.88},{.29,'i',.67},{.4,'-',0},{.544,'a',.93},{.66,'i',.69},
                {.79,'-',0},{.90,'m',.7},{1.,'a',.97},{1.08,'-',0},{1.2,'e',.95},{1.31,'m',.76},
                {1.419,'a',.76},{1.558,'u',.4},{1.74,'o',.98},{1.92,'-',0}}},
    {"CallStaff",{{0,'-',0},{.1,'o',.72},{.181,'m',.76},{.265,'i',.91},{.41,'e',.92},{.56,'o',.93},
                  {.71,'i',.84},{.82,'o',.88},{.955,'-',0},{1.073,'o',.76},{1.17,'m',.87},{1.23,'i',.62},
                  {1.318,'m',.88},{1.439,'a',.88},{1.574,'u',.48},{1.743,'e',.92},{1.95,'-',0}}},
    {"Itadakimasu",{{0,'-',0},{.17,'-',0},{.305,'i',.85},{.41,'-',0},{.52,'a',.86},{.608,'a',.38},
                     {.747,'a',1},{.962,'i',.82},{1.086,'m',.94},{1.26,'a',.966},{1.427,'u',.56},
                     {1.517,'u',.28},{1.59,'-',0},{2.,'-',0}}},
    {"Vowels",{{0,'-',0},{.136,'a',1},{.37,'a',1},{.496,'-',0},{.63,'i',1},{.87,'i',1},{1.,'-',0},
               {1.13,'u',1},{1.37,'u',1},{1.5,'-',0},{1.63,'e',1},{1.87,'e',1},{2.,'-',0},
               {2.13,'o',1},{2.37,'o',1},{2.5,'-',0}}}
};
void dialogue(Pose& p,string name,double t){
    auto i=score.find(name);
    if(i==score.end())return;
    auto& q=i->second;
    for(int k=0;k<int(q.size());k++){
        auto [time,v,intensity]=q[k];
        if(v=='-')continue;
        double a=k==0?1:smooth(q[k-1].sec,time,t),b=k+1==int(q.size())?1:smooth(q[k+1].sec,time,t);
        const string key=v=='a'?"aa":v=='i'?"ih":v=='u'?"ou":v=='e'?"ee":v=='o'?"oh":"press";
        p.values[key]+=a*b*intensity;
    }
}
void eyelids(Pose& p,double blink){
    p.value("blinkLeft",blink);p.value("blinkRight",blink);
}
double pulse(double t,double center,double width=.102){
    return smooth(width,0.,abs(t-center));
}
void glance(Pose& p,double x,double y){
    p.value("lookLeft",x);p.value("lookRight",-x);
    p.value("lookDown",y);p.value("lookUp",-y);
}
void gesture(Pose& p,double a,double lift){
    auto& arm=p.rig.right;
    auto key=[&](int id,Q target){p.local[id]=blend(p.local[id],target,a);};
    key(arm.arm,rot(1,24.4,-49.6));key(arm.elbow,rot(-24,0,139+lift*4));
    key(arm.hand,rot(90,0,-5+lift*7));
    for(int k=0;k<4;k++){
        auto& f=arm.fingers[k];
        key(f[0],rot(0,array<double,4>{10,3,-5,-16}[k],-2));
        key(f[1],rot(0,0,-2));key(f[2],rot(0,0,-1));
    }
    key(arm.fingers[4][0],rot(0,24,3));key(arm.fingers[4][1],rot(0,7,0));
}
void moveFoot(Pose& p,int s,V ankle,Q boot){
    const auto& a=s>0?p.rig.left:p.rig.right;
    p.fk();
    V d=ankle-p.pos[a.thigh],n=unit(d);
    double h=len(p.rest(a.thigh)-p.rest(a.knee)),k=len(p.rest(a.ankle)-p.rest(a.knee)),l=min(h+k-.001,len(d));
    double b=(sq(h)-sq(k)+sq(l))/(2*l);
    V pole{.06*s,0,1},knee=n*b+unit(pole-n*dot(n,pole))*sqrt(max(0.,sq(h)-sq(b)));
    Q leg=Q::align(p.rest(a.knee)-p.rest(a.thigh),knee);
    Q lower=Q::align(p.rest(a.ankle)-p.rest(a.knee),n*l-knee);
    p.local[a.thigh]=p.global[p.rig.hips].inverse()*leg;
    p.local[a.knee]=leg.inverse()*lower;
    p.local[a.ankle]=lower.inverse()*boot;
}
// Calculate the required front ease from the actual two-bone IK bend.
void kneeEase(Pose& p){
    auto& r=p.rig;
    p.fk();
    double left=0.,right=0.;
    for(int s:{-1,1}){
        auto& leg=s<0?r.right:r.left;
        V d=p.global[r.hips].inverse()*(p.pos[leg.knee]-p.pos[leg.thigh]);
        (s<0?right:left)=atan2(d.z,d.y)/rad;
    }
    for(int j:{0,1,7}){
        double a=j==0?max(left,right):(j==1?left:right);
        double need=max(0.,a-5.95)*(j==0?1.:1.084);
        auto& q=p.local[r.pleats[j][0]];
        double swing=asin(clamp((q*Y).z,-1.,1.))/rad;
        q=rot(max(0.,need-swing))*q;
        auto& hem=p.local[r.pleats[j][1]];
        hem=rot(-.54*need)*hem;
    }
}
void gait(Pose& p,double t,bool forward){
    const auto& r=p.rig;
    double cycle=t/1.2,phase=tau*cycle,w=cos(phase),sway=sin(phase);
    double stride=152,travel=forward?2*stride*cycle:0.;
    p.shift={7.2*sway,4.2+10.6*sq(w),travel};
    p.local[r.hips]=rot(0,-3.3*w,1.3*sway);
    p.local[r.waist]=rot(-2.6,4.5*w,-1.1*sway);
    p.local[r.upper]=rot(0,2.7*w,-.8*sway);
    for(int s:{1,-1}){
        const auto& a=s>0?r.left:r.right;
        double f=cycle+(s==1?0.:.5);f-=floor(f);
        double step=sat(2*f-1.),swing=sin(step*pi);
        double z=f<.5?stride*(.5-2.*f):stride*(.5-cos(step*pi)*.5-.5)-stride*.165*sin(step*tau);
        double toe=-19.*sin(tau*step)*swing-5.2*swing;
        // Match ground height as the heel peels off and the toe clears.
        double lift=31.*swing+.44*abs(toe);
        moveFoot(p,s,{s*(43.+2*swing),942.-lift,travel+z-3.},rot(toe,3.*s,0));
        p.local[a.arm]=rot(-s*16.5*w-5.,s*2.1,(69.66+4.6*sq(sway))*s);
        p.local[a.elbow]=rot(0,-s*(8.2+4.3*max(0.,-s*w)),-6.4*s);
    }
    p.local[r.head]=rot(1.7+.71*sin(2*phase),-3.1*w,.8*sway);
    // Adjacent panels ride over the leading leg at different times. Keep
    // a little overlapping follow-through in the lower half of each pleat.
    for(int j=0;j<8;++j){
        double a=tau*j/8.,l=sin(a),c=cos(a);
        double h=0.;
        for(int s:{-1,1}){
            double k=c>0?1:-1;
            double response=sat((s*k*w+.16)/1.16);
            double edge=smooth(-.62,.04,s*l);
            h+=k*response*edge;
        }
        h*=smooth(.1,.68,abs(c));
        p.local[r.pleats[j][0]]=rot(h*10.8+1.22*sin(phase-.36+a),0,1.33*sin(phase-.56));
        p.local[r.pleats[j][1]]=rot(4.3*h+3.51*sin(phase-1.21+a*.72),.75*sway,1.8*sin(phase-1.3));
    }
    kneeEase(p);
    double bounce=sin(2*phase-.4);
    p.local[r.tail[0]]=rot(-.4+.97*bounce,-3.2*sway,3.32*sin(phase-.8));
    p.local[r.tail[1]]=rot(-1.4+1.4*sin(2*phase-1.3),-2.6*sway,3.36*sin(phase-1.55));
    p.local[r.tail[2]]=rot(-1.+1.2*sin(2*phase-2.),-1.5*sway,3.85*sin(phase-2.36));
    for(int s:{-1,1})p.local[(s==1?r.left:r.right).drop]=rot(7.6*sin(phase*2-.7*s),1.1*w,8.8*sin(phase-.6+.2*s));
}
void cafe(Pose& p,double t){
    p.seatedLegs();
    p.value("spoonHold",1.);
    double scoop=smooth(.06,.99,t),rise=smooth(1.25,2,t);
    auto& r=p.rig;
    for(int s:{-1,1}){
        const auto& a=s>0?r.left:r.right;
        V wrist=s<0?V{-111.+14.*scoop,308.+5*scoop-28*rise,177.+12.*scoop-7*rise}:V{126.,333.,166.};
        V d=unit(V{-s*(s<0?.59:.29),.037,1});
        Q hand=Q::frame(d*s,V{-1.*s,.41,0});
        p.aimArm(s,wrist,{s*.55,1,-.43},hand);
        for(int j=0;j<4;j++)for(int k=0;k<3;k++){
            double curl=s<0?array<double,3>{42.,62.,26.}[k]+j*4.05:array<double,3>{14.,17.,10.}[k];
            p.local[a.fingers[j][k]]=rot(0,0,s*curl);
        }
        p.local[a.fingers[4][0]]=rot(-13,5,14*s);
    }
}
void act(Pose& p,const Take& take,double t){
    const string& n=take.name;
    const auto& r=p.rig;
    dialogue(p,n,t);
    if(n=="Walk"||n=="WalkToCafe"){
        gait(p,t,n=="WalkToCafe");p.fk();return;
    }
    double sway=0,tilt=0,follow=0,blink=0;
    if(n=="Drive"){
        p.drive();double look=smooth(.39,1.16,t)*smooth(2.72,2.,t);
        p.local[r.head]=rot(-1.2+1.85*look,-29.4*look,2.*look);
        blink=pulse(t,.45);glance(p,-.76*look,.18*(1-look));follow=2.44*sin(t*5.)*look;
    }else if(n=="Notice"){
        double beat=pulse(t,.71,.27)+pulse(t,1.625,.274),on=smooth(.01,.44,t);
        p.value("notice",.62+.29*on+.08*beat);
        blink=.61*pulse(t,.441,.073);
        p.local[r.head]=rot(-1.8-3.*beat,-5.2+4.45*on,-1.8+1.44*on);
        p.local[r.upper]=rot(-1.1*on,0,-.3);
        glance(p,-.31+.245*on,-.28-.16*beat);follow=2.5*beat;
    }else if(n=="Waiting"||n=="CallStaff"){
        bool call=n=="CallStaff";
        double look=smooth(.46,1.3,t)*smooth(2.2,1.55,t);
        p.local[r.head]=rot(-1.8*sin(7*t),(call?-18.:14.)*look,1.1+2*look);
        p.value("notice",call?.39:.49);p.value("sad",call?.19:.075);
        blink=pulse(t,call?.91:.81);glance(p,look*(call?-.51:.42),-.18);
        follow=3*sin(5*t)*look;
    }else if(n=="Itadakimasu"){
        cafe(p,t);
        double close=smooth(.396,.677,t)*smooth(1.854,1.365,t);
        double dip=sin(pi*smooth(.56,1.65,t));
        p.value("delight",.867+.13*dip);
        p.value("smilingEyes",close);
        p.local[r.head]=rot(-5.2-6.36*dip,3.-4.78*dip,2.8+1.55*dip);
        glance(p,.18,.61);follow=3.25*sin(6*t);
    }else if(n=="Turn"){
        auto turn=[](double t){return smooth(.19,.876,t)*smooth(2.1,1.45,t);};
        double a=turn(t),v=(turn(t+.10)-turn(t-.10))/.43;
        p.local[r.waist]=rot(0,6*a,0);p.local[r.upper]=rot(0,11*a,-1.*a);
        p.local[r.neck]=rot(0,5*a);p.local[r.head]=rot(-2*a,37*a,3.8*a);
        glance(p,.94*turn(t+.19),-.12);
        blink=pulse(t,.28)+pulse(t,1.72);
        double trailing=(turn(t-.024)-turn(t-.251))/.47;
        sway=-3.12*v-1.82*trailing;tilt=6.47*v;follow=-12.*v+4.36*trailing;
        p.value("notice",.55*a);
    }else if(n=="RaiseHand"){
        double a=smooth(.08,.76,t)*smooth(2.16,1.62,t);
        double waved=sin((t-.65)*10.63)*a;
        gesture(p,a,waved);
        p.local[r.head]=rot(-1.3*a,-7*a,3.52*a);
        p.local[r.upper]=rot(0,-3.13*a,1.4*a);
        p.value("delight",.63*a);
        blink=pulse(t,.51);glance(p,.34*a,0);
        sway=2.57*sin(5.75*t)*a;tilt=3.9*waved;follow=6.*waved;
    }else if(n=="StepBack"){
        double v=smooth(.1,1.19,t);
        p.shift={-6*sin(pi*v),3+8.1*sin(v*pi),-80*v};
        for(int s:{1,-1}){
            double k=smooth(s==1?.07:.52,s==1?.68:1.22,t);
            moveFoot(p,s,{s*55.,942.-23.*sin(pi*k),-3.-80*k},rot(-4*sin(pi*k)));
        }
        kneeEase(p);
        p.local[r.head]=rot(6.2*sin(pi*v),-3.6,-1.7);
        p.value("surprised",.48*sin(v*pi));
        sway=1.76*sin(v*tau);follow=6.7*sin(v*tau);
    }
    if(n!="Itadakimasu"&&n!="Drive"&&n!="Vowels"){
        double breath=.6*sin(t*tau*.61);
        p.local[r.chest]=rot(-.27+.31*breath);
        if(n!="StepBack")for(int j=0;j<8;j++){
            p.local[r.pleats[j][0]]=rot(0,.87*tilt,sway*.37);
            p.local[r.pleats[j][1]]=rot(.32*tilt,.64*tilt,.25*sway);
        }
    }
    if(blink>0)eyelids(p,blink);
    for(int j=0;j<3;j++){
        p.local[r.tail[j]]=rot(-.34*abs(sway),-.53*tilt,sway*(.83+.16*j));
    }
    for(int s:{-1,1})p.local[(s==1?r.left:r.right).drop]=rot(.81*follow,s*tilt*.26,follow*(1+.18*s));
    p.fk();
}
}
