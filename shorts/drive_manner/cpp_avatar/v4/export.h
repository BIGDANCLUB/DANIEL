#pragma once
#include "../v3/glb.h"

namespace atelier::v4 {
// Reuse the v3 binary accessors, skin, morph bindings and take sampler. Only
// the material definitions, thumbnail path and generator string change here.
struct Writer : GLB {
    void material(const Style& m, int faceTexture) {
        string index = to_string(m.texture);
        string tex = R"({"index":)" + index + "}";
        bool face = m.texture == faceTexture;
        ostringstream s;
        s << R"({"name":")" << m.name << R"(","doubleSided":)" << (m.both ? "true" : "false")
          << R"(,"pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":1)";
        if (m.texture >= 0)
            s << R"(,"baseColorTexture":)" << tex;
        s << "}";
        // GLTFLoader uses KHR_materials_unlit. VRMLoaderPlugin removes that
        // fallback from MToon materials before constructing its shaders.
        if (face)
            s << R"(,"emissiveFactor":[0.011,0.017,0.088])";
        if (m.name == "Minase | jaw outline") {
            s << R"(,"extensions":{"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                 R"("outlineWidthMode":"screenCoordinates","outlineWidthFactor":0.00127,)"
                 R"("outlineColorFactor":[0.139,0.05,0.038],"outlineLightingMixFactor":0})";
        } else
            s << R"(,"extensions":{"KHR_materials_unlit":{})";
        if (face) {
            s << R"(,"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                 R"("shadeColorFactor":[0.841,0.744,0.782],"shadeMultiplyTexture":)"
              << tex
              << R"(,"shadingShiftFactor":0.733,"shadingToonyFactor":0.994,"giEqualizationFactor":0.95,)"
                 R"("outlineWidthMode":"none"})";
        }
        s << "}}";
        mats.add(s.str());
    }

    void save(bool vrm, int faceTexture) {
        asVRM = vrm;
        if (vrm)
            avatar.setup(rig);
        else
            avatar.combineHands();
        pose.init(rig, true);
        idle.fk();
        driver.drive();
        cafe(eating, 1.1);
        eating.fk();
        armature();
        geometry();
        animation();
        auto image = [&](const string& name, const vector<uint8_t>& data) {
            return images.add(R"({"name":")" + name + R"(","mimeType":"image/png","bufferView":)" +
                              to_string(view(data)) + "}");
        };
        for (auto& [name, data] : imgs)
            textures.add(R"({"source":)" + to_string(image(name, data)) + R"(,"sampler":0})");
        for (const auto& m : materials)
            material(m, faceTexture);
        ostringstream s;
        s << R"({"asset":{"version":"2.0","generator":"Minase Atelier / C++17 v4"},)"
             R"("extensionsUsed":["KHR_materials_unlit","VRMC_materials_mtoon")";
        if (vrm) {
            int thumb = image("Minase", Bitmap("v4/.tmp/thumb.png").png());
            s << R"(,"VRMC_vrm","VRMC_springBone"],"extensions":{)" << avatar.vrm(rig, thumb) << ","
              << avatar.springs(rig) << R"(},"extras":{"minasePerformance":)" << vrmTakes << "},";
        } else
            s << R"(],"animations":)" << clips.str() << ",";
        align();
        s << R"("scene":0,"scenes":[{"name":"Minase","nodes":)" << roots.str() << R"(}],"nodes":)"
          << nodes.str() << R"(,"meshes":)" << meshes.str() << R"(,"skins":)" << skins.str()
          << R"(,"materials":)" << mats.str() << R"(,"textures":)" << textures.str() << R"(,"images":)"
          << images.str()
          << R"(,"samplers":[{"wrapS":33071,"wrapT":33071,"magFilter":9729,"minFilter":9987}])"
             R"(,"accessors":)"
          << accessors.str() << R"(,"bufferViews":)" << views.str() << R"(,"buffers":[{"byteLength":)"
          << bin.size() << "}]}";
        string json = s.str();
        while (json.size() % 4)
            json += ' ';
        string file = vrm ? "out/minase_v4.vrm" : "out/minase_v4.glb";
        ofstream out(file, ios::binary);
        auto u32 = [&](uint32_t n) { out.write(reinterpret_cast<char*>(&n), 4); };
        u32(0x46546c67);
        u32(2);
        u32(28 + json.size() + bin.size());
        u32(json.size());
        u32(0x4e4f534a);
        out << json;
        u32(bin.size());
        u32(0x004e4942);
        out.write(reinterpret_cast<const char*>(bin.data()), bin.size());
        if (!out)
            throw runtime_error(file);
        cout << file << "   " << out.tellp() << " bytes   " << parts.size() << " parts\n"
             << vertices << " vertices   " << triangles << " triangles (" << lines << " contour triangles)\n";
    }
};
} // namespace atelier::v4
