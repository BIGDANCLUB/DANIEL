#pragma once
#include "fit.h"
namespace atelier::body {
struct Surface {
    vector<Sample> points;
    vector<Quad> faces;
    vector<V> normals;
    int append(Sample t){points.push_back(move(t));return int(points.size())-1;}
    Surface(const Source&m,const Retarget&fit){
        vector<int> ids(m.p.size(),-1);
        for(auto q:m.quads){
            V p;
            for(int i:q)p+=m.p[i]*.25;
            if(p.y>4.85||p.y< -7.48)continue;
            if(abs(p.x)<2.48&&p.y<.83&&p.y> -2.37)continue;
            for(int &i:q){
                if(ids[i]<0)ids[i]=append(fit.vertex(i));
                i=ids[i];
            }
            // The conversion to drawing coordinates flips winding once.
            swap(q[1],q[3]);
            faces.push_back(q);
        }
        subdivide();
        levelShoulders();
        armpit();
        slope();
        softenCrown();
        deltoid();
        elbowFold();
        updateNormals();
    }
    void subdivide(){
        // One Catmull-Clark pass with the same stencil for position and weights.
        int n=points.size();
        vector<vector<int>> adjacent(n),around(n);
        map<pair<int,int>,int> edges;
        vector<Quad> refined;
        vector<int> centers;
        for(auto &face:faces){
            Sample center;
            for(int k:face)center.add(points[k],.25);
            centers.push_back(append(move(center)));
        }
        int j=0;
        for(auto &face:faces){
            int f=centers[j++];
            int e[4];
            for(int k=0;k<4;k++){
                int a=face[k],b=face[(k+1)%4];
                auto pair=minmax(a,b);int &mid=edges[pair];
                if(!mid){
                    Sample v;v.add(points[a],.25).add(points[b],.25);
                    mid=append(move(v));
                    adjacent[a].push_back(b);adjacent[b].push_back(a);
                }
                points[mid].add(points[f],.25);e[k]=mid;
                around[a].push_back(f);
            }
            for(int k=0;k<4;k++)refined.push_back({face[k],e[k],f,e[(k+3)%4]});
        }
        for(auto &[ab,mid]:edges){
            double total=0;for(auto [k,v]:points[mid].w)total+=v;
            if(total<.88)points[mid]=blendSample(points[ab.first],points[ab.second],.5);
        }
        vector<Sample> smooth(n);
        for(int i=0;i<n;i++){
            int count=adjacent[i].size();
            if(int(around[i].size())!=count){smooth[i]=points[i];continue;}
            smooth[i].add(points[i],1.-2./count);
            for(int v:adjacent[i])smooth[i].add(points[v],1./sq(count));
            for(int v:around[i])smooth[i].add(points[v],1./sq(count));
        }
        move(smooth.begin(),smooth.end(),points.begin());
        faces.swap(refined);
    }
    // Smooth the transition from trunk space to humeral space, including
    // the weights. Tangential redistribution alone leaves a ridge when the
    // arm is lowered. Leave the clavicle and the elbow landmarks intact.
    void levelShoulders(){
        vector<vector<int>> near(points.size());
        for(auto q:faces)for(int j=0;j<4;j++)near[q[j]].push_back(q[(j+1)%4]);
        vector<int> region;
        vector<double> amount(points.size());
        for(int i=0;i<int(points.size());i++){
            V v=points[i].p;
            double x=abs(v.x),y=v.y;
            amount[i]=smooth(31,51,x)*smooth(142.,98.,x)*smooth(273.,236.,y)*
                (.38+.21*smooth(227.,203.,y));
            if(amount[i]>.003&&!near[i].empty())region.push_back(i);
        }
        for(int iter=0;iter<5;iter++){
            vector<Sample> changes;
            for(auto i:region){
                Sample avg;
                for(int j:near[i])avg.add(points[j],1./near[i].size());
                changes.push_back(blendSample(points[i],avg,amount[i]));
            }
            int k=0;for(int i:region)points[i]=move(changes[k++]);
        }
    }
    // Let the medial fold move in ahead of the underside of the deltoid
    // as the arm comes down. Otherwise the two arcs invert at adduction.
    void armpit(){
        for(auto &v:points){
            V p=v.p;
            double x=abs(p.x),y=p.y;
            if(x<57||x>139||y>280||y<205)continue;
            double medial=bell(x,76.,10.7)*smooth(228.,251.,y)*smooth(62.,74.,x);
            v.w=blended(v.w,{{side(sgn(p.x)).arm,1}},.247*medial*(1.-.64*smooth(9.,23.,p.z)));
            v.p.y-=3.67*bell(x,97.,12.)*smooth(220.,237.,y);
        }
        // Redistribute the densely folded loops of the axilla. Smooth the
        // skinning field with the geometry to avoid hard bands in T and FK.
        vector<vector<int>> adjacent(points.size());
        for(auto q:faces)for(int j=0;j<4;j++)adjacent[q[j]].push_back(q[(j+1)%4]);
        vector<pair<int,double>> active;
        for(int i=0;i<int(points.size());i++){
            auto v=points[i].p;
            double f=bell(abs(v.x),84.1,12.8)*bell(v.y,236.,18.2)*smooth(-13.,10.,v.z);
            if(f>.003&&!adjacent[i].empty())active.emplace_back(i,.68*f);
        }
        for(int step=0;step<13;step++){
            vector<Sample> relaxed;
            for(auto [i,f]:active){
                Sample avg;
                for(int j:adjacent[i])avg.add(points[j],1./adjacent[i].size());
                relaxed.push_back(blendSample(points[i],avg,f));
            }
            size_t k=0;
            for(auto [i,f]:active)points[i]=move(relaxed[k++]);
        }
    }
    void slope(){
        // T is horizontal. A small downward shift over the acromion
        // brings the outside of the relaxed deltoid in over the humerus.
        for(auto &v:points){
            V p=v.p;
            double x=abs(p.x),y=p.y;
            if(x<32||x>190||y>286)continue;
            double arm=smooth(53.,94.,x)*smooth(184.,143.,x);
            double upper=smooth(228.,204.,y);
            double shoulder=smooth(38.,72.,x)*smooth(135.,99.,x)*upper;
            v.p.y+=4.4*arm*upper+3.35*shoulder;
            v.p.y+=1.83*bell(x,141.,23.)*smooth(227.,205.,y);
            double rear=smooth(2.,-21.,p.z);
            // The posterior fold lies behind the anterior fold. The small
            // depth-dependent shift keeps an air space inside the socket
            // without exposing the long hair through the resting axilla.
            v.p.y+=4.4*bell(x,97.,16.8)*smooth(222.,235.,y);
            v.p.y+=7.74*bell(x,95.,15.3)*smooth(225.,237.,y)*rear;
            v.p.y+=.66*bell(x,124.,22.)*smooth(220.,233.,y);
            v.p.z-=.063*arm*(p.z+8.3);
            // Reduce the deep fold of the posterior axilla in elevation.
            // Keep it against the back of the arm as the humerus turns in.
            double hollow=bell(x,92.,16.8)*smooth(223.,245.,y);
            double cuff=bell(x,106.,18.)*smooth(225.,239.,y);
            v.p.y-=hollow*(1.54*(1.-rear)-.84*rear)+.24*cuff;
            v.w=blended(v.w,{{side(sgn(p.x)).arm,1}},hollow*.029*(1.-rear));
            double crown=bell(x,85,17.)*smooth(225,207,y);
            v.p.y-=1.16*crown;
            v.p.y-=.9*bell(x,139.,22.)*smooth(227.,209.,y);
            v.p.y-=1.25*bell(x,192.,17.4)*smooth(227.,240.,y);
        }
    }
    // Smooth the joint axis and its skin together where the shoulder
    // turns from a shallow resting slope into the top of a raised arm.
    void softenCrown(){
        vector<vector<int>> adjacent(points.size());
        for(auto f:faces)for(int j=0;j<4;j++)adjacent[f[j]].push_back(f[(j+1)%4]);
        vector<pair<int,double>> cap;
        for(int i=0;i<int(points.size());i++){
            V p=points[i].p;
            double x=abs(p.x);
            double k=smooth(47.,69.,x)*smooth(123.,96.,x)*smooth(227.,210.,p.y);
            if(k<.001||adjacent[i].empty())continue;
            points[i].p.y-=(2.73*bell(x,73.,13.9)+1.15*bell(x,63.,9.5))*k;
            cap.push_back({i,k});
        }
        for(int j=0;j<12;j++){
            vector<Sample> next;
            for(auto [i,k]:cap){
                Sample q;
                for(int a:adjacent[i])q.add(points[a],1./adjacent[i].size());
                next.push_back(blendSample(points[i],q,k*.54));
            }
            int u=0;
            for(auto [i,k]:cap)points[i]=move(next[u++]);
        }
    }
    // The inner deltoid is highest immediately outside the clavicle.
    // Keep its apex over the arm pivot even with a fixed shoulder bone.
    void deltoid(){
        for(auto &v:points){
            V p=v.p;
            double x=abs(p.x),c=smooth(225.,208.,p.y)*smooth(39.,55.,x);
            if(c<.001||x>152)continue;
            double top=bell(p.z,-10.,22.);
            double dome=bell(x,71.,18.45);
            v.p.y-=c*top*(3.92*dome+.48*bell(x,93.,20.8));
            double acromion=bell(x,64.2,14.1)*smooth(50.,59.,x);
            v.p.y-=c*top*(1.16*acromion+.36*bell(x,78.,17.));
            v.p.y-=c*bell(p.z,-17.,11.)*(.94*bell(x,80.,20.1)+.64*bell(x,62.,10.8));
        }
    }
    void elbowFold(){
        // Linear skinning shortens the inside of the joint. Let the inner
        // skin fold over a longer distance than the olecranon, so adjacent
        // loops stay in order at full flexion. Keep CC0 weights outside.
        for(auto &v:points){
            int s=v.p.x<0?-1:1;
            const auto &a=side(s);
            V q=mirror(v.p-pivot(a.elbow),s);
            if(abs(q.x)>58||abs(q.y)>45)continue;
            double interior=max(q.z*.85,q.z*.30-q.y*.95);
            double bent=smooth(-6.,12.,interior);
            double t=mix(19.,48.,bent);
            double flex=smooth(-t,t,q.x+.063*q.z);
            double w=(.39+.61*smooth(-6.,5.,interior))*smooth(57.,43.,abs(q.x));
            v.w=blended(v.w,{{a.arm,1-flex},{a.elbow,flex}},w);
        }
    }
    void updateNormals(){
        normals.assign(points.size(),{});
        for(auto f:faces){
            auto at=[&](int k){return points[f[k]].p;};
            V n=cross(at(2)-at(0),at(3)-at(1));
            for(auto i:f)normals[i]+=n;
        }
        for(auto &v:normals)v=unit(v);
    }
};
} // namespace atelier::body
