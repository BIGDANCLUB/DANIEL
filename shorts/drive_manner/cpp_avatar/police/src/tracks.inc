JsonList clips;
string vrmTakes;
static string floats(const vector<float> &data) {
    ostringstream out;
    out << setprecision(7) << "[";
    for (size_t i = 0; i < data.size(); i++) {
        if (i)
            out << ",";
        out << data[i];
    }
    out << "]";
    return out.str();
}
static bool constant(const vector<float> &data, int width) {
    for (int i = width; i < int(data.size()); i++)
        if (abs(data[i] - data[i % width]) > 1.e-7)
            return false;
    return true;
}
void animation() {
    int slot = nodes.add(R"({"name":"TabletMount"})");
    roots.add(to_string(slot));
    ostringstream stage;
    stage << R"({"fps":30,"takes":{)";
    for (auto &take : takes) {
        if (&take != &takes[0])
            stage << ",";
        stage << '"' << take.name << R"(":{"line":")" << take.line << R"(","frames":)" << take.frames
              << R"(,"tracks":[)";
        vector<float> time, root, tablet;
        vector<vector<float>> joints(rig.joints.size());
        map<int, vector<float>> weights;
        map<string, vector<float>> keys;
        for (auto &[id, list] : expressions)
            for (auto &morph : list)
                keys[morph.name] = {};
        for (int frame = 0; frame <= take.frames; frame++) {
            float t = frame / 30.f;
            time.push_back(t);
            Pose p(rig);
            try {
                act(p, take, t);
            } catch (exception &e) {
                throw runtime_error(take.name + " frame " + to_string(frame) + " " + e.what());
            }
            if (p.plate.y > 0) {
                auto v = world(p.plate);
                tablet.insert(tablet.end(), {float(v.x), float(v.y), float(v.z)});
            }
            V hips = world(p.pos[0]);
            root.insert(root.end(), {float(hips.x), float(hips.y), float(hips.z)});
            for (int i = 0; i < int(joints.size()); i++) {
                auto &joint = joints[i];
                auto q = p.local[i].norm().gltf();
                if (frame) {
                    double d = 0;
                    for (int a = 0; a < 4; a++)
                        d += joint[joint.size() - 4 + a] * q[a];
                    if (d < 0)
                        for (auto &v : q)
                            v = -v;
                }
                joint.insert(joint.end(), q.begin(), q.end());
            }
            for (auto &[name, data] : keys)
                data.push_back(float(sat(p.values[name])));
            for (auto &[id, list] : expressions)
                for (auto &morph : list)
                    weights[id].push_back(keys[morph.name].back());
        }
        JsonList channels, samplers;
        int input = 0;
        if (!asVRM)
            input = acc(view(time), 5126, time.size(), "SCALAR",
                        ",\"min\":[0],\"max\":[" + to_string(time.back()) + "]");
        bool first = true;
        auto addTrack = [&](string label, int node, string path, const vector<float> &data, int width) {
            if (asVRM) {
                if (!first)
                    stage << ",";
                first = false;
                vector<float> d = data;
                if (constant(d, width))
                    d.resize(width);
                stage << "[\"" << label << "\"," << floats(d) << "]";
            } else {
                int output = acc(view(data), 5126, data.size() / width,
                                 width == 1   ? "SCALAR"
                                 : width == 3 ? "VEC3"
                                              : "VEC4");
                int sampler =
                    samplers.add("{\"input\":" + to_string(input) + ",\"output\":" + to_string(output) +
                                 ",\"interpolation\":\"LINEAR\"}");
                channels.add("{\"sampler\":" + to_string(sampler) +
                             ",\"target\":{\"node\":" + to_string(node) + ",\"path\":\"" + path + "\"}}");
            }
        };
        if (!tablet.empty())
            addTrack("@tablet", slot, "translation", tablet, 3);
        addTrack("@hips", 0, "translation", root, 3);
        for (int i = 0; i < int(joints.size()); i++) {
            auto &data = joints[i];
            // The VRM player starts from neutral T each frame. GLB
            // mixers start from the relaxed standing pose instead.
            if (constant(data, 4) && abs(data[0]) + abs(data[1]) + abs(data[2]) < 1e-7) {
                auto base = idle.local[i].gltf();
                if (asVRM || abs(base[0]) + abs(base[1]) + abs(base[2]) < 1e-7)
                    continue;
            }
            addTrack(rig.joints[i].name, i, "rotation", data, 4);
        }
        auto active = [](auto &v) { return any_of(v.begin(), v.end(), [](float a) { return a != 0; }); };
        if (asVRM) {
            for (auto &[key, data] : keys)
                if (active(data))
                    addTrack("$" + key, 0, "weights", data, 1);
        } else {
            for (auto [id, node] : avatar.meshNodes)
                if (active(weights[id]))
                    addTrack("", node, "weights", weights[id], 1);
            clips.add("{\"name\":\"" + take.name + "\",\"samplers\":" + samplers.str() +
                      ",\"channels\":" + channels.str() + "}");
        }
        stage << "]}";
    }
    stage << "}}";
    vrmTakes = stage.str();
}
