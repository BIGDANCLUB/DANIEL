#pragma once
#include "pose.h"
namespace atelier {
struct Take {string name,line;int frames;};
const vector<Take> takes={{"Stand","立ち姿",30}};
void act(Pose& p,const Take&,double){p.fk();}
}
