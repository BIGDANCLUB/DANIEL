#pragma once
#include "../../v5/export.h"
#include <cstdio>

namespace atelier::face {
// Reuse the rig, clip sampler, named expression bindings and material contract.
// Keep morphs dense for the shared body atlas and mesh import pipeline.
struct Writer : v5::Writer {
    // Vertex layout follows v3/glb.h. The C++ skin is also the authoritative
    // source for the shared boundary, including the row's exact float values.
    // Like closedSmile, happy and smilingEyes already shut both lids.
    // Avoid adding a second complete blink or vowel on top of that pose.
    // Only the expression objects are changed. VRMC_vrm.meta is retained.
    string faceJSON(int thumb) const {
        string json=avatarJSON(thumb);
        for (string key:{"happy","smilingEyes"}) {
            string tag="\""+key+"\":{";
            auto pos=json.find(tag);
            if(pos==string::npos) throw runtime_error("Missing "+key);
            string option=R"("overrideBlink":"blend",)";
            if(key=="happy") option+=R"("overrideMouth":"blend",)";
            json.insert(pos+tag.size(),option);
        }
        return json;
    }
    void geometry(){
        for(auto &part:parts){
            JsonList primitives;
            for(auto &[mat,m]:part.primitives){
                auto &style=materials.at(mat);
                if(m.idx.empty())continue;
                vector<float> pos,norm,uv;vector<uint16_t> col,weights;
                vector<uint8_t> joints;
                int id=stoi(part.name);
                compact(id,mat,m);
                V lo{100,100,100},hi=-lo;
                for(auto &a:m.pts){
                    Binding b=(id==2 && a.aux.z==1. ? Mix(rig.head).toward(rig.neck,a.aux.y) : rig.weights(id,a)).pack();
                    V position=a.p,normal=a.n;
                    if(id==8){
                        tie(position,normal)=pose.bind(a,b);
                        gripKey(driver,mat,pos.size()/3,a,position,b);
                        spoonKey(eating,mat,pos.size()/3,a,position,b);
                    }
                    if(id==17)kneeKey(driver,mat,pos.size()/3,a,position,b);
                    V p=world(position);
                    joints.insert(joints.end(),b.joint.begin(),b.joint.end());
                    weights.insert(weights.end(),b.weight.begin(),b.weight.end());
                    if(!isfinite(p.x+p.y+p.z+normal.x+normal.y+normal.z+a.c.x+a.c.y+a.c.z+a.u+a.v))throw runtime_error(part.name);
                    lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
                    hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
                    pos.insert(pos.end(),{float(p.x),float(p.y),float(p.z)});
                    norm.insert(norm.end(),{float(normal.x),float(-normal.y),float(normal.z)});
                    for(double f:{a.c.x,a.c.y,a.c.z})col.push_back(lround(linear(f)*65535));
                    col.push_back(65535);
                    if(style.texture>=0)uv.insert(uv.end(),{float(a.u),float(a.v)});
                }
                vector<unsigned> indices=m.idx;
                for(size_t k=0;k<indices.size();k+=3)swap(indices[k+1],indices[k+2]);
                int n=m.pts.size(),ii;
                vertices+=n;triangles+=indices.size()/3;
                if(mat==ink)lines+=indices.size()/3;
                if(n<65535){
                    vector<uint16_t> small(indices.begin(),indices.end());ii=acc(view(small,34963),5123,small.size(),"SCALAR");
                }else ii=acc(view(indices,34963),5125,indices.size(),"SCALAR");
                int pp=acc(view(pos,34962),5126,n,"VEC3",",\"min\":"+numbers(lo)+",\"max\":"+numbers(hi));
                int nn=acc(view(norm,34962),5126,n,"VEC3");
                int cc=acc(view(col,34962),5123,n,"VEC4",",\"normalized\":true");
                int ji=acc(view(joints,34962),5121,n,"VEC4");
                int we=acc(view(weights,34962),5123,n,"VEC4",",\"normalized\":true");
                string bind=",\"JOINTS_0\":"+to_string(ji)+",\"WEIGHTS_0\":"+to_string(we);
                string tex=uv.empty()?"":",\"TEXCOORD_0\":"+to_string(acc(view(uv,34962),5126,n,"VEC2"));
                primitives.add("{\"attributes\":{\"POSITION\":"+to_string(pp)+",\"NORMAL\":"+to_string(nn)
                    +",\"COLOR_0\":"+to_string(cc)+bind+tex+"},\"indices\":"+to_string(ii)+",\"material\":"+to_string(mat)+targets(id,mat,n)+"}");
            }
            int pid=stoi(part.name);
            avatar.meshNodes.push_back({pid,int(nodes.items.size())});
            JsonList names,weights;
            for(auto& target:expressions[pid]){names.add("\""+target.name+"\"");weights.add("0");}
            string morph=names.items.empty()?"":",\"weights\":"+weights.str()+",\"extras\":{\"targetNames\":"+names.str()+"}";
            int mi=meshes.add("{\"name\":\""+part.name+"\",\"primitives\":"+primitives.str()+morph+"}");
            roots.add(to_string(nodes.add("{\"name\":\""+part.name+"\",\"skin\":0,\"mesh\":"+to_string(mi)+"}")));
        }
    }
    void saveFace(bool draft) {
        asVRM=true;
        avatar.setup(rig);
        pose.init(rig,true);
        idle.fk();
        driver.drive();
        cafe(eating,1.1);
        eating.fk();
        armature();
        geometry();
        animation();
        auto image=[&](const string &name,const vector<uint8_t> &data) {
            return images.add(R"({"name":")"+name+R"(","mimeType":"image/png","bufferView":)"+to_string(view(data))+"}");
        };
        vector<int> sources(imgs.size(),-1);
        for(string name:{"Minase | raven satin","Minase | complexion","Minase | violet slate iris",
                         "Minase | mouth interior","Minase | ribbed merino","Minase | midnight twill"}) {
            for(size_t i=0;i<imgs.size();i++) if(imgs[i].first==name)
                sources[i]=image(name,imgs[i].second);
        }
        const int thumb=image("Minase",Bitmap(".tmp/thumb.png").png());
        if(thumb!=6)throw runtime_error("Unexpected thumbnail index");
        for(size_t i=0;i<imgs.size();i++){
            if(sources[i]<0)sources[i]=image(imgs[i].first,imgs[i].second);
            textures.add(R"({"source":)"+to_string(sources[i])+R"(,"sampler":0})");
        }
        for(const auto &m:materials){
            material(m,materials.at(complexion).texture);
            if(m.name=="Minase | lid shadow")mats.items.back().insert(1,R"("alphaMode":"BLEND",)");
        }
        align();
        ostringstream s;
        s << R"({"asset":{"version":"2.0","generator":"Minase Atelier / C++17 v6 face"},)"
             R"("extensionsUsed":["KHR_materials_unlit","VRMC_materials_mtoon","VRMC_vrm","VRMC_springBone"],)"
             R"("extensions":{)" << faceJSON(thumb) << "," << avatar.springs(rig)
          << R"(},"extras":{"minasePerformance":)" << vrmTakes << "},"
          << R"("scene":0,"scenes":[{"name":"Minase","nodes":)" << roots.str() << R"(}],"nodes":)"
          << nodes.str() << R"(,"meshes":)" << meshes.str() << R"(,"skins":)" << skins.str()
          << R"(,"materials":)" << mats.str() << R"(,"textures":)" << textures.str() << R"(,"images":)" << images.str()
          << R"(,"samplers":[{"wrapS":33071,"wrapT":33071,"magFilter":9729,"minFilter":9987}],"accessors":)"
          << accessors.str() << R"(,"bufferViews":)" << views.str() << R"(,"buffers":[{"byteLength":)"
          << bin.size() << "}]}";
        string json=s.str();
        while(json.size()%4)json+=' ';
        const char *file=draft?".tmp/draft/face.writing":".tmp/face.writing";
        ofstream out(file,ios::binary);
        auto u32=[&](uint32_t n){out.write(reinterpret_cast<char*>(&n),4);};
        u32(0x46546c67);u32(2);u32(28+json.size()+bin.size());u32(json.size());u32(0x4e4f534a);
        out<<json;
        u32(bin.size());u32(0x004e4942);
        out.write(reinterpret_cast<const char*>(bin.data()),bin.size());
        cout<<out.tellp()<<" bytes, "<<vertices<<" vertices, "<<triangles<<" triangles\n";
        out.close();
        const char *dest=draft?".tmp/draft/minase_v6_face.vrm":"out/minase_v6_face.vrm";
        if(!out || rename(file,dest))throw runtime_error("Could not save face VRM");
    }
};
} // namespace atelier::face
