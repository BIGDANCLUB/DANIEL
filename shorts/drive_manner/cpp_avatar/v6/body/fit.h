#pragma once
#include "source.h"
#include "../../v3/correct.h"
namespace atelier::body {
Skeleton skeleton;
RestPose rest;
V pivot(int k){return rest.frame.at(k).newPivot;}
const Side &side(int s){return s>0?skeleton.left:skeleton.right;}
V mirror(V p,int s){return {s*p.x,p.y,p.z};}
double findWeight(const Weights&w,int k){auto it=w.find(k);return it==w.end()?0:it->second;}
Weights blended(const Weights&a,const Weights&b,double t){
    if(t<=0)return a;
    if(t>=1)return b;
    Weights w;
    for(auto [k,v]:a)w[k]+=v*(1-t);
    for(auto [k,v]:b)w[k]+=v*t;
    return w;
}
Weights fromMix(Mix b){Weights w;for(auto [k,v]:b.w)w[k]+=v;return w;}
Binding pack(const Weights&w){
    Mix b(0);b.w.clear();
    for(auto [k,v]:w)if(v>1.e-5)b.w.push_back({k,v});
    if(b.w.empty())throw runtime_error("missing binding");
    return b.pack();
}
// Local longitudinal, dorsal, radial coordinates of a bone in the source.
// Source positions use dm and Y up. Cloth/model construction uses the v3
// drawing frame, so the dorsal coordinate points along negative Y in T.
struct Axis{
    V o,x,y,z;double length;
    Axis(V a,V b,V across):o(a),x(unit(b-a)),y(unit(cross(across,x))),z(cross(x,y)),length(len(b-a)){}
    V local(V p)const{V v=p-o;return {dot(v,x),dot(v,y),dot(v,z)};}
    V fit(V p,V start,double span,double girth)const{
        V v=local(p);return start+V{v.x*span/length,-v.y*girth,v.z*girth};
    }
};
struct Sample{
    V p{};
    Weights w;
    Sample& add(const Sample &a,double t){
        p+=a.p*t;
        for(auto [k,v]:a.w)w[k]+=v*t;
        return *this;
    }
};
Sample blendSample(const Sample&a,const Sample&b,double t){
    return {mix(a.p,b.p,t),blended(a.w,b.w,t)};
}

struct Retarget {
    const Source &src;
    V shoulder,elbow,wrist,hip,knee,ankle,metacarpal,across;
    Axis humerus,radius,hand,femur,shin;
    struct Digit{Axis axis; V start; double span;};
    vector<Digit> fingers;
    V handT;
    Retarget(const Source &m):src(m),
        shoulder(m.joint("upperarm01.L")),elbow(m.joint("lowerarm01.L")),wrist(m.joint("wrist.L")),
        hip(m.joint("upperleg01.L")),knee(m.joint("lowerleg01.L")),ankle(m.joint("foot.L")),
        metacarpal(m.joint("finger3-1.L")),across(m.joint("finger2-1.L")-m.joint("finger5-1.L")),
        humerus(shoulder,elbow,Z),radius(elbow,wrist,across),hand(wrist,metacarpal,across),
        femur(hip,knee,Z),shin(knee,ankle,Z),handT(pivot(side(1).hand)){
        for(int i=0;i<5;i++){
            auto&chain=side(1).fingers[i];
            for(int k=0;k<3;k++){
                string key="finger"+to_string((i+1)%5+1)+"-"+to_string(k+1)+".L";
                V a=m.joint(key),b=m.joint(key,true);
                double span=k==2?array<double,5>{11.9,12.3,11.9,10.3,12.2}[i]:
                    len(pivot(chain[k+1])-pivot(chain[k]));
                fingers.push_back({Axis(a,b,across),pivot(chain[k]),span});
            }
        }
    }
    static int digitNumber(string bone){return (bone.at(6)-'1'+4)%5;}
    static int boneId(string bone,int s){
        const auto &r=skeleton; const auto&a=side(s);
        auto is=[&](string prefix){return bone.find(prefix)==0;};
        if(is("upperarm"))return a.arm;
        if(is("lowerarm"))return a.elbow;
        if(is("clavicle")||is("shoulder"))return a.shoulder;
        if(is("finger"))return a.fingers[digitNumber(bone)].at(bone.at(8)-'1');
        if(is("wrist")||is("metacarpal"))return a.hand;
        if(is("upperleg"))return a.thigh;
        if(is("lowerleg"))return a.knee;
        if(is("foot"))return a.ankle;
        if(is("toe"))return a.toe;
        if(is("neck"))return r.neck;
        if(is("spine01"))return r.upper;
        if(is("spine02")||is("breast"))return r.chest;
        if(is("spine03")||is("spine04"))return r.waist;
        return r.hips;
    }
    // Preserve natural clavicle slopes, acromion, scapula and rib cage.
    // Increase depth around the bust, grade to the fixed belt circumference.
    V trunk(V p)const{
        static const Curve height{{-1.5,536},{-.45,442},{.37,402},{1.22,365},{1.6,342},{2.14,308},{2.65,278},
            {3.2,249},{3.684,226},{4.18,200.5},{4.5,183},{4.84,165},{5.5,132}};
        static const Curve width{{-.5,47.6},{1.22,45.8},{1.6,46.8},{2.17,48.8},{2.72,49.2},{3.68,48.3},{4.58,45.5}};
        static const Curve depth{{-.5,48.},{1.22,58},{1.65,57.2},{2.21,54.4},{2.69,58.8},{3.26,52},{3.87,46.4},{4.54,47.1}};
        static const Curve offset{{-.5,-4},{1.22,-12.7},{1.72,-14.1},{2.61,-14.7},{3.36,-14.3},{4.12,-12.7},{4.57,-14.8}};
        double y=height(p.y),x=p.x*width(p.y);
        double z=p.z*depth(p.y)+offset(p.y);
        double clavicle=bell(y,210.4-.159*x+2.1*cos(.11*x),4.9)*bell(x,39,20)*smooth(0,16,z);
        z+=1.41*clavicle;
        return {x,y,z};
    }
    // The wrist and metacarpals are a continuous part of the original hand.
    // Straighten each digit in its own frame before blending across the webs.
    V palm(V p,int index)const{
        V h=hand.local(p);
        V base=handT+V{60*h.x,-h.y*53,h.z*48};
        double t=smooth(.15,.86,h.x);
        base.y+=t*(1.5-1.33*h.z);
        base.z+=t*1.6;
        double amount=0;V sum;
        for(auto &[key,w]:src.influence[index]){
            if(key.find("finger")!=0)continue;
            int i=digitNumber(key),k=key[8]-'1';
            auto &f=fingers.at(i*3+k);
            V c=f.axis.local(p);
            V q=f.start+V{c.x*f.span/f.axis.length,-c.y*48.6,c.z*48.6};
            // Seat the web on the actual palm. The thumb can oppose the
            // fingers and has its own nail direction and metacarpal angle.
            if(i==4){
                double d=h.x;
                V line=handT+V{d*67,2.+32.*(d-.29),11.+27*(d-.29)};
                q=mix(base,line+(base-handT-V{d*60,32*(d-.29),11+23*(d-.29)})*.9,.7);
            }else{
                double along=q.x-handT.x;
                q.y+=array<double,4>{-1.7,.1,1.,1.4}[i];
                q.z+=array<double,4>{2.5,1.15,.32,.54}[i];
                q.z+=(1.4-i)*.029*max(0.,along-50.);
                q=mix(base,q,smooth(.58,.993,h.x));
            }
            sum+=q*w;amount+=w;
        }
        return base*(1.-amount)+sum;
    }
    V upper(V p,int index,const Weights&w,int s)const{
        auto &arm=side(s);auto&left=side(1);
        V a=pivot(left.arm),b=pivot(left.elbow),c=pivot(left.hand);
        V original=trunk(p);
        V h=humerus.local(p),r=radius.local(p);
        double u=h.x/humerus.length,v=r.x/radius.length;
        double factor=findWeight(w,arm.arm);
        double armpit=smooth(1.25,1.63,p.x)*smooth(3.79,3.22,p.y)*smooth(2.98,3.41,p.y);
        double shoulderBlend=max(smooth(.03,.92,factor),.81*armpit);
        shoulderBlend=max(shoulderBlend,smooth(1.53,2.,p.x));
        double scale=49.7+1.9*bell(u,.435,.16)-1.75*bell(u,.88,.22);
        V top=humerus.fit(p,a,b.x-a.x,scale);
        V bottom=radius.fit(p,b,c.x-b.x,50.4+4.36*bell(v,.258,.178)-2.26*smooth(.4,.86,v)+4.14*smooth(.77,.94,v));
        bottom.y+=1.25*bell(v,.19,.23);
        bottom.z+=2.67*bell(v,.36,.26);
        // The proximal flexor mass is deeper than the flat section above
        // the wrist. Add volume in the palm-to-back direction only.
        double muscle=smooth(-.04,.20,v)*smooth(.92,.56,v);
        bottom.z+=muscle*(.13*(bottom.z-b.z)-.36);
        bottom.y+=muscle*.027*(bottom.y-b.y);
        // Interpolate the two segment frames over the olecranon instead of
        // putting a seam at the elbow.
        V armPoint=mix(top,bottom,smooth(-.19,.19,.5*(u-1+v)));
        if(v>.6)armPoint=mix(armPoint,palm(p,index),smooth(.78,1.07,v));
        // Keep some breadth over the styloids even in a turned wrist.
        double carpus=bell(armPoint.x,c.x-4.,20.4);
        armPoint.y+=(armPoint.y-c.y)*.134*carpus;
        armPoint.z+=(armPoint.z-c.z)*.147*carpus;
        V q=mix(original,armPoint,shoulderBlend);
        if(u<.48){
            double plane=194.6+.277*(q.x-24.)+.0138*sq(q.z+10.4);
            double shoulder=smooth(23.,42.,q.x)*smooth(84.,56.,q.x)*smooth(216.,196.,q.y);
            q.y+=shoulder*.945*(plane-q.y);
            double cap=bell(q.x,75,20)*smooth(230.,202.,q.y);
            q.y-=3.7*cap;
            // Leave room under the arm for the axillary fold during
            // adduction. Do not displace the lateral deltoid contour.
            q.y-=5.2*bell(q.x,109.,23.)*smooth(222.,244.,q.y);
            q.y-=1.5*bell(q.x,110.,24.)*smooth(232.,201.,q.y);
        }
        return q;
    }
    V leg(V p)const{
        auto &a=side(1);V h=pivot(a.thigh),k=pivot(a.knee),f=pivot(a.ankle);
        V v=femur.local(p),w=shin.local(p);
        double t=v.x/femur.length,u=w.x/shin.length;
        V thigh=mix(h,k,t)+V{v.y*46.8,0,v.z*48.5};
        double slim=1.-.055*bell(u,.42,.23);
        V calf=mix(k,f,u)+V{w.y*47.6*slim-3.6*bell(u,.42,.34)-2.5*smooth(.67,.94,u),
            0,w.z*49+1.6*bell(u,.38,.27)};
        V q=mix(thigh,calf,smooth(-.075,.09,(t-1+u)*.5));
        q.x-=2.2*bell(q.y,734,50);
        double calfFull=bell(q.y,795,64);
        double tendons=bell(q.y,893.,34.);
        double centerX=55.48+3.22*smooth(779.,871.,q.y);
        q.x+=(q.x-centerX)*(.156*calfFull+.301*tendons);
        q.z+=(q.z+5.7)*(.045*calfFull+.059*tendons);
        q.x-=.62*calfFull;
        return q;
    }
    Sample vertex(int index)const{
        V p=src.p[index];int s=p.x<0?-1:1; p.x=abs(p.x);
        Weights w;double total=0;
        for(auto &[n,v]:src.influence[index]){w[boneId(n,s)]+=v; total+=v;}
        if(total<.1)w[skeleton.hips]=1;
        else for(auto &[j,v]:w)v/=total;
        bool limb=p.x>2.05;
        V q=(p.y<-.3&&!limb)?leg(p):upper(p,index,w,s);
        auto &a=side(s);
        if(q.y<390){
            if(q.x<124){
                // Keep the medial shoulder anchored. Blend the axillary
                // fold more narrowly than the top of the deltoid.
                double arm=findWeight(w,a.arm);
                double inner=smooth(233.,250.,q.y);
                double outer=smooth(236.,210.,q.y);
                double c=mix(76.,88.,inner)-outer*5.4;
                double roll=smooth(c-19,c+25,q.x);
                double upperWeight=mix(arm,roll,.57);
                upperWeight*=smooth(46.,76.,q.x)*smooth(267.,234.,q.y);
                upperWeight=max(upperWeight,smooth(78,114,q.x));
                double shoulder=sat(findWeight(w,a.shoulder)+.47*smooth(18,58,q.x)*smooth(261,217,q.y));
                w=blended(fromMix(skeleton.torso(q.y)),{{a.shoulder,1}},shoulder);
                w=blended(w,{{a.arm,1}},upperWeight);
            }else if(q.x<252){
                double bend=smooth(-17.,17.,q.x-pivot(side(1).elbow).x+q.z*.16);
                w=blended(w,{{a.arm,1-bend},{a.elbow,bend}},.34);
            }else if(q.x<handT.x+10){
                double bend=smooth(-14.,12.,q.x-handT.x);
                w=blended(w,{{a.elbow,1-bend},{a.hand,bend}},.48);
            }
        }else if(q.y>620){
            double bend=smooth(694.,739.,q.y);
            w=blended(w,{{a.thigh,1-bend},{a.knee,bend}},.42*smooth(829.,773.,q.y));
        }
        return {mirror(q,s),w};
    }
};
} // namespace atelier::body
