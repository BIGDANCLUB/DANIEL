#pragma once
#include "mesh.h"
namespace atelier {
// Rasterise the fringe in light space once. The soft occlusion on the face
// follows the actual bangs, including the asymmetric openings over the brows.
struct FringeShadow {
    static constexpr int N=1024;
    vector<float> depth=vector<float>(N*N,-1000);
    V project(V p)const{
        return {(p.x+.11*p.z+64)*8,(p.y+.224*p.z-32)*8,p.z};
    }
    FringeShadow(){
        for(const auto& part:parts) {
            int id=stoi(part.name);
            if(id!=6 && id!=7)continue;
            for(auto& [mat,m]:part.primitives) {
                if(mat==ink)continue;
                for(size_t i=0;i<m.idx.size();i+=3){
                    V a=project(m.pts[m.idx[i]].p), b=project(m.pts[m.idx[i+1]].p), c=project(m.pts[m.idx[i+2]].p);
                    if(max({a.z,b.z,c.z})<0)continue;
                    V u=b-a,v=c-a;
                    double det=u.x*v.y-u.y*v.x;
                    if(abs(det)<1e-7)continue;
                    int x0=max(0,int(min({a.x,b.x,c.x}))),x1=min(N-1,int(ceil(max({a.x,b.x,c.x}))));
                    int y0=max(0,int(min({a.y,b.y,c.y}))),y1=min(N-1,int(ceil(max({a.y,b.y,c.y}))));
                    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                        double r=((x-a.x)*v.y-(y-a.y)*v.x)/det;
                        double s=((y-a.y)*u.x-(x-a.x)*u.y)/det;
                        if(r>=0 && s>=0 && r+s<=1){
                            auto& z=depth[y*N+x];
                            z=max(z,float(a.z+r*u.z+s*v.z));
                        }
                    }
                }
            }
        }
    }
    double sample(V p)const{
        V q=project(p);
        int i=lround(q.x),j=lround(q.y);
        if(i<10 || i>=N-10 || j<10 || j>=N-10)return 0;
        int count=0;
        for(int y=-6;y<=6;y+=3) for(int x=-6;x<=6;x+=3)
            count+=depth[(j+y)*N+i+x]>p.z+.8;
        return count/25.;
    }
};
} // namespace atelier
