"""Optional offline VRM checks using the schema cache from v3/validate_vrm.py."""
import json
import struct
import os
from pathlib import Path

from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

out = Path(".tmp/draft" if os.environ.get("FACE_DRAFT") else "out")
schemas = Path("../../v3/.cache/schemas")
files = sorted(schemas.glob("*.schema.json"))
if not files:
    raise SystemExit("The optional VRM schema check needs ../../v3/.cache/schemas")

registry = Registry().with_resources(
    (f.name, Resource.from_contents(json.loads(f.read_bytes()), default_specification=DRAFT4))
    for f in files
)
with (out / "minase_v6_face_a.vrm").open("rb") as stream:
    magic, version, _, size, kind = struct.unpack("<4sIII4s", stream.read(20))
    assert magic == b"glTF" and version == 2 and kind == b"JSON"
    doc = json.loads(stream.read(size))

report = {}
for name in ("VRMC_vrm", "VRMC_springBone"):
    schema = registry.contents(name + ".schema.json")
    value = doc["extensions"][name]
    Draft4Validator(schema, registry=registry).validate(value)
    report[name] = {"specVersion": value["specVersion"], "passed": True}
    print(name, "OK")
(out / "schema_vrm.json").write_text(json.dumps(report, indent=2) + "\n")
