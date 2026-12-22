#pragma once
#include "sculpt.h"

namespace atelier::face {
// Half width, line height, lift at each corner, aperture, roundness,
// fraction above the resting line, lip projection, visible upper enamel.
struct Articulation {
    double width,mid,rise,gap,curve,up,purse,teeth;
};
const map<string,Articulation> speech{
    {"",         {8.95,137.40,1.87,.042,.82,.42,0.,0.}},
    {"aa",       {11.16,137.07,.64,11.73,.68,.42,.02,.145}},
    {"ih",       {11.42,137.38,1.31,3.37,.76,.51,.02,.81}},
    {"ou",       {4.83,137.06,.13,4.56,.59,.47,1.60,.01}},
    {"ee",       {11.86,137.12,1.51,6.38,.74,.46,.16,.31}},
    {"oh",       {6.61,137.28,.17,9.87,.55,.43,1.26,.061}},
    {"notice",   {8.37,137.16,-1.07,.038,.89,.42,.01,0.}},
    {"delight",  {10.31,137.52,2.33,.051,.74,.42,.22,0.}},
    {"press",    {7.23,137.42,-.42,.034,1.12,.42,-.27,0.}},
    {"happy",    {12.94,137.08,3.65,12.38,.68,.35,.13,.18}},
    {"angry",    {8.69,136.78,-2.25,.041,1.,.42,-.23,0.}},
    {"sad",      {11.01,136.97,-2.06,7.89,.52,.47,.09,.217}},
    {"relaxed",  {8.91,137.58,1.91,.045,.89,.42,.06,0.}},
    {"surprised",{3.87,137.28,-.08,6.36,.52,.44,1.05,.067}},
    {"smile",    {9.81,137.53,2.43,.041,.79,.42,.13,0.}},
    {"grin",     {13.02,137.41,3.01,5.46,.79,.38,.15,.93}},
    {"closedSmile",{11.23,137.53,3.18,.046,.84,.42,.18,0.}},
    {"openSmile",{12.61,137.13,4.17,14.28,.64,.39,.13,.158}},
    {"worried",  {9.13,137.42,-.9,.064,.87,.42,.21,0.}},
    {"scream",   {14.11,137.61,-.03,19.86,.48,.463,.06,.161}}
};
struct Mouth {
    const string &key;
    const Articulation &f;
    explicit Mouth(const string &name):key(name),f(speech.at(name)){}
    double opening(double t)const{
        double d=pow(max(0.,1.-t*t),f.curve);
        double widen=(key=="scream"||key=="sad")?1.+.19*t*t:1.;
        return f.gap*d*widen;
    }
    double edge(double t,bool upper)const{
        double arch=restingMouth(t)-lipCenter+1.87*sq(t);
        double y=f.mid-f.rise*t*t+arch*(1.-.61*smooth(.1,7.,f.gap));
        if(key=="sad"||key=="scream")y-=.78*bell(abs(t),.56,.39);
        if(key=="worried")y+=.56*sin(2.73*pi*t)+.16*sin(4.1*pi*t);
        return y+((upper?0.:1.)-f.up)*opening(t);
    }
    // The outgoing edge of each roll and the point that returns underneath
    // it move together. A narrow philtrum meets the two upper arcs. The lower
    // roll is broader and sits back slightly in profile.
    V surface(double j,double v,bool upper)const{
        double i=abs(j);
        double t=sin(.5*pi*clamp(j/mouthN,-1.,1.));
        double q=sat((i-mouthN)/(cheekN-mouthN));
        double d=.27*v+.73*v*v;
        double limit=upper?lipStart:lipEnd;
        double atRim=lipLevel(upper,v);
        double turn=smooth(.14,1.,d)*d;
        double axial=mix(f.width,lowerColumn(mouthN,limit),turn)
                   +(upper?1.02:1.76)*sin(pi*d)*smooth(2.,10.,f.gap);
        double x=i<=mouthN ? abs(t)*axial : mix(axial,mouthBoundary(atRim),q);
        double start=edge(t,upper);
        double y=mix(mix(start,limit,d),atRim,smooth(0.,1.,q));
        V p=faceSurface(sgn(j)*x,y);
        double a=abs(t),width=(1.-smooth(.56,1.,a));
        double distance=abs(y-start);
        double center=bell(a,0.,.604)*smooth(1.,.84,a);
        double masked=(1.-smooth(.71,1.,v))*(1.-smooth(.1,.95,q));
        double roll=upper ? (.73*bell(distance,0.,1.71)+.962*bell(distance,1.32,.99)
                                  +.15*bell(a,.32,.21)*bell(distance,1.62,.74))
                          : (.487*bell(distance,0.,1.77)+.876*bell(distance,1.403,1.25)
                                  -.332*bell(distance,3.82,1.57));
        double corner=bell(a,1.,.14)*bell(q,0.,.147)*bell(distance,.17,1.29);
        double purse=f.purse*bell(distance,.56,2.19)*width;
        p.z+=masked*(roll*center+purse-.506*corner);
        if(v==0.&&i<=mouthN){
            // Share exactly one point at the corner and a small, level
            // edge at rest. A split of 0.04 keeps the interior triangulated.
            p.z=faceSurface(sgn(j)*x,y).z+(.942-.12*smooth(.13,8.,f.gap))*center
                +.91*f.purse*width-.506*corner;
        }
        // Match the jaw on the fixed seam. Grow from the *resting* row,
        // independent of how many vowel deltas are added by the film.
        V ref=p;
        ref.y=mix(lipCenter,atRim,smooth(0.,.96,v)+q*(1.-smooth(0.,.96,v)));
        return p+(moveJaw(ref,key)-ref);
    }
    V lining(double t,double v)const{
        V top=surface(mouthN*t,0,true),bottom=surface(mouthN*t,0,false);
        V p=mix(top,bottom,v);
        double room=opening(sin(pi*.5*t));
        double depth=min(5.1,.45*room);
        p.z-=depth*pow(max(0.,sin(pi*v)),.72);
        return p;
    }
};
int interiorAtlas() {
    Bitmap tex(448,320);
    for(int j=0;j<tex.h;j++)for(int i=0;i<tex.w;i++){
        double t=2.*(i+.5)/tex.w-1.,v=(j+.5)/tex.h;
        V c=mix(rgb(0x381b2b),rgb(0x99414d),smooth(.27,.89,v));
        c=mix(c,rgb(0x5c242c),.79*smooth(.5,1.,abs(t)));
        c=mix(c,rgb(0x431523),.68*smooth(.79,.978,abs(t)));
        c+=V{20.,9.,8.}*bell(v,.92,.14)*bell(t,0.,.37);
        tex.set(i,j,c);
    }
    return paint("Minase | mouth interior",tex);
}
void makeMouth(){
    part("25 / Lips");
    int mouth=interiorAtlas();
    vector<string> keys;
    for(auto &[name,f]:speech)if(!name.empty())keys.push_back(name);
    for(bool top:{true,false}){
        poseGrid(complexion,2*cheekN,lipRows,[&](double u,double v,const string &k){
            return dermis(Mouth(k).surface((2.*u-1.)*cheekN,v,top));
        },top?-1:1,keys);
    }
    // Follow the moving profile from the base of the nose to the chin
    // with a narrow inverted edge. The thin strip retreats inside the
    // skin on the flanks and ends before the corners of the mouth.
    for(bool upper:{true,false}){
        poseGrid(ink,14,lipRows,[&](double u,double v,const string &k){
            Mouth m(k);
            double j=(2.*u-1.)*7.;
            V p=m.surface(j,v,upper);
            V dx=m.surface(j+.01,v,upper)-m.surface(j-.01,v,upper);
            V dy=m.surface(j,min(1.,v+.001),upper)-m.surface(j,max(.0,v-.001),upper);
            V n=unit(cross(dx,dy))*(upper?-1.:1.);
            double fade=smooth(7.,3.2,abs(j));
            p+=n*((.177+.046*bell(p.y,145.,4.5))*fade);
            p.z-=.27*(1.-fade);
            return Pt(p,mix(rgb(0xa66a60),rgb(0x874942),smooth(141.,151.,p.y)));
        },upper?1:-1,keys);
    }
    poseGrid(mouth,2*mouthN,18,[&](double u,double v,const string &k){
        double t=2*u-1.;
        return Pt(Mouth(k).lining(t,v),white,.5+.5*sin(.5*pi*t),v);
    },1,keys);
    // A shallow arch of enamel inside the upper lip and a much smaller
    // lower edge on open vowels. Never stretch teeth all the way to the
    // corners. The dark well remains behind the tongue from both sides.
    for(bool upper:{true,false}) {
        poseGrid(detail,40,5,[&](double u,double v,const string &k){
            Mouth m(k);
            double t=(2.*u-1.)*(upper?.662:.462);
            double span=upper?m.f.teeth:.042*smooth(4.,9.,m.f.gap);
            double h=(.007+span)*(1.-.31*t*t)*smooth(1.,.712,abs(2.*u-1.));
            double v0=upper?.023+v*h:.985-(1.-v)*h;
            double amt=min(.91,.15*m.opening(t));
            V p=m.lining(t,v0);
            p.z+=amt*(.24+.52*sin(pi*v0)+.13*sin(pi*u))*smooth(1.,.744,abs(2.*u-1.));
            V c=mix(rgb(0xb19095),rgb(0xfff6ec),.22+.77*smooth(.0,.74,v));
            if(!upper)c=mix(rgb(0xfad6c2),rgb(0xe6978b),.56*v);
            if(m.f.teeth>.6)c+=V{4,8,6}*bell(v,.31,.31);
            c=mix(c,rgb(0xad7573),.68*pow(abs(2*u-1),3.));
            return Pt(p,c);
        },1,keys);
    }
    poseGrid(detail,38,11,[&](double u,double v,const string &k){
        Mouth m(k);
        double t=(2*u-1.)*.749;
        double y0=.546+.417*t*t+.028*bell(t,0.,.148);
        double y=mix(y0,.959,v);
        V p=m.lining(t,y);
        double amt=min(1.89,.165*m.opening(t));
        double round=pow(sin(pi*u),.737);
        p.z+=amt*(.213+.577*pow(sin(pi*v),.87))*round-.72*(1.-round)*smooth(2.,8.,m.f.gap);
        V c=mix(rgb(0xbe525a),rgb(0xff998f),smooth(.06,.97,v));
        c=mix(c,rgb(0x8e3840),.73*pow(abs(t),2.9));
        c+=V{19,11,9}*bell(abs(t),.26,.229)*bell(v,.214,.161);
        c+=V{28,26,20}*bell(t,-.207,.139)*bell(v,.826,.067);
        return Pt(p,c);
    },1,keys);
    for(bool top:{true,false}) {
        poseGrid(detail,2*mouthN,4,[&](double u,double v,const string &k){
            Mouth m(k);
            double t=2*u-1.;
            V p=m.surface(t*mouthN,0.,top);
            double a=abs(sin(.5*pi*t)),opening=smooth(.12,9.,m.f.gap);
            double width=(.056+.391*pow(sin(pi*u),.427))*(.81+.41*opening+.855*bell(a,.921,.101));
            p.y+=width*(v-.51)*(top?1.:.62);
            p.z+=.135+(top?.064:0.);
            V c=top?mix(rgb(0x682e29),rgb(0xc06e60),.9*bell(a,0.,.648))
                   :mix(rgb(0x843633),rgb(0xea8371),.95*bell(a,0.,.57));
            return Pt(p,c);
        },1,keys);
    }
}
} // namespace atelier::face
