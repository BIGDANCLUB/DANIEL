import * as T from 'three'

// Rasterize the interior surfaces in Car coordinates, then check every head vertex.
// z = seat surface, y = ceiling. Ignore the floor and the other seats.
export function clearance(car, actor) {
  const inv = car.matrixWorld.clone().invert(),
    v = new T.Vector3()
  const local = (o) => inv.clone().multiply(o.matrixWorld)
  const surface = (roof) => {
    const scale = 1000,
      w = 360,
      h = 460,
      depth = new Float32Array(w * h).fill(Infinity)
    const xy = (p) => [scale * (p.x + 0.618), scale * (roof ? p.z + 0.2 : p.y - 0.94), roof ? p.y : -p.z]
    car.getObjectByName(roof ? 'Greenhouse' : 'Cabin').traverse((o) => {
      if (!o.isMesh) return
      if (roof ? !/Liner|Roof|Trim/.test(o.material.name) : !/Hide|Trim|Fabric/.test(o.material.name))
        return
      const m = local(o),
        g = o.geometry
      const pts = Array.from({ length: g.attributes.position.count }, (_, i) =>
        xy(v.fromBufferAttribute(g.attributes.position, i).applyMatrix4(m)),
      )
      const pt = (i) => pts[g.index ? g.index.getX(i) : i]
      for (let i = 0; i < (g.index?.count ?? pts.length); i += 3) {
        const [x, y, z] = pt(i),
          [b, c, d] = pt(i + 1),
          [e, f, l] = pt(i + 2)
        if (roof ? Math.max(z, d, l) < 1.19 : Math.min(z, d, l) > 0.55) continue
        const den = (b - x) * (f - y) - (c - y) * (e - x)
        if (Math.abs(den) < 1e-8) continue
        for (
          let j = Math.max(0, Math.ceil(Math.min(y, c, f)));
          j <= Math.min(h - 1, Math.max(y, c, f));
          j++
        )
          for (
            let k = Math.max(0, Math.ceil(Math.min(x, b, e)));
            k <= Math.min(w - 1, Math.max(x, b, e));
            k++
          ) {
            const u = ((k - x) * (f - y) - (j - y) * (e - x)) / den,
              t = ((j - y) * (b - x) - (k - x) * (c - y)) / den
            if (u < 0 || t < 0 || u + t > 1) continue
            const a = j * w + k
            depth[a] = Math.min(depth[a], z + u * (d - z) + t * (l - z))
          }
      }
    })
    let gap = Infinity,
      count = 0
    actor.traverse((o) => {
      if (!o.isSkinnedMesh || !/Buzz|Face|Ears/.test(o.name)) return
      const m = local(o)
      for (let i = 0; i < o.geometry.attributes.position.count; i++) {
        const [x, y, z] = xy(o.getVertexPosition(i, v).applyMatrix4(m))
        const surface = depth[Math.round(x) + w * Math.round(y)]
        if (Number.isFinite(surface)) {
          gap = Math.min(gap, surface - z)
          count++
        }
      }
    })
    if (!count) throw Error('No samples')
    return { mm: +(gap * 1000).toFixed(2), count }
  }
  return { ceiling: surface(true), headrest: surface(false) }
}

// Minimum palm/finger distances to the circular steering rim centreline, in mm.
export function gripDistances(car, actor) {
  const { steering_center, steering_axis, steering_radius } = car.userData
  const c = new T.Vector3(...steering_center),
    axis = new T.Vector3(...steering_axis).normalize()
  const inv = car.matrixWorld.clone().invert(),
    p = new T.Vector3()
  const hands = { left: {}, right: {} }
  actor.traverse((o) => {
    if (!o.isSkinnedMesh || !o.name.includes('Palms') || o.material.name !== 'Sunlit skin') return
    const m = inv.clone().multiply(o.matrixWorld),
      g = o.geometry.attributes
    for (let i = 0; i < g.position.count; i++) {
      const bone = o.skeleton.bones[g.skinIndex.getX(i)].name
      const found = /^(right|left)(Hand|Thumb|Little|Ring|Middle|Index)/.exec(bone)
      if (!found) continue
      const [, side, digit] = found
      o.getVertexPosition(i, p).applyMatrix4(m).sub(c)
      const d = p.dot(axis)
      const radial = p.addScaledVector(axis, -d).length() - steering_radius
      const distance = 1000 * Math.hypot(d, radial)
      hands[side][digit] = Math.min(hands[side][digit] ?? Infinity, +distance.toFixed(2))
    }
  })
  if (Object.values(hands).some((h) => Object.keys(h).length !== 6)) throw Error('missing steering grip')
  return hands
}
