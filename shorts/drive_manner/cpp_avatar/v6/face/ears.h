#pragma once
#include "sculpt.h"
#include "../../v3/portrait.h"

namespace atelier::face {
// The back-of-head grid is open under each pinna. Connect the actual
// rectangular opening to a succession of closed anatomical rings, turning
// around the outer rim before returning to the scalp behind the ear.
struct Ear {
    int s;
    explicit Ear(int side):s(side){}
    static int count(){return 2*(auralN+earLast-earFirst);}
    pair<V,double> perimeter(int i)const{
        double x,y;
        int j=i;
        if(j<=auralN){x=j;y=earFirst;}
        else if((j-=auralN)<=earLast-earFirst){x=auralN;y=earFirst+j;}
        else if((j-=earLast-earFirst)<=auralN){x=auralN-j;y=earLast;}
        else {j-=auralN;x=0.;y=earLast-j;}
        double h=yTable.at(y);
        double ax=x/auralN-.5,ay=(h-yTable.at(earFirst))/(yTable.at(earLast)-yTable.at(earFirst))-.5;
        double a=atan2(ax,-ay);
        return {rear(s,x,h),a};
    }
    V vertical()const{return {0.,1.,0.};}
    V horizontal()const{return {.519*s,0.,-.8548};}
    V outward()const{return {.8548*s,0.,.519};}
    pair<V,double> disc(double a,double r)const{
        double u=sin(a)*r,v=-cos(a)*r;
        double y=12.46*v+.54*r*r+.8*bell(v,.86,.37)*r;
        double x=(9.14-.14*y)*u-.217*y+.45*v*v;
        // Helix, antihelix and its two crura. The tragus partly shields
        // the canal. All are folds of the same surface, including the lobe.
        double bowl=bell(u,-.11,.43)*bell(v,.023,.51);
        double ridge=.619+.046*sin(2*a)-.11*max(0.,v);
        double roll=bell(r,.854,.145)*(1.-.73*smooth(.36,.93,v))*(1.-.47*smooth(-.55,-1.,u));
        double fork=bell(u,.12-.49*v,.119)*bell(v,-.26,.273);
        double anti=bell(r,ridge,.096)*smooth(-.59,.32,u)*smooth(.68,.27,v);
        double arc=bell(u,.128+.77*v-.86*v*v,.131)*bell(v,-.033,.32);
        double tragus=bell(u,-.57,.178)*bell(v,.081,.22);
        double canal=bell(u,-.262,.21)*bell(v,.134,.203);
        double lobe=bell(u,-.093,.52)*bell(v,.804,.246);
        double relief=1.38+2.59*roll-1.26*bowl+.86*anti+.69*arc+.85*fork+
                      1.34*tragus-.72*canal+1.04*lobe-.82*bell(r,1.,.071);
        double shade=.222+.407*bowl+.269*canal+.319*bell(r,.682,.118)*smooth(.53,.21,v)
                    -.191*roll-.152*anti-.061*fork-.131*arc-.12*tragus-.15*lobe;
        V center{49.74*s,113.97,-6.96};
        V p=center+horizontal()*x+vertical()*y+outward()*relief;
        return {p,shade};
    }
    V stud()const{
        return disc(pi+.053,.713).first+outward()*.83;
    }
    // Curved pigment follows the helix and the inner cartilage, directly
    // on the relief. Thin into the folds instead of cutting through the ear.
    void accent(const vector<V> &path,double weight,double inkValue) const {
        grid(complexion,3,28,[&](double u,double t){
            V tangent=unit(spline(path,t+.004)-spline(path,t-.004));
            V h=V{tangent.y,-tangent.x,0.};
            V q=spline(path,t)+h*((u-.5)*weight*pow(sin(pi*t),.699));
            auto [p,shade]=disc(atan2(q.x,-q.y),hypot(q.x,q.y));
            Pt a=swatch(p+outward()*.186,mix(shade,inkValue,pow(sin(pi*t),.57)),.47);
            a.n=outward();
            return a;
        },s);
    }
    void sculpt()const{
        auto &line=parts.back().primitives[ink];
        size_t start=line.pts.size();
        grid(complexion,count(),24,[&](double u,double v){
            auto [p,a]=perimeter(lround(u*count()));
            auto [point,shade]=disc(a,v);
            return swatch(point,shade,.58-.49*v);
        },-s,Line(.184,0x954e43),true);
        for(size_t j=start;j<line.pts.size();j++){
            double r=double((j-start)/(count()+1))/24.;
            auto &p=line.pts[j];
            p.p=mix(p.bind,p.p,smooth(.64,.93,r));
        }
        grid(complexion,count(),7,[&](double u,double v){
            auto [p,a]=perimeter(lround(u*count()));
            auto [outer,shade]=disc(a,1.);
            V h=horizontal()*(sin(a)*1.77)-Y*(cos(a)*2.68);
            V mid=outer-outward()*3.24-h*.21;
            V pos=hermite(outer,p,mid-outer+h, (p-mid)*1.3,v);
            // Reconstruct the colour at the cut-out using exactly the
            // same latitude and circumferential coordinate as rear().
            double w=cranium.w(p.y);
            double angle=acos(clamp(abs(p.x)/w,0.,1.));
            double arc=smooth(0.,.51,angle/(.5*pi));
            V c=mix(pigment(s*w,p.y),rgb(0xdfaa9a),.68*smooth(.0,.68,arc)*smooth(155.,143.,p.y));
            double amount=(skinBase.x-c.x+1.5*(skinBase.y-c.y))/303.;
            double warmth=clamp((c.x-skinBase.x+99.*amount)/9.,-.968,.968);
            double t=smooth(.23,.94,v);
            double sh=mix(shade,amount,t)+.123*sin(pi*v)*(1.-t);
            Pt q=swatch(pos,sh,mix(.09,warmth,t));
            q.n=unit(mix(outward(),rearNormal(p),smooth(.24,.99,v)));
            return q;
        },-s,{},true);
        accent({{-.38,-.50},{-.09,-.67},{.38,-.58},{.66,-.26},{.64,.096},{.41,.37},{.082,.46},{-.19,.50}},.052,.914);
        accent({{-.58,-.35},{-.22,-.34},{.112,-.243},{.275,-.065},{.196,.174},{-.01,.312},{-.162,.338}},.057,.867);
        accent({{-.56,-.18},{-.52,-.01},{-.38,.152},{-.41,.28},{-.539,.425}},.055,.938);
        accent({{.01,-.87},{.49,-.672},{.72,-.382},{.861,-.035}},.079,.017);
    }
};
V neckRing(double a) {
    return {19.5*sin(a),throat+5.55*cos(a),-5.5+21.*cos(a)};
}
void upperNeck(){
    auto &m=parts.back().primitives[complexion];
    // Only 64 unique points on the boundary. Wrap, do not double the seam.
    const int base=m.pts.size(),nu=64,nv=16;
    for(int j=0;j<=nv;j++)for(int i=0;i<nu;i++){
        double a=tau*i/nu,v=double(j)/nv;
        V seam=neckRing(a);
        double y=mix(126.2+6.71*cos(a),seam.y,v);
        double low=smooth(.34,.95,v);
        double rx=18.64+.86*low+2.33*smooth(.48,.08,v);
        double rz=19.96+1.04*low+1.93*smooth(.57,.15,v);
        double center=-5.5+1.92*smooth(.91,.13,v);
        V p{rx*sin(a),y,center+rz*cos(a)};
        double edge=149.46+.69*p.z-.069*abs(p.x);
        double shadow=.348*smooth(edge+8.64,edge-7.21,y)+.131*smooth(.21,-.85,cos(a));
        shadow+=.117*bell(y,149.6+.28*p.z,5.24)*smooth(.96,.18,cos(a));
        shadow*=smooth(.94,.637,v);
        Pt q=swatch(j==nv?seam:p,shadow,.25*smooth(.914,.58,v));
        q.n=unit({sin(a)/rx,0.,cos(a)/rz});
        q.aux={0.,smooth(.273,.874,v),1.};
        m.pts.push_back(q);
        if(j==0)continue;
        unsigned l=base+(j-1)*nu+i,r=base+(j-1)*nu+(i+1)%nu;
        m.idx.insert(m.idx.end(),{l,r,l+nu,r,r+nu,l+nu});
    }
}
void auricles(){
    part("02 / Ears");
    for(int s:{-1,1})Ear(s).sculpt();
    upperNeck();
    // Keep the inherited pendant pivot and the matching spring bones.
    // Only the posed jewellery is shortened. Bind coordinates still
    // identify the stationary stud and swinging portion independently.
    earrings();
    for(auto &[mat,m]:parts.back().primitives)for(auto &a:m.pts) {
        int s=sgn(a.p.x);
        V drop=a.p-V{46.24*s,129.58,-6.8};
        double f=smooth(2.,8.4,drop.y);
        drop.x*=mix(.831,.666,f);
        drop.z*=mix(.892,.702,f);
        drop.y*=mix(.834,.656,f);
        drop.z+=.7*f;
        a.p=Ear(s).stud()+drop;
        if(a.c.z>a.c.x+15.)a.c=mul(a.c,V{.96,.68,.91})+V{12.,3.,5.};
    }
}
} // namespace atelier::face
