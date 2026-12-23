"""Make a standalone, physically empty variant without touching episode six."""
from asset import HERE, append, pack, unpack
from mesh import V, S, mat, box, tube, surface, flatten

doc, source = unpack(HERE.parent / "wagon3d/out/galmom_wagon.glb")
nodes = doc["nodes"]
seat = next(n for n in nodes if n["name"] == "ChildSeat")
remove = seat.pop("children")
# These inserts are at the end of the original file. Refuse to discard anything else.
assert {nodes[i]["name"] for i in remove} == {"SleepingChild", "Blanket", "FivePointHarness", "Sunshade"}
assert sorted(remove) == list(range(len(nodes) - 4, len(nodes)))
del nodes[-4:]
seat["extras"].update(cover="removed", occupied=False)
doc["nodes"][0]["extras"].update(occupants=[])
doc["nodes"][0]["extras"].pop("rear_adult", None)
doc["meshes"] = doc["meshes"][:1 + max(n.get("mesh", -1) for n in nodes)]
# Repack, excising even the binary vertex data for the old insert.
prims = [p for m in doc["meshes"] for p in m["primitives"]]
def remap(key, uses):
    keep = sorted(set(d[k] for d, k in uses))
    doc[key] = [doc[key][i] for i in keep]
    ids = {old: new for new, old in enumerate(keep)}
    for d, k in uses:
        d[k] = ids[d[k]]

remap("accessors", [(p, "indices") for p in prims] +
      [(p["attributes"], k) for p in prims for k in p["attributes"]])
remap("bufferViews", [(p, "bufferView") for p in doc["accessors"] + doc["images"]])
data = bytearray()
for v in doc["bufferViews"]:
    i = v.get("byteOffset", 0)
    v["byteOffset"] = len(data)
    data.extend(source[i:i + v["byteLength"]])
    data.extend(b"\x00" * (-len(data) % 4))
# Shoulder webbing lies flat down the padding and parts over the cushion.
for name, color in [("Soft webbing", "343342"), ("Piping", "777a86"), ("Tongue", "929599"), ("Latch", "e76350")]:
    mat(name, color, both=True)
def p(x, y, z):
    return V([.349 + x, .6575 + y, -.857 + z])
for side in [-1, 1]:
    strap = [p(x * side, y, z) for x, y, z in [
        (.068,.528,.138), (.068,.521,.157), (.066,.454,.169), (.069,.414,.168),
        (.077,.371,.164), (.085,.303,.174), (.091,.247,.181), (.092,.226,.191),
        (.092,.22,.211), (.087,.226,.247), (.079,.231,.291)]]
    surface("Soft webbing", [[q + [dx,0,0] for dx in [-.016,.016]] for q in strap])
    for x in [-.014,.014]:
        tube("Piping", [q + [x,.0006,.0006] for q in strap], .0007, 5)
    box("Tongue", *p(side*.079,.235,.29), .042,.006,.029,.002)
    box("Soft webbing", *p(side*.079,.239,.284), .038,.004,.009)
box("Soft webbing", *p(0,.241,.335), .06,.02,.052,.008)
box("Latch", *p(0,.252,.333), .039,.006,.024,.002)
mesh = dict(name="RestingStraps",primitives=[])
for (_, material), chunks in S.objects.items():
    pos, norm, f, *_ = flatten(chunks)
    mesh["primitives"].append(dict(indices=append(doc,data,f.ravel(),True),
        attributes=dict(POSITION=append(doc,data,pos,bounds=True), NORMAL=append(doc,data,norm)),
        material=len(doc["materials"])))
    doc["materials"].append(S.materials[material])
seat["children"] = [len(nodes)]
nodes.append(dict(name=mesh["name"],mesh=len(doc["meshes"])))
doc["meshes"].append(mesh)
remap("materials", [(p, "material") for p in prims + mesh["primitives"]])
pack("wagon_empty", doc, data)
