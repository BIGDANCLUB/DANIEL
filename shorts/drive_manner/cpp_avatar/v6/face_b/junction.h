#pragma once
namespace atelier::face_a {
Part& section(const string &name){
    for(auto &p:parts)if(p.name.compare(0,name.size(),name)==0)return p;
    throw runtime_error("Missing section "+name);
}
// A's face and lids only address the first 958 rows. Place a small continuous
// set of ear/neck shades in unused texels without resampling any visible UV.
const V baseShade{244.,217.,203.};
void atlas(){
    Bitmap map(".tmp/approved_map.png");
    if(map.w!=1024||map.h!=1024)throw runtime_error("Unexpected A complexion");
    for(int j=976;j<1024;j++)for(int i=0;i<1024;i++){
        double a=clamp((i-144.)/792.,-.12,1.08);
        double heat=clamp((j-1000.)/16.,-1.,1.);
        V c=baseShade-V{99.,136.,124.}*a+V{9.,-6.,-7.}*heat;
        if(abs(i-144)<=2&&abs(j-1000)<=2)c=baseShade;
        map.set(i,j,c);
    }
    imgs.at(materials.at(complexion).texture).second=map.png();
}
void applyShade(Pt &p,double shade,double warmth){
    p.c=white;
    p.u=(144.5+792.*clamp(shade,-.11,1.04))/1024.;
    p.v=(1000.5+16.*clamp(warmth,-.95,.95))/1024.;
}
void matchColor(Pt &p,V color){
    double a=(baseShade.x-color.x+1.5*(baseShade.y-color.y))/303.;
    applyShade(p,a,(color.x-baseShade.x+99.*a)/9.);
}
// Former Porcelain vertices now use the same MToon material as A's face.
// Preserve the original face as the first vertices of the enlarged primitive.
void relink(Part &p,int id){
    auto &m=p.primitives.at(skin),&to=p.primitives[complexion];
    int offset=to.pts.size();
    to.pts.insert(to.pts.end(),m.pts.begin(),m.pts.end());
    for(auto j:m.idx)to.idx.push_back(offset+j);
    for(auto &key:expressions[id]){
        for(auto [i,v]:key.offsets[skin])key.offsets[complexion][offset+i]=v;
        key.offsets.erase(skin);
    }
    p.primitives.erase(skin);
}
V neckRing(double a) {
    return {19.5*sin(a),164.115+.020*1006/1.68+5.55*cos(a),-5.5+21.*cos(a)};
}
void neckAndSkin(){
    atlas();
    Part &head=section("01 /"), &ears=section("02 /");
    auto &face=head.primitives.at(complexion).pts;
    auto &back=head.primitives.at(skin).pts;
    if(face.size()!=89*89||back.size()!=17*89)throw runtime_error("A surface grid");
    for(int j=0;j<89;j++)for(int i=0;i<17;i++){
        Pt &p=back[17*j+i];
        auto &q=face[89*j+(i<8?88:0)];
        double t=smooth(0.,5.8,min(i,16-i));
        double y=q.v*108.+63.;
        V c=v5::skinColor((q.u-.5)*108.,y);
        c=mix(c,rgb(0xe6ab98),t*.54*smooth(157.,119.,y));
        c=mix(c,rgb(0xe9b8a8),.31*smooth(124.,144.,y)*smooth(159.,151.,y));
        matchColor(p,c);
        p.n=unit(mix(q.n,p.n,t));
    }
    relink(head,1);
    for(auto &p:ears.primitives.at(skin).pts){
        // Preserve the antihelix, concha and lobe gradients. The old palette
        // addresses encode red and green; keep the local contrast on the
        // face's own base colour instead of the separate emissive material.
        double d=clamp((210.-(p.v*128.-.5)*255./127.)/130.,-.09,.92);
        double root=bell(p.p.y,109.,9.)*smooth(-1.,-19.,p.p.z);
        applyShade(p,.048+.82*d+.044*root,.41+.39*d);
    }
    relink(ears,2);
    auto &m=ears.primitives.at(complexion);
    // A 64-point welded, open boundary as specified in body/INTERFACE.md.
    // The neck is the only borrowed surface from the earlier v6 trial.
    const int base=m.pts.size(),nu=64,nv=16;
    for(int j=0;j<=nv;j++)for(int i=0;i<nu;i++){
        double a=tau*i/nu,v=double(j)/nv;
        V seam=neckRing(a);
        double y=mix(126.2+6.71*cos(a),seam.y,v);
        double low=smooth(.34,.95,v);
        double rx=19.11+.39*low+1.93*smooth(.48,.08,v);
        double rz=19.74+1.26*low+.93*smooth(.57,.15,v);
        double center=-5.5+3.76*smooth(1.,.29,v);
        V p{rx*sin(a),y,center+rz*cos(a)};
        double edge=153.1+.67*p.z-.082*abs(p.x);
        double shadow=.293*smooth(edge+8.64,edge-7.21,y)+.103*smooth(.21,-.85,cos(a));
        shadow+=.089*bell(y,151.+.28*p.z,5.24)*smooth(.96,.18,cos(a));
        shadow*=smooth(.96,.677,v);
        Pt q(j==nv?seam:p);
        applyShade(q,shadow,.21*smooth(.914,.58,v));
        q.n=unit({sin(a)/rx,0.,cos(a)/rz});
        q.aux={0.,smooth(.273,.874,v),1.};
        m.pts.push_back(q);
        if(j==0)continue;
        unsigned l=base+(j-1)*nu+i,r=base+(j-1)*nu+(i+1)%nu;
        m.idx.insert(m.idx.end(),{l,r,l+nu,r,r+nu,l+nu});
    }
    // The tinted strip below the lip is makeup, separate from skin.
    // Preserve its exact palette and emissive response. The three
    // temporary body primitives sharing the old palette are discarded
    // at assembly. No face, neck or ear uses the body palette.
    int tint=paint("Minase | lip tint");
    materials[tint].texture=materials[skin].texture;
    auto &mouth=section("25 /").primitives;
    mouth[tint]=move(mouth.at(skin));
    mouth.erase(skin);
    for(auto &k:expressions[25]){
        k.offsets[tint]=move(k.offsets.at(skin));
        k.offsets.erase(skin);
    }
    // Keep A's temporary body below the collar. The assembly tool replaces
    // this entire section with the production body's lower neck and arms.
    for(auto &[mat,mesh]:section("08 /").primitives){
        size_t k=0;
        for(size_t t=0;t<mesh.idx.size();t+=3){
            bool remove=true;
            for(int j=0;j<3;j++){
                V q=mesh.pts[mesh.idx[t+j]].bind;
                if(q.y>169.+5.55*cos(atan2(q.x,q.z+5.5)))remove=false;
            }
            if(!remove)for(int j=0;j<3;j++)mesh.idx[k++]=mesh.idx[t+j];
        }
        mesh.idx.resize(k);
    }
}
} // namespace atelier::face_a
