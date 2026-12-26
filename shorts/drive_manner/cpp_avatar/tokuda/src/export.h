#pragma once
#include "common.h"
namespace atelier::tokuda {
// Keep Kanamori's hierarchy, joint labels, binary accessors, compaction
// and morph encoding. Only the drafting grid and blend zones differ.
struct Model : GLB {
    void skeleton() {
        rig.joints.resize(rig.necklace);
        auto set = [&](int i, V p) { rig.joints[i].p = p; };
        set(rig.hips, {0, 947, 6});
        set(rig.waist, {0, 777, 8});
        set(rig.chest, {0, 621, 4});
        set(rig.upper, {0, 501, 0});
        set(rig.neck, {0, 413, 4});
        set(rig.head, {0, 308, 31});
        for (int s : {-1, 1}) {
            auto &a = s > 0 ? rig.left : rig.right;
            set(a.shoulder, {s * 59., 464, armZ});
            set(a.arm, {s * shoulderX, armY, armZ});
            set(a.elbow, {s * elbowX, armY, armZ});
            set(a.hand, {s * handX, armY, armZ});
            for (auto &finger : a.fingers)
                for (int j : finger)
                    set(j, handPoint(rig.joints[j].p));
            set(a.thigh, {s * 90., 956, 5});
            set(a.knee, {s * 85., 1337, 5});
            set(a.ankle, {s * 85., 1715, 5});
            set(a.toe, {s * 100., 1787, 146});
        }
    }
    Mix torso(double y) const {
        Mix b(rig.hips);
        return b.toward(rig.waist, smooth(922, 764, y))
            .toward(rig.chest, smooth(777, 612, y))
            .toward(rig.upper, smooth(633, 502, y));
    }
    Mix weight(int id, const Pt &pt) const {
        auto p = pt.bind;
        double x = abs(p.x), y = p.y;
        const Side &s = p.x > 0 ? rig.left : rig.right;
        if (id <= 7 || id >= 20)
            return Mix(rig.head);
        if (id == 8)
            return torso(y).toward(rig.neck, smooth(440, 386, y)).toward(rig.head, smooth(389, 314, y));
        if (id == 10 || id == 14 || id == 15) {
            auto b = torso(y);
            b.toward(s.shoulder, .27 * smooth(65, 147, x) * smooth(620, 505, y));
            if (id == 14) {
                double f = smooth(889, 1107, y) * .67;
                double near = smooth(-60, 60, x);
                b.toward(s.thigh, f * near / (1 - f * (1 - near)));
                b.toward(p.x > 0 ? rig.right.thigh : rig.left.thigh, f * (1 - near));
            }
            return b;
        }
        if (id == 11) {
            return Mix(rig.upper)
                .toward(s.shoulder, smooth(60, 135, x))
                .toward(s.arm, smooth(118, 216, x))
                .toward(s.elbow, smooth(361, 467, x));
        }
        if (id == 12) {
            Mix b = Mix(s.elbow).toward(s.hand, smooth(630, 660, x));
            if (pt.digit >= 0)
                for (int j : s.fingers.at(pt.digit)) {
                    double a = abs(rig.joints[j].p.x);
                    b.toward(j, smooth(a - 7, a + 7, x));
                }
            return b;
        }
        if (id == 16 || id == 17) {
            double f = smooth(895, 1040, y) * mix(smooth(0, 85, x), 1., smooth(967, 1058, y));
            return torso(y)
                .toward(s.thigh, f)
                .toward(s.knee, smooth(1240, 1421, y))
                .toward(s.ankle, smooth(1640, 1730, y));
        }
        if (id == 18 || id == 19)
            return Mix(s.ankle).toward(s.toe, smooth(88, 140, p.z) * smooth(1730, 1795, y));
        throw runtime_error("No skin for " + to_string(id));
    }
    // glb.h uses metres per source pixel for morph displacements, and
    // world() for armature positions. Rebase once before calling it.
    void save() {
        skeleton();
        for (auto &part : parts) {
            int id = stoi(part.name);
            for (auto &[mat, m] : part.primitives) {
                for (auto &v : m.pts)
                    v.p = rebase(v.p + (id >= 30 ? Y * floorY
                                                 : Z * (id < 8 || id >= 20 ? 16.
                                                        : id == 8          ? 16. * smooth(423, 323, v.p.y)
                                                                           : 0.)));
            }
            for (auto &k : expressions[id])
                for (auto &[mat, values] : k.offsets)
                    for (auto &[i, d] : values)
                        d *= px / metres;
        }
        const auto draftingJoints = rig.joints;
        for (auto &j : rig.joints)
            j.p = rebase(j.p);
        armature();
        rig.joints = draftingJoints;
        for (auto &part : parts) {
            JsonList primitives, keys;
            int id = stoi(part.name);
            for (auto &[mat, m] : part.primitives) {
                compact(id, mat, m);
                if (m.idx.empty())
                    continue;
                vector<float> pos, norm, uv;
                vector<uint16_t> color, weights;
                vector<uint8_t> joints;
                V lo{10, 10, 10}, hi = -lo;
                for (const auto &v : m.pts) {
                    const auto b = weight(id, v).pack();
                    joints.insert(joints.end(), b.joint.begin(), b.joint.end());
                    weights.insert(weights.end(), b.weight.begin(), b.weight.end());
                    V p = world(v.p);
                    if (!isfinite(p.x + p.y + p.z + len(v.n) + len(v.c) + v.u + v.v))
                        throw runtime_error(part.name);
                    lo = {min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)};
                    hi = {max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)};
                    pos.insert(pos.end(), {float(p.x), float(p.y), float(p.z)});
                    norm.insert(norm.end(), {float(v.n.x), float(-v.n.y), float(v.n.z)});
                    for (double c : {v.c.x, v.c.y, v.c.z, 255.})
                        color.push_back(lround(linear(c) * 65535));
                    if (materials.at(mat).texture >= 0)
                        uv.insert(uv.end(), {float(v.u), float(v.v)});
                }
                for (size_t i = 1; i < m.idx.size(); i += 3)
                    swap(m.idx[i], m.idx[i + 1]);
                int n = m.pts.size(), indices = m.idx.size();
                vertices += n;
                triangles += indices / 3;
                int ii = n > 65535 ? acc(view(m.idx, 34963), 5125, indices, "SCALAR")
                                   : acc(view(vector<uint16_t>(m.idx.begin(), m.idx.end()), 34963), 5123,
                                         indices, "SCALAR");
                string normalized = R"(,"normalized":true)";
                ostringstream o;
                o << R"({"attributes":{"POSITION":)"
                  << acc(view(pos, 34962), 5126, n, "VEC3",
                         ",\"min\":" + numbers(lo) + ",\"max\":" + numbers(hi))
                  << R"(,"NORMAL":)" << acc(view(norm, 34962), 5126, n, "VEC3") << R"(,"COLOR_0":)"
                  << acc(view(color, 34962), 5123, n, "VEC4", normalized);
                if (id < 30)
                    o << R"(,"JOINTS_0":)" << acc(view(joints, 34962), 5121, n, "VEC4") << R"(,"WEIGHTS_0":)"
                      << acc(view(weights, 34962), 5123, n, "VEC4", normalized);
                if (!uv.empty())
                    o << R"(,"TEXCOORD_0":)" << acc(view(uv, 34962), 5126, n, "VEC2");
                o << R"(},"indices":)" << ii << R"(,"material":)" << mat << targets(id, mat, n) << "}";
                primitives.add(o.str());
            }
            for (auto &t : expressions[id])
                keys.add("\"" + t.name + "\"");
            if (id >= 30)
                part.name = part.name.substr(5);
            string title = "\"name\":\"" + part.name + "\"";
            int mesh = meshes.add("{" + title + ",\"primitives\":" + primitives.str() +
                                  ",\"extras\":{\"targetNames\":" + keys.str() + "}}");
            roots.add(to_string(nodes.add(
                "{" + title + (id >= 30 ? ",\"scale\":[0,0,0],\"mesh\":" : ",\"skin\":0,\"mesh\":") +
                to_string(mesh) + "}")));
        }
        for (auto &[name, data] : imgs)
            images.add("{\"name\":\"" + name +
                       "\",\"mimeType\":\"image/png\",\"bufferView\":" + to_string(view(data)) + "}");
        for (auto &m : materials)
            mats.add("{\"name\":\"" + m.name + "\",\"texture\":" + to_string(m.texture) +
                     ",\"doubleSided\":" + (m.both ? "true" : "false") + "}");
        align();
        ofstream data(".tmp/geometry.bin", ios::binary), doc(".tmp/geometry.json");
        data.write(reinterpret_cast<const char *>(bin.data()), bin.size());
        doc << R"({"buffers":[{"byteLength":)" << bin.size() << R"(}],"bufferViews":)" << views.str()
            << R"(,"accessors":)" << accessors.str() << R"(,"meshes":)" << meshes.str() << R"(,"skins":)"
            << skins.str() << R"(,"nodes":)" << nodes.str() << R"(,"materials":)" << mats.str()
            << R"(,"images":)" << images.str() << R"(,"scenes":[{"nodes":)" << roots.str() << "}]}";
        if (!data || !doc)
            throw runtime_error("Failed to export geometry");
        cout << parts.size() << " meshes, " << vertices << " vertices, " << triangles << " triangles\n";
    }
    static V rebase(V p) { return V{0, sole, 0} + (p - Y * floorY) * (px / metres); }
};
} // namespace atelier::tokuda
