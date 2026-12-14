#pragma once
#include "mesh.h"
namespace atelier {
// Every key is sampled from the same parametric domain. Keep the base mesh
// and store only displacements, keyed by expression and primitive.
struct Morph {
    string name;
    map<int,map<int,V>> offsets;
};
map<int,vector<Morph>> expressions;
using PosedSheet=function<Pt(double,double,const string&)>;
void poseGrid(int mat,int nu,int nv,PosedSheet sample,int winding,const vector<string>& keys){
    auto& part=parts.back();
    int start=part.primitives[mat].pts.size();
    grid(mat,nu,nv,[&](double u,double v){return sample(u,v,"");},winding);
    auto &pts=part.primitives[mat].pts;
    auto &targets=expressions[stoi(part.name)];
    for(auto &key:keys){
        auto index=find_if(targets.begin(),targets.end(),[&](const Morph& it){return it.name==key;});
        if(index==targets.end()){
            targets.push_back({key,{}});
            index=prev(targets.end());
        }
        auto &d=index->offsets[mat];int k=start;
        for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++,k++){
            V dp=sample(double(i)/nu,double(j)/nv,key).p-pts[k].p;
            if(len(dp)>1e-8)d[k]=dp;
        }
    }
}
} // namespace atelier
