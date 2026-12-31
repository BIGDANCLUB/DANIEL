// A fitted cushion profile in driver-hip coordinates, including the bolsters
// and the headrest. Apply the correction in the inverse blended skin matrix,
// leaving the wagon and the skeletal animation untouched.
import * as T from 'three'
const { smoothstep: sm, lerp } = T.MathUtils
export function seatFit(actor) {
  const items = []
  let rig
  actor.traverse((o) => {
    if (
      !o.isSkinnedMesh ||
      !/^(01__Face_[12]$|0[456]|Kanzashi|Shawl|Obi|Musubi|Kosode|Susoyo|.*(Sleeve|Awase|Tabi)$)/.test(
        o.name,
      )
    )
      return
    rig = o.skeleton
    const { position: p, skinIndex: j, skinWeight: w } = o.geometry.attributes
    const hem = o.name === 'Susoyo'
    items.push({
      p,
      j,
      w,
      hem,
      shoe: o.name.endsWith('Tabi'),
      bow: o.name.startsWith('Musubi'),
      src: hem ? p : p.clone(),
    })
  })
  let prev = 0
  const m = new T.Matrix4(),
    v = new T.Vector3(),
    delta = new T.Vector3()
  return (inv, sit, lean) => {
    const same = (sit === 0 || sit === 1) && prev === (sit ? sit + lean : 0)
    if (same && !sit) return
    prev = sit === 1 ? 1 + lean : sit
    const transforms = rig.bones.map(
      (b, i) =>
        new T.Matrix4().multiplyMatrices(inv, b.matrixWorld).multiply(rig.boneInverses[i]).elements,
    )
    for (const { p, j, w, src, hem, shoe, bow } of items) {
      if (same && !hem) continue
      if (!sit) {
        if (!hem) p.copyArray(src.array)
        p.needsUpdate = true
        continue
      }
      for (let i = 0; i < p.count; i++) {
        const x = src.getX(i),
          y = src.getY(i),
          z = src.getZ(i)
        if (shoe) {
          p.setXYZ(i, x, y + 0.008 * sit * (1 - sm(y, 0, 0.055)), z)
          continue
        }
        if (z > 0.126 && !hem) continue
        const e = m.elements
        e.fill(0)
        for (let k = 0; k < 4; k++) {
          const weight = w.getComponent(i, k)
          if (!weight) continue
          const b = transforms[j.getComponent(i, k)]
          for (let l = 0; l < 16; l++) e[l] += b[l] * weight
        }
        v.set(x, y, z).applyMatrix4(m)
        const h = v.y
        let wall = -0.068 - 0.088 * sm(h, 0.108, 0.396) + 0.066 * sm(Math.abs(v.x), 0.09, 0.174)
        wall = lerp(
          wall,
          -0.097 - 0.02 * sm(h, 0.67, 0.75) - 0.043 * sm(Math.abs(v.x), 0.104, 0.16),
          sm(h, 0.46, 0.55),
        )
        if (bow) wall -= 0.003
        // Progressively flatten the layers nearest the seat.
        const start = wall + 0.048
        if (v.z < start) {
          const depth = start - v.z
          const shift = (depth - (0.048 * depth) / (0.048 + depth)) * sit
          delta.set(0, 0, shift)
          m.setPosition(0, 0, 0).invert()
          delta.applyMatrix4(m)
          p.setXYZ(i, x + delta.x, y + delta.y, z + delta.z)
        } else if (!hem) p.setXYZ(i, x, y, z)
      }
      p.needsUpdate = true
    }
  }
}
