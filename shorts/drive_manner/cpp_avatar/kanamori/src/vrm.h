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
        for(int i=0;i<rig.necklace;i++)human.push_back(i);
        tips={{"ChainTip",rig.necklace,{0,281,83}},{"RightVentTip",rig.flap[0],{-85,637,-97}},
              {"LeftVentTip",rig.flap[1],{85,637,-97}}};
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
        out<<R"("expressions":{"preset":{)";
        bool first=true;
        for(auto& [name,list]:bind){
            if(!first)out<<",";
            first=false;
            out<<'"'<<name<<R"(":{"morphTargetBinds":[)";
            for(int j=0;j<int(list.size());j++){
                if(j)out<<",";
                out<<R"({"node":)"<<list[j].first<<R"(,"index":)"<<list[j].second<<R"(,"weight":1})";
            }
            out<<"]";
            if(name=="surprised"||name=="sad"||name=="angry"||name=="relaxed"||name=="happy"){
                out<<R"(,"overrideMouth":"blend")";
                if(name!="happy"&&name!="relaxed")out<<R"(,"overrideBlink":"blend")";
            }
            out<<"}";
        }
        out<<"}}";
        return out.str();
    }
    string vrm(const Skeleton& rig,int thumb)const{
        ostringstream out;
        out<<R"("VRMC_vrm":{"specVersion":"1.0","meta":{"name":"金森","version":"1.0","authors":["ざまぁドライブ"],)"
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
        out<<R"(]},"lookAt":{"offsetFromHeadBone":[0,0.054,0.093],"type":"expression",)"
             R"("rangeMapHorizontalInner":{"inputMaxValue":36,"outputScale":1},)"
             R"("rangeMapHorizontalOuter":{"inputMaxValue":36,"outputScale":1},)"
             R"("rangeMapVerticalUp":{"inputMaxValue":22,"outputScale":1},)"
             R"("rangeMapVerticalDown":{"inputMaxValue":24,"outputScale":1}},)"<<bindings()<<"}";
        return out.str();
    }
    string springs(const Skeleton& rig)const{
        ostringstream out;
        out<<R"("VRMC_springBone":{"specVersion":"1.0","colliders":[)"
             R"({"node":)"<<rig.upper<<R"(,"shape":{"capsule":{"offset":[-0.05,0.015,0.066],"tail":[0.05,0.015,0.066],"radius":0.045}}},)"
             R"({"node":)"<<rig.hips<<R"(,"shape":{"capsule":{"offset":[-0.135,-0.04,-0.033],"tail":[0.135,-0.04,-0.033],"radius":0.074}}}],)"
             R"("colliderGroups":[{"name":"Chest","colliders":[0]},{"name":"Seat","colliders":[1]}],"springs":[)";
        for(int i=0;i<3;i++){
            if(i)out<<",";
            auto &tip=tips[i];
            out<<R"({"name":")"<<rig.joints[tip.parent].name<<R"(","center":)"<<(i?rig.waist:rig.hips)
               <<R"(,"joints":[{"node":)"<<tip.parent<<R"(,"stiffness":)"<<(i?2.85:2.1)
               <<R"(,"dragForce":0.64,"hitRadius":0.005,"gravityPower":0.006,"gravityDir":[0,-1,0]},{"node":)"
               <<int(rig.joints.size())+i<<R"(}],"colliderGroups":[)"<<(i?1:0)<<"]}";
        }
        out<<"]}";
        return out.str();
    }
};
} // namespace atelier
