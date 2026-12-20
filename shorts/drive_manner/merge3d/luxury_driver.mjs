import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { kowamotePlayer } from '../cpp_avatar/kowamote/player.mjs'
import { contact } from '../highway3d/studio.mjs'

// The fastened shoulder and lap webbing is a scene prop, separate from
// the retracted belt on the B-pillar. Hide it before playing ExitCar.
export function fastened(spec) {
  const group = new T.Group()
  group.name = 'DriverBelt'
  group.position.fromArray(spec.driver_hip)
  const web = new T.MeshStandardMaterial({ color: 0x27282f, roughness: 0.78, side: T.DoubleSide })
  const thread = new T.MeshStandardMaterial({ color: 0x55555a, roughness: 0.7 })
  function ribbon(knots, lap) {
    const path = new T.CatmullRomCurve3(knots.map((p) => new T.Vector3(...p)))
    const edges = [[], []],
      positions = [],
      indices = []
    for (let i = 0; i <= 64; i++) {
      const t = i / 64,
        mid = path.getPointAt(t)
      const normal = lap
        ? new T.Vector3(-0.6 * Math.cos(Math.PI * t), 0.6, 1)
        : new T.Vector3(0, Math.max(0, 1 - 2 * t), Math.min(1, t * 3))
      const across = normal.cross(path.getTangentAt(t)).normalize()
      for (let j = 0; j < 2; j++) {
        const p = mid.clone().addScaledVector(across, (j - 0.5) * 0.048)
        edges[j].push(p)
        positions.push(...p.toArray())
      }
      const k = 2 * i
      if (i) indices.push(k - 2, k - 1, k, k, k - 1, k + 1)
    }
    const geom = new T.BufferGeometry()
    geom.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
    geom.setIndex(indices)
    geom.computeVertexNormals()
    group.add(new T.Mesh(geom, web))
    for (const p of edges)
      group.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p), 64, 0.0012, 5), thread))
  }
  ribbon([
    [-0.302, 0.74, -0.45],
    [-0.243, 0.691, -0.246],
    [-0.196, 0.68, -0.138],
    [-0.153, 0.652, -0.057],
    [-0.121, 0.586, 0.063],
    [-0.075, 0.521, 0.136],
    [-0.036, 0.435, 0.178],
    [0.031, 0.326, 0.211],
    [0.107, 0.214, 0.212],
    [0.22, 0.139, 0.169],
    [0.287, 0.037, 0.06],
  ])
  ribbon(
    [
      [-0.297, -0.122, -0.092],
      [-0.275, 0.013, 0.108],
      [-0.19, 0.161, 0.204],
      [0, 0.166, 0.241],
      [0.198, 0.14, 0.193],
      [0.287, 0.037, 0.06],
    ],
    true,
  )
  return group
}

export async function onSet(drive, people) {
  const asset = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('../cpp_avatar/kowamote/out/kowamote_v1.vrm', import.meta.url).href)
  const actor = asset.scene
  const player = kowamotePlayer(asset)
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  const seat = new T.Group()
  seat.name = 'SedanDriver'
  seat.add(fastened(drive.car.userData))
  drive.car.add(seat)
  const outside = new T.Group()
  outside.position.set(7.832, 0.007, 43.385)
  outside.rotation.y = Math.PI - 0.322
  contact(outside, 0, 0, 0.88, 0.67, 0.007)
  people.verge.add(outside)
  function pose(s, pov) {
    seat.visible = !s.roadside && pov !== 'sedan'
    const visible = s.roadside && !people.cop
    outside.visible = visible
    const parent = visible ? outside : seat
    if (actor.parent !== parent) parent.add(actor)
    if (!visible) player.seek('Drive', 0)
    else {
      const t = Math.max(0, s.seconds - 24)
      if (t < 1.6) player.seek('LookDown', t)
      else player.seek('LowerGlasses', t - 1.6)
      const k = people.kanamori.actor
      k.rotation.y = -0.322
      k.getObjectByName('spine').rotation.x = 0.023
      k.getObjectByName('head').rotation.set(-0.11, 0.01, -0.013)
      k.traverse((o) => {
        if (!o.morphTargetDictionary) return
        for (const [key, i] of Object.entries(o.morphTargetDictionary))
          o.morphTargetInfluences[i] = { surprised: 0.62, sad: 0.34, relaxed: 0.04, lookUp: 0.42 }[key] || 0
      })
    }
  }
  return { actor, seat, outside, player, pose }
}
