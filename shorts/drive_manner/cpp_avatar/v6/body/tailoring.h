#pragma once
#include "surface.h"
#include "../../v3/wardrobe.h"
namespace atelier::body {
// Pt::digit is otherwise unused in our reskinned meshes. Keep a per-sample
// binding through the shared geometry tools, including replicated outlines.
vector<Binding> weights;
Pt attach(Pt p,const Weights& w){
    p.digit=-2-int(weights.size());
    weights.push_back(pack(w));
    return p;
}
Binding bindingOf(int id,const Pt&p){
    if(p.digit<=-2)return weights.at(-p.digit-2);
    return skeleton.weights(id,p).pack();
}
int rib,wool;
constexpr double joinY=164.115+.020*1006/1.68;
V neckRing(double a){return {19.5*sin(a),joinY+5.55*cos(a),-5.5+21*cos(a)};}
double neckAngle(V p){return atan2(p.x/19.5,(p.z+5.5)/21);}
Weights collarWeights(double y){
    return blended({{skeleton.neck,1}},{{skeleton.upper,1}},smooth(joinY+5.55,207,y));
}
double opening(V p){
    double x=abs(p.x),y=p.y;
    if(x>110)return -50.;
    static const Curve edge{{160,44.2},{187,46.8},{203,48.4},{218,49.16},
        {231,50.68},{241,52.76},{253,56.13},{267,58.53}};
    double r=hypot(p.z+5.8,3.);
    double cheek=edge(y)-x+.072*(r-14.)-1.9*smooth(-8.,-39.,p.z);
    // An elliptical lower armhole, tangent to the straight upper part.
    double pit=y-262.32+.0114*sq(r);
    return .5*(cheek+pit+hypot(cheek-pit,25.32));
}
V skinColor(V p,V n){
    double x=abs(p.x),y=p.y,z=p.z;
    double light=0,rose=0;
    if(y<400){
        if(x<115){
            double front=smooth(-9,7,z);
            double ridge=212.8-.151*x+1.7*cos(x*.11);
            double hollow=bell(y,220,14)*bell(x,55,17)*front;
            light+=.23*bell(y,ridge-3.,3.54)*bell(x,39,21)*front;
            light-=.57*bell(y,ridge+1.7,2.71)*bell(x,42,19)*front;
            light-=.135*hollow;
            double pit=bell(x,76,18)*bell(y,246,20);
            double hollowCurve=y-(241.+.053*sq(x-77.)-.27*z);
            double pinch=bell(hollowCurve,0.,4.6)*bell(x,78,15)*smooth(-7,7,z);
            light+=.102*bell(hollowCurve,-5.,5.)*bell(x,77.,15.)*front-.161*pinch;
            light-=.197*pit+.209*bell(opening(p),.4,3.1);
            double axilla=bell(x,82.,16.3)*smooth(-6.,8.,z);
            double deltoid=y+.014*sq(x-81.)-.39*(x-81.)+.48*z;
            light+=axilla*(.184*bell(deltoid,237.,3.83)-.327*bell(deltoid,241.6,2.88)
                -.217*bell(deltoid,244.,5.76));
            rose+=.109*pit+.053*hollow;
            light+=.33*bell(y,207,9)*bell(x,77,15);
        }
        double elbow=bell(x,196,16), wrist=bell(x,333,11);
        rose+=(.19+.11*smooth(0.,-18.,z))*elbow+.174*wrist;
        double t=(z+10.-(y-226))*.707;
        double tangent=(z+10.+(y-226))*.707;
        double bend=x-196.25+.179*tangent;
        double fold=smooth(8.,16.,t)*bell(tangent,-.6,6.96)*smooth(-5.,7.,z);
        light+=fold*(.106*bell(bend,-3.2,1.96)-.29*bell(bend,.3,1.32)
            +.14*bell(bend,2.8,1.14)-.169*bell(bend,5.3,1.2));
        light+=smooth(-9.,-16.,t)*(.214*bell(bend,-2.33,5.)-.13*bell(bend,4.88,4.81));
        rose+=.094*bell(bend,-1.,5.9)*fold;
        light-=.096*elbow*smooth(-18,4,z)+.105*wrist;
        light+=.093*bell(x,216,21)*smooth(230,212,y);
        double palm=smooth(328,362,x);
        rose+=palm*(.114+.11*bell(x,383,6)+.25*smooth(403,429,x));
        light+=palm*(.087*bell(x,381,4)-.138*bell(x,400,1.75));
    }else{
        double knee=bell(y,719,26);
        rose+=.35*knee+.13*bell(y,908,15);
        light-=.41*smooth(805.,766.,y)+.38*bell(y,901,5);
        double edge=787.1+.093*(x-52.)+.086*z;
        light-=.54*smooth(edge+7.,edge-7.4,y)*smooth(751.,771.,y);
        light-=.13*bell(y,edge-6.6,6.21)*smooth(-12.,8.,z);
        light+=.093*bell(y,816,56)*smooth(-16,8,z);
    }
    light+=.105*dot(n,unit({sgn(p.x)*.29,-.75,.65}));
    V tint=rgb(0xf4d9cb)+V{28,54,57}*light+V{3,-53,-44}*rose;
    return mix(tint,rgb(0xf4d9cb),y<400?smooth(301.,318.,x):0.);
}
// The temporary head and the production head both meet the same 64-point
// loop, exactly two centimetres below the top lip. Only a very short strip
// continues into the folded collar. Its top edge has no duplicated UV seam.
void joinNeck(bool temporary){
    auto& m=parts.back().primitives[skin];
    auto& line=parts.back().primitives[ink];
    constexpr unsigned nu=64;
    int first=temporary?-15:0;
    for(int j=first;j<=1;j++){
        unsigned start=m.pts.size(),outline=line.pts.size();
        for(unsigned i=0;i<nu;i++){
            double a=tau*i/nu;
            V r=neckRing(a);
            double y=j==1?r.y+2.6:mix(r.y,132.5,-j/15.);
            double taper=smooth(156.,133.,y);
            V p{(19.5-1.1*taper+.17*max(j,0))*sin(a),y,
                -5.5+3.14*taper+(21.-.73*taper+.18*max(j,0))*cos(a)};
            double cast=smooth(5.,-6.,p.y-151-.51*p.z+.1*abs(p.x))*smooth(0.,-5.,j);
            Pt v(p,mix(rgb(0xf4d9cb),rgb(0xdfa898),.78*cast));
            v.n=unit({sin(a)/19.5,0,cos(a)/21});
            v=attach(v,{{skeleton.head,taper},{skeleton.neck,1.-taper}});
            m.pts.push_back(v);
            if(j<0){
                v.c=rgb(0x874d44);v.p+=v.n*(.396*smooth(-1.,-3.,j));
                v.n=-v.n;line.pts.push_back(v);
            }
        }
        if(j==first)continue;
        for(unsigned i=0;i<nu;i++){
            unsigned a=start+i,b=start+(i+1)%nu;
            m.idx.insert(m.idx.end(),{a-nu,b-nu,a,b-nu,b,a});
            if(j<0){
                a=outline+i;b=outline+(i+1)%nu;
                line.idx.insert(line.idx.end(),{a,b-nu,a-nu,a,b,b-nu});
            }
        }
    }
}
struct Corner {
    Sample point;
    V normal;
    double d,top;
    Corner between(const Corner&b,double f)const{
        return {blendSample(point,b.point,f),unit(mix(normal,b.normal,f)),mix(d,b.d,f),mix(top,b.top,f)};
    }
};
using Patch=vector<Corner>;
template<class F> Patch trim(const Patch &face,F distance){
    Patch out;
    if(face.empty())return out;
    auto *prev=&face.back();
    double before=distance(*prev);
    for(auto &p:face){
        double after=distance(p);
        if((before<0)!=(after<0))out.push_back(prev->between(p,before/(before-after)));
        if(after>=0)out.push_back(p);
        prev=&p;before=after;
    }
    return out;
}
struct Builder{
    Mesh mesh;
    map<array<long long,5>,int> ids;
    int add(Pt p,const Weights &w){
        array<long long,5> key{};
        int i=0;for(double v:{p.p.x,p.p.y,p.p.z,p.u,p.v}) key[i++]=llround(v*1.e6);
        auto [it,added]=ids.emplace(key,int(mesh.pts.size()));
        if(added)mesh.pts.push_back(attach(p,w));
        return it->second;
    }
    void triangle(int a,int b,int c){
        if(a==b||b==c||a==c)return;
        mesh.idx.insert(mesh.idx.end(),{unsigned(a),unsigned(b),unsigned(c)});
    }
    template<class F>void fan(const Patch &face,F fn){
        if(face.size()<3)return;
        int first=-1,prev=-1;
        for(auto &corner:face){
            int i=add(fn(corner),corner.point.w);
            if(first<0)first=i;
            else if(prev>=0)triangle(first,prev,i);
            prev=i;
        }
    }
    void publish(int mat,Line line={}){
        if(mesh.pts.empty())throw runtime_error("empty surface");
        for(auto &a:mesh.pts)if(len(a.n)<.1)a.n={};
        for(size_t k=0;k<mesh.idx.size();k+=3){
            auto &a=mesh.pts[mesh.idx[k]],&b=mesh.pts[mesh.idx[k+1]],&c=mesh.pts[mesh.idx[k+2]];
            V n=unit(cross(b.p-a.p,c.p-a.p));
            a.n+=n;b.n+=n;c.n+=n;
        }
        for(auto &a:mesh.pts)a.n=len(a.n)<1.e-6?Z:unit(a.n);
        auto &dst=parts.back().primitives[mat];
        unsigned start=dst.pts.size();
        dst.pts.insert(dst.pts.end(),mesh.pts.begin(),mesh.pts.end());
        for(auto i:mesh.idx)dst.idx.push_back(i+start);
        if(line.r<=0)return;
        auto &contour=parts.back().primitives[ink];start=contour.pts.size();
        for(auto a:mesh.pts){
            double r=line.r;
            V hue=line.c;
            if(mat==skin){
                if(a.p.y<400){
                    r*=1.-.388*smooth(316,394,abs(a.p.x));
                    // The armhole finish hides the edge over the clavicle. The
                    // return under the arm becomes a silhouette in elevation.
                    double under=smooth(228.,247.,a.p.y)*smooth(16.,-4.,a.p.z);
                    r*=1.-(.92-.51*under)*bell(opening(a.p),0,3);
                    double interior=smooth(50.,61.,abs(a.p.x))*smooth(117.,105.,abs(a.p.x))*
                        smooth(210.,224.,a.p.y)*smooth(-32.,-14.,a.p.z);
                    // In a raised pose the inner fold becomes the outside
                    // silhouette. Keep a narrow, warm edge in both poses.
                    r*=1.-(.472-.25*under)*interior;
                    hue=mix(hue,rgb(0xb77970),interior*(1.-.72*under));
                    // The front of the axillary fold is seen against the
                    // upper arm, so it gets a short soft crease, not a rim.
                    double lip=bell(abs(a.p.x),95.,15.)*bell(a.p.y,240.,8.9)*smooth(-8.,1.,a.p.z);
                    hue=mix(hue,rgb(0xefac9b),lip);
                    r*=1.-.84*lip;
                    double fold=bell(abs(a.p.x),72.,7.6)*bell(a.p.y,251.,7.7)*smooth(3.,17.,a.p.z);
                    hue=mix(hue,rgb(0xd28276),.82*fold);
                }
            }
            a.p+=a.n*r;a.n=-a.n;a.c=hue;
            contour.pts.push_back(a);
        }
        for(size_t i=mesh.idx.size();i>0;i-=3){
            bool flush=true;
            for(int k=1;k<=3;k++){
                auto j=mesh.idx[i-k];
                if(len(contour.pts[start+j].p-mesh.pts[j].p)>(mat==skin?.092:.026))flush=false;
            }
            if(!flush)for(int k=1;k<=3;k++)contour.idx.push_back(start+mesh.idx[i-k]);
        }
    }
};
// Stretch-knit eases over the chest instead of tracing the centre depression.
// Fit the cross sections of the garment to the smoothed body and roll the
// final centimetre of ease under the waistband.
Pt garment(const Corner &c){
    V p=c.point.p; double x=abs(p.x),y=p.y;
    static const Profile envelope{
        {182,24,19,-30},{197,32,22,-35},{219,48,36,-39},{236,55,54,-42},
        {252,62.3,73.6,-44.3},{269,64.75,87.5,-43.2},{279,65.1,90.15,-41.4},
        {293,63.2,86.5,-38.3},{305,58.35,77.3,-35.6},{316,56.2,69.1,-32.5},
        {329,52.6,65.7,-30.1},{338,52.5,65.25,-29.7},{346,53.4,66.6,-29.6},
        {352,52.15,65.8,-27.4},{357,49.35,63.3,-25.9},{364,49.3,62.8,-25.5}};
    static const Curve origin{{175,-6},{199,-10},{216,-8},{232,-4},{248,2},{262,9},{278,13},{300,14},{327,16},{357,18}};
    double a=atan2(p.x,(p.z-origin(y))*1.04);
    V drape=envelope.point(a,y);
    double front=smooth(-.14,.56,cos(a));
    double cup=3.44*sq(sin(a*2))*bell(y,275,29)*front;
    drape.z+=cup;
    double gathered=bell(y,346-2.6*cos(4.2*a),10);
    double fold=(sin(12*a+.19*y+.3*sin(4*a))*.78+.38*cos(17*a-.15*y))*gathered;
    double amt=smooth(204,269,y);
    double distance=1.92+1.13*bell(y,223,27)+.3*cos(a);
    distance-=.51*smooth(230.,206.,y)*smooth(32.,48.,x);
    V n=unit({sin(a),0,cos(a)});
    double contact=smooth(0,14,c.d);
    V q=mix(p+c.normal*distance,drape,amt*smooth(-19,11,c.d));
    double phase=abs(a)/pi;
    double radius=fold+.15*cos(28*a)*contact+.18*bell(y,345-3*cos(2*a),2.5);
    double ridge=210.4-.14*x+1.51*cos(.127*x);
    double clavicle=bell(y,ridge,3.01)*bell(x,31.,19.)*front;
    q+=n*radius+Z*(1.6*clavicle);
    // Keep the binding tangent to the pectoral fold at the front.
    // The skin shares this same profile over the last two centimetres.
    double frontTurn=smooth(-8.,12.,p.z)*bell(x,66.7,14.2)*bell(y,246.3,9.7);
    q.x-=sgn(p.x)*3.84*frontTurn;
    q.z+=.28*frontTurn;
    // Carry the front layer behind the rolled edge, across the small
    // valley between the pectoral fold and the inner upper arm.
    double foldEase=smooth(50.,61.,x)*bell(y,256.6,10.7)*bell(p.z,15.8,12.5);
    q.x+=sgn(p.x)*5.92*foldEase*(.153+.847*smooth(-.81,4.97,c.d));
    double hem=346.51+1.85*sin(3*a+.39)+1.06*sin(7*a)-.39*cos(12*a);
    double crease=bell(y,hem,2.22)*front;
    double roll=bell(y,hem+.24,3.6);
    double pinch=bell(y,hem+4.73,2.03);
    double wrinkle=bell(y,hem-5.26,2.9)*bell(abs(a),1.,.88);
    q+=n*(1.02*roll-.42*pinch-.47*wrinkle);
    q.y+=.72*sin(7*a+.72)*bell(y,344,8);
    double u=phase+.0089*gathered*sin(4.7*a+.197*y)*smooth(0.,.28,abs(a));
    double shade=.93+.081*cos(a)+.034*cos(4.5*a)*front-.084*bell(y,192,6)
        -.27*bell(y,311-3.1*sq(sin(a*2)),19)*front-.11*bell(y,354.,4.)
        +.049*fold-.063*bell(c.d,5.,4.);
    shade+=.077*bell(y,266,16)*front*bell(x,34,20);
    shade+=.114*clavicle-.147*bell(y,ridge+3.17,2.69)*front*bell(x,34,23);
    shade+=.031*crease+.054*roll-.147*pinch-.079*wrinkle;
    shade-=.045*bell(y,348.1,8.71)*bell(abs(a),.79,.52)*cos(6*a+.37*y);
    V color=mix(rgb(0xa52b3d),rgb(0x781931),.23*smooth(.59,1.44,abs(a)))*shade;
    return Pt(q,color,u,sat((y-177)/183.));
}
// The edge is a sweep along one cut. A single local frame and one set of
// skin weights are shared by the exposed shoulder, return and garment. The
// width is measured in the surface tangent plane, independent of UV stretch.
V seamAxis(const Corner&v){
    V p=v.point.p,n=v.normal;
    V g{opening(p+X)-opening(p-X),opening(p+Y)-opening(p-Y),opening(p+Z)-opening(p-Z)};
    return unit(g-n*dot(g,n));
}
constexpr double tapeWidth=2.78;
Pt outside(const Corner&v){
    Pt out=garment(v);
    if(v.d<13.&&v.point.p.y<290.)
        out.p+=seamAxis(v)*(tapeWidth*smooth(13.,0.,v.d));
    return out;
}
Pt skinPoint(const Corner&v){
    V p=v.point.p;
    if(v.d> -21.&&p.y<307.&&abs(p.x)<110){
        double amt=smooth(202.,266.,p.y);
        V covered=garment(v).p-v.normal*(1.26-.42*amt-.635*smooth(225.,205.,p.y));
        p=mix(p,covered,smooth(-20.,0.,v.d));
    }
    Pt t(p,skinColor(v.point.p,v.normal));t.n=v.normal*3;
    return t;
}
void piping(Builder&band,Builder&lining,const Corner&a,const Corner&b){
    // The narrow binding rolls over the outer cut and ends flush against
    // the visible knit. The return is two-sided even inside the armhole.
    auto edge=[](const Corner&v,int k){
        V p=garment(v).p,axis=seamAxis(v);
        V n=unit(v.normal+unit({p.x,0,p.z-8})*(.54*smooth(218.,263.,p.y)));
        static const double u[]={0,-.044,-.037,.027,.137,.52,.882,.979,1};
        static const double r[]={0,-.328,-.025,.219,.31,.332,.253,.139,0};
        static const double shade[]={.55,.635,.754,.891,1.,.956,.883,.791,.68};
        V q=k==0?skinPoint(v).p:p+axis*(u[k]*tapeWidth)+n*r[k];
        if(k==8)q=outside(v).p;
        return Pt(q,rgb(0x2a2d4a)*shade[k]);
    };
    for(int j=0;j<8;j++){
        Builder &mesh=j<2?lining:band;
        int p=mesh.add(edge(a,j),a.point.w),q=mesh.add(edge(b,j),b.point.w);
        int r=mesh.add(edge(a,j+1),a.point.w),s=mesh.add(edge(b,j+1),b.point.w);
        mesh.triangle(p,q,s);mesh.triangle(p,s,r);
    }
}
void merinoMap(){
    Bitmap map(1024,512);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double u=(i+.5)/map.w,v=(j+.5)/map.h;
        double r=16*u,d=abs(r-round(r));
        double yarn=.023*sin(tau*(r*6.+.117*zig(v*73)))+.013*cos(tau*71*v);
        V c=white*(.974-.125*bell(d,0,.087)+.034*bell(d,.126,.066)+yarn);
        map.set(i,j,mix(c,V{165,125,141},.91*bell(d,0,.028)));
    }
    rib=paint("Minase | ribbed merino",map);
}
void highNeck(){
    part("11 / High neck");
    // The ribs keep going down the fold. Leave a narrow cast shadow
    // underneath it, with no separate ring sitting over the yarn.
    auto fold=[](double u,double t){
        double a=tau*u;
        double edge=t+.027*sin(a*3-.33)*smooth(.36,.86,t)+.014*sin(a*6.1)*smooth(.56,.87,t);
        double ease=.38*sin(8*a+2*t)*bell(t,.81,.31)+.12*cos(28*a);
        double r=22.16+5.04*t*t+.67*t+1.45*bell(edge,.864,.186)-.42*bell(edge,.57,.142)+ease;
        double y=164.115+27.1*t+(5.55+1.31*t)*cos(a)+1.08*sin(3*a+.5)*t*t;
        y+=.33*sin(7*a+4.1*t)*t;
        return V{r*sin(a),y,-5.5+(r+1.24)*cos(a)};
    };
    constexpr int n=96;
    grid(rib,n,19,[&](double u,double t){
        V p=fold(u,t);
        double a=tau*u;
        double shade=.922+.073*cos(a)-.067*bell(t,.065,.096)+.060*bell(t,.663,.206)
            -.194*bell(t,1.,.082)+.033*sin(6*a+t*3)*t;
        return attach(Pt(p,rgb(0xa72a3e)*shade,1-abs(2*u-1),.16*t),collarWeights(p.y));
    },1,{.32,0x4c1826},true);
    grid(cloth,n,7,[&](double u,double v){
        V p=fold(u,.093*v);
        V d{sin(tau*u),0,cos(tau*u)};
        p+=d*(.21+.455*sin(pi*v));
        return attach(Pt(p,binding*(.91+.098*cos(tau*u)+.089*sin(pi*v))),collarWeights(p.y));
    },1,{.32,0x211c35},true);
    grid(cloth,n,5,[&](double u,double t){
        double a=tau*u;V p=fold(u,0)+V{sin(a),0,cos(a)}*.21;
        V inner{20.54*sin(a),p.y+.6,-5.5+21.92*cos(a)};
        p=mix(p,inner,t)-Y*(.226*sin(pi*t));
        return attach(Pt(p,binding*(.88-.34*t)),{{skeleton.neck,1}});
    },1,{},true);
    grid(cloth,n,2,[&](double u,double t){
        double a=tau*u;
        V p{20.54*sin(a),164.715+5.55*cos(a)+t*11.37,-5.5+21.92*cos(a)};
        return attach(Pt(p,mix(binding,rgb(0x421425),t)*.66),{{skeleton.neck,1}});
    },-1,{},true);
    grid(rib,n,5,[&](double u,double t){
        V p=fold(u,1);double a=tau*u;
        p+=Y*(.95*sin(pi*t)+2.48*t)-V{sin(a),0,cos(a)}*(7.9*t);
        return attach(Pt(p,rgb(0x862035)*(.964-.34*t),1-abs(2*u-1),.16+.01*t),collarWeights(p.y));
    },1,{},true);
}
void waistband(){
    belt(); // original belt, loops, holes, tongue and metal rim
    // Keep the original casting, buckle position and tongue. Polish the
    // upper bevel and give the inside of the opening a muted brass shadow.
    for(auto& pt:parts.back().primitives[metal].pts){
        const V p=pt.p;
        double highlight=.35*bell(p.y,356.4,1.21)+.24*bell(p.x,-9.2,.72);
        double sheen=bell(p.x+.46*(p.y-365.),-5.2,3.1)*smooth(66.55,67.52,p.z);
        pt.c=mix(pt.c,rgb(0xffeab1),min(.8,highlight+.51*sheen));
        pt.c*=.93+.09*smooth(66.,67.86,p.z)-.15*bell(p.y,372.31,.56);
    }
    Mesh &strap=parts[parts.size()-2].primitives[leather];
    for(auto& pt:strap.pts){
        V p=pt.p;
        double y=p.y;
        double a=atan2(p.x,p.z-18.);
        double sheen=.56+.27*cos(5.8*a+.7)+.14*cos(2*a);
        if(y<361.||y>370.||len(pt.c)>34.){
            pt.c+=V{26.,17.,13.}*(sheen*(.72+.53*bell(y,358.,1.41))+.19);
            pt.c*=1.-.23*bell(y,373.,1.16)-.12*bell(y,356.6,1.);
            pt.c+=V{17,14,11}*(.57+.43*cos(5.6*a-.85))*(bell(y,357.,.9)+bell(y,371.,.83));
        }
    }
}
void tailor(const Surface&mesh,bool withHead){
    Builder arms,legs,knit,tape,returnEdge;
    for(auto &face:mesh.faces){
        Patch poly;
        double averageY=0;
        for(int i:face){
            auto &v=mesh.points[i];V p=v.p;
            double top=p.y-neckRing(neckAngle(p)).y;
            averageY+=p.y*.25;
            poly.push_back({v,mesh.normals[i],opening(p),top});
        }
        if(averageY>490){
            poly=trim(poly,[](auto&v){return v.point.p.y-643.;});
            poly=trim(poly,[](auto&v){return 918.-v.point.p.y;});
            legs.fan(poly,skinPoint);
            continue;
        }
        poly=trim(poly,[](auto&v){return v.top;});
        poly=trim(poly,[](auto&v){return 362.-v.point.p.y;});
        if(poly.empty())continue;
        for(auto &v:poly)if(v.top<32){
            double a=neckAngle(v.point.p),f=max(smooth(0.,25.,v.top),smooth(22.,38.,abs(v.point.p.x)));
            V ring=neckRing(a)+Y*v.top;
            v.point.p=mix(ring,v.point.p,f);
            v.point.w=blended(collarWeights(ring.y),v.point.w,f);
            v.d=opening(v.point.p);
        }
        auto exposed=trim(poly,[](auto&v){return -v.d;});
        arms.fan(exposed,skinPoint);
        auto band=trim(poly,[](auto&v){return v.d;});
        if(band.empty())continue;
        // Add course rows at the gathered hem. Both neighbours of a cut
        // use the same interpolation along the underlying skin edge.
        auto emit=[](auto&v){return outside(v);};
        if(averageY>310){
            Patch rest=band;
            for(double y=321.04;y<358.8&&rest.size()>=3;y+=1.87){
                auto strip=trim(rest,[&](auto&v){return y-v.point.p.y;});
                if(strip.empty())continue;
                knit.fan(strip,emit);
                rest=trim(rest,[&](auto&v){return v.point.p.y-y;});
            }
            knit.fan(rest,emit);
        }else knit.fan(band,emit);
        for(size_t i=0;i<band.size();++i){
            auto &a=band[i],&b=band[(i+1)%band.size()];
            if(abs(a.d)<1e-6&&abs(b.d)<1e-6)piping(tape,returnEdge,a,b);
        }
    }
    part("08 / Neck shoulders arms and hands");
    arms.publish(skin,{.745,0x82463f});
    joinNeck(withHead);
    highNeck();
    part("12 / Rib knit");knit.publish(rib,{.39,0x501829});
    part("13 / Armhole piping");tape.publish(cloth);returnEdge.publish(ends);
    part("17 / Legs");legs.publish(skin,{.842,0x7f423f});
}
} // namespace atelier::body
