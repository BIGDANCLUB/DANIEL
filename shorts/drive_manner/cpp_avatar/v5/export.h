#pragma once
#include "../v3/glb.h"

namespace atelier::v5 {
// Reuse the v3 binary accessors, skin, morph bindings and take sampler. The new
// face drawings live alongside the v3 presets, under expressions.custom.
struct Writer : GLB {
    string avatarJSON(int thumb) const {
        // AvatarVRM already determines the bindings after compacting the meshes.
        // Classify the additional names as custom, retaining the original
        // preset and custom dictionaries and their override behaviour.
        string json = avatar.vrm(rig, thumb);
        for (string key : {"smile", "grin", "closedSmile", "openSmile", "worried", "scream"}) {
            auto pos = json.find("\"" + key + "\":{\"morphTargetBinds\":[");
            if (pos == string::npos)
                throw runtime_error("Missing expression " + key);
            auto end = json.find("]}", pos);
            if (end == string::npos || pos == 0 || json[pos - 1] != ',')
                throw runtime_error("Unexpected preset format for " + key);
            string entry = json.substr(pos, end + 1 - pos);
            json.erase(pos - 1, end + 3 - pos);
            if (key == "closedSmile" || key == "scream")
                entry += R"(,"overrideBlink":"blend")";
            if (key == "grin" || key == "openSmile" || key == "scream")
                entry += R"(,"overrideMouth":"blend")";
            const string heading = R"("custom":{)";
            auto custom = json.find(heading);
            if (custom == string::npos)
                throw runtime_error("Missing custom expressions");
            json.insert(custom + heading.size(), entry + "},");
        }
        return json;
    }
    void material(const Style &m, int faceTexture) {
        string index = to_string(m.texture);
        string tex = R"({"index":)" + index + "}";
        bool face = m.texture == faceTexture;
        bool satin = m.name == "Minase | raven satin";
        ostringstream s;
        s << R"({"name":")" << m.name << R"(","doubleSided":)" << (m.both ? "true" : "false")
          << R"(,"pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":1)";
        if (m.texture >= 0)
            s << R"(,"baseColorTexture":)" << tex;
        s << "}";
        // GLTFLoader uses KHR_materials_unlit. VRMLoaderPlugin removes that
        // fallback from MToon materials before constructing its shaders.
        if (m.name == "Minase | fine fringe")
            s << R"(,"alphaMode":"BLEND")";
        if (face)
            s << R"(,"emissiveFactor":[0.021,0.029,0.057])";
        if (m.name == "Minase | jaw outline") {
            s << R"(,"extensions":{"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                 R"("outlineWidthMode":"screenCoordinates","outlineWidthFactor":0.00127,)"
                 R"("outlineColorFactor":[0.139,0.05,0.038],"outlineLightingMixFactor":0})";
        } else
            s << R"(,"extensions":{"KHR_materials_unlit":{})";
        if (face) {
            s << R"(,"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                 R"("shadeColorFactor":[0.935,0.844,0.879],"shadeMultiplyTexture":)"
              << tex
              << R"(,"shadingShiftFactor":0.754,"shadingToonyFactor":0.948,"giEqualizationFactor":0.95,)"
                 R"("outlineWidthMode":"none"})";
        }
        if (satin) {
            s << R"(,"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                 R"("shadeColorFactor":[0.72,0.74,0.91],"shadeMultiplyTexture":)"
              << tex
              << R"(,"shadingShiftFactor":0.52,"shadingToonyFactor":0.925,"giEqualizationFactor":0.92,)"
                 R"("parametricRimColorFactor":[0.196,0.154,0.19],"rimLightingMixFactor":0.25,)"
                 R"("parametricRimFresnelPowerFactor":17.5,"parametricRimLiftFactor":-0.024,)"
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
        auto image = [&](const string &name, const vector<uint8_t> &data) {
            return images.add(R"({"name":")" + name + R"(","mimeType":"image/png","bufferView":)" +
                              to_string(view(data)) + "}");
        };
        for (auto &[name, data] : imgs)
            textures.add(R"({"source":)" + to_string(image(name, data)) + R"(,"sampler":0})");
        for (const auto &m : materials)
            material(m, faceTexture);
        ostringstream s;
        s << R"({"asset":{"version":"2.0","generator":"Minase Atelier / C++17 v5"},)"
             R"("extensionsUsed":["KHR_materials_unlit","VRMC_materials_mtoon")";
        if (vrm) {
            int thumb = image("Minase", Bitmap("v5/.tmp/thumb.png").png());
            s << R"(,"VRMC_vrm","VRMC_springBone"],"extensions":{)" << avatarJSON(thumb) << ","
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
        string file = vrm ? "out/minase_v5.vrm" : "out/minase_v5.glb";
        ofstream out(file, ios::binary);
        auto u32 = [&](uint32_t n) { out.write(reinterpret_cast<char *>(&n), 4); };
        u32(0x46546c67);
        u32(2);
        u32(28 + json.size() + bin.size());
        u32(json.size());
        u32(0x4e4f534a);
        out << json;
        u32(bin.size());
        u32(0x004e4942);
        out.write(reinterpret_cast<const char *>(bin.data()), bin.size());
        if (!out)
            throw runtime_error(file);
        cout << file << "   " << out.tellp() << " bytes   " << parts.size() << " parts\n"
             << vertices << " vertices   " << triangles << " triangles (" << lines << " contour triangles)\n";
    }
};
} // namespace atelier::v5
