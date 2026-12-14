#pragma once
#include "face.h"
namespace atelier {
struct LipPose{
    double width,y,rise,open,round,thickness;
};
const map<string,LipPose> phonemes{
    {"",{7.96,143.45,.206,.022,1,.558}},
    {"aa",{9.27,142.77,.56,10.64,.641,.72}},
    {"ih",{10.43,142.78,.88,3.77,.73,.66}},
    {"ou",{4.51,142.45,.14,4.91,.557,.72}},
    {"ee",{10.18,142.68,1.26,6.58,.723,.6}},
    {"oh",{5.69,142.64,.19,9.62,.537,.65}},
    {"notice",{8.49,143.42,-1.43,.035,.992,.74}},
    {"delight",{10.48,143.76,3.07,.049,.885,.658}},
    {"press",{6.21,143.38,-.24,.008,1.3,.924}},
    {"happy",{10.02,143.51,2.68,.046,.82,.61}},
    {"angry",{7.86,143.26,-1.14,.05,1.1,.66}},
    {"sad",{7.52,143.27,-1.86,.046,1.1,.59}},
    {"relaxed",{7.,143.83,1.24,.04,.81,.56}},
    {"surprised",{4.92,142.74,.22,6.54,.52,.623}}
};
void makeMouth(){
    part("25 / Lips");
    vector<string> names;
    for(auto &k:phonemes)if(k.first!="")names.push_back(k.first);
    Bitmap map(512,256);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double t=(i+.5)*2/map.w-1,v=(j+.5)/map.h;
        V c=mix(rgb(0x562633),rgb(0xc35a5b),smooth(.15,1.,v));
        double tongue=.644+.254*sq(t);
        c=mix(c,rgb(0xff9f94),.9*smooth(tongue-.03,tongue+.025,v));
        c+=V{18,16,13}*bell(t,-.12,.33)*bell(v,.79,.11);
        double teeth=.233*(1-.84*sq(t));
        c=mix(c,mix(rgb(0xd7b8af),rgb(0xfff3e9),smooth(0,teeth,v)),smooth(teeth+.014,teeth-.015,v));
        map.set(i,j,c);
    }
    int interior=paint("Minase | mouth interior",map);
    auto at=[&](double u,double v,const string& key,int plane){
        const auto& f=phonemes.at(key);
        double t=2*u-1,x=t*f.width;
        double d=pow(max(0.,1-sq(t)),f.round);
        double open=d*f.open,mid=f.y-f.rise*sq(t)+.113*bell(t,0,.265);
        double y=mid-.302*open;
        double z=.378+.68*smooth(0,3.5,f.open)+.36*bell(f.width,4.62,1.26);
        V c;
        if(plane==0){
            y+=open*v;
            c=white;
        }else if(plane==2){
            double w=f.thickness*(.215+.83*pow(sin(pi*u),.38))*(.71+.64*abs(t));
            y+=w*(v-.51);
            c=mix(rgb(0x633732),rgb(0xffdcc5),.96*bell(t,0,.219));
            z+=.111;
        }else{
            y+=open+f.thickness*(v-.58)*.49*d;
            c=mix(rgb(0xa45350),rgb(0xffab97),.54*bell(t,0,.48));
            z+=.052;
        }
        return Pt({x,y,lipPlane(x,y)+z},c,u,v);
    };
    for(int i:{0,2,3})
        poseGrid(i==0?interior:detail,36,i==0?12:2,[&](double u,double v,const string& key){return at(u,v,key,i);},1,names);
}
} // atelier
