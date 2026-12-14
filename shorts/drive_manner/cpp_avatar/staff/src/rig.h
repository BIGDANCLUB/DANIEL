#pragma once
#include "mesh.h"
namespace atelier {
// Joint pivots in the same drawing space as the surface construction.
// glTF node rotations are identity in the relaxed standing pose.
constexpr double sole=1234.,metres=1.72/(sole-16);
V world(V p){return V{p.x,sole-p.y,p.z}*metres;}
constexpr double wrist=424,axisY=265,axisZ=-8;
const array<double,4> knuckles={519.,523.,520.,515.};
const array<double,4> fingerZ={13.6,-.9,-15.,-28.};
const array<double,4> fingerLength={61.,65.,61.,50.};
V rawDigitPoint(int i,int k){
    if(i==4)return vector<V>{{479,274,6},{497,281,23},{516,281,34},{531,279,38}}.at(k);
    double t=array<double,4>{0,.45,.75,1}.at(k);
    return {knuckles[i]+fingerLength[i]*t,269.+(i==3?1:0)+2.1*t*t,fingerZ[i]+(1.6-i)*1.2*t};
}
V handPoint(V p){
    return V{sgn(p.x)*wrist,axisY,axisZ}+
           mul(p-V{sgn(p.x)*465,270,axisZ},V{.98,.89,.93});
}
V digitPoint(int i,int k){return handPoint(rawDigitPoint(i,k));}
struct Bone { string name; int parent; V p; };
struct Side {
    int shoulder,arm,elbow,hand,thigh,knee,ankle,toe;
    array<array<int,3>,5> fingers;
};
struct Binding{
    array<uint8_t,4> joint{};
    array<uint16_t,4> weight{};
};
struct Mix {
    vector<pair<int,double>> w;
    Mix(int i){w.push_back({i,1});}
    Mix& toward(int j,double amount){
        amount=sat(amount);
        if(amount>0){
            for(auto& [k,v]:w)v*=1.-amount;
            w.push_back({j,amount});
        }
        return *this;
    }
    Binding pack()const{
        auto weights=w;
        sort(weights.begin(),weights.end(),[](auto a,auto b){return a.second>b.second;});
        if(weights.size()>4)weights.resize(4);
        double total=0;for(auto [j,v]:weights)total+=v;
        int slot=0,rest=65535;
        Binding b;
        for(auto [j,v]:weights){
            int k=int(lround(65535*v/total));
            if(!k)continue;
            b.joint[slot]=j;b.weight[slot]=k;
            slot++;rest-=k;
        }
        b.weight[0]+=rest;
        return b;
    }
};
struct Skeleton {
    vector<Bone> joints;
    int add(string name,int parent,V p){
        int index=joints.size();
        joints.push_back({name,parent,p});return index;
    }
    int hips,waist,chest,upper,neck,head;
    Side left,right;
    int tie[2];
    Skeleton(){
        hips=add("hips",-1,{0,561,-2});
        waist=add("spine",hips,{0,449,-6});
        chest=add("chest",waist,{0,349,-9});
        upper=add("upperChest",chest,{0,270,-10});
        neck=add("neck",upper,{0,209,0});
        head=add("head",neck,{0,141,3});
        for(int s:{1,-1}){
            auto& arm=s>0?left:right;string a=s>0?"left":"right";
            arm.shoulder=add(a+"Shoulder",upper,{41.*s,226,-8});
            arm.arm=add(a+"UpperArm",arm.shoulder,{115.*s,axisY,axisZ});
            arm.elbow=add(a+"LowerArm",arm.arm,{270.*s,axisY,axisZ});
            arm.hand=add(a+"Hand",arm.elbow,{wrist*s,axisY,axisZ});
            for(int i=0;i<5;i++){
                string digit=a+vector<string>{"Index","Middle","Ring","Little","Thumb"}[i];
                auto& chain=arm.fingers[i];
                for(int j=0;j<3;j++){
                    V p=digitPoint(i,j);p.x*=s;
                    string label=(j==2?"Distal":i==4?(j==0?"Metacarpal":"Proximal"):(j==0?"Proximal":"Intermediate"));
                    chain[j]=add(digit+label,j==0?arm.hand:chain[j-1],p);
                }
            }
            arm.thigh=add(a+"UpperLeg",hips,{59.*s,564,4});
            arm.knee=add(a+"LowerLeg",arm.thigh,{76.*s,862,8});
            arm.ankle=add(a+"Foot",arm.knee,{94.*s,1166,-6});
            arm.toe=add(a+"Toes",arm.ankle,{106.*s,1211,79});
        }
        for(int s:{-1,1})tie[(s+1)/2]=add(s<0?"RightTie":"LeftTie",hips,{s*6.,466,-82});
    }
    Mix torso(double y)const{
        Mix b(hips);
        b.toward(waist,smooth(534,445,y)).toward(chest,smooth(455,337,y)).toward(upper,smooth(350,269,y));
        return b;
    }
    Mix weights(int id,const Pt& pt)const{
        V p=pt.bind;
        const auto& s=p.x>0?left:right;
        double x=abs(p.x),y=p.y,z=p.z;
        if(id<=7||id>=20)return Mix(head);
        if(id==8)return torso(y).toward(neck,smooth(235,182,y)).toward(head,smooth(180,134,y));
        if(id==9 || id==10 || id==11){
            Mix b=torso(y);
            if(id!=9)b.toward(s.shoulder,smooth(53,110,x)*smooth(370,260,y));
            if(id==10)b.toward(s.arm,.64*smooth(87,141,x)*smooth(363,276,y));
            if(id==11)b.toward(s.arm,smooth(99,143,x)).toward(s.elbow,smooth(233,307,x));
            return b;
        }
        if(id==12){
            Mix b=Mix(s.elbow).toward(s.hand,smooth(413,433,x));
            if(pt.digit>=0){
                for(int joint:s.fingers[pt.digit]){
                    double a=abs(joints[joint].p.x);
                    b.toward(joint,smooth(a-6.5,a+6.5,x));
                }
            }
            return b;
        }
        if(id==13 || id==14 || id==15){
            Mix b=torso(y);
            if(id==13)b.toward(s.shoulder,smooth(53,110,x)*smooth(370,260,y));
            if(id==14){
                // Carry each side of the apron on its thigh; keep the centre continuous.
                double factor=smooth(497,655,y),side=.5+.5*smooth(0,53,x);
                int other=p.x>0?right.thigh:left.thigh;
                b.toward(other,(1-side)*factor/max(1e-8,1-side*factor)).toward(s.thigh,side*factor);
            }
            if(id==15)b.toward(tie[p.x>0],smooth(474,530,y));
            return b;
        }
        if(id==16)return torso(y);
        if(id==17){
            double lateral=smooth(0,49,x);
            double lap=smooth(503,659,y)*mix(lateral,1.,smooth(619,675,y));
            return torso(y).toward(s.thigh,lap)
                 .toward(s.knee,smooth(791,929,y)).toward(s.ankle,smooth(1113,1185,y));
        }
        if(id==18)return Mix(s.ankle).toward(s.toe,smooth(64,109,z)*smooth(1175,1209,y));
        throw runtime_error("Missing binding for mesh "+to_string(id));
    }
};
} // namespace atelier
