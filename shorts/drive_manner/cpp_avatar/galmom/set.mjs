// Preview props stay outside the actor and both existing vehicle files.
import * as T from 'three'
// Right shoulder and lap paths in millimetres from the wagon seat anchor.
// The upper path follows the Drive pose across the hood and T-shirt.
function seatbelt(seat) {
  const root = new T.Group()
  root.position.fromArray(seat.driver_hip)
  const webbing = new T.MeshStandardMaterial({ color: 0x23222a, roughness: 0.81, side: T.DoubleSide })
  const edge = new T.MeshStandardMaterial({ color: 0x44424c, roughness: 0.75 })
  function strip(lap, points) {
    const curve = new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p).multiplyScalar(0.001)))
    const v = [],
      ix = [],
      edges = [[], []]
    for (let i = 0; i <= 72; i++) {
      const t = i / 72,
        mid = curve.getPointAt(t)
      const normal = lap
        ? new T.Vector3(-0.83 * Math.cos(t * Math.PI), 0.7, 1)
        : new T.Vector3(0, Math.max(0, 1 - t * 1.95), Math.min(1, 2.71 * t))
      const width = normal.cross(curve.getTangentAt(t)).normalize()
      for (let j = 0; j < 2; j++) {
        const p = mid.clone().addScaledVector(width, (j - 0.5) * 0.042)
        v.push(...p.toArray())
        edges[j].push(p)
      }
      const k = i * 2
      if (i) ix.push(k - 2, k - 1, k, k, k - 1, k + 1)
    }
    const shape = new T.BufferGeometry()
    shape.setIndex(ix)
    shape.setAttribute('position', new T.Float32BufferAttribute(v, 3))
    shape.computeVertexNormals()
    root.add(new T.Mesh(shape, webbing))
    for (const side of edges)
      root.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(side), 72, 0.00125, 6), edge))
  }
  strip(false, [
    [-365, 719, -332],
    [-158, 467, -109],
    [-112, 422, 12],
    [-94, 386, 67],
    [-72, 353, 99],
    [-51, 315, 121],
    [-29, 277, 129],
    [0, 245, 123],
    [72, 166, 110],
    [119, 128, 121],
    [163, 93, 115],
    [225, 17, 73],
  ])
  strip(true, [
    [-235, -112, -74],
    [-211, 33, 83],
    [-139, 92, 143],
    [2, 103, 152],
    [139, 94, 133],
    [225, 17, 73],
  ])
  return root
}

function radial(stops) {
  const c = document.createElement('canvas')
  c.width = c.height = 256
  const ctx = c.getContext('2d')
  const gradient = ctx.createRadialGradient(128, 128, 0, 128, 128, 128)
  for (const [f, a] of stops) gradient.addColorStop(f, 'rgba(255,255,255,' + a + ')')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, 256, 256)
  return new T.CanvasTexture(c)
}
export function props(scene) {
  const feather = radial([
    [0, 1],
    [0.41, 0.865],
    [0.71, 0.4],
    [0.9, 0.062],
    [1, 0],
  ])
  const pad = radial([
    [0, 1],
    [0.67, 1],
    [0.94, 0.19],
    [1, 0],
  ])
  function disk(x, z, w, h, color, opacity = 1, map = feather, y = 0.001) {
    const obj = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.MeshBasicMaterial({
        color,
        map,
        opacity,
        transparent: true,
        depthWrite: false,
      }),
    )
    obj.position.set(x, y, z)
    obj.rotation.x = -Math.PI / 2
    obj.renderOrder = y * 10000 - 20
    scene.add(obj)
    return obj
  }
  const concrete = disk(0, 0, 17, 17, 0xb1aeb0, 1, pad, -0.001)
  const shade = disk(0, 0, 2.8, 5.36, 0x2a252b, 0.61)
  const tyres = []
  for (const side of [-1, 1])
    for (const axle of [-1, 1]) {
      tyres.push(disk(side * 0.719, axle * 1.27, 0.56, 0.73, 0x19151c, 0.86))
    }
  const feet = [-1, 1].map(() => disk(0, 0, 0.24, 0.46, 0x4d434d, 0.29))
  const bounce = disk(0, 0, 0.94, 0.65, 0x433442, 0.095)
  let harness
  return (vrm, car, drive, rig, studio) => {
    const outside = car && !studio
    concrete.visible = outside
    for (const m of [shade, ...tyres]) m.visible = car
    if (drive && !harness) {
      harness = seatbelt(rig.car.userData)
      scene.add(harness)
    }
    if (harness) harness.visible = drive
    bounce.visible = !!vrm
    let alpha = 0
    for (const [i, foot] of feet.entries()) {
      foot.visible = false
      if (!vrm) continue
      const bone = vrm.humanoid.getNormalizedBoneNode((i ? 'left' : 'right') + 'Foot')
      const q = bone.getWorldQuaternion(new T.Quaternion())
      const p = bone.localToWorld(new T.Vector3(0, -0.138, 0.046))
      const strength = 1 - T.MathUtils.smoothstep(p.y, 0.013, 0.28)
      if (!strength) continue
      alpha += strength
      foot.visible = true
      foot.position.set(p.x, 0.002, p.z)
      foot.rotation.z = new T.Euler().setFromQuaternion(q, 'YXZ').y
      foot.material.opacity = 0.37 * strength
    }
    if (vrm) {
      const p = vrm.humanoid.getNormalizedBoneNode('hips').getWorldPosition(new T.Vector3())
      bounce.position.set(p.x, 0.001, p.z)
      bounce.material.opacity = 0.065 * alpha
    }
  }
}
