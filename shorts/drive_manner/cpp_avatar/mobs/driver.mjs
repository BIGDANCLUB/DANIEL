// DM-007. Apply to the unposed VRM in a right-hand-drive World node.
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { seated, referenceSeat } from './rig.mjs'
import { reaction, beltPaths, duration } from './performance.mjs'

const vec = (a) => new T.Vector3().fromArray(a)
const smooth = T.MathUtils.smoothstep
export { reaction }
export { cars } from './performance.mjs'

export function belt(spec, id, paths = beltPaths(id)) {
  const obj = new T.Group()
  obj.name = 'DriverBelt'
  obj.position.fromArray(spec.driver_hip)
  const web = new T.MeshStandardMaterial({ color: 0x292933, side: T.DoubleSide, roughness: 0.92 })
  const line = new T.MeshStandardMaterial({ color: 0x575964, roughness: 0.84 })
  function band(points, lap) {
    const path = new T.CatmullRomCurve3(points.map(vec))
    const pos = [],
      indices = [],
      edges = [[], []]
    for (let j = 0; j <= 72; j++) {
      const t = j / 72,
        p = path.getPointAt(t),
        along = path.getTangentAt(t)
      const across = lap
        ? vec([0, 0.414, -1])
        : vec([0.97, 0.084 + 0.74 * smooth(0.536 - p.y, 0.02, 0.11), 0])
      across.addScaledVector(along, -across.dot(along)).normalize()
      for (let k = 0; k < 2; k++) {
        const v = p.clone().addScaledVector(across, (k - 0.5) * paths.width)
        edges[k].push(v)
        pos.push(...v.toArray())
      }
      const n = j * 2
      if (n > 0) indices.push(n - 2, n - 1, n, n - 1, n + 1, n)
    }
    const geo = new T.BufferGeometry()
    geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
    geo.setIndex(indices)
    geo.computeVertexNormals()
    const strip = new T.Mesh(geo, web)
    strip.name = lap ? 'Lap' : 'Shoulder'
    strip.castShadow = true
    obj.add(strip)
    for (const e of edges)
      obj.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(e), 72, 0.00113, 6), line))
  }
  band(paths.strap, false)
  band(paths.lap, true)
  return obj
}

function sample(track, t, fps) {
  const frame = T.MathUtils.clamp(t * fps, 0, track.length - 1)
  const k = Math.floor(frame),
    a = track[k],
    b = track[Math.min(k + 1, track.length - 1)]
  const mix = (x, y) => x + (y - x) * (frame - k)
  const face = {}
  for (const key of Object.keys(a.face)) face[key] = mix(a.face[key], b.face[key])
  return { yaw: mix(a.yaw, b.yaw), pitch: mix(a.pitch, b.pitch), roll: mix(a.roll, b.roll), face }
}

export function driverPlayer(asset, spec = referenceSeat) {
  const actor = asset.scene,
    vrm = asset.userData.vrm
  const baked = asset.parser.json.extras.driver,
    id = baked.id
  const bone = (k) => vrm.humanoid.getRawBoneNode(k)
  const group = new T.Group()
  group.name = 'mob' + id
  vrm.humanoid.autoUpdateHumanBones = false
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  const hip = vec(spec.driver_hip)
  const matches =
    vec(spec.steering_center).sub(hip).distanceTo(vec(referenceSeat.steering_center)) < 1e-6 &&
    vec(spec.steering_axis).distanceTo(vec(referenceSeat.steering_axis)) < 1e-6 &&
    Math.abs(spec.steering_radius - referenceSeat.steering_radius) < 1e-6 &&
    Math.abs(spec.floor_y - hip.y - referenceSeat.floor_y) < 1e-6
  const data = matches ? baked : seated(T, bone, id, spec)
  const webbing = belt(spec, id, baked.belt)
  group.add(actor, webbing)
  actor.position.copy(hip).add(vec(data.offset)).sub(bone('hips').position)
  const entries = Object.entries(data.rotations).map(([name, q]) => [bone(name), q])
  function pose(t, cut = 7 + id, face = {}) {
    for (const [joint, q] of entries) joint.quaternion.fromArray(q)
    const track = baked.takes?.[cut]
    const state = track ? sample(track, t, baked.fps) : reaction(id, t, cut)
    for (const [key, w] of [
      ['neck', 0.32],
      ['head', 0.68],
    ]) {
      const joint = bone(key)
      joint.quaternion.multiply(
        new T.Quaternion().setFromEuler(
          new T.Euler(w * state.pitch, w * state.yaw, w * state.roll, 'YXZ'),
        ),
      )
    }
    const em = vrm.expressionManager
    em.resetValues()
    Object.assign(state.face, face)
    for (const [key, value] of Object.entries(state.face)) em.setValue(key, value)
    em.update()
    group.updateMatrixWorld(true)
    return state
  }
  pose(0, 0)
  return { group, actor, webbing, vrm, pose, bone, id, data, duration }
}

export async function driver(car, id) {
  const asset = await new GLTFLoader()
    .register((parser) => new VRMLoaderPlugin(parser))
    .loadAsync(new URL('./out/mob' + id + '_v1.vrm', import.meta.url).href)
  const world = car.getObjectByName('World') ?? car
  const player = driverPlayer(asset, world.userData)
  world.add(player.group)
  return player
}
