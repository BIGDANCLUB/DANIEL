#pragma once
#include "mesh.h"
namespace atelier {
// Joint pivots in the same drawing space as the surface construction.
// glTF node rotations are identity in the relaxed standing pose.
constexpr double sole=1234.,metres=1.80/(sole-10);
V world(V p){return V{p.x,sole-p.y,p.z}*metres;}
constexpr double wrist=465,axisY=270,axisZ=-8;
const array<double,4> knuckles={519.,523.,520.,515.};
const array<double,4> fingerZ={13.6,-.9,-15.,-28.};
const array<double,4> fingerLength={61.,65.,61.,50.};
V digitPoint(int i,int k){
    if(i==4)return vector<V>{{479,274,6},{497,281,23},{516,281,34},{531,279,38}}.at(k);
    double t=array<double,4>{0,.45,.75,1}.at(k);
    return {knuckles[i]+fingerLength[i]*t,269.+(i==3?1:0)+2.1*t*t,fingerZ[i]+(1.6-i)*1.2*t};
}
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
    int necklace,flap[2];
    Skeleton(){
        hips=add("hips",-1,{0,607,-2});
        waist=add("spine",hips,{0,480,-6});
        chest=add("chest",waist,{0,362,-9});
        upper=add("upperChest",chest,{0,288,-10});
        neck=add("neck",upper,{0,225,0});
        head=add("head",neck,{0,159,6});
        for(int s:{1,-1}){
            auto& arm=s>0?left:right;string a=s>0?"left":"right";
            arm.shoulder=add(a+"Shoulder",upper,{54.*s,247,-8});
            arm.arm=add(a+"UpperArm",arm.shoulder,{146.*s,axisY,axisZ});
            arm.elbow=add(a+"LowerArm",arm.arm,{306.*s,axisY,axisZ});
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
            arm.thigh=add(a+"UpperLeg",hips,{76.*s,614,57});
            arm.knee=add(a+"LowerLeg",arm.thigh,{98.*s,865,12});
            arm.ankle=add(a+"Foot",arm.knee,{111.*s,1166,-6});
            arm.toe=add(a+"Toes",arm.ankle,{147.*s,1211,79});
        }
        necklace=add("CurbChain",upper,{0,247,66});
        for(int s:{-1,1})flap[(s+1)/2]=add(s<0?"RightVent":"LeftVent",hips,{s*85.,513,-91});
    }
    Mix torso(double y)const{
        Mix b(hips);
        b.toward(waist,smooth(562,457,y)).toward(chest,smooth(481,355,y)).toward(upper,smooth(369,280,y));
        return b;
    }
    Mix weights(int id,const Pt& pt)const{
        V p=pt.bind;
        const auto& s=p.x>0?left:right;
        double x=abs(p.x),y=p.y,z=p.z;
        if(id<=7||id>=20)return Mix(head);
        if(id==8)return torso(y).toward(neck,smooth(245,199,y)).toward(head,smooth(207,151,y));
        if(id==9)return Mix(upper).toward(necklace,.46*smooth(42,22,x));
        if(id==10||id==11){
            Mix b=torso(y);
            b.toward(s.shoulder,smooth(65,139,x)*smooth(353,258,y));
            if(id==11)b.toward(s.arm,smooth(111,181,x)).toward(s.elbow,smooth(271,344,x));
            return b;
        }
        if(id==12||id==13){
            Mix b=Mix(s.elbow).toward(s.hand,smooth(462,475,x));
            if(id==13)return Mix(s.elbow);
            if(pt.digit>=0){
                for(int joint:s.fingers[pt.digit]){
                    double a=abs(joints[joint].p.x);
                    b.toward(joint,smooth(a-6.5,a+6.5,x));
                }
            }
            return b;
        }
        if(id==16)return Mix(hips);
        if(id==14||id==15){
            Mix b=torso(y);
            b.toward(s.shoulder,smooth(76,145,x)*smooth(366,254,y));
            if(id==14){
                double cap=smooth(127,199,x)*smooth(358,247,y);
                b.toward(s.arm,.88*cap);
                double front=smooth(-18,82,z);
                b.toward(s.thigh,smooth(535,672,y)*front);
            }
            if(id==14)b.toward(flap[p.x>0],.47*smooth(518,648,y)*smooth(0,-104,z)*smooth(0,59,x));
            return b;
        }
        if(id==17){
            double lateral=smooth(0,58,x);
            double join=smooth(683,737,y);
            double lap=smooth(566,709,y)*mix(lateral,1.,join);
            return Mix(hips).toward(s.thigh,lap)
                 .toward(s.knee,smooth(805,925,y)).toward(s.ankle,smooth(1113,1185,y));
        }
        if(id==18||id==19)return Mix(s.ankle).toward(s.toe,smooth(64,109,z)*smooth(1175,1209,y));
        throw runtime_error("Missing binding for mesh "+to_string(id));
    }
};
} // namespace atelier
