#pragma once
#include "pose.h"
namespace atelier {
struct OfficerVRM : AvatarVRM {
    void setup(const Skeleton &rig) {
        for (int i = 0; i < int(rig.joints.size()); ++i)
            human.push_back(i);
    }
    string vrm(const Skeleton &rig, int thumb) const {
        ostringstream out;
        out << R"("VRMC_vrm":{"specVersion":"1.0","meta":{"name":"交通隊の巡査部長","version":"1.0","authors":["ざまぁドライブ"],)"
               R"("licenseUrl":"https://vrm.dev/licenses/1.0/","avatarPermission":"onlyAuthor","commercialUsage":"personalProfit",)"
               R"("allowRedistribution":false,"thumbnailImage":)"
            << thumb << "},";
        out << R"("humanoid":{"humanBones":{)";
        for (int i : human) {
            if (i != human.front())
                out << ",";
            out << '"' << rig.joints[i].name << R"(":{"node":)" << i << "}";
        }
        out << R"(}},"firstPerson":{"meshAnnotations":[)";
        for (auto [id, node] : meshNodes) {
            if (node != meshNodes.front().second)
                out << ",";
            out << R"({"node":)" << node << R"(,"type":")"
                << ((id <= 7 || id >= 20) ? "thirdPersonOnly" : "both") << R"("})";
        }
        out << R"(]},"lookAt":{"offsetFromHeadBone":[0,0.051,0.086],"type":"expression",)"
               R"("rangeMapHorizontalInner":{"inputMaxValue":36,"outputScale":1},)"
               R"("rangeMapHorizontalOuter":{"inputMaxValue":36,"outputScale":1},)"
               R"("rangeMapVerticalUp":{"inputMaxValue":22,"outputScale":1},)"
               R"("rangeMapVerticalDown":{"inputMaxValue":24,"outputScale":1}},)"
            << bindings() << "}";
        return out.str();
    }
};
} // namespace atelier
