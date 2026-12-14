#pragma once
#include "mesh.h"
namespace atelier {
// Joint pivots in the same drawing space as the surface construction.
// glTF node rotations are identity in the relaxed standing pose.
V world(V p){return V{p.x,1014.7375-p.y,p.z}*(1.68/1006.);}
struct Bone { string name; int parent; V p; };
struct Side {
    int shoulder,arm,elbow,hand,thigh,knee,ankle,toe,drop;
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
    int tail[3],pleats[8][2];
    Side left,right;
    Skeleton(){
        hips=add("hips",-1,{0,438,4});
        waist=add("spine",hips,{0,362,10});
        chest=add("chest",waist,{0,300,1});
        upper=add("upperChest",chest,{0,243,-5});
        neck=add("neck",upper,{0,194,-6});
        head=add("head",neck,{0,146,-4});
        for(int s:{1,-1}){
            auto& arm=s>0?left:right;string a=s>0?"left":"right";
            arm.shoulder=add(a+"Shoulder",upper,{25.*s,202,-8});
            arm.arm=add(a+"UpperArm",arm.shoulder,{70.*s,226,-10});
            arm.elbow=add(a+"LowerArm",arm.arm,{93.*s,350,-5});
            arm.hand=add(a+"Hand",arm.elbow,{138.*s,479,13});
            for(int i=0;i<5;i++){
                string digit=a+vector<string>{"Index","Middle","Ring","Little","Thumb"}[i];
                auto& chain=arm.fingers[i];
                double x=vector<double>{149.7,154.8,157.3,156.35,138.2}[i];
                double z=29.7-8.18*i;
                bool thumb=i==4;
                chain[0]=add(digit+(thumb?"Metacarpal":"Proximal"),arm.hand,thumb?V{x*s,505,21}:V{x*s,527,z});
                chain[1]=add(digit+(thumb?"Proximal":"Intermediate"),chain[0],thumb?V{137.*s,521,27}:V{(x-.28)*s,546.-(i==3?3:0),z+.5});
                double h=vector<double>{555.7,562.2,558.7,550.7,536.8}[i];
                chain[2]=add(digit+"Distal",chain[1],thumb?V{136.7*s,h,30.1}:V{(x-4.95)*s,h,z+.8+.8*i});
            }
            arm.thigh=add(a+"UpperLeg",hips,{34.*s,442,5});
            arm.knee=add(a+"LowerLeg",arm.thigh,{54.*s,717,6});
            arm.ankle=add(a+"Foot",arm.knee,{58.*s,942,-3});
            arm.toe=add(a+"Toes",arm.ankle,{60.*s,996,48});
            arm.drop=add(a+"Pendant",head,{46.24*s,129.58,-6.8});
        }
        // The long hair below the nape should follow the back when the
        // head turns. Blend the crown into this chain through the neck.
        tail[0]=add("HairNape",upper,{0,145,-49});
        tail[1]=add("HairMid",tail[0],{0,223,-56});
        tail[2]=add("HairEnds",tail[1],{0,321,-61});
        for(int i=0;i<8;i++){
            double a=tau*i/8.;
            pleats[i][0]=add("Skirt"+to_string(i),hips,{53*sin(a),393,13+50*cos(a)});
            pleats[i][1]=add("Skirt"+to_string(i)+"Hem",pleats[i][0],{113*sin(a),593,5+95*cos(a)});
        }
    }
    Mix torso(double y)const{
        Mix b(hips);b.toward(waist,smooth(421,337,y)).toward(chest,smooth(346,276,y))
            .toward(upper,smooth(281,223,y)).toward(neck,smooth(205,176,y)).toward(head,smooth(168,135,y));
        return b;
    }
    Mix weights(int id,const Pt& pt)const{
        V p=pt.bind;
        const auto& s=p.x>0?left:right;
        double x=abs(p.x),y=p.y;
        if(id==8 && pt.digit>=0)id=p.x>0?10:9;
        switch(id){
            case 20:case 21:case 22:case 23:case 24:case 25:
            case 1:case 2:case 7:return Mix(head);
            case 3:return Mix(head).toward(s.drop,smooth(129,135,y));
            case 4:case 5:case 6:{
                if(y<99 || (p.z>0 && y<155))return Mix(head);
                return Mix(head).toward(neck,.68*smooth(146,220,y)).toward(tail[0],smooth(151,228,y))
                      .toward(tail[1],smooth(196,275,y)).toward(tail[2],smooth(270,367,y));
            }
            case 8:{
                Mix b=torso(y);
                b.toward(s.shoulder,smooth(21,59,x)*smooth(180,211,y));
                double cap=smooth(195,250,y)*smooth(26,57,x);
                b.toward(s.arm,max(cap,smooth(53,92,x)*smooth(192,233,y)));
                if(y>253)b=Mix(s.arm);
                b.toward(s.elbow,smooth(325,378,y));
                b.toward(s.hand,smooth(462,495,y));
                return b;
            }
            case 9:case 10:{
                Mix b(s.hand);
                for(int joint:s.fingers.at(pt.digit)){
                    double center=joints[joint].p.y;
                    b.toward(joint,smooth(center-5,center+5,y));
                }
                return b;
            }
            case 11:case 12:case 13:return torso(y);
            case 14:case 15:return Mix(hips).toward(waist,.695);
            case 16:{
                double a=atan2(p.x,p.z-13*smooth(665,371,y))*8/tau+8.;
                int i=int(floor(a))%8,j=(i+1)%8;
                double u=a-floor(a),t=smooth(392,493,y),v=smooth(521,682,y);
                Mix b(hips);
                b.w={{hips,1-t},{pleats[i][0],t*(1-u)*(1-v)},{pleats[j][0],t*u*(1-v)},
                        {pleats[i][1],t*(1-u)*v},{pleats[j][1],t*u*v}};
                return b;
            }
            case 17:case 18:case 19:
                return Mix(s.thigh).toward(s.knee,smooth(673,758,y)).toward(s.ankle,smooth(902,959,y))
                       .toward(s.toe,smooth(33,64,p.z)*smooth(966,991,y));
        }
        throw runtime_error("part without skin weights");
    }
};
} // namespace atelier
