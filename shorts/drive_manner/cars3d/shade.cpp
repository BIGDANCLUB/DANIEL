// Orthographic visibility integral. Each ray direction shares one software depth buffer.
// Input is world space. Each vertex receives a cosine-weighted hemisphere integral.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
#include <omp.h>
using namespace std;
struct Vec{
    float x,y,z;
    Vec operator+(const Vec& b) const{return {x+b.x,y+b.y,z+b.z};}
    Vec operator-(const Vec& b) const{return {x-b.x,y-b.y,z-b.z};}
    Vec operator*(float f) const{return {x*f,y*f,z*f};}
    float dot(const Vec& b) const{return x*b.x+y*b.y+z*b.z;}
    Vec cross(const Vec& b) const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct Tri{int a,b,c;};
extern "C" void bake(const int N,const int M,const Vec *p,const Vec *n,const Tri *faces,float *res,int rays){
    constexpr int S=1536;
    constexpr float f=S/5.87f;
    #pragma omp parallel num_threads(4)
    {
        vector<float> depth(S*S);
        vector<Vec> q(N);
        vector<float> pos(N),neg(N);
        #pragma omp for schedule(static)
        for(int j=0;j<rays;++j){
            float y=(j+.5f)*2/rays-1,phi=j*2.39996323f,dx=cos(phi),dz=sin(phi),c=sqrtf(1-y*y);
            Vec d={dx*c,y,dz*c},u={dz,0,-dx},v=d.cross(u);
            fill(depth.begin(),depth.end(),-50.f);
            for(int i=0;i<N;i++){
                Vec r=p[i]-Vec{0,.96f,0};
                q[i]={S*.5f+r.dot(u)*f,S*.5f+r.dot(v)*f,r.dot(d)};
            }
            for(int i=0;i<M;i++){
                Vec a=q[faces[i].a], b=q[faces[i].b], c=q[faces[i].c];
                int x0=int(ceil(min(a.x,min(b.x,c.x)))), x1=int(max(a.x,max(b.x,c.x)));
                int y0=int(ceil(min(a.y,min(b.y,c.y)))), y1=int(max(a.y,max(b.y,c.y)));
                if(x1<x0 || y1<y0 || x0<0 || x1>=S || y0<0 || y1>=S)continue;
                b=b-a;c=c-a;
                float det=b.x*c.y-b.y*c.x;
                if(abs(det)<.0001f)continue;
                float du=c.y/det,dv=-b.y/det;
                for(int y=y0;y<=y1;y++){
                    float U=(x0-a.x)*du-(y-a.y)*c.x/det,V=(x0-a.x)*dv+(y-a.y)*b.x/det;
                    int index=y*S+x0;
                    for(int x=x0;x<=x1;x++,U+=du,V+=dv,index++){
                        if(U>=0 && V>=0 && U+V<=1){
                            float z=a.z+U*b.z+V*c.z;
                            depth[index]=max(z,depth[index]);
                        }
                    }
                }
            }
            for(int i=0;i<N;i++){
                auto a=q[i];
                int x=int(a.x+.5f),y=int(a.y+.5f);
                if(x<0 || y<0 || x>=S || y>=S)continue;
                float cos=n[i].dot(d);
                float gap=depth[y*S+x]-a.z;
                float f=1.f;
                if(gap>.003f+.0029f/max(.15f,abs(cos))){
                    // Allow a little bounce from distant surfaces.
                    f=.19f*min(1.f,gap/.9f);
                }
                if(cos>0)pos[i]+=f*cos;else neg[i]-=f*cos;
            }
        }
        #pragma omp critical
        for(int i=0;i<N;i++){res[2*i]+=pos[i];res[2*i+1]+=neg[i];}
    }
}
