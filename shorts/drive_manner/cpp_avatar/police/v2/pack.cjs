// Preserve the v1 exporter, including its skin, expression bindings and animation data.
// Use the two actual Minase v4 shader definitions, rebinding only the skin map.
const fs = require('node:fs')
const assert = require('node:assert/strict')
function read(path) {
  const bytes = fs.readFileSync(path)
  assert.equal(bytes.readUInt32LE(0), 0x46546c67)
  const end = 20 + bytes.readUInt32LE(12)
  return {
    doc: JSON.parse(bytes.subarray(20, end)),
    binary: bytes.subarray(end),
    header: bytes.subarray(0, 20),
  }
}
const ext = process.argv[2]
assert.ok(['vrm', 'glb'].includes(ext))
const { doc, binary, header } = read('v2/.tmp/police.' + ext)
const source = read('../out/minase_v4.vrm').doc.materials
doc.asset.generator = 'Patrol Atelier / C++17 v2'
doc.extensionsUsed.push('VRMC_materials_mtoon')
for (const key of ['complexion', 'jaw outline']) {
  const original = source.find((m) => m.name === 'Minase | ' + key)
  const target = doc.materials.find((m) => m.name === 'Patrol | ' + key)
  target.extensions = original.extensions
  if (key === 'complexion') {
    target.emissiveFactor = original.emissiveFactor
    target.extensions.VRMC_materials_mtoon.shadeMultiplyTexture = target.pbrMetallicRoughness.baseColorTexture
  }
}
if (ext === 'vrm') {
  // Keep even the thumbnail index identical to v1. The new hair map follows it.
  const meta = doc.extensions.VRMC_vrm.meta
  const hair = doc.textures.find((t) => doc.images[t.source].name === 'Patrol | cropped hair')
  const id = hair.source
  const thumb = meta.thumbnailImage
  assert.equal(id, 4)
  ;[doc.images[thumb], doc.images[id]] = [doc.images[id], doc.images[thumb]]
  hair.source = thumb
  meta.thumbnailImage = id
}
const json = Buffer.from(JSON.stringify(doc))
const padding = Buffer.alloc((4 - (json.length % 4)) % 4, 0x20)
header.writeUInt32LE(json.length + padding.length, 12)
header.writeUInt32LE(header.length + json.length + padding.length + binary.length, 8)
fs.writeFileSync('out/police_v2.' + ext, Buffer.concat([header, json, padding, binary]))
