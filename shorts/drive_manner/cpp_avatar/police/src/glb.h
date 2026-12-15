#pragma once
#include "rig.h"
#include "acting.h"

namespace atelier {
struct JsonList {
    vector<string> items;
    int add(string s) {
        items.push_back(s);
        return int(items.size()) - 1;
    }
    string str() {
        string s = "[";
        for (size_t i = 0; i < items.size(); i++) {
            if (i)
                s += ",";
            s += items[i];
        }
        return s + "]";
    }
};
string numbers(V p) {
    ostringstream s;
    s << setprecision(10) << "[" << float(p.x) << "," << float(p.y) << "," << float(p.z) << "]";
    return s.str();
}
double linear(double srgb) {
    double x = sat(srgb / 255.0);
    return x <= .04045 ? x / 12.92 : pow((x + .055) / 1.055, 2.4);
}
struct GLB {
    vector<uint8_t> bin;
    JsonList views, accessors, meshes, mats, nodes, roots, images, textures;
    int triangles = 0, vertices = 0, lines = 0;
    void align() {
        while (bin.size() % 4)
            bin.push_back(0);
    }
    template <class T> int view(const vector<T> &v, int target = 0) {
        align();
        int offset = bin.size(), bytes = sizeof(T) * v.size();
        auto ptr = reinterpret_cast<const uint8_t *>(v.data());
        bin.insert(bin.end(), ptr, ptr + bytes);
        return views.add("{\"buffer\":0,\"byteOffset\":" + to_string(offset) + ",\"byteLength\":" +
                         to_string(bytes) + (target ? ",\"target\":" + to_string(target) : "") + "}");
    }
    int acc(int bv, int component, int count, string type, string rest = "") {
        return accessors.add("{\"bufferView\":" + to_string(bv) +
                             ",\"componentType\":" + to_string(component) + ",\"count\":" + to_string(count) +
                             ",\"type\":\"" + type + "\"" + rest + "}");
    }
    // The last two helper joints of the staff rig are for the apron ties.
    struct PatrolRig : Skeleton {
        PatrolRig() { joints.resize(tie[0]); }
    } rig;
    bool asVRM = false;
    OfficerVRM avatar;
    Pose idle{rig};
#include "tracks.inc"
    JsonList skins;
    void armature() {
        JsonList joints;
        vector<float> ibm;
        int n = rig.joints.size();
        for (int i = 0; i < n; i++) {
            auto &bone = rig.joints[i];
            JsonList children;
            for (int j = i + 1; j < n; j++)
                if (rig.joints[j].parent == i)
                    children.add(to_string(j));
            for (int j = 0; j < int(avatar.tips.size()); j++)
                if (avatar.tips[j].parent == i)
                    children.add(to_string(n + j));
            V p = world(bone.p);
            V local = bone.parent < 0 ? p : p - world(rig.joints[bone.parent].p);
            if (bone.parent < 0)
                roots.add(to_string(i));
            string branch = children.items.empty() ? "" : ",\"children\":" + children.str();
            string rotation;
            if (!asVRM) {
                auto a = idle.local[i].norm().gltf();
                rotation = ",\"rotation\":" + floats(vector<float>(a.begin(), a.end()));
            }
            nodes.add("{\"name\":\"" + bone.name + "\",\"translation\":" + numbers(local) + rotation +
                      branch + "}");
            joints.add(to_string(i));
            ibm.insert(ibm.end(),
                       {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, float(-p.x), float(-p.y), float(-p.z), 1});
        }
        for (const auto &tip : avatar.tips) {
            V local = world(tip.p) - world(rig.joints[tip.parent].p);
            nodes.add(R"({"name":")" + tip.name + R"(","translation":)" + numbers(local) + "}");
        }
        int m = acc(view(ibm), 5126, n, "MAT4");
        skins.add("{\"name\":\"Patrol\",\"skeleton\":0,\"joints\":" + joints.str() +
                  ",\"inverseBindMatrices\":" + to_string(m) + "}");
        cout << n << " joints   ";
    }

    string targets(int id, int mat, int n) {
        JsonList all;
        for (auto &target : expressions[id]) {
            vector<float> data;
            V low{1, 1, 1}, high = -low;
            const auto &delta = target.offsets[mat];
            for (int i = 0; i < n; i++) {
                auto it = delta.find(i);
                V v = it == delta.end() ? V{} : it->second;
                v = V{v.x, -v.y, v.z} * metres;
                low = {min(low.x, v.x), min(low.y, v.y), min(low.z, v.z)};
                high = {max(high.x, v.x), max(high.y, v.y), max(high.z, v.z)};
                data.insert(data.end(), {float(v.x), float(v.y), float(v.z)});
            }
            int p = acc(view(data, 34962), 5126, n, "VEC3",
                        ",\"min\":" + numbers(low) + ",\"max\":" + numbers(high));
            all.add("{\"POSITION\":" + to_string(p) + "}");
        }
        return all.items.empty() ? "" : ",\"targets\":" + all.str();
    }
    // A taper can collapse its last row of samples to a single point.
    // Remove its empty triangles, then use one index map for both the
    // neutral mesh and every matching expression displacement.
    void compact(int id, int material, Mesh &mesh) {
        vector<unsigned> indices;
        vector<int> remap(mesh.pts.size(), -1);
        auto convert = [](V p) {
            auto v = world(p);
            return V{float(v.x), float(v.y), float(v.z)};
        };
        for (size_t i = 0; i < mesh.idx.size(); i += 3) {
            auto a = mesh.idx[i], b = mesh.idx[i + 1], c = mesh.idx[i + 2];
            V p = convert(mesh.pts[a].p), q = convert(mesh.pts[b].p), r = convert(mesh.pts[c].p);
            if (len(cross(q - p, r - p)) == 0.)
                continue;
            for (auto k : {a, b, c}) {
                remap[k] = 0;
                indices.push_back(k);
            }
        }
        int n = 0;
        for (size_t j = 0; j < remap.size(); j++)
            if (remap[j] != -1) {
                remap[j] = n;
                mesh.pts[n++] = mesh.pts[j];
            }
        for (auto &key : expressions[id]) {
            auto &offsets = key.offsets[material];
            map<int, V> updated;
            for (auto &[i, v] : offsets)
                if (remap[i] != -1)
                    updated.emplace(remap[i], v);
            offsets.swap(updated);
        }
        mesh.pts.resize(n);
        for (auto &k : indices)
            k = remap[k];
        mesh.idx.swap(indices);
    }
    void geometry() {
        for (auto &part : parts) {
            JsonList primitives;
            for (auto &[mat, m] : part.primitives) {
                auto &style = materials.at(mat);
                if (m.idx.empty())
                    continue;
                vector<float> pos, norm, uv;
                vector<uint16_t> col, weights;
                vector<uint8_t> joints;
                int id = stoi(part.name);
                compact(id, mat, m);
                V lo{100, 100, 100}, hi = -lo;
                for (auto &a : m.pts) {
                    Binding b = rig.weights(id, a).pack();
                    V position = a.p, normal = a.n;
                    V p = world(position);
                    joints.insert(joints.end(), b.joint.begin(), b.joint.end());
                    weights.insert(weights.end(), b.weight.begin(), b.weight.end());
                    if (!isfinite(p.x + p.y + p.z + normal.x + normal.y + normal.z + a.c.x + a.c.y + a.c.z +
                                  a.u + a.v))
                        throw runtime_error(part.name);
                    lo = {min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)};
                    hi = {max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)};
                    pos.insert(pos.end(), {float(p.x), float(p.y), float(p.z)});
                    norm.insert(norm.end(), {float(normal.x), float(-normal.y), float(normal.z)});
                    for (double f : {a.c.x, a.c.y, a.c.z})
                        col.push_back(lround(linear(f) * 65535));
                    col.push_back(65535);
                    if (style.texture >= 0)
                        uv.insert(uv.end(), {float(a.u), float(a.v)});
                }
                vector<unsigned> indices = m.idx;
                for (size_t k = 0; k < indices.size(); k += 3)
                    swap(indices[k + 1], indices[k + 2]);
                int n = m.pts.size(), ii;
                vertices += n;
                triangles += indices.size() / 3;
                if (mat == ink)
                    lines += indices.size() / 3;
                if (n < 65535) {
                    vector<uint16_t> small(indices.begin(), indices.end());
                    ii = acc(view(small, 34963), 5123, small.size(), "SCALAR");
                } else
                    ii = acc(view(indices, 34963), 5125, indices.size(), "SCALAR");
                int pp = acc(view(pos, 34962), 5126, n, "VEC3",
                             ",\"min\":" + numbers(lo) + ",\"max\":" + numbers(hi));
                int nn = acc(view(norm, 34962), 5126, n, "VEC3");
                int cc = acc(view(col, 34962), 5123, n, "VEC4", ",\"normalized\":true");
                int ji = acc(view(joints, 34962), 5121, n, "VEC4");
                int we = acc(view(weights, 34962), 5123, n, "VEC4", ",\"normalized\":true");
                string bind = ",\"JOINTS_0\":" + to_string(ji) + ",\"WEIGHTS_0\":" + to_string(we);
                string tex =
                    uv.empty() ? "" : ",\"TEXCOORD_0\":" + to_string(acc(view(uv, 34962), 5126, n, "VEC2"));
                primitives.add("{\"attributes\":{\"POSITION\":" + to_string(pp) +
                               ",\"NORMAL\":" + to_string(nn) + ",\"COLOR_0\":" + to_string(cc) + bind + tex +
                               "},\"indices\":" + to_string(ii) + ",\"material\":" + to_string(mat) +
                               targets(id, mat, n) + "}");
            }
            int pid = stoi(part.name);
            avatar.meshNodes.push_back({pid, int(nodes.items.size())});
            JsonList names, weights;
            for (auto &target : expressions[pid]) {
                names.add("\"" + target.name + "\"");
                weights.add("0");
            }
            string morph = names.items.empty() ? ""
                                               : ",\"weights\":" + weights.str() +
                                                     ",\"extras\":{\"targetNames\":" + names.str() + "}";
            int mi = meshes.add("{\"name\":\"" + part.name + "\",\"primitives\":" + primitives.str() + morph +
                                "}");
            roots.add(to_string(
                nodes.add("{\"name\":\"" + part.name + "\",\"skin\":0,\"mesh\":" + to_string(mi) + "}")));
        }
    }
    void write(string file, bool vrm = false) {
        asVRM = vrm;
        if (vrm)
            avatar.setup(rig);
        idle.fk();
        armature();
        geometry();
        animation();
        for (auto &[name, data] : imgs) {
            int id = images.add("{\"name\":\"" + name + "\",\"mimeType\":\"image/png\",\"bufferView\":" +
                                to_string(view(data)) + "}");
            textures.add("{\"source\":" + to_string(id) + ",\"sampler\":0}");
        }
        for (auto &m : materials) {
            string tex =
                m.texture < 0 ? "" : ",\"baseColorTexture\":{\"index\":" + to_string(m.texture) + "}";
            mats.add("{\"name\":\"" + m.name +
                     "\",\"pbrMetallicRoughness\":{\"metallicFactor\":0,\"roughnessFactor\":1" + tex +
                     "},\"doubleSided\":" + (m.both ? "true" : "false") +
                     ",\"extensions\":{\"KHR_materials_unlit\":{}}}");
        }
        string extensionList = R"("KHR_materials_unlit")", extensions;
        if (vrm) {
            auto picture = Bitmap(".tmp/thumb.png").png();
            int thumb = images.add(R"({"name":"Patrol","mimeType":"image/png","bufferView":)" +
                                   to_string(view(picture)) + "}");
            extensionList += R"(,"VRMC_vrm")";
            extensions = R"("extensions":{)" + avatar.vrm(rig, thumb) + "},";
        }
        if (vrm)
            extensions += R"("extras":{"policePerformance":)" + vrmTakes + "},";
        else
            extensions += R"("animations":)" + clips.str() + ",";
        align();
        string json =
            R"({"asset":{"version":"2.0","generator":"Haakari Atelier / C++17 v1"},"extensionsUsed":[)" +
            extensionList + "]," + extensions +
            R"("scene":0,)"
            "\"scenes\":[{\"name\":\"Patrol\",\"nodes\":" +
            roots.str() + "}],\"nodes\":" + nodes.str() + ",\"meshes\":" + meshes.str() +
            ",\"skins\":" + skins.str() + ",\"materials\":" + mats.str() + ",\"textures\":" + textures.str() +
            ",\"images\":" + images.str() +
            ",\"samplers\":[{\"wrapS\":33071,\"wrapT\":33071,\"magFilter\":9729,\"minFilter\":9987}]" +
            ",\"accessors\":" + accessors.str() + ",\"bufferViews\":" + views.str() +
            ",\"buffers\":[{\"byteLength\":" + to_string(bin.size()) + "}]}";
        while (json.size() % 4)
            json += ' ';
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
} // namespace atelier
