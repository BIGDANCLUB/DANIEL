#pragma once
#include "../../kanamori/src/glb.h"
#include "../../kanamori/v2/face.h"

namespace atelier::v2 {
// The same MToon ramp and fallback as Minase v4. Keep the lens' BLEND
// material and all binding/skin data from Kanamori's own writer.
struct Writer : GLB {
    string material(int id) const {
        const auto& m = materials.at(id);
        string tex = R"({"index":)" + to_string(m.texture) + "}";
        ostringstream s;
        s << R"({"name":")" << m.name << R"(",)";
        if (m.opacity < 1)
            s << R"("alphaMode":"BLEND",)";
        s << R"("pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":1)";
        if (m.texture >= 0)
            s << R"(,"baseColorTexture":)" << tex;
        if (m.opacity < 1)
            s << R"(,"baseColorFactor":[1,1,1,)" << m.opacity << "]";
        s << R"(},"doubleSided":)" << (m.both ? "true" : "false");
        if (id == jawGuide)
            return s.str() + R"(,"extensions":{"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                             R"("outlineWidthMode":"screenCoordinates","outlineWidthFactor":0.00127,)"
                             R"("outlineColorFactor":[0.139,0.05,0.038],"outlineLightingMixFactor":0}}})";
        if (id == complexion)
            s << R"(,"emissiveFactor":[0.018,0.019,0.089],"emissiveTexture":)" << tex;
        s << R"(,"extensions":{"KHR_materials_unlit":{})";
        if (id == complexion)
            s << R"(,"VRMC_materials_mtoon":{"specVersion":"1.0",)"
                 R"("shadeColorFactor":[0.705,0.525,0.579],"shadeMultiplyTexture":)"
              << tex
              << R"(,"shadingShiftFactor":0.56,"shadingToonyFactor":0.86,"giEqualizationFactor":0.95,)"
                 R"("outlineWidthMode":"none"})";
        return s.str() + "}}";
    }

    void save(bool vrm) {
        if (vrm)
            avatar.setup(rig);
        armature();
        geometry();
        auto image = [&](const string& name, const vector<uint8_t>& data) {
            return images.add(R"({"name":")" + name + R"(","mimeType":"image/png","bufferView":)" +
                              to_string(view(data)) + "}");
        };
        for (auto& [name, data] : imgs)
            textures.add(R"({"source":)" + to_string(image(name, data)) + R"(,"sampler":0})");
        for (int i = 0; i < int(materials.size()); i++)
            mats.add(material(i));
        ostringstream s;
        s << R"({"asset":{"version":"2.0","generator":"Kanamori Atelier / C++17 v3"},)"
             R"("extensionsUsed":["KHR_materials_unlit","VRMC_materials_mtoon")";
        if (vrm) {
            int thumb = image("Kanamori", Bitmap("thumb.png").png());
            s << R"(,"VRMC_vrm","VRMC_springBone"],"extensions":{)" << avatar.vrm(rig, thumb) << ","
              << avatar.springs(rig) << "},";
        } else
            s << "],";
        align();
        s << R"("scene":0,"scenes":[{"name":"Kanamori","nodes":)" << roots.str() << R"(}],"nodes":)"
          << nodes.str() << R"(,"meshes":)" << meshes.str() << R"(,"skins":)" << skins.str()
          << R"(,"materials":)" << mats.str() << R"(,"textures":)" << textures.str() << R"(,"images":)"
          << images.str()
          << R"(,"samplers":[{"wrapS":10497,"wrapT":10497,"magFilter":9729,"minFilter":9987}],)"
          << R"("accessors":)" << accessors.str() << R"(,"bufferViews":)" << views.str()
          << R"(,"buffers":[{"byteLength":)" << bin.size() << "}]}";
        string json = s.str();
        while (json.size() % 4)
            json += ' ';
        string file = vrm ? "out/kanamori_v3.vrm" : "out/kanamori_v3.glb";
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
} // namespace atelier::v2
