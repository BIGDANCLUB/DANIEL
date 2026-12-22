#pragma once
#include "../../v3/face.h"
#include <set>

namespace atelier::face {
// All dimensions here use the same drawing coordinates as v3/rig.h.
// Rows across the sockets and lips fork at the inner corner, trace the
// rim and merge again on the other side. There is no skin behind either
// aperture. The films address the moving patches through different shape
// dictionaries, so the common rim vertices are split at export.
constexpr int inner=10, eyeN=32, outside=12, halfN=inner+eyeN+outside;
constexpr int mouthN=18, cheekN=32;
constexpr int upperRows=14, lowerRows=11, lipRows=14;
constexpr double inEye=11.89,outEye=36.09,outerCorner=107.63;
constexpr double browY=88.5, orbitalFloor=121.6, lipStart=126.4, lipCenter=137.4, lipEnd=151.6;
constexpr double chin=155.75;
constexpr double throat=164.115+.020*1006/1.68;
const V skinBase=rgb(0xf4d9cb);

// Width, forehead/cheek plane (excluding the nose and lips), occiput.
// The narrowing accelerates continuously from the malar plane through the
// jaw. Roll the last 1.6 units over the underside instead of a pointed V.
const Profile cranium{
    {17., .04, -5., -5.1},{20.,18.,14.,-25.},{29.,32.3,35.,-41.8},{42.,43.7,48.2,-53.7},
    {56.,49.83,54.34,-60.7},{72.,52.29,56.52,-63.14},{83.,52.46,55.73,-62.24},
    {91.,52.21,54.23,-60.1},{99.,51.87,52.68,-57.73},{105.,51.23,52.05,-55.1},
    {111.,49.91,52.43,-51.37},{117.,47.03,53.19,-46.86},{122.,43.94,53.83,-40.82},
    {127.,41.37,54.07,-34.21},{131.,38.76,54.30,-28.43},{135.,34.96,54.47,-21.62},
    {139.,29.96,54.01,-14.34},{143.,24.38,51.72,-6.2},{147.,17.78,50.31,3.7},
    {150.,12.28,50.1,12.45},{152.5,7.96,49.72,21.38},{154.1,4.89,49.08,30.91},
    {155.1,2.72,47.97,37.59},{155.53,1.43,46.32,40.89},{155.70,.661,45.24,42.72},
    {chin,0.,44.1,44.1}
};
double equator(double y) {
    return mix(cranium.b(y),cranium.f(y),.484+.027*bell(y,124.,18.));
}
double cheekPlane(double x, double y) {
    double w=cranium.w(y);
    double q=w>1e-6?clamp(x/w,-1.,1.):0.;
    double side=sqrt(max(0.,1.-q*q));
    double z=mix(equator(y),cranium.f(y),side);
    // The malar pad continues around the socket. Blend the vertical
    // sections of the lower face towards the receding corners of the lips.
    double a=abs(x);
    z+=1.54*side*bell(y,121.,10.6)*bell(a,26.5,13.6);
    double muzzle = cranium.f(y) - .569*(sqrt(x*x+11.56)-3.4);
    double weight = smooth(121.4,134.7,y)*smooth(154.9,148.8,y)*smooth(.94,.29,abs(q));
    return mix(z,muzzle,weight);
}
// A shallow corneal cap, inset in the orbit. Use the same arc for both
// the gaze geometry and the eyelid margin, including in profile.
double globe(double a, double y) {
    double h=a-23.5, v=y-106.86;
    double slope = .378+.0052*h;
    return 46.29-h*slope-.0435*sq(max(0.,a-28.6))+.034*v-.0056*v*v;
}
double meridian(double y) {
    static const Curve tip{
        {84.,55.62},{92.,54.36},{99.36,52.7},{104.,52.15},{107.5,52.21},
        {111.,52.81},{114.37,54.35},{116.64,55.83},{119.15,58.19},
        {120.54,59.47},{121.96,60.21},{123.12,60.29},
        {124.17,59.90},{125.83,58.51},{127.8,56.67},{129.6,55.52},
        {131.8,54.98},{134.26,54.94},{136.16,54.76},{138.,54.31}};
    return tip(y);
}
V faceSurface(double x,double y) {
    double a=abs(x),w=cranium.w(y);
    double cheek=cheekPlane(x,y);
    double socket = smooth(82.,97.,y)*smooth(122.4,115.5,y)
                  * smooth(3.1,10.6,a)*smooth(min(w-.001,46.8),37.54,a);
    double z=mix(cheek,globe(a,y)+.79,socket);
    // Two cross-sections widen into the alae below the softly rounded tip.
    double nose = smooth(85.,95.,y)*smooth(138.,133.,y);
    double spread=7.6-1.31*bell(y,121.,5.2)+1.42*bell(y,127.4,3.1);
    z+=nose*(meridian(y)-cranium.f(y))*bell(x,0.,spread);
    z+=.59*bell(a,4.1,1.95)*bell(y,125.8,2.1);
    z-=.21*bell(a,5.45,1.76)*bell(y,128.1,1.4);
    z+=.192*bell(a,1.44,1.11)*bell(y,131.,2.3);
    return {x,y,z};
}
// Normal transfer follows a broader, uninterrupted cheek surface. A small
// amount of geometric direction survives on the underside and jaw, never
// a high-contrast patch on the nostril or an isolated shadow on a lip.
V studioNormal(V p) {
    double a=abs(p.x), q=min(1.,a/max(.45,cranium.w(p.y)));
    double down=smooth(124.,160.,p.y);
    double angle=asin(q)*(.66+.34*smooth(.82,1.,q))*(1.-.48*down);
    double pitch=.00335*(p.y-90.)+.29*down+1.05*smooth(151.,156.6,p.y);
    double curl=smooth(146.,155.75,p.y)*smooth(45.,30.,p.z);
    pitch=mix(pitch,1.5,curl);
    return unit({sgn(p.x)*sin(angle)*cos(pitch),sin(pitch),cos(angle)*cos(pitch)});
}
Pt dermis(V p) {
    Pt a(p,white,.5+p.x/120.,max(.004,(p.y-40.)/150.));
    a.n=studioNormal(p);
    return a;
}
Pt swatch(V p,double shade,double warmth=0.) {
    return Pt(p,white,.10+.80*sat(shade),.919+.065*clamp(warmth,-1.,1.));
}
double restingMouth(double t) {
    return lipCenter-1.87*sq(t)*(.86+.14*sq(t));
}
V pigment(double x,double y) {
    double a=abs(x), q=a/max(.4,cranium.w(y));
    V c=skinBase;
    c=mix(c,rgb(0xf5cfc7),.67*bell(y,103.,22.6));
    c+=V{3.0,4.0,5.0}*bell(a,4.,20.2)*bell(y,122.,31.);
    // Soft, distributed rouge with barely perceptible diagonal hatch.
    double blush=bell(a,28.1,13.6)*bell(y,118.8,8.46);
    c=mix(c,rgb(0xf78584),.29*blush);
    c=mix(c,rgb(0xeb8984),.085*blush*bell(zig(.52*x+.18*y),0.,.192)*bell(y,120.,3.6));
    c+=V{8,12,11}*bell(a,31.4,.61)*bell(y,118.5,.28);
    c+=V{7,9,8}*bell(a,29.9,.38)*bell(y,118.91,.24);
    double shade=bell(a,25.,14.7)*bell(y,100.,4.1);
    c=mix(c,rgb(0xb05c5d),.26*shade);
    c=mix(c,rgb(0xc66261),.255*bell(a,36.55,4.5)*bell(y,105.6,5.1));
    c=mix(c,rgb(0xf69585),.23*bell(a,25.3,12.6)*bell(y,112.84,2.57));
    c=mix(c,rgb(0xeca38f),.19*smooth(95.,66.,y-11.*sq(a/45.)));
    c=mix(c,rgb(0xe79885),.25*smooth(.86,1.02,q));
    c=mix(c,rgb(0xffead9),.17*smooth(.955,1.,q)*smooth(111.,140.,y));
    // One small, oblique highlight. Keep a short warm break just
    // underneath it, with no broad specular patch over the bridge.
    c=mix(c,rgb(0xdb8977),.129*bell(x,.24,2.51)*bell(y,126.42,1.29));
    c=mix(c,rgb(0xce8a81),.056*bell(x,3.28,2.29)*bell(y,121.15,4.1));
    c=mix(c,rgb(0xae5f54),.625*bell(x,.48,.398)*bell(y,126.57+.43*(x-.48),.33));
    double glint=hypot((x+.86+.22*(y-121.87))/.791,(y-121.87)/1.618);
    c=mix(c,rgb(0xfff9ef),.87*smooth(1.38,.547,glint)+.115*bell(glint,0.,1.57));
    // Lip pigment is painted in the coordinates of the resting edge loops.
    // UVs stay put on the moving skin as the mouth opens.
    double t=x/8.95, d=y-restingMouth(clamp(t,-1.,1.)), cover=smooth(1.14,.50,abs(t));
    c=mix(c,rgb(0xff9186),.26*cover*bell(d,1.13,2.22));
    c=mix(c,rgb(0xd27672),.181*cover*bell(d,-.23-.26*bell(abs(t),.37,.23),.69));
    c=mix(c,rgb(0xf77c70),.315*cover*bell(d,.71,1.05));
    c=mix(c,rgb(0xc17e73),.19*bell(t,0.,.48)*bell(d,3.61,.91));
    c=mix(c,rgb(0xcc756b),.32*bell(a,8.88,.72)*bell(d,-.09,.53));
    c=mix(c,rgb(0xfff3e4),.83*bell(t,-.127,.126)*bell(d,1.64,.235));
    c=mix(c,rgb(0xfff8ee),.55*bell(t,.141,.062)*bell(d,1.53,.189));
    return c;
}
void paintSkin() {
    FringeShadow cast;
    Bitmap tex(1024,1280);
    for(int j=0;j<tex.h;j++)for (int i=0;i<tex.w;i++){
        double u=(i+.5)/tex.w,v=(j+.5)/tex.h;
        V c;
        if (v>.827) {
            double sh=sat((u-.10)/.80);
            double warmth=(v-.919)/.065;
            c = skinBase-V{99.,136.,124.}*sh+V{9.,-6.,-7.}*warmth;
        } else {
            double x=(u-.5)*120., y=40.+150.*v;
            c=pigment(x,y);
            if(abs(x)>cranium.w(y)) {
                double dist=(abs(x)-cranium.w(y))/(60.-cranium.w(y));
                V edge=pigment(sgn(x)*cranium.w(y),y);
                c=mix(edge,rgb(0xdfaa9a),.68*smooth(.0,.68,dist)*smooth(155.,143.,y));
            }
            if(y<134.&&abs(x)<cranium.w(y)){
                double f=cast.sample(faceSurface(x,y))*smooth(130.,99.,y);
                c=mix(c,rgb(0xcb7b70),.215*smooth(.04,.97,f));
            }
        }
        tex.set(i,j,c);
    }
    complexion=paint("Minase | complexion",tex);
}
// The same chin motion is applied to both sides of every exported patch
// boundary. Limit the downward travel for aa + .41 oh + .50 sad in DM-006.
const map<string,double> falls{{"aa",1.32},{"ih",.27},{"ou",.52},{"ee",.86},{"oh",1.13},
    {"happy",1.92},{"grin",.54},{"openSmile",2.14},{"surprised",.92},{"scream",2.97},{"sad",.86}};
V moveJaw(V p,const string &key) {
    auto found=falls.find(key);
    if(found==falls.end())return p;
    double fall=found->second*smooth(136.,155.5,p.y)*smooth(-7.,39.,p.z);
    p.y+=fall;
    p.z-=.18*fall;
    p.x+=.018*fall*p.x*bell(p.y,153.4,5.1);
    return p;
}
// Parameterisation of the face outside the active cavities.
double eyeColumn(double i,double y) {
    double w=cranium.w(y);
    double scale=min(1.,w/42.7);
    if(i<=inner)return inEye*scale*i/inner;
    if(i<=inner+eyeN)return mix(inEye,outEye,(i-inner)/eyeN)*scale;
    double phi=asin(outEye*scale/w);
    return w*sin(mix(phi,pi/2,(i-inner-eyeN)/outside));
}
double mouthBoundary(double y) {return min(22.3,cranium.w(y)*.838);}
double lowerColumn(double i,double y) {
    double w=cranium.w(y);
    if(w<.0001)return 0.;
    double seam=mouthBoundary(y),innerWidth=min(10.46,seam*.62);
    if(i<=mouthN)return sin(.5*pi*i/mouthN)*innerWidth;
    if(i<=cheekN)return mix(innerWidth,seam,(i-mouthN)/(cheekN-mouthN));
    return w*sin(mix(asin(seam/w),pi/2,(i-cheekN)/(halfN-cheekN)));
}
double aroundSocket(bool top,double v) {
    return mix(outerCorner,top?browY:orbitalFloor,.38*v+.62*v*v);
}
double lipLevel(bool top,double v) {
    return mix(lipCenter,top?lipStart:lipEnd,.27*v+.73*v*v);
}
const vector<double> yTable=[]{
    vector<double> out;
    for(int j=0;j<15;j++)out.push_back(mix(17.,browY,sq(j/15.)));
    for(int j=upperRows;j>0;j--)out.push_back(aroundSocket(true,double(j)/upperRows));
    for(int j=0;j<lowerRows;j++)out.push_back(aroundSocket(false,double(j)/lowerRows));
    for(int j=0;j<6;j++)out.push_back(mix(orbitalFloor,lipStart,j/6.));
    for(int j=lipRows;j>0;j--)out.push_back(lipLevel(true,double(j)/lipRows));
    for(int j=0;j<lipRows;j++)out.push_back(lipLevel(false,double(j)/lipRows));
    for(int j=0;j<=10;j++)out.push_back(mix(chin,lipEnd,sq(1.-.1*j)));
    return out;
}();
constexpr int backN=18,auralN=6;
const int earFirst=lower_bound(yTable.begin(),yTable.end(),95.)-yTable.begin();
const int earLast=lower_bound(yTable.begin(),yTable.end(),121.89)-yTable.begin();
V rear(int s,double col,double y){
    double a=.5*pi*(1.+col/backN),m=equator(y);
    return {s*cranium.w(y)*sin(a),y,m+(m-cranium.b(y))*cos(a)};
}
V rearNormal(V p){
    double f=equator(p.y);
    double u=smooth(8.,42.,f-p.z);
    V n=unit({p.x,(p.y-90.)*.74,p.z-f});
    return unit(mix(studioNormal(p),n,u));
}
void makeFace(){
    part("01 / Face");
    for(int s:{1,-1}){
        grid(complexion,halfN,15,[&](double u,double v){
            double y=mix(17.,browY,v*v);
            return dermis(faceSurface(s*eyeColumn(u*halfN,y),y));
        },s);
        grid(complexion,halfN,6,[&](double u,double v){
            double y=mix(orbitalFloor,lipStart,v);
            return dermis(faceSurface(s*mix(eyeColumn(u*halfN,y),lowerColumn(u*halfN,y),v),y));
        },s);
        for(bool top:{true,false})
            grid(complexion,halfN-cheekN,lipRows,[&](double u,double v){
                double y=lipLevel(top,v);
                return dermis(faceSurface(s*lowerColumn(cheekN+u*(halfN-cheekN),y),y));
            },top?-s:s);
        grid(complexion,halfN,10,[&](double u,double v){
            double y=mix(chin,lipEnd,sq(1.-v));
            return dermis(faceSurface(s*lowerColumn(halfN*u,y),y));
        },s);
        auto wall=[&](int start,int first,int last){
            grid(complexion,backN-start,last-first,[&](double u,double v){
                double y=yTable.at(first+lround((last-first)*v));
                V p=rear(s,mix(double(start),double(backN),u),y);
                double distance=smooth(0.,.51,(start+u*(backN-start))/backN);
                Pt a=dermis(p);
                a.u=.5+s*mix(cranium.w(y),59.8,distance)/120.;
                a.n=rearNormal(p);
                return a;
            },s);
        };
        wall(0,0,earFirst);
        wall(auralN,earFirst,earLast);
        wall(0,earLast,yTable.size()-1);
        // A separate, smooth back-facing rim. Only the outer jaw, forehead
        // and short break at the nose tip receive ink. Nothing bridges the
        // far orbit or sits over the inner canthus at three-quarter views.
        auto &line=parts.back().primitives[ink];
        size_t start=line.pts.size(),first=line.idx.size();
        grid(ink,56,yTable.size()-1,[&](double u,double v){
            double y=yTable.at(lround(v*(yTable.size()-1)));
            double col=u*56.;
            u=min(1.,col/40.);
            double a=(u-.075*sin(2*pi*u))*pi/2;
            double x=cranium.w(y)*sin(a);
            V p=col>40.?rear(s,(col-40.)*backN/16.,y):faceSurface(s*x,y);
            double tip=bell(x,0.,5.1)*bell(y,122.27,4.4);
            double weight=max(.54*tip,smooth(.50,.95,u)*smooth(106.,129.,y));
            weight=max(weight,smooth(132.,153.,y)*smooth(.08,.5,u));
            weight=max(weight,smooth(149.,155.2,y));
            return Pt(p,mix(rgb(0xaa695f),rgb(0x763f37),weight));
        },-s);
        for(size_t i=start;i<line.pts.size();i++){
            Pt &a=line.pts[i];
            double u=double((i-start)%57)/40.,y=a.p.y,x=abs(a.p.x);
            double tip=bell(x,0.,4.8)*bell(y,122.25,6.01);
            double width=.246*tip+.386*max(smooth(147.,155.3,y),smooth(.44,.97,u)*smooth(107.,132.,y));
            width=max(width,.318*smooth(123.,140.,y)*smooth(.01,.5,u));
            double recess=.47*(1.-smooth(.45,.86,u))*(1.-smooth(144.,151.,y))*(1.-smooth(.12,.67,tip));
            double front=smooth(6.9,1.4,x)*smooth(110.,118.,y);
            width=max(width,.194*front);
            recess*=1.-front;
            if (u>1.)width*=smooth(1.41,1.17,u);
            // All wedges meet the very same point at the pole.
            // Finite differences on the collapsed quads have no unique
            // tangent there. Give the last ring a common lower normal.
            if (y>153.81) {
                V pole=unit({-.151*a.p.x,-1.,-.078*(a.p.z-44.1)});
                a.n=unit(mix(a.n,pole,smooth(153.81,155.68,y)));
            }
            a.p-=a.n*width+Z*recess;
        }
        size_t keep=first;
        for(size_t q=first;q<line.idx.size();q+=3){
            size_t base=line.idx[q]-start;
            double y=line.pts[base+start].bind.y;
            if(base%57<12 && y>=lipStart-.01 && y<lipEnd)continue;
            for(int i=0;i<3;i++)line.idx[keep++]=line.idx[q+i];
        }
        line.idx.resize(keep);
    }
    // A recessed jaw follows the silhouette at film scale. Both the outline
    // width and the two-pass screen-space shader are part of DM-003's rig.
    const int guide=paint("Minase | jaw outline");
    grid(guide,44,20,[](double u,double v){
        double a=pi*(u-.5), y=chin-.011-37.1*sq(1.-v);
        V p=faceSurface(sin(a)*cranium.w(y),y);
        p.z-=pow(cos(a),1.47)*(.21+5.63*smooth(153.5,141.,y));
        // Never let the auxiliary screen-space outline enter the mouth
        // cavity, even for DM-006's additive raw-mesh speech weights.
        double hollow=11.4*smooth(22.4,12.1,abs(p.x))*smooth(120.,128.,y)*smooth(154.6,147.,y);
        p.z-=hollow*pow(cos(a),1.57);
        p.x*=1.-.095*smooth(133.,145.,y)*smooth(154.3,148.9,y);
        return Pt(p,rgb(0x77433d));
    });
    for(auto &pt:parts.back().primitives.at(guide).pts)
        pt.p-=pt.n*(.23+.48*smooth(138.,119.,pt.p.y));
    for(auto &[mat,m]:parts.back().primitives)
        for(size_t i=0;i<m.pts.size();i++)
            for(auto &[key,amount]:falls){
                V p=m.pts[i].p;
                appendMorph(1,mat,key,i,moveJaw(p,key)-p);
            }
}
} // namespace atelier::face
