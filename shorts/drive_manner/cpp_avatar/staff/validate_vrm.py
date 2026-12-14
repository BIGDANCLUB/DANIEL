"""Check VRM extensions with the published schemas, cached locally after first use."""
from pathlib import Path
import json
import struct
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

CACHE = Path(".cache/schemas")
CACHE.mkdir(parents=True,exist_ok=True)
VRM = 'https://raw.githubusercontent.com/vrm-c/vrm-specification/master/specification/'
GLTF = 'https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/schema/'
extensions = ["VRMC_vrm","VRMC_springBone"]

def get(key):
    assert key.endswith(".schema.json") and "/" not in key
    filename = CACHE/key
    if not filename.exists():
        url = next((VRM + ext + "-1.0/schema/" for ext in extensions if key.startswith(ext + ".")),GLTF)
        with urllib.request.urlopen(url+key,timeout=20) as r:
            data = r.read()
            json.loads(data)
            filename.write_bytes(data)
    return key, json.loads(filename.read_text())

def refs(doc):
    if isinstance(doc,dict):
        for k,v in doc.items():
            if k == "$ref" and not v.startswith("#"):
                yield v.split("#")[0]
            else:
                yield from refs(v)
    if isinstance(doc,list):
        for v in doc:
            yield from refs(v)

pending = {name+".schema.json" for name in extensions}
schemas = {}
with ThreadPoolExecutor(max_workers=4) as pool:
    while pending:
        schemas.update(pool.map(get,sorted(pending)))
        pending = set(refs(schemas)).difference(schemas)
registry = Registry().with_resources((k, Resource.from_contents(v,default_specification=DRAFT4)) for k,v in schemas.items())
print("Loaded",len(schemas),"schemas")
file = Path("out/staff_v1.vrm")
with file.open("rb") as f:
    magic,ver,nbytes,json_size,chunk_type = struct.unpack("<4sIII4s",f.read(20))
    assert magic==b"glTF" and ver==2 and nbytes==file.stat().st_size and chunk_type==b"JSON"
    doc=json.loads(f.read(json_size))
for name in extensions:
    Draft4Validator(schemas[name+".schema.json"],registry=registry).validate(doc["extensions"][name])
    print(name,"OK")
vrm = doc["extensions"]["VRMC_vrm"]
bones = vrm["humanoid"]["humanBones"]
assert len(set(i["node"] for i in bones.values()))==len(bones)
for name, bone in bones.items():
    assert doc["nodes"][bone["node"]]["name"]==name
custom=vrm["expressions"]["custom"]
assert {"bow","troubled","firm","smilingEyes","press"} <= custom.keys()
takes=doc["extras"]["staffPerformance"]["takes"]
assert len(takes)==7
for name,expr in (vrm["expressions"]["preset"] | custom).items():
    for bind in expr["morphTargetBinds"]:
        mesh = doc["meshes"][doc["nodes"][bind["node"]]["mesh"]]
        target = mesh["extras"]["targetNames"][bind["index"]]
        assert target==name or (name=="blink" and target in ("blinkLeft","blinkRight"))
        assert all(len(p["targets"])>bind["index"] for p in mesh["primitives"])
print("Humanoid and expression references OK")
physics=doc["extensions"]["VRMC_springBone"]
for collider in physics["colliders"]:
    assert 0<=collider["node"]<len(doc["nodes"])
for group in physics["colliderGroups"]:
    assert all(0<=k<len(physics["colliders"]) for k in group["colliders"])
for spring in physics["springs"]:
    indices=[joint["node"] for joint in spring["joints"]]
    assert len(indices)>=2 and 0<=spring["center"]<len(doc["nodes"])
    for i,j in zip(indices,indices[1:]):
        assert j in doc["nodes"][i]["children"]
    assert all(0<=k<len(physics["colliderGroups"]) for k in spring.get("colliderGroups",[]))
print("Spring references OK")
report={
    "schemasLoaded":len(schemas),
    "validatedExtensions":extensions,
    "specVersion":vrm["specVersion"],
    "humanBones":len(bones),
    "presetExpressions":len(vrm["expressions"]["preset"]),
    "customExpressions":list(custom),
    "takes":{name:t["frames"] for name,t in takes.items()},
    "springChains":len(physics["springs"]),
    "colliders":len(physics["colliders"]),
    "checksPassed":True,
}
Path("out/schema_vrm.json").write_text(json.dumps(report,indent=2)+"\n")

def load_model(path):
    with path.open("rb") as f:
        f.seek(12)
        size, kind=struct.unpack("<I4s",f.read(8))
        assert kind==b'JSON'
        return json.loads(f.read(size))

def hierarchy(data):
    mapping=data['extensions']['VRMC_vrm']['humanoid']['humanBones']
    parents={i:name for name,b in mapping.items() for i in data['nodes'][b['node']].get('children',[])}
    return {name:parents.get(b['node']) for name,b in mapping.items()}

def measure(data):
    pos=[data['accessors'][p['attributes']['POSITION']] for m in data['meshes'] for p in m['primitives']]
    low=min(p['min'][1] for p in pos)
    high=max(p['max'][1] for p in pos)
    return dict(heightCm=round(100*(high-low),3),bottomMetres=low,topMetres=high,
                humanBones=len(hierarchy(data)),joints=len(data['skins'][0]['joints']),
                sameParents=hierarchy(doc)==hierarchy(data))

names={'minase':Path('../out/minase_v3.vrm'),'staff':file,'kanamori':Path('../kanamori/out/kanamori_v1.vrm')}
sizes={name:measure(load_model(path)) for name,path in names.items()}
assert all(item['sameParents'] and item['humanBones']==52 for item in sizes.values())
assert 171.5<sizes['staff']['heightCm']<172.5
Path('out/height.json').write_text(json.dumps(sizes,indent=2)+'\n')
print('Height in cm', {key:value['heightCm'] for key,value in sizes.items()})
glb=load_model(Path('out/staff_v1.glb'))
assert {a['name'] for a in glb['animations']}==set(takes)
assert all(data['nodes'][i]['name']==k for data in (doc,glb) for k,n in bones.items() for i in (n['node'],))
for key,take in takes.items():
    for name,values in take['tracks']:
        width=3 if name.startswith('@') else 1 if name.startswith('$') else 4
        assert len(values) in {width, width*(take['frames']+1)}
print('The GLB and VRM name the same bones and takes.')
