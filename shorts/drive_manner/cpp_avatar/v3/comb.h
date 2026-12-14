#pragma once
#include "mesh.h"

namespace atelier {
// Lay tapered ink strokes directly on the individual tufts as seen from
// the crown centre. Their edges follow the curved surface in profile too.
struct Brush {
    struct Facet { V a,ab,ac; double top,bottom; };
    vector<Facet> shell;
    V origin{0,83,-6};
    Brush(int surface){
        for(const auto& part:parts){
            auto found=part.primitives.find(surface);
            if(found==part.primitives.end())continue;
            const Mesh& m=found->second;
            for(size_t i=0;i<m.idx.size();i+=3){
                V a=m.pts[m.idx[i]].p,b=m.pts[m.idx[i+1]].p,c=m.pts[m.idx[i+2]].p;
                double top=min({a.y,b.y,c.y});
                if(top>105)continue;
                if(len(b-a)<.372)continue;
                shell.push_back({a-origin,b-a,c-a,top,max({a.y,b.y,c.y})});
            }
        }
    }
    V trace(V pt)const{
        V d=unit(pt-origin);
        double distance=0;
        for(auto& f:shell){
            if(f.top>pt.y+17||f.bottom<pt.y-17)continue;
            V h=cross(d,f.ac);double det=dot(f.ab,h);
            if(abs(det)<1e-8)continue;
            double u=-dot(f.a,h)/det;
            if(u<-.001||u>1.001)continue;
            V q=cross(-f.a,f.ab);double v=dot(d,q)/det;
            if(v<-.001||v+u>1.001)continue;
            distance=max(distance,dot(f.ac,q)/det);
        }
        return distance>0?origin+d*(distance+.137):pt-d*3.7;
    }
    void strokeOn(const vector<V>& guide,double side,double w,unsigned color,int n=38){
        auto center=[&](double t){
            V p=spline(guide,t);
            p.x*=side;
            return p;
        };
        vector<V> left(n+1),right(n+1);
        for(int j=0;j<=n;j++){
            double t=double(j)/n;
            V c=center(t);
            V h=unit(cross(center(t+.002)-center(t-.002),c-origin));
            double radius=.013+w*pow(sin(t*pi),.74)*(1.32-.61*t);
            left[j]=trace(c-h*radius);right[j]=trace(c+h*radius);
            if(len(right[j]-left[j])>1.05+w*2)left[j]=right[j]=trace(c);
        }
        auto& indices=parts.back().primitives[ends].idx;
        size_t base=indices.size();
        grid(ends,1,n,[&](double u,double v){
            int j=lround(n*v);
            V p=mix(left[j],right[j],u);
            return Pt(p,rgb(color));
        });
        // Stop a line when its projection jumps to a different strand.
        size_t keep=base;
        for(int j=0;j<n;j++){
            double gap=max(len(left[j+1]-left[j]),len(right[j+1]-right[j]));
            if(gap>4.37)continue;
            for(int i=0;i<2;i++){
                if(len(right[j+i]-left[j+i])<.0001)continue;
                for(int k=0;k<3;k++)indices[keep++]=indices[base+6*j+3*i+k];
            }
        }
        indices.resize(keep);
    }
};
void applyInk(int material){
    Brush brush(material);
    part("07.5 / Hair detail");
    for(int s:{-1,1}){
        brush.strokeOn({{.1,20,35},{4,19.5,37},{12.5,22,44},{23,29.8,51},{32,44,54},{37.95,64,51},{39.64,85,46}},s,.437,0x18151d);
        brush.strokeOn({{1.3,19.16,35},{6.5,18.8,36},{12.65,20.12,41.99},{20.26,24.54,47.14},{26,30.48,50.4}},s,.157,0x181520);
        brush.strokeOn({{0.,18.15,31.2},{6.59,16.62,28.23},{18.75,17.63,30.58},{34.2,25.3,32.1},
                          {45.34,39.34,36.26},{52.21,60.78,26.53},{54.74,81.35,9.83},{57.8,94.72,-8.23}},s,.379,0x1d1920);
        brush.strokeOn({{.13,14.27,22.04},{4,12.95,19.7},{13.63,12.27,15.63},{29.8,16.82,10.36},
                          {49.81,35.5,1.11},{60.78,56.5,-6.51},{62.74,84.87,-15.7}},s,.324,0x211e24);
        brush.strokeOn({{10.3,23.8,46.7},{16.9,36.42,58.2},{20.1,46.4,64.3},{22.85,53.7,57.9}},s,.122,0x242127);
        brush.strokeOn({{45.03,44.03,42.74},{49.1,63.82,35.3},{50.32,74.11,27.1},{51.5,87.8,13.59},{51.58,96.01,-4.66}},s,.285,0x16151b);
        brush.strokeOn({{43.83,50,44},{47.2,61.68,37.38},{50.23,74.49,32.5},{53.1,87.82,13.99}},s,.118,0x685f68);
        brush.strokeOn({{.1,10.65,-12.22},{5,11.07,-15.4},{15.09,14.82,-25.68},{25,26,-45.9},
                 {30.2,49,-59.34},{32.7,77.54,-65.5}},s,.376,0x1c1a21);
        brush.strokeOn({{1.26,10.3,-7.5},{12.15,10.8,-12.23},{29.31,18.74,-26.03},{43.77,33.22,-35.12},
                          {51.89,59.74,-41.47},{56.13,85,-42.73}},s,.319,0x211e24);
    }
    brush.strokeOn({{.57,22.72,44.98},{3.8,28.5,54.11},{6.74,42.95,67.38},{8.7,59.18,73.48},{8.59,86.48,68.63}},1,.245,0x211d24);
    brush.strokeOn({{1.,20.28,40.61},{-5.55,26.84,50.73},{-11.36,43.12,66.55},{-16.99,71.7,67.6}},1,.32,0x1e1a20);
}
} // atelier
