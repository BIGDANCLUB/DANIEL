import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'

const smooth = T.MathUtils.smoothstep

function seatbelt(hip) {
  const group = new T.Group()
  group.name = 'Fastened_rear_right'
  group.position.fromArray(hip)
  const web = new T.MeshStandardMaterial({ color: 0x222630, roughness: 0.83, side: T.DoubleSide })
  const edge = new T.MeshStandardMaterial({ color: 0x4e5058, roughness: 0.7 })
  function band(path, lap) {
    const curve = new T.CatmullRomCurve3(path.map((a) => new T.Vector3(...a)))
    const vertices = [],
      indices = [],
      rails = [[], []]
    for (let i = 0; i <= 64; i++) {
      const t = i / 64,
        p = curve.getPointAt(t),
        along = curve.getTangentAt(t)
      const across = lap ? new T.Vector3(0, 1, -0.51) : new T.Vector3(0.96, 0.72, -0.014)
      across.addScaledVector(along, -across.dot(along)).normalize()
      for (let j = 0; j < 2; j++) {
        const q = p.clone().addScaledVector(across, (j - 0.5) * 0.044)
        vertices.push(...q.toArray())
        rails[j].push(q)
      }
      const n = i * 2
      if (i) indices.push(n - 2, n - 1, n, n, n - 1, n + 1)
    }
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(vertices, 3))
    g.setIndex(indices)
    g.computeVertexNormals()
    group.add(new T.Mesh(g, web))
    for (const rail of rails)
      group.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(rail), 64, 0.0012, 6), edge))
  }
  band([
    [-0.323, 0.715, -0.25],
    [-0.207, 0.583, -0.132],
    [-0.142, 0.493, -0.012],
    [-0.119, 0.466, 0.106],
    [-0.093, 0.411, 0.155],
    [-0.057, 0.337, 0.169],
    [0.012, 0.25, 0.148],
    [0.088, 0.172, 0.129],
    [0.178, 0.091, 0.124],
    [0.235, 0.012, 0.067],
  ])
  band(
    [
      [-0.247, -0.045, -0.096],
      [-0.22, 0.032, 0.054],
      [-0.177, 0.086, 0.144],
      [-0.061, 0.116, 0.164],
      [0.087, 0.101, 0.166],
      [0.182, 0.073, 0.14],
      [0.235, 0.012, 0.067],
    ],
    true,
  )
  for (const [color, y] of [
    [0x21212b, -0.017],
    [0xbc3529, 0.014],
  ]) {
    const m = new T.Mesh(
      new T.BoxGeometry(0.048, color === 0xbc3529 ? 0.014 : 0.061, 0.069),
      new T.MeshStandardMaterial({ color }),
    )
    m.position.set(0.24, y, 0.06)
    group.add(m)
  }
  return group
}

export async function passenger(car) {
  const gltf = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('./out/husband_v1.vrm', import.meta.url).href)
  const { radians, rotationOrder, expressions } = gltf.parser.json.extras.husbandPose
  const actor = gltf.scene,
    vrm = gltf.userData.vrm
  vrm.update(0)
  const bone = (k) => actor.getObjectByName(k)
  const hip = car.userData.seats.find((v) => v.row === 2 && v.position === 'right').hip
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  actor.position.fromArray(hip).sub(bone('hips').position)
  const group = new T.Group(),
    belt = seatbelt(hip)
  group.name = 'Husband'
  group.add(actor, belt)
  car.add(group)
  function pose(t, shrink = 0) {
    for (const [name, r] of Object.entries(radians)) bone(name).rotation.set(...r, rotationOrder)
    const head = bone('head'),
      em = vrm.expressionManager
    const watch = 0.5 + 0.5 * Math.cos(1.24 * t)
    head.rotation.y += 0.22 * watch
    head.rotation.x += 0.055 * watch + 0.12 * shrink
    head.rotation.z -= 0.032 * shrink
    bone('neck').rotation.x += 0.064 * shrink
    bone('upperChest').rotation.x += 0.044 * shrink + 0.009 * Math.sin(t * 3)
    em.resetValues()
    for (const [k, v] of Object.entries(expressions)) em.setValue(k, v)
    em.setValue('blink', 1 - smooth(Math.abs(((t + 1.95) % 4.57) - 2.285), 0.02, 0.126))
    em.update()
  }
  pose(0)
  return { group, actor, vrm, pose, belt, bone }
}
