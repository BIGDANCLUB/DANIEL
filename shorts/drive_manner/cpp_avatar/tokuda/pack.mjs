// Package the C++ geometry in VRM 1.0 and glTF 2.0. Both sample the same performances.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { performance } from './motion.mjs'
const ext = process.argv[2]
assert(['vrm', 'glb'].includes(ext))
const vrm = ext === 'vrm'
const read = (file) => JSON.parse(fs.readFileSync(file))
const doc = read('.tmp/geometry.json')
const chunks = [fs.readFileSync('.tmp/geometry.bin')]
doc.scene = 0
doc.skins[0].name = doc.scenes[0].name = 'Tokuda'
doc.asset = { version: '2.0', generator: 'Tokuda / C++17 v1.1' }
doc.extensionsUsed = ['KHR_materials_unlit']
doc.textures = doc.images.map((_, source) => ({ source, sampler: 0 }))
doc.samplers = [{ wrapS: 33071, wrapT: 33071, magFilter: 9729, minFilter: 9987 }]
doc.materials = doc.materials.map(({ name, texture, doubleSided }) => ({
  name,
  doubleSided,
  ...(name === 'Clear film' ? { alphaMode: 'BLEND' } : {}),
  ...(name.endsWith('wash') ? { alphaMode: 'BLEND' } : {}),
  pbrMetallicRoughness: {
    metallicFactor: 0,
    ...(name === 'Clear film' ? { baseColorFactor: [1, 1, 1, 0.25] } : {}),
    roughnessFactor: 1,
    ...(texture < 0 ? {} : { baseColorTexture: { index: texture } }),
  },
  extensions: { KHR_materials_unlit: {} },
}))
const used = new Set(doc.meshes.flatMap((m) => m.primitives.map((p) => p.material)))
const keep = doc.materials.filter((m, i) => used.has(i))
for (const m of doc.meshes) for (const p of m.primitives) p.material = keep.indexOf(doc.materials[p.material])
doc.materials = keep
for (const m of doc.meshes) {
  if (!m.extras.targetNames.length) delete m.extras
  else m.weights = m.extras.targetNames.map(() => 0)
}
const car = fs.readFileSync('../../exit3d/out/mob2_compact.glb')
const seat = JSON.parse(car.subarray(20, 20 + car.readUInt32LE(12))).nodes.find(
  (n) => n.name === 'World',
).extras
const motion = performance(doc, seat)
const index = Object.fromEntries(doc.nodes.map(({ name }, i) => [name, i]))
function view(data) {
  const byteOffset = doc.buffers[0].byteLength,
    byteLength = data.length
  const pad = Buffer.alloc((4 - (byteLength % 4)) % 4)
  chunks.push(data, pad)
  doc.buffers[0].byteLength += byteLength + pad.length
  return doc.bufferViews.push({ buffer: 0, byteOffset, byteLength }) - 1
}
function accessor(data, n = 1, bounds = false) {
  assert(data.every(Number.isFinite))
  const bufferView = view(Buffer.from(new Float32Array(data).buffer))
  const count = data.length / n
  const type = n === 1 ? 'SCALAR' : 'VEC' + n
  return (
    doc.accessors.push({
      bufferView,
      count,
      type,
      componentType: 5126,
      ...(bounds && { min: [0], max: [data.at(-1)] }),
    }) - 1
  )
}
const annotations = []
const groups = []
const preset = {},
  custom = {}
for (const [node, info] of doc.nodes.entries()) {
  if (info.mesh === undefined) continue
  const id = parseInt(info.name)
  annotations.push({ node, type: id <= 7 || id >= 20 ? 'thirdPersonOnly' : 'both' })
  const names = doc.meshes[info.mesh].extras?.targetNames
  if (!names) continue
  groups.push([node, names])
  names.forEach((name, index) => {
    const dictionary = [
      'smug',
      'scheme',
      'scheme_glint',
      'typing',
      'laugh',
      'pale',
      'pale_marks',
      'lap',
      'typeGrip',
    ].includes(name)
      ? custom
      : preset
    for (const key of name.startsWith('blink') ? [name, 'blink'] : [name]) {
      dictionary[key] ??= { morphTargetBinds: [] }
      dictionary[key].morphTargetBinds.push({ node, index, weight: 1 })
    }
  })
}
if (vrm) {
  doc.extras = { tokudaPerformance: motion }
  doc.extensionsUsed.push('VRMC_vrm', 'VRMC_materials_mtoon')
  const thumbnailImage =
    doc.images.push({
      name: 'Tokuda',
      mimeType: 'image/png',
      bufferView: view(fs.readFileSync('.tmp/thumb.png')),
    }) - 1
  const humanBones = Object.fromEntries(doc.skins[0].joints.map((node) => [doc.nodes[node].name, { node }]))
  const meta = {
    name: '得田さん',
    version: '1.1',
    authors: ['ざまぁドライブ'],
    commercialUsage: 'personalProfit',
    licenseUrl: 'https://vrm.dev/licenses/1.0/',
    avatarPermission: 'onlyAuthor',
    allowRedistribution: false,
    thumbnailImage,
  }
  const range = (inputMaxValue) => ({ inputMaxValue, outputScale: 1 })
  doc.extensions = {
    VRMC_vrm: {
      specVersion: '1.0',
      meta,
      humanoid: { humanBones },
      firstPerson: { meshAnnotations: annotations },
      lookAt: {
        type: 'expression',
        offsetFromHeadBone: [0, 0.022, 0.085],
        rangeMapHorizontalInner: range(36),
        rangeMapHorizontalOuter: range(36),
        rangeMapVerticalDown: range(24),
        rangeMapVerticalUp: range(22),
      },
      expressions: { preset, custom },
    },
  }
  const skin = doc.materials.find((m) => m.name.endsWith('complexion'))
  skin.emissiveFactor = [0.011, 0.027, 0.183]
  skin.emissiveTexture = skin.pbrMetallicRoughness.baseColorTexture
  skin.extensions = {
    VRMC_materials_mtoon: {
      specVersion: '1.0',
      shadeColorFactor: [0.841, 0.744, 0.782],
      shadeMultiplyTexture: skin.emissiveTexture,
      shadingShiftFactor: 0.733,
      shadingToonyFactor: 0.994,
      giEqualizationFactor: 0.95,
      outlineWidthMode: 'none',
    },
  }
  doc.materials.find((m) => m.name.endsWith('jaw outline')).extensions = {
    VRMC_materials_mtoon: {
      specVersion: '1.0',
      outlineWidthMode: 'screenCoordinates',
      outlineWidthFactor: 0.00127,
      outlineColorFactor: [0.139, 0.05, 0.038],
      outlineLightingMixFactor: 0,
    },
  }
} else {
  // AnimationMixer plays bone rotations, pelvis translations and all facial weights.
  doc.animations = Object.entries(motion.takes).map(([name, { frames, tracks }]) => {
    const channels = [],
      samplers = []
    const time = accessor(
      Array.from({ length: frames + 1 }, (_, i) => i / motion.fps),
      1,
      true,
    )
    let once
    const add = (node, path, row, n, single) => {
      if (single) once ??= accessor([0], 1, true)
      const sampler =
        samplers.push({ input: single ? once : time, output: accessor(row, n), interpolation: 'LINEAR' }) - 1
      channels.push({ sampler, target: { node, path } })
    }
    const em = {}

    for (const [key, row] of tracks) {
      if (key[0] === ':') {
        const node = index[key.slice(1)]
        add(node, 'translation', row, 3, row.length === 3)
        add(node, 'scale', [1, 1, 1], 3, true)
      } else if (key[0] === '~') add(index[key.slice(1)], 'rotation', row, 4, row.length === 4)
      else if (key[0] === '$') em[key.slice(1)] = row
      else if (key === '@hips') {
        // Preserve the duration even if the hip track is constant.
        const positions =
          row.length === 3
            ? Array(frames + 1)
                .fill(row)
                .flat()
            : row
        add(index.hips, 'translation', positions, 3, false)
      } else add(index[key], 'rotation', row, 4, row.length === 4)
    }
    if (em.blink) em.blinkLeft = em.blinkRight = em.blink
    for (const [node, keys] of groups) {
      if (!keys.some((k) => em[k])) continue
      const row = []
      for (let i = 0; i <= frames; i++) for (const key of keys) row.push(em[key]?.[i] ?? em[key]?.[0] ?? 0)
      add(node, 'weights', row, 1, false)
    }
    return { name, channels, samplers }
  })
}
const json = Buffer.from(JSON.stringify(doc))
const pad = Buffer.alloc((4 - (json.length % 4)) % 4, 32)
const size = doc.buffers[0].byteLength,
  len = json.length + pad.length
const words = (...values) => Buffer.from(new Uint32Array(values).buffer)
const file = Buffer.concat([
  words(0x46546c67, 2, size + len + 28, len, 0x4e4f534a),
  json,
  pad,
  words(size, 0x004e4942),
  ...chunks,
])
assert.equal(file.length, size + len + 28)
fs.writeFileSync('out/tokuda_v1.' + ext, file)
