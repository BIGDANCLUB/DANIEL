#pragma once
#include "correctives.h"
namespace atelier::body {
// The normal of a wrapped fingertip or a seated pleat changes much more
// than that of the corresponding rigid phalanx. Calculate the target surface
// normal in the fitted pose, then undo the same blend used by the vertex
// shader. UV seams are joined by the original bind position.
using Offsets=map<string,vector<V>>;
struct Neighbours{
    vector<unsigned> root;
    vector<vector<unsigned>> adjacent;
    Neighbours(const Mesh&m,bool edges=false):root(m.pts.size()){
        map<array<int,3>,unsigned> ids;
        for(unsigned i=0;i<m.pts.size();i++){
            auto v=m.pts[i].p;
            array<int,3> k{int(lround(v.x*1e5)),int(lround(v.y*1e5)),int(lround(v.z*1e5))};
            root[i]=ids.emplace(k,i).first->second;
        }
        if(!edges)return;
        adjacent.resize(root.size());
        for(unsigned k=0;k<m.idx.size();k+=3)for(int j=0;j<3;j++){
            auto a=root[m.idx[k+j]],b=root[m.idx[k+(j+1)%3]];
            adjacent[a].push_back(b);adjacent[b].push_back(a);
        }
        for(auto& list:adjacent){
            sort(list.begin(),list.end());list.erase(unique(list.begin(),list.end()),list.end());
        }
    }
    vector<V> normals(const Mesh &m,const vector<V>&points)const{
        vector<V> result(root.size());
        for(unsigned k=0;k<m.idx.size();k+=3){
            auto a=m.idx[k],b=m.idx[k+1],c=m.idx[k+2];
            V normal=cross(points[b]-points[a],points[c]-points[a]);
            normal=normal/sqrt(max(.00001,len(normal)));
            result[root[a]]+=normal;result[root[b]]+=normal;result[root[c]]+=normal;
        }
        for(unsigned k=0;k<root.size();k++)result[k]=unit(result[root[k]]);
        return result;
    }
    void relax(vector<V>&p,const vector<double>&factor,int steps)const{
        vector<V> q=p;
        for(int i=0;i<steps;i++){
            for(unsigned j=0;j<p.size();j++)if(j==root[j]&&factor[j]>.001){
                V total{};
                for(auto k:adjacent[j])total+=p[k];
                if(!adjacent[j].empty())q[j]=mix(p[j],total/double(adjacent[j].size()),factor[j]);
            }
            for(unsigned j=0;j<p.size();j++)p[j]=q[root[j]];
        }
    }
};
V undoNormal(const Pose& pose,Binding b,V n,V neutral){
    Basis m;
    for(int k=0;k<4;k++)if(b.weight[k]){
        Q q=pose.global[b.joint[k]];double w=b.weight[k]/65535.;
        m.x+=q*X*w;m.y+=q*Y*w;m.z+=q*Z*w;
    }
    if(abs(dot(m.x,cross(m.y,m.z)))<.014||len(n)<.9)return neutral;
    return unit(m.invert(n));
}
Offsets poseNormals(GLB &glb,int id,int mat,Mesh&m){
    Offsets result;
    if(id!=8&&id!=16&&id!=17)return result;
    if(id==8&&mat!=skin&&mat!=ink)return result;
    const unsigned count=m.pts.size();
    static const Handset phone;
    // A reference wrist roll in the actual DM-006 phone grip. In the
    // wrist frame all five pads are invariant, while at the forearm end
    // the circumferential compression depends on the radius and ulna.
    const Q clasp=Q{.60758,.15024,.4752,.61843}.norm();
    Neighbours graph(m,id==8);
    auto&keys=expressions[id];
    auto delta=[&](const string &name,int i){
        for(auto &key:keys)if(key.name==name){
            auto &data=key.offsets[mat];
            if(auto it=data.find(i);it!=data.end())return it->second;
        }
        return V{};
    };
    vector<V> common(count);
    vector<Binding> binds;
    for(auto&p:m.pts)binds.push_back(bindingOf(id,p));
    auto calculate=[&](const string &name,const Pose&pose){
        const bool seat=name=="seatDrape";
        vector<V> points(count),original(count);
        vector<double> mask(count),smoothFactor(count),socket(count),pad(count),web(count);
        for(unsigned i=0;i<count;i++){
            auto &a=m.pts[i];
            V v=a.p;
            V dp=delta(name,i)+(seat?V{}:delta("seatDrape",i));
            points[i]=pose.deform(v+dp,binds[i]);
            original[i]=points[i];
            if(id==8){
                Contact c(v,binds[i]);
                double t=c.v.x;
                bool active=name=="wheelGrip"||(seat&&v.x>0)||(!seat&&v.x<0&&c.digit==4);
                if(!seat&&abs(v.x)>58&&abs(v.x)<138&&v.y<276){
                    double f=smooth(59.,73.,abs(v.x))*smooth(133.,99.,abs(v.x))
                        *smooth(191.,223.,v.y)*smooth(259.,246.,v.y)
                        *smooth(-1.,-12.,opening(v))*(.27+.73*smooth(-29.,9.,v.z));
                    socket[i]=.49*f;
                    mask[i]=f;
                }else if(!seat&&abs(abs(v.x)-pivot(side(1).elbow).x)<44){
                    mask[i]=smooth(44.,32.,abs(abs(v.x)-pivot(side(1).elbow).x));
                    smoothFactor[i]=.087*mask[i];
                }else if(seat&&v.x<0&&t>-9.&&t<47.){
                    mask[i]=smooth(-9.,1.,t)*smooth(47.,35.,t);
                    web[i]=.65*bell(t,15.,10.7)*smooth(-8.,4.,v.z)*mask[i];
                }else if(t>0&&v.x<0&&name=="spoonHold"){
                    mask[i]=smooth(0.,12.,t);
                    socket[i]=.7*bell(t,21.,15.)*smooth(-10.,5.,v.z)+.24*bell(t,72,6.4);
                    pad[i]=.16*bell(t,18.,11.)*smooth(-8.,6.,v.z);
                }else if(active){
                    mask[i]=smooth(-3.,12.,t);
                    if(name=="wheelGrip"){
                        mask[i]=smooth(-35.,-18.,t);
                        socket[i]=.467*bell(t,36.,8.3)*bell(v.y,236.,7.4)*bell(v.z,6.,8.1);
                        smoothFactor[i]=(.29*bell(t,-1,24)+.18*bell(t,44,14))*mask[i];
                    }else if(seat){
                        // The inside of the bent wrist compresses around the carpal bones.
                        // Blend across both sides of the wrist seam before fitting the pad.
                        double carpus=bell(t,-.6,9.1)*(.43+.57*smooth(220.,233.,v.y));
                        mask[i]=max(mask[i],carpus);
                        socket[i]=.61*carpus+.63*bell(t,34.,14.7)*bell(v.z,7.4,13.)*bell(v.y,237.,12.);
                        socket[i]+=.36*bell(t,11.,9.2)*smooth(-10.,1.,v.z);
                        web[i]=.73*bell(t,35.,10.9)*bell(v.z,7.5,8.6)*bell(v.y,237.,8.2);
                        pad[i]+=.27*bell(t,51.,6.8)*smooth(228.,232.,v.y);
                        double thumb=smooth(.03,.69,c.fingerWeight)*(c.digit==4?1.:0.);
                        smoothFactor[i]=(.49*thumb*bell(t,25,13)+.31*bell(t,12.,13.))*mask[i];
                    }
                }
            }else if(id==16)mask[i]=1;
            else mask[i]=smooth(790.,758.,v.y);
        }
        if(id==8){
            graph.relax(points,smoothFactor,3);
            graph.relax(points,socket,14);
            graph.relax(points,pad,15);
            if(seat)graph.relax(points,web,17);
        }
        if(id==8&&seat)for(unsigned i=0;i<count;i++)if(m.pts[i].p.x>300.&&(smoothFactor[i]>.01||socket[i]>.015||web[i]>.006)){
            // Tangential relaxation can shorten a chord through the casing.
            // Project the thenar pad onto a gently rounded safety envelope.
            V p=phone.local(phone.root+clasp.inverse()*(points[i]-phone.root));
            if(p.x>=-17.)continue;
            V axis{max(-35.6,p.x),p.y,0};
            V d=p-axis;
            double limit=9.51+1.08*smooth(-16.,-36.,p.x)-1.74*smooth(-3.,9.,p.z);
            double r=len(d);
            if(r<=.01)continue;
            double extra=.5*(limit-r+sqrt(sq(r-limit)+18.4))*smooth(-17.,-28.,p.x);
            points[i]=phone.root+clasp*(phone.world(p+d*(extra/r))-phone.root);
        }
        for(unsigned i=0;i<count;i++)if(len(points[i]-original[i])>.0001){
            V dp=pose.corrective(m.pts[i].p+delta(name,i)+(seat?V{}:delta("seatDrape",i)),points[i],binds[i]);
            for(auto&key:keys){
                if(key.name==name)key.offsets[mat][i]+=dp;
                else if(seat)key.offsets[mat][i]-=dp;
            }
        }
        if(mat==ink)return;
        auto geom=graph.normals(m,points);
        auto& normals=result[name];
        normals.resize(count);
        for(unsigned i=0;i<count;i++){
            V n=m.pts[i].n,dn{};
            if(mask[i]>.0001)dn=(undoNormal(pose,binds[i],geom[i],n)-n)*mask[i];
            normals[i]=dn-(seat?V{}:common[i]);
            if(seat)common[i]=dn;
        }
    };
    // DM-006 changes the left wrist and retains the driver FK on the
    // opposite side. Correct the right thumb before baking grip overrides.
    Pose holding=phone.hand;
    holding.local[holding.rig.left.hand]=clasp;
    auto& hand=holding.rig.right;
    for(int j:{hand.arm,hand.elbow,hand.hand})holding.local[j]=glb.driver.local[j];
    for(auto &chain:hand.fingers)for(int j:chain)holding.local[j]=glb.driver.local[j];
    holding.fk();
    calculate("seatDrape",id==8?holding:glb.driver);
    if(id==8)calculate("wheelGrip",glb.driver);
    calculate("spoonHold",glb.eating);
    return result;
}
}
