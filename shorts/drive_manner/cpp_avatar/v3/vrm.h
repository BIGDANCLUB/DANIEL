#pragma once
#include "rig.h"
#include "morph.h"

namespace atelier {
// All joint transforms are identity rotations in the exported bind pose.
// For VRM, flatten the upper arm, forearm and palm independently while
// keeping the exact original segment lengths and the thumb facing forward.
struct RestFrame {
    V oldPivot,newPivot;
    bool upperArm=false;
    V x=X,y=Y,z=Z;
    V rotate(V v) const {return {dot(x,v),dot(y,v),dot(z,v)};}
    V move(V p) const {return rotate(p-oldPivot)+newPivot;}
};
struct RestPose {
    vector<RestFrame> frame;
    void init(const Skeleton& rig,bool tPose){
        for(auto& j:rig.joints)frame.push_back({j.p,j.p});
        if(!tPose)return;
        for(int s:{-1,1}){
            auto& arm=s>0?rig.left:rig.right;
            auto flatten=[&](int i,int next){
                auto& f=frame[i];
                f.newPivot=frame[rig.joints[i].parent].move(f.oldPivot);
                f.x=unit(frame[next].oldPivot-f.oldPivot)*s;
                f.y=unit(cross(Z,f.x));
                f.z=cross(f.x,f.y);
            };
            flatten(arm.arm,arm.elbow);
            frame[arm.arm].upperArm=true;
            flatten(arm.elbow,arm.hand);
            flatten(arm.hand,arm.fingers[1][0]);
            // Straighten the long fingers in the T-pose. The opposable thumb
            // retains its angle to the palm.
            for(int k=0;k<5;k++){
                auto& digit=arm.fingers[k];
                if(k!=4){
                    flatten(digit[0],digit[1]);
                    flatten(digit[1],digit[2]);
                    auto& f=frame[digit[2]];
                    f.newPivot=frame[digit[1]].move(f.oldPivot);
                    f.x=unit({-.365,1.*s,.022*s});f.y=unit(cross(Z,f.x));f.z=cross(f.x,f.y);
                    continue;
                }
                for(int i:digit){
                    auto& f=frame[i];
                    const auto& p=frame[arm.hand];
                    f.newPivot=p.move(f.oldPivot);
                    f.x=p.x;f.y=p.y;f.z=p.z;
                }
            }
        }
    }
    pair<V,V> bind(const Pt& v,const Binding& bind)const{
        V p{},n{},axis{};V center{};
        for(int k=0;k<4;k++)if(bind.weight[k]){
            const auto& f=frame[bind.joint[k]];
            double w=bind.weight[k]/65535.;
            p+=f.move(v.p)*w;n+=f.rotate(v.n)*w;
            axis+=f.x*w;
            if(f.upperArm)center=f.oldPivot;
        }
        // Compensate volume loss at the deltoid when arms are lowered.
        if(center.y>0 && dot(axis,axis)<.99999){
            double d=pow(dot(axis,axis),-.83)-1;
            V radial=p-center;
            p+=V{radial.x,radial.y,0}*(d*smooth(48,74,abs(v.bind.x)));
        }
        return {p,unit(n)};
    }
};

// VRM 1.0. Metadata fields with no supplied value retain private defaults.
// End markers are ordinary glTF nodes outside the skin.
struct AvatarVRM {
    vector<int> human;
    vector<pair<int,int>> meshNodes;
    vector<Bone> tips;
    int hairEnd,leftEnd,rightEnd,hemEnd;
    // Keep finger geometry with the arm. A cached rest-pose bounding sphere
    // for each hand alone can fall outside the view when arms are lowered.
    void combineHands(){
        auto found=find_if(parts.begin(),parts.end(),[](auto& p){return stoi(p.name)==8;});
        auto& arm=*found;
        arm.name="08 / Neck shoulders arms and hands";
        auto isHand=[](auto& p){int id=stoi(p.name);return id==9||id==10;};
        for(auto& p:parts)if(isHand(p)){
            for(auto& [id,src]:p.primitives){
                auto& dst=arm.primitives.at(id);
                auto first=dst.pts.size();
                dst.pts.insert(dst.pts.end(),src.pts.begin(),src.pts.end());
                for(auto index:src.idx)dst.idx.push_back(first+index);
            }
        }
        parts.erase(remove_if(parts.begin(),parts.end(),isHand),parts.end());
    }
    void setup(const Skeleton& rig){
        combineHands();
        for(int i=0;i<rig.tail[0];i++)
            if(i!=rig.left.drop && i!=rig.right.drop)human.push_back(i);
        hairEnd=int(rig.joints.size());leftEnd=hairEnd+1;rightEnd=hairEnd+2;
        tips={{"HairTip",rig.tail[2],{0,405,-60}},
              {"LeftGemTip",rig.left.drop,{46.24,156,-6.8}},
              {"RightGemTip",rig.right.drop,{-46.24,156,-6.8}}};
        hemEnd=rightEnd+1;
        for(int j=0;j<8;j++){
            double a=tau*j/8.;
            tips.push_back({"HemTip"+to_string(j),rig.pleats[j][1],{158*sin(a),765,134*cos(a)}});
        }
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
            bool special=name=="seatDrape"||name=="wheelGrip"||name=="notice"||name=="delight"
                ||name=="smilingEyes"||name=="press"||name=="spoonHold";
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
        out<<R"("VRMC_vrm":{"specVersion":"1.0","meta":{"name":"水無瀬","version":"3.0","authors":["ざまぁドライブ"],)"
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
        out<<R"(]},"lookAt":{"offsetFromHeadBone":[0,0.063,0.072],"type":"expression",)"
             R"("rangeMapHorizontalInner":{"inputMaxValue":36,"outputScale":1},)"
             R"("rangeMapHorizontalOuter":{"inputMaxValue":36,"outputScale":1},)"
             R"("rangeMapVerticalUp":{"inputMaxValue":22,"outputScale":1},)"
             R"("rangeMapVerticalDown":{"inputMaxValue":24,"outputScale":1}},)"<<bindings()<<"}";
        return out.str();
    }
    string springs(const Skeleton& rig)const{
        ostringstream out;
        out<<R"("VRMC_springBone":{"specVersion":"1.0","colliders":[)";
        auto capsule=[&](int node,V a,V b,double radius){
            auto vec=[&](V p){
                V v=world(p)-world(rig.joints[node].p);
                out<<"["<<v.x<<","<<v.y<<","<<v.z<<"]";
            };
            out<<R"({"node":)"<<node<<R"(,"shape":{"capsule":{"offset":)";
            vec(a);out<<R"(,"tail":)";vec(b);out<<R"(,"radius":)"<<radius<<"}}}";
        };
        capsule(rig.upper,{0,204,7},{0,302,9},.078);
        out<<",";
        capsule(rig.waist,{0,303,8},{0,427,4},.076);
        // Virtual contact capsules on the thighs drive the corresponding
        // front and back panels. Align each contact with its pleat so that
        // the fabric is displaced forward rather than slipping sideways.
        for(int j=0;j<8;j++){
            double a=tau*j/8.,x=113*sin(a);
            double z=5+95*cos(a)-(cos(a)>0?101.5:-99.5);
            auto support=[&](int leg){
                out<<",";
                capsule(leg,{x,518,z},{x,769,z},.084);
            };
            if(j==2 || j==6){
                auto leg=j==2?rig.left:rig.right;
                out<<",";
                capsule(leg.thigh,rig.joints[leg.thigh].p,rig.joints[leg.knee].p,.052);
            }else{
                if(j<=4)support(rig.left.thigh);
                if(j==0 || j>=4)support(rig.right.thigh);
            }
        }
        out<<R"(],"colliderGroups":[{"name":"Back","colliders":[0,1]})";
        int index=2;
        for(int j=0;j<8;j++){
            out<<R"(,{"name":"Panel )"<<j<<R"(","colliders":[)"<<index++;
            if(j==0||j==4)out<<","<<index++;
            out<<"]}";
        }
        out<<R"(],"springs":[)";
        auto chain=[&](string name,vector<int> joints,double stiffness,double drag,double g,int group=-1){
            out<<R"({"name":")"<<name<<R"(","center":)"<<rig.hips<<R"(,"joints":[)";
            for(int j:joints){
                if(j!=joints.front())out<<",";
                out<<R"({"node":)"<<j;
                if(j!=joints.back()){
                    double radius=group<0?0:group==0?.019:(j==joints.front()?.057:.086);
                    out<<R"(,"stiffness":)"<<stiffness<<R"(,"dragForce":)"<<drag<<R"(,"hitRadius":)"<<radius
                       <<R"(,"gravityPower":)"<<g<<R"(,"gravityDir":[0,-1,0])";
                }
                out<<"}";
            }
            out<<"]";
            if(group>=0)out<<R"(,"colliderGroups":[)"<<group<<"]";
            out<<"}";
        };
        chain("Hair",{rig.tail[0],rig.tail[1],rig.tail[2],hairEnd},2.94,.61,.019,0);
        out<<",";
        chain("Left sapphire",{rig.left.drop,leftEnd},.43,.36,.35);
        out<<",";
        chain("Right sapphire",{rig.right.drop,rightEnd},.43,.36,.35);
        for(int j=0;j<8;j++){
            out<<",";
            chain("Skirt "+to_string(j),{rig.pleats[j][0],rig.pleats[j][1],hemEnd+j},4.12,.69,0.,1+j);
        }
        out<<"]}";
        return out.str();
    }
};
} // namespace atelier
