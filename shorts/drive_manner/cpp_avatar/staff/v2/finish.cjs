// Replace only the JSON chunk. Keep the buffer, including all of v1's
// animation data, exactly as the staff writer emitted it.
const fs = require('node:fs')
const assert = require('node:assert/strict')
const ext = process.argv[2]
assert.ok(['vrm', 'glb'].includes(ext))
const src = fs.readFileSync('v2/.tmp/base.' + ext)
const start = 20 + src.readUInt32LE(12)
const doc = JSON.parse(src.subarray(20, start))
const material = (name) => doc.materials.find((m) => m.name === 'Haakari | ' + name)
doc.asset.generator = 'Haakari Atelier / C++17 v2'
doc.extensionsUsed.push('VRMC_materials_mtoon')
const skin = material('complexion')
// The server passes directly below Table_light in DM-001. Keep the v4
// threshold and two tones, but move part of the lit texture into emission
// so the additional light does not wash out his face. A viewer without
// MToon can use the full-colour unlit fallback on the standalone GLB.
if (ext === 'vrm') {
  delete skin.extensions.KHR_materials_unlit
  skin.pbrMetallicRoughness.baseColorFactor = [0.162, 0.211, 0.194, 1]
  skin.emissiveTexture = skin.pbrMetallicRoughness.baseColorTexture
  skin.emissiveFactor = [0.893, 0.77, 0.818]
} else {
  skin.emissiveFactor = [0.011, 0.017, 0.088]
}
skin.extensions.VRMC_materials_mtoon = {
  specVersion: '1.0',
  shadeColorFactor: ext === 'vrm' ? [0.016, 0.004, 0.006] : [0.841, 0.744, 0.782],
  shadeMultiplyTexture: skin.pbrMetallicRoughness.baseColorTexture,
  shadingShiftFactor: 0.733,
  shadingToonyFactor: 0.994,
  giEqualizationFactor: 0.95,
  outlineWidthMode: 'none',
}
material('jaw outline').extensions = {
  VRMC_materials_mtoon: {
    specVersion: '1.0',
    outlineWidthMode: 'screenCoordinates',
    outlineWidthFactor: 0.00127,
    outlineColorFactor: [0.139, 0.05, 0.038],
    outlineLightingMixFactor: 0,
  },
}
const json = Buffer.from(JSON.stringify(doc))
const padding = Buffer.alloc((4 - (json.length % 4)) % 4, 0x20)
const bytes = Buffer.concat([src.subarray(0, 20), json, padding, src.subarray(start)])
bytes.writeUInt32LE(bytes.length, 8)
bytes.writeUInt32LE(json.length + padding.length, 12)
fs.writeFileSync('out/staff_v2.' + ext, bytes)
