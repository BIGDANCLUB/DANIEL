// DM-024. All edits affect the loaded instances only.
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish } from '../highway3d/studio.mjs'

export async function createProps() {
  const url = new URL('./out/props.glb', import.meta.url)
  const root = finish((await new GLTFLoader().loadAsync(url.href)).scene)
  const nodes = new Map()
  root.traverse((o) => nodes.set(o.name, o))
  const get = (name) => nodes.get(name)
  for (const o of get('World').children) o.visible = false
  get('FenceBroken').position.y = 0
  for (const id of ['Kadomatsu', 'Shimekazari']) get(id).rotation.y = Math.PI / 2
  return { root, get }
}

// Swap index buffers instead of mutating the shared model. Returns an undo function.
function filterFaces(object, select) {
  const old = object.geometry,
    g = old.clone()
  const p = g.attributes.position,
    index = g.index.array,
    kept = []
  for (let i = 0; i < index.length; i += 3) {
    const ids = [index[i], index[i + 1], index[i + 2]]
    if (select(ids, p)) kept.push(...ids)
  }
  g.setIndex(kept)
  object.geometry = g
  return () => {
    object.geometry = old
    g.dispose()
  }
}

export function installFence(stage, props) {
  const fence = stage.get('Fence'),
    undo = [],
    spans = []
  fence.traverse((o) => {
    if (!o.isMesh || o.material.name === 'Rubber') return
    const rails = []
    undo.push(
      filterFaces(o, (ids, p) => {
        if (p.getX(ids[0]) > -20.8) return true
        const zs = ids.map((i) => p.getZ(i))
        // All three left rails run 21.69 m without intermediate vertices.
        if (Math.max(...zs) - Math.min(...zs) > 20) {
          rails.push(...ids)
          return false
        }
        return Math.abs((zs[0] + zs[1] + zs[2]) / 3 - 0.91) > 1.568
      }),
    )
    if (!rails.length) return
    for (const [a, b] of [
      [-10.85, -0.69],
      [2.51, 10.84],
    ]) {
      const span = o.clone()
      span.geometry = o.geometry.clone()
      span.geometry.setIndex(rails)
      const p = span.geometry.attributes.position,
        uv = span.geometry.attributes.uv
      for (const i of new Set(rails)) {
        const z = p.getZ(i),
          value = z < 0 ? a : b
        p.setZ(i, value)
        uv.setY(i, uv.getY(i) + (value - z) / 1.7)
      }
      spans.push(span)
    }
  })
  if (spans.length !== 2) throw Error('Expected the DM-023 left fence')
  fence.add(...spans)
  const ok = props.get('FenceOK'),
    broken = props.get('FenceBroken')
  const cord = stage.get('Open').children.find((o) => o.material?.name === 'Earth')
  let restoreCord
  function hit(on = true) {
    ok.visible = !on
    broken.visible = on
    if (on && !restoreCord) {
      restoreCord = filterFaces(
        cord,
        (ids, p) =>
          !ids.every(
            (i) => Math.abs(p.getX(i) + 20.48) < 0.04 && p.getY(i) < 0.1 && Math.abs(p.getZ(i) - 0.89) < 1.61,
          ),
      )
    } else if (!on && restoreCord) {
      restoreCord()
      restoreCord = null
    }
  }
  hit(false)
  return {
    hit,
    remove() {
      hit(false)
      for (const s of spans) {
        s.removeFromParent()
        s.geometry.dispose()
      }
      undo.forEach((f) => f())
      ok.visible = broken.visible = false
    },
  }
}

export function installDent(wagon, props) {
  const dent = props.get('Dent'),
    smoke = props.get('Smoke')
  const frame = wagon.getObjectByName('Frame'),
    nose = wagon.getObjectByName('Nose')
  const part = (parent, material) => parent.children.find((o) => o.material?.name === material)
  const strip = part(frame, 'Body'),
    plate = part(nose, 'Plate')
  wagon.add(dent, smoke)
  let restore
  function hit(on = true) {
    if (on && !restore) {
      restore = filterFaces(
        strip,
        (ids, p) =>
          !ids.every(
            (i) => Math.abs(p.getX(i)) < 0.51 && p.getY(i) > 0.48 && p.getY(i) < 0.72 && p.getZ(i) > 1.74,
          ),
      )
    } else if (!on && restore) {
      restore()
      restore = null
    }
    dent.visible = smoke.visible = on
    plate.visible = !on
  }
  hit(false)
  return {
    hit,
    remove() {
      hit(false)
      props.get('World').add(dent, smoke)
    },
  }
}

// Store the driver's side of the raised pedal treads in hinge coordinates.
const pads = new WeakMap()
function tread(node) {
  if (!pads.has(node)) {
    const p = node.children.find((o) => o.material?.name === 'Rubber').geometry.attributes.position
    const yz = []
    for (let i = 0; i < p.count; i++) yz.push([p.getY(i), p.getZ(i)])
    pads.set(node, yz)
  }
  return pads.get(node)
}

// Heel stays on the mat. Find the first point of contact as the toes come down.
export function press(props, name = 'Accelerator', t = 0) {
  const gas = name === 'Accelerator'
  if (!gas && name !== 'Brake') throw RangeError(name)
  t = Math.max(0, Math.min(1, t))
  const a = t * (gas ? 0.175 : 0.21)
  for (const id of ['Accelerator', 'Brake']) props.get(id).rotation.x = id === name ? a : 0
  const pedal = props.get(name),
    pivot = pedal.position,
    foot = props.get('Foot')
  const heel = gas ? 0.067 - 0.021 * t : 0.119 - 0.018 * t
  const vertices = tread(pedal).map(([y, z]) => [
    pivot.y + y * Math.cos(a) - z * Math.sin(a),
    pivot.z + y * Math.sin(a) + z * Math.cos(a),
  ])
  let theta = 0.72,
    floor = 0
  for (let i = 0; i < 4; i++) {
    floor = -Math.min(0.00492 * Math.sin(theta), 0.002 * Math.cos(theta) + 0.000369 * Math.sin(theta))
    theta = Math.max(...vertices.map(([y, z]) => Math.atan2(y - floor, heel - z)))
  }
  foot.rotation.set(theta, 0, 0)
  foot.position.set(600 + pivot.x, floor, heel)
  props.get('Pedals').visible = foot.visible = true
}
