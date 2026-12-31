"""Read only the selected actors, keep the source rig and remap referenced GLB data."""

import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

actors = {
    "priest": ("../mobs/out/mob1_v1.vrm", "神主"),
    "miko_a": ("../mobs/out/mob2_v1.vrm", "巫女A"),
    "miko_b": ("../staff/out/staff_v2.vrm", "巫女B"),
}


def read(path):
    raw = Path(path).read_bytes()
    end = 20 + int.from_bytes(raw[12:16], "little")
    return json.loads(raw[20:end]), raw[end + 8 :]


def write(path, doc, data):
    doc["buffers"] = [{"byteLength": len(data)}]
    js = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(
            struct.pack(
                "<4sIII4s", b"glTF", 2, 28 + len(js) + len(data), len(js), b"JSON"
            )
        )
        f.write(js)
        f.write(struct.pack("<I4s", len(data), b"BIN\0"))
        f.write(data)


def array(doc, data, i):
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    return np.frombuffer(
        data,
        {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]],
        offset=v.get("byteOffset", 0),
        count=a["count"]
        * {"MAT4": 16, "VEC4": 4, "VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]],
    ).reshape(a["count"], -1)


def bounds(a, p):
    a.update(min=p.min(0).tolist(), max=p.max(0).tolist())


class Actor:
    def __init__(self, name):
        self.name = name
        self.priest = name == "priest"
        self.a = name == "miko_a"
        src, label = actors[name]
        d, data = read(src)
        self.doc = d
        self.buf = bytearray(data)
        d.pop("extras", None)
        d["asset"]["generator"] = "DM-023 / shrine"
        d["extensions"].pop("VRMC_springBone", None)
        d["extensionsUsed"] = list(d["extensions"]) + [
            "KHR_materials_unlit",
            "VRMC_materials_mtoon",
        ]
        self.vrm = v = d["extensions"]["VRMC_vrm"]
        v["meta"]["name"] = "DM-023 " + label
        # Keep the staff rig's named accessory joints too, without the apron springs.
        skin = d["skins"][0]
        skin["name"] = name
        nodes, meshes = d["nodes"], d["meshes"]
        d["nodes"], d["meshes"] = nodes[: 52 if len(skin["joints"]) == 52 else 56], []
        d["scenes"] = [{"nodes": [0], "name": name}]
        mapping = {}
        for i, node in enumerate(nodes):
            if "mesh" not in node:
                continue
            k = int(node["name"][:2])
            if k in (9, 10, 11, 13, 14, 15, 16, 17, 18) or self.priest and k == 4:
                continue
            mesh = meshes[node["mesh"]]
            if not self.priest and 4 <= k <= 7:
                continue
            if self.a and k == 27:
                mesh["primitives"] = mesh["primitives"][-1:]
            mapping[i] = self.add(mesh)
            if k in (6, 7):
                self.priest_hair(mesh)
        for n in d["nodes"]:
            if "children" in n:
                n["children"] = [
                    j
                    for j in n["children"]
                    if j < len(d["nodes"])
                    and j < (52 if len(skin["joints"]) == 52 else 56)
                ]
        for group in v["expressions"].values():
            for ch in group.values():
                for b in ch["morphTargetBinds"]:
                    b["node"] = mapping[b["node"]]
        v["firstPerson"]["meshAnnotations"] = [
            {"node": mapping[b["node"]], "type": b["type"]}
            for b in v["firstPerson"]["meshAnnotations"]
            if b["node"] in mapping
        ]
        self.mat = len(d["materials"])
        d["materials"].append(
            {
                "name": "Shrine silk and trim",
                "doubleSided": True,
                "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1},
                "extensions": {"KHR_materials_unlit": {}},
            }
        )
        for image in d["images"]:
            if self.priest and image["name"] == "Crown highlights":
                bv = d["bufferViews"][image["bufferView"]]
                start = bv["byteOffset"]
                rgb = np.array(
                    Image.open(
                        io.BytesIO(data[start : start + bv["byteLength"]])
                    ).convert("RGB")
                )
                lum = rgb.mean(2).astype(float)
                # Fine silver strands mixed into the dark crop, including the nape.
                u = np.arange(lum.shape[1])[None, :]
                silver = (np.sin(0.183 * u) + np.sin(0.59 * u) + np.sin(0.91 * u)) ** 4
                rgb = np.clip(
                    lum[:, :, None] * [0.93, 0.95, 1.01]
                    + [26, 26, 30]
                    + silver[:, :, None] * 1.35,
                    0,
                    255,
                ).astype("u1")
                out = io.BytesIO()
                Image.fromarray(rgb).save(out, format="PNG")
                image["bufferView"] = self.buffer(out.getvalue())

    def add(self, m):
        d = self.doc
        j = len(d["nodes"])
        d["scenes"][0]["nodes"].append(j)
        d["nodes"].append({"name": m["name"], "mesh": len(d["meshes"]), "skin": 0})
        d["meshes"].append(m)
        return j

    def priest_hair(self, mesh):
        for pr in mesh["primitives"]:
            a = pr["attributes"]
            if "TEXCOORD_0" in a:
                c = array(self.doc, self.buf, a["COLOR_0"])
                c[:, :3] = np.minimum(65535, c[:, :3] * [1.42, 1.51, 1.57])

    def buffer(self, b, target=None):
        views = self.doc["bufferViews"]
        v = {"buffer": 0, "byteOffset": len(self.buf), "byteLength": len(b)}
        if target:
            v["target"] = target
        views.append(v)
        self.buf.extend(b)
        self.buf.extend(b"\0" * (-len(b) % 4))
        return len(views) - 1

    def attribute(self, p, kind=5126, position=False, normalized=False):
        flat = p.reshape(-1, p.shape[-1]).astype(
            {5121: "u1", 5123: "<u2", 5126: "<f4"}[kind]
        )
        assert np.isfinite(flat).all()
        size = flat.shape[1]
        a = {
            "bufferView": self.buffer(flat.tobytes(), 34963 if size == 1 else 34962),
            "componentType": kind,
            "type": "SCALAR" if size == 1 else "VEC" + str(size),
            "count": len(flat),
        }
        if normalized:
            a["normalized"] = True
        if position:
            bounds(a, flat)
        self.doc["accessors"].append(a)
        return len(self.doc["accessors"]) - 1

    def save(self, version="v1"):
        d = self.doc
        meta = self.vrm["meta"]
        path = Path(
            "work/" + self.name + ("" if version == "v1" else "_" + version) + ".png"
        )
        if path.exists() and "thumbnailImage" not in meta:
            meta["thumbnailImage"] = len(d["images"])
            d["images"].append({"mimeType": "image/png"})
        if "thumbnailImage" in meta:
            thumb = d["images"][meta["thumbnailImage"]]
            thumb["name"] = self.name
        if path.exists():
            thumb["bufferView"] = self.buffer(path.read_bytes())

        # Repack only reachable data. The source wardrobe and its textures are discarded.
        def prune(key, refs):
            old = d[key]
            kept = sorted({o[i] for o, i in refs})
            remap = {i: j for j, i in enumerate(kept)}
            for o, i in refs:
                o[i] = remap[o[i]]
            d[key] = [old[i] for i in kept]

        prim = [p for m in d["meshes"] for p in m["primitives"]]
        prune("materials", [(p, "material") for p in prim])
        refs = []
        for m in d["materials"]:
            for obj in [
                m,
                m["pbrMetallicRoughness"],
                m.get("extensions", {}).get("VRMC_materials_mtoon", {}),
            ]:
                refs.extend(
                    (t, "index") for k, t in obj.items() if k.endswith("Texture")
                )
        prune("textures", refs)
        prune(
            "images",
            [(t, "source") for t in d["textures"]]
            + ([(meta, "thumbnailImage")] if "thumbnailImage" in meta else []),
        )
        refs = [(d["skins"][0], "inverseBindMatrices")]
        for p in prim:
            refs.append((p, "indices"))
            for attr in [p["attributes"]] + p.get("targets", []):
                refs.extend((attr, k) for k in attr)
        prune("accessors", refs)
        views = d["accessors"] + d["images"]
        for acc in d["accessors"]:
            if "sparse" in acc:
                views.extend(acc["sparse"][k] for k in ("indices", "values"))
        prune("bufferViews", [(a, "bufferView") for a in views if "bufferView" in a])
        data = bytearray()
        for v in d["bufferViews"]:
            start = v.get("byteOffset", 0)
            v["byteOffset"] = len(data)
            data.extend(self.buf[start : start + v["byteLength"]])
            data.extend(b"\0" * (-len(data) % 4))
        target = Path("out/" + self.name + "_" + version + ".vrm")
        write(target, d, data)
        print(target, target.stat().st_size, flush=True)
