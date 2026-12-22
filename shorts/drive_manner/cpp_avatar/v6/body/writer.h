#pragma once
#include "../../v3/glb.h"
#include "normals.h"
#include "hands.h"
#include "shoulder.h"
namespace atelier::body {
void binaryFile(string path,const vector<uint8_t>&data){
    ofstream stream(path,ios::binary);
    stream.write(reinterpret_cast<const char*>(data.data()),data.size());
    if(!stream)throw runtime_error(path);
}
// Keep the original facial UV chart intact and put a compact skin palette
// below it. The body uses two coordinates (local value and warmth).
const int paletteHeight=192;
void atlas(){
    Bitmap face(".tmp/face.png"),small(".tmp/porcelain.png");
    int offset=face.h+paletteHeight;
    Bitmap atlas(face.w,offset+HandPaint::height+ShoulderPaint::height);
    if(face.w<512||small.w!=128||small.h!=128)throw runtime_error("Unexpected v5 skin texture");
    for(int y=0;y<offset;y++)for(int x=0;x<atlas.w;x++){
        V c=face.at(x,y);
        if(y>=face.h+16){
            if(x<190)c=small.at(x-16,y-face.h-39);
            else{
                double l=(clamp(x-224,0,255)/255.-.68)*2;
                double r=(clamp(y-face.h-40,0,127)/127.-.16)*1.42;
                c=rgb(0xf4d9cb)+V{28,54,57}*l+V{3,-53,-44}*r;
            }
        }
        atlas.set(x,y,c);
    }
    HandPaint hands;
    hands.paint(atlas,offset);
    for(auto &part:parts)if(auto it=part.primitives.find(skin);it!=part.primitives.end()){
        for(auto &v:it->second.pts){
            V d=v.c-rgb(0xf4d9cb);
            double l=(53*d.x+3*d.y)/1646.;
            double r=(54*d.x-28*d.y)/1646.;
            v.u=(224.5+255*sat(.68+.5*l))/atlas.w;
            v.v=(face.h+40.5+127*sat(.16+r/1.42))/atlas.h;
            v.c=white;
        }
        if(stoi(part.name)==8){
            hands.mapHand(it->second,offset,atlas.w,atlas.h);
            ShoulderPaint::paint(it->second,atlas,offset+HandPaint::height);
        }
    }
    binaryFile(".tmp/atlas.png",atlas.png());
}
struct Export: GLB {
    Export(){
        pose.init(rig,true);idle.fk();driver.drive();cafe(eating,1.1);
        for(int sign:{-1,1}){
            auto &leg=sign>0?rig.left:rig.right;
            Q thigh=rot(88.,0,5.15*sign),shin=rot(-1.7,0,2.464*sign);
            eating.local[leg.thigh]=thigh;
            eating.local[leg.knee]=thigh.inverse()*shin;
            eating.local[leg.ankle]=shin.inverse()*rot(0,3.85*sign);
        }
        // Match the axial roll transfer made in pack.cjs before computing
        // the skinned pose and its elbow and shoulder correctives.
        for(auto p:{&driver,&eating}){
            for(auto arm:{rig.left,rig.right}){
                auto &u=p->local[arm.arm];
                Q t=Q::axis(X,2.*(p==&driver?.71:.745)*atan2(u.x,u.w)/rad);
                p->local[arm.elbow]=t*p->local[arm.elbow];
                u=u*t.inverse();
            }
            p->fk();
        }
    }
    string morphs(int id,int mat,Mesh&m){
        auto normals=poseNormals(*this,id,mat,m);
        int n=m.pts.size();
        if(normals.empty())return targets(id,mat,n);
        JsonList all;
        for(auto& target:expressions[id]){
            vector<float> data,dirs;
            V low{100,100,100},high=-low;
            const auto &delta=target.offsets[mat];
            for(int i=0;i<n;i++){
                auto it=delta.find(i);V v=it==delta.end()?V{}:it->second;
                v=V{v.x,-v.y,v.z}*(1.68/1006.);
                low={min(low.x,v.x),min(low.y,v.y),min(low.z,v.z)};
                high={max(high.x,v.x),max(high.y,v.y),max(high.z,v.z)};
                data.insert(data.end(),{float(v.x),float(v.y),float(v.z)});
                V a=normals.at(target.name).at(i);
                dirs.insert(dirs.end(),{float(a.x),float(-a.y),float(a.z)});
            }
            int p=acc(view(data,34962),5126,n,"VEC3",",\"min\":"+numbers(low)+",\"max\":"+numbers(high));
            int normal=acc(view(dirs,34962),5126,n,"VEC3");
            all.add("{\"POSITION\":"+to_string(p)+",\"NORMAL\":"+to_string(normal)+"}");
        }
        return all.items.empty()?"":",\"targets\":"+all.str();
    }
    // Only body meshes are serialized here. Pack them into the existing v5
    // VRM in a separate step, retaining the exact original bind matrices.
    string primitive(int id,int mat,Mesh&m){
        auto &style=materials.at(mat);
        vector<float>pos,norm,uv;vector<uint16_t>col,w,indices;
        vector<uint8_t>j;
        V lo{100,100,100},hi=-lo;
        compact(id,mat,m);
        if(m.pts.size()>=65535)throw runtime_error("Index width");
        for(auto &a:m.pts){
            Binding b=bindingOf(id,a);
            auto p=world(a.p);
            if(!isfinite(p.x+p.y+p.z+a.n.x+a.n.y+a.n.z+a.u+a.v)||len(a.n)<.99)throw runtime_error("Invalid vertex");
            j.insert(j.end(),b.joint.begin(),b.joint.end());
            w.insert(w.end(),b.weight.begin(),b.weight.end());
            lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
            hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
            pos.insert(pos.end(),{float(p.x),float(p.y),float(p.z)});
            norm.insert(norm.end(),{float(a.n.x),float(-a.n.y),float(a.n.z)});
            for(double f:{a.c.x,a.c.y,a.c.z})col.push_back(lround(linear(f)*65535));
            col.push_back(65535);
            if(style.texture>=0||mat==skin)uv.insert(uv.end(),{float(a.u),float(a.v)});
        }
        for(size_t i=0;i<m.idx.size();i+=3){
            indices.push_back(m.idx[i]);indices.push_back(m.idx[i+2]);indices.push_back(m.idx[i+1]);
        }
        int n=m.pts.size();vertices+=n;triangles+=indices.size()/3;
        auto attribute=[&](auto const& data,int component,string kind,string extra=""){
            return to_string(acc(view(data,34962),component,n,kind,extra));
        };
        string fields="\"POSITION\":"+attribute(pos,5126,"VEC3",",\"min\":"+numbers(lo)+",\"max\":"+numbers(hi));
        fields+=",\"NORMAL\":"+attribute(norm,5126,"VEC3");
        if(mat!=skin)fields+=",\"COLOR_0\":"+attribute(col,5123,"VEC4",",\"normalized\":true");
        fields+=",\"JOINTS_0\":"+attribute(j,5121,"VEC4");
        fields+=",\"WEIGHTS_0\":"+attribute(w,5123,"VEC4",",\"normalized\":true");
        if(!uv.empty())fields+=",\"TEXCOORD_0\":"+attribute(uv,5126,"VEC2");
        int index=acc(view(indices,34963),5123,indices.size(),"SCALAR");
        string name=mat==skin?"Minase | complexion":style.name;
        return "{\"attributes\":{"+fields+"},\"indices\":"+to_string(index)+",\"material\":\""+name+"\""+morphs(id,mat,m)+"}";
    }
    void writeBody(){
        for(auto&part:parts){
            int id=stoi(part.name);JsonList primitives,names,defaults;
            for(auto&[mat,m]:part.primitives)corrections(*this,id,mat,m);
            for(auto&[mat,m]:part.primitives)if(!m.idx.empty())primitives.add(primitive(id,mat,m));
            for(auto&target:expressions[id]){names.add("\""+target.name+"\"");defaults.add("0");}
            string extra=names.items.empty()?"":",\"weights\":"+defaults.str()+",\"extras\":{\"targetNames\":"+names.str()+"}";
            meshes.add("{\"name\":\""+part.name+"\",\"primitives\":"+primitives.str()+extra+"}");
        }
        ofstream data(".tmp/body.json");
        data<<"{\"meshes\":"<<meshes.str()<<",\"accessors\":"<<accessors.str()<<",\"bufferViews\":"<<views.str()<<"}";
        binaryFile(".tmp/body.bin",bin);
        binaryFile(".tmp/knit.png",imgs.at(materials[rib].texture).second);
        binaryFile(".tmp/skirt.png",imgs.at(materials[wool].texture).second);
        cout<<vertices<<" body vertices, "<<triangles<<" triangles\n";
    }
};
} // namespace atelier::body
