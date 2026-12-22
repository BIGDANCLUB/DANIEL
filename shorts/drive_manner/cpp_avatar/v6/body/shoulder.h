#pragma once
#include "tailoring.h"
namespace atelier::body {
// Bake a small continuous chart for the upper, anterior fold. Project the
// existing per-vertex complexion into this chart first so seams outside the
// fold retain precisely the old colour. Use only the camera-facing layer.
struct ShoulderPaint {
    static constexpr int height=352;
    static constexpr double step=4.1;
    static V uv(V p){return {(abs(p.x)-7.)*step,(p.y-184.)*step,p.z};}
    static V tint(V c,V pt){
        double x=abs(pt.x),y=pt.y,z=pt.z;
        double w=bell(x,79.8,10.75)*smooth(0.,10.,z)*smooth(62.,70.,x)*smooth(104.,95.,x);
        // A concave crease that ends in a gradual, diffuse blush.
        double d=y-(240.76-.636*(x-74.)+.023*sq(x-76.));
        c=mix(c,rgb(0xe6998e),w*.273*bell(d,.33,3.31));
        c=mix(c,rgb(0xc57971),w*.274*bell(d,.02,.96));
        c=mix(c,rgb(0xffecdb),w*.44*bell(d,-3.2,2.35));
        // The two lobes of the deltoid meet at the acromion.
        double top=bell(x,69.,18)*smooth(-2.,9.,z);
        c=mix(c,rgb(0xffeddb),.43*top*bell(y,213.,6.25));
        c=mix(c,rgb(0xeda196),.104*top*bell(y,222.7,6.4));
        return c;
    }
    static void paint(Mesh &m,Bitmap &atlas,int offset){
        Mesh out;
        map<pair<unsigned,bool>,unsigned> vertices;
        vector<float> depth(atlas.w*height,-1e4);
        for(size_t k=0;k<m.idx.size();k+=3){
            auto source=[&](int i)->Pt&{return m.pts[m.idx[k+i]];};
            V a=uv(source(0).p),b=uv(source(1).p),c=uv(source(2).p);
            double det=(b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y);
            V center=(source(0).p+source(1).p+source(2).p)/3;
            bool use=abs(center.x)>40&&abs(center.x)<116&&center.y>198&&center.y<255&&
                center.z>-2.5&&abs(det)>.005&&cross(source(1).p-source(0).p,source(2).p-source(0).p).z>0;
            if(use){
                auto at=[&](const Pt&p){return atlas.sample(p.u*atlas.w-.5,p.v*atlas.h-.5);};
                V ca=at(source(0)),cb=at(source(1)),cc=at(source(2));
                for(int j=max(0,int(floor(min({a.y,b.y,c.y}))));j<=min(height-1,int(ceil(max({a.y,b.y,c.y}))));j++)
                    for(int i=int(min({a.x,b.x,c.x}));i<=int(max({a.x,b.x,c.x}));i++){
                        double x=i+.5-a.x,y=j+.5-a.y;
                        double u=(x*(c.y-a.y)-y*(c.x-a.x))/det;
                        double v=(y*(b.x-a.x)-x*(b.y-a.y))/det;
                        if(min({u,v,1.-u-v})<-.0002)continue;
                        V p=source(0).p*(1-u-v)+source(1).p*u+source(2).p*v;
                        float &z=depth[i+atlas.w*j];
                        if(p.z<z)continue;
                        z=p.z;
                        atlas.set(i,j+offset,tint(ca*(1-u-v)+cb*u+cc*v,p));
                    }
            }
            for(int j=0;j<3;j++){
                auto k0=make_pair(m.idx[k+j],use);
                auto [it,added]=vertices.emplace(k0,out.pts.size());
                if(added){
                    auto p=source(j);
                    if(use){V st=uv(p.p);p.u=st.x/atlas.w;p.v=(st.y+offset)/atlas.h;}
                    out.pts.push_back(p);
                }
                out.idx.push_back(it->second);
            }
        }
        // Extend the chart into the mip-map guard band.
        int n=atlas.w;
        for(int pass=0;pass<9;pass++){
            auto old=depth;
            for(int i=n;i<n*(height-1);i++)if(old[i]<-1e3){
                V sum{};int count=0;
                for(int j:{i-1,i+1,i-n,i+n})if(old[j]>-1e3){
                    sum+=atlas.at(j%n,j/n+offset);count++;
                }
                if(count){atlas.set(i%n,i/n+offset,sum/count);depth[i]=0;}
            }
        }
        for(int i=0;i<int(depth.size());i++)if(depth[i]<-1e3)atlas.set(i%n,i/n+offset,rgb(0xf4d9cb));
        m=move(out);
    }
};
}
