"""geo_raw/ の PLATEAU タイルを、駅ごとの建物データにまとめる（第1段：中間ファイル geo_raw/built/<slug>.npz）。

  python tools/geo_build.py            # 9 駅ぶん
  python tools/geo_build.py 大崎 東京   # 指定した駅だけ
座標: 駅を原点にしたメートル。three.js の向き（+X=東、+Y=上、−Z=北）。建物ごとに最下点を 0 に下ろす（地形の起伏は平らにする）。
"""
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".pydeps"))
import DracoPy  # noqa: E402
import numpy as np  # noqa: E402

RAW = ROOT / "geo_raw"
A, F_ = 6378137.0, 1 / 298.257222101
E2 = F_ * (2 - F_)


def llh2ecef(lat, lon, h=0.0):
    la, lo = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(la) ** 2)
    return np.array([(n + h) * math.cos(la) * math.cos(lo), (n + h) * math.cos(la) * math.sin(lo), (n * (1 - E2) + h) * math.sin(la)])


def enu_matrix(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([[-math.sin(lo), math.cos(lo), 0],
                     [-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)],
                     [math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]])


def split_glb(b):
    assert b[:4] == b"glTF"
    o, js, binc = 12, None, b""
    while o < len(b):
        ln, typ = struct.unpack_from("<I4s", b, o)
        d = b[o + 8:o + 8 + ln]
        o += 8 + ln
        if typ == b"JSON":
            js = json.loads(d)
        elif not binc:
            binc = d
    return js, binc


def read_tile(path):
    """→ [(ECEF 座標 (n,3), ECEF 法線 (n,3), 面 (m,3), 建物ID (n,), LOD の辞書 or None)]"""
    b = path.read_bytes()
    lods = None
    if b[:4] == b"b3dm":
        _, _, _, ftj, ftb, btj, btb = struct.unpack_from("<4sIIIIII", b, 0)
        o = 28 + ftj + ftb
        bt = json.loads(b[o:o + btj]) if btj else {}
        btbin = b[o + btj:o + btj + btb]
        if isinstance(bt.get("_lod"), dict):
            n = len(bt["gml_id"])
            lods = np.frombuffer(btbin, dtype=np.int8, count=n, offset=bt["_lod"]["byteOffset"]).astype(np.int32)
        b = b[o + btj + btb:]
    g, binc = split_glb(b)
    rtc = (g.get("extensions") or {}).get("CESIUM_RTC", {}).get("center")
    out = []
    for node in g.get("nodes", []):
        if "mesh" not in node:
            continue
        assert "rotation" not in node and "scale" not in node and "matrix" not in node, f"想定外のノード変換: {path}"
        t = np.array(node.get("translation", [0, 0, 0]), dtype=np.float64)
        for prim in g["meshes"][node["mesh"]]["primitives"]:
            ext = prim["extensions"]["KHR_draco_mesh_compression"]
            bv = g["bufferViews"][ext["bufferView"]]
            m = DracoPy.decode(binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
            att = {a["unique_id"]: np.asarray(a["data"]) for a in m.attributes}
            p = att[ext["attributes"]["POSITION"]].astype(np.float64).reshape(-1, 3) + t
            nr = att[ext["attributes"]["NORMAL"]].astype(np.float64).reshape(-1, 3) if "NORMAL" in ext["attributes"] else None
            idk = "_BATCHID" if "_BATCHID" in ext["attributes"] else "_FEATURE_ID_0"
            ids = att[ext["attributes"][idk]].reshape(-1).astype(np.int64)
            f = np.asarray(m.faces).reshape(-1, 3).astype(np.int64)
            # glTF は Y が上。3D Tiles の世界（ECEF、Z が上）へ: (x, y, z) → (x, −z, y)
            ecef = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
            if rtc is not None:
                ecef += np.array(rtc)
            necef = None if nr is None else np.stack([nr[:, 0], -nr[:, 2], nr[:, 1]], 1)
            out.append((ecef, necef, f, ids, lods))
    return out


def build(name, st, man):
    lat, lon = st["lat"], st["lon"]
    R = enu_matrix(lat, lon)
    o = llh2ecef(lat, lon)
    radius = man["radius_m"]
    P, N, F, VB, bc, bh, bl, bbox = [], [], [], [], [], [], [], []
    nv = nb = 0
    for rel in sorted(set(man["stations"][name])):
        for ecef, necef, f, ids, lods in read_tile(RAW / rel):
            enu = (ecef - o) @ R.T
            uniq, inv = np.unique(ids, return_inverse=True)
            k = len(uniq)
            lo_ = np.full((k, 3), np.inf)
            hi_ = np.full((k, 3), -np.inf)
            np.minimum.at(lo_, inv, enu)
            np.maximum.at(hi_, inv, enu)
            cen = (lo_ + hi_) / 2
            keep = np.hypot(cen[:, 0], cen[:, 1]) <= radius
            if not keep.any():
                continue
            vkeep = keep[inv]
            fkeep = vkeep[f].all(1)
            remap = np.cumsum(vkeep) - 1
            bmap = np.cumsum(keep) - 1
            e, n_, u = enu[vkeep, 0], enu[vkeep, 1], enu[vkeep, 2] - lo_[inv[vkeep], 2]
            P.append(np.stack([e, u, -n_], 1).astype(np.float32))
            if necef is not None:
                ne = necef[vkeep] @ R.T
                N.append(np.stack([ne[:, 0], ne[:, 2], -ne[:, 1]], 1).astype(np.float32))
            else:
                N.append(np.zeros((int(vkeep.sum()), 3), np.float32))
            F.append((remap[f[fkeep]] + nv).astype(np.uint32))
            VB.append((bmap[inv[vkeep]] + nb).astype(np.uint32))
            bc.append(cen[keep, :2])
            bh.append((hi_ - lo_)[keep, 2])
            bbox.append(np.concatenate([lo_[keep, :2], hi_[keep, :2]], 1))
            if lods is not None:
                safe = np.clip(uniq[keep], 0, len(lods) - 1)
                bl.append(lods[safe])
            else:
                bl.append(np.full(int(keep.sum()), -1))
            nv += int(vkeep.sum())
            nb += int(keep.sum())
    (RAW / "built").mkdir(exist_ok=True)
    np.savez_compressed(RAW / "built" / f"{st['slug']}.npz", P=np.concatenate(P), N=np.concatenate(N), F=np.concatenate(F),
                        VB=np.concatenate(VB), center=np.concatenate(bc), height=np.concatenate(bh), lod=np.concatenate(bl), bbox=np.concatenate(bbox))
    h, lod = np.concatenate(bh), np.concatenate(bl)
    print(f"{name}: 建物 {nb} 棟 / 頂点 {nv:,} / 面 {sum(len(x) for x in F):,} / 最高 {h.max():.0f}m / 中央値 {np.median(h):.1f}m / "
          f"LOD2 {int((lod == 2).sum())}・LOD1 {int((lod == 1).sum())}・不明 {int((lod < 0).sum())}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    man = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    st = {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}
    for name in (sys.argv[1:] or list(man["stations"])):
        build(name, st[name], man)


if __name__ == "__main__":
    main()
