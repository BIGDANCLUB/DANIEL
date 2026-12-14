#pragma once
#include "rig.h"
#include "morph.h"

namespace atelier {
// VRM 1.0. Metadata fields with no supplied value retain private defaults.
// End markers are ordinary glTF nodes outside the skin.
struct AvatarVRM {
    vector<int> human;
    vector<pair<int,int>> meshNodes;
    vector<Bone> tips;
    void setup(const Skeleton& rig){
        for(int i=0;i<rig.tie[0];i++)human.push_back(i);
        tips={{"RightRibbonTip",rig.tie[0],{-52,722,-102}},
              {"LeftRibbonTip",rig.tie[1],{40,697,-103}}};
    }
    string bindings()const{
        map<string,vector<pair<int,int>>> bind;
        for(auto [id,node]:meshNodes){
            auto& keys=expressions[id];
            for(int i=0;i<int(keys.size());i++){
                auto& key=keys[i];
                if(none_of(key.offsets.begin(),key.offsets.end(),[](auto& m){return !m.second.empty();}))continue;
                bind[key.name].push_back({node,i});
                if(key.name=="blinkLeft"||key.name=="blinkRight")bind["blink"].push_back({node,i});
            }
        }
        ostringstream out;
        out<<R"("expressions":{)";
        for(bool custom:{false,true}){
        out<<(custom?R"(,"custom":{)":R"("preset":{)");
        bool first=true;
        for(auto& [name,list]:bind){
            bool special=name=="bow"||name=="troubled"||name=="firm"||name=="smilingEyes"||name=="press";
            if(custom!=special)continue;
            if(!first)out<<",";
            first=false;
            out<<'"'<<name<<R"(":{"morphTargetBinds":[)";
            for(int j=0;j<int(list.size());j++){
                if(j)out<<",";
                out<<R"({"node":)"<<list[j].first<<R"(,"index":)"<<list[j].second<<R"(,"weight":1})";
            }
            out<<"]";
            if(name=="surprised")out<<R"(,"overrideBlink":"blend","overrideMouth":"blend")";
            out<<"}";
        }
        out<<"}";
        }
        out<<"}";
        return out.str();
    }
    string vrm(const Skeleton& rig,int thumb)const{
        ostringstream out;
        out<<R"("VRMC_vrm":{"specVersion":"1.0","meta":{"name":"喫茶 葉あかり の店員","version":"1.0","authors":["ざまぁドライブ"],)"
              R"("licenseUrl":"https://vrm.dev/licenses/1.0/","avatarPermission":"onlyAuthor","commercialUsage":"personalProfit",)"
              R"("allowRedistribution":false,"thumbnailImage":)"<<thumb<<"},";
        out<<R"("humanoid":{"humanBones":{)";
        for(int i:human){
            if(i!=human.front())out<<",";
            out<<'"'<<rig.joints[i].name<<R"(":{"node":)"<<i<<"}";
        }
        out<<R"(}},"firstPerson":{"meshAnnotations":[)";
        for(auto [id,node]:meshNodes){
            if(node!=meshNodes.front().second)out<<",";
            out<<R"({"node":)"<<node<<R"(,"type":")"<<((id<=7||id>=20)?"thirdPersonOnly":"both")<<R"("})";
        }
        out<<R"(]},"lookAt":{"offsetFromHeadBone":[0,0.051,0.086],"type":"expression",)"
             R"("rangeMapHorizontalInner":{"inputMaxValue":36,"outputScale":1},)"
             R"("rangeMapHorizontalOuter":{"inputMaxValue":36,"outputScale":1},)"
             R"("rangeMapVerticalUp":{"inputMaxValue":22,"outputScale":1},)"
             R"("rangeMapVerticalDown":{"inputMaxValue":24,"outputScale":1}},)"<<bindings()<<"}";
        return out.str();
    }
    string springs(const Skeleton& rig)const{
        ostringstream out;
        out<<R"("VRMC_springBone":{"specVersion":"1.0","colliders":[)";
        out<<R"({"node":)"<<rig.hips<<R"(,"shape":{"capsule":{"offset":[0.0,0.07,-0.025],"tail":[0.0,-0.145,-0.02],"radius":0.097}}})";
        out<<R"(],"colliderGroups":[{"name":"Apron ties","colliders":[0]}],"springs":[)";
        for(int j=0;j<2;j++){
            if(j)out<<",";
            out<<R"({"name":"Ribbon )"<<j<<R"(","center":)"<<rig.hips<<R"(,"joints":[{"node":)"<<rig.tie[j]
               <<R"(,"stiffness":2.9,"dragForce":0.66,"hitRadius":0.006,"gravityPower":0.03,"gravityDir":[0,-1,0]},)"
               <<R"({"node":)"<<rig.joints.size()+j<<R"(}],"colliderGroups":[0]})";
        }
        out<<"]}";
        return out.str();
    }
};
} // namespace atelier
