import * as T from 'three'
import { legs } from '../../omairi3d/gait.mjs'

const { sin, cos, atan2, hypot, sqrt, min, max, acos, abs } = Math
const V = () => new T.Vector3()
const { smoothstep: sm, lerp } = T.MathUtils
const sides = ['left', 'right']

// Keep the timing, sway, bob and arm action of gait.legs. Resolve the last
// few mm with v8's nonvertical rest bones and keep a planted zori level.
export function stride(actor, bone) {
  const gait = legs(actor, bone)
  const at = (k) => actor.worldToLocal(bone(k).getWorldPosition(V()))
  const hips = bone('hips'),
    base = hips.position.y
  const limbs = sides.map((s) => {
    const thigh = bone(s + 'UpperLeg'),
      shin = bone(s + 'LowerLeg'),
      foot = bone(s + 'Foot')
    const h = at(s + 'UpperLeg'),
      ankle = at(s + 'Foot')
    const pitch = (p) => atan2(-p.z, -p.y)
    return {
      s,
      thigh,
      shin,
      foot,
      h,
      ankle,
      a: hypot(shin.position.y, shin.position.z),
      b: hypot(foot.position.y, foot.position.z),
      u: pitch(shin.position),
      v: pitch(foot.position),
    }
  })
  return (P) => {
    if (!P.moving) return
    gait.step(P, { arms: 0.29, height: 0.46 })
    let drop = base - hips.position.y
    for (const l of limbs) {
      const f = P.feet[l.s]
      l.lift = 0.049 * f.lift * min(1, f.len / 0.9)
      l.dz = f.z - P.d + l.ankle.z - l.h.z
      l.dy = l.h.y - l.ankle.y - l.lift
      drop = max(drop, l.dy - sqrt(max(0, (l.a + l.b) ** 2 - l.dz ** 2)))
    }
    hips.position.y = base - drop
    for (const l of limbs) {
      const { dz, dy, a, b } = l,
        length = hypot(dz, dy - drop)
      const ac = (x) => acos(max(-1, min(1, x)))
      const A = ac((a * a + length * length - b * b) / (2 * a * length))
      const K = ac((length * length - a * a - b * b) / (2 * a * b))
      const up = -atan2(dz, dy - drop) - A - l.u,
        knee = K + l.u - l.v
      l.thigh.rotation.set(up, 0, 0)
      l.shin.rotation.set(knee, 0, 0)
      l.foot.rotation.set(-up - knee, 0, 0)
    }
  }
}

// Each ring encloses both legs. Use the actual ankle and knee centres in
// actor space, independently of the actor's world placement and yaw.
export function hem(actor, bone) {
  const o = actor.getObjectByName('Susomawashi'),
    pos = o.geometry.attributes.position
  const rest = pos.array.slice(),
    p = V(),
    q = V()
  const hips = bone('hips'),
    bind = hips.matrixWorld.clone()
  const local = new T.Matrix4(),
    unpose = new T.Matrix4()
  const at = (k) => bone(k).getWorldPosition(V()).applyMatrix4(local)
  const leg = (s) => ['UpperLeg', 'LowerLeg', 'Foot'].map((n) => at(s + n))
  local.copy(actor.matrixWorld).invert()
  const refs = sides.map(leg)
  // Match the cut in tailoring.lower. Redistribute each ring over its
  // arc length, so the print does not stretch only at the side seams.
  const [cols, rows] = o.userData.rings
  const lengths = new Float32Array(cols),
    row = new Float32Array(cols * 3)
  function even(i) {
    row.set(pos.array.subarray(i * 3, (i + cols) * 3))
    for (let j = 1; j < cols; j++) {
      const k = j * 3
      lengths[j] =
        lengths[j - 1] +
        hypot(row[k] - row[k - 3], row[k + 1] - row[k - 2], row[k + 2] - row[k - 1])
    }
    let k = 1
    for (let j = 1; j < cols - 1; j++) {
      const d = (lengths[cols - 1] * j) / (cols - 1)
      while (lengths[k] < d) k++
      const t = (d - lengths[k - 1]) / (lengths[k] - lengths[k - 1])
      p.fromArray(row, (k - 1) * 3).lerp(q.fromArray(row, k * 3), t)
      pos.setXYZ(i + j, p.x, p.y, p.z)
    }
  }
  return () => {
    local.copy(actor.matrixWorld).invert()
    unpose.copy(hips.matrixWorld).invert().multiply(actor.matrixWorld).premultiply(bind)
    const legs = sides.map(leg)
    const sample = (side, y) => {
      const [h, k, a] = legs[side],
        [H, K, A] = refs[side]
      const t = Math.min(1, Math.max(0, (y - A.y) / (K.y - A.y)))
      const z = lerp(a.z - A.z, k.z - K.z, t)
      return y < K.y ? z : lerp(z, h.z - H.z, sm(y, K.y, H.y))
    }
    const drop = bind.elements[13] - hips.position.y
    const lift = max(...legs.map((l, i) => l[2].y - refs[i][2].y))
    for (let i = 0; i < pos.count; i++) {
      p.fromArray(rest, 3 * i)
      if (p.y < 0.984) {
        const l = sample(0, p.y),
          r = sample(1, p.y)
        const center = (l + r) * 0.5,
          gap = abs(l - r) * 0.5
        // A rounded rectangle elongated between the lead and trailing feet.
        const side = Math.tanh((p.z + 0.003) * 24)
        const low = 1 - sm(p.y, 0.12, 0.45)
        const splay = (l - r) * 0.5 * side * 0.37 * (1 - sm(abs(p.x), 0.01, 0.155))
        q.set(p.x + splay, p.y - drop + (drop + lift) * low, p.z + center + gap * side * 1.02)
        q.applyMatrix4(unpose)
        p.lerp(q, 1 - sm(p.y, 0.76, 0.984))
      }
      pos.setXYZ(i, p.x, p.y, p.z)
    }
    for (let i = 0; i < rows; i++) even(i * cols)
    pos.needsUpdate = true
  }
}

// The cuff stays on the forearm. Interpolate the hanging part of the
// flat pattern in upper-chest space to avoid twisting it round the elbow.
export function sleeves(actor, bone) {
  const chest = bone('upperChest')
  const bind = chest.matrixWorld.clone(),
    inv = new T.Matrix4()
  const p = V(),
    q = V(),
    v = V(),
    target = V()
  const pieces = sides.map((side, i) => {
    const mesh = actor.getObjectByName(i ? 'RightSode' : 'LeftSode')
    const g = mesh.geometry,
      { position, skinIndex, skinWeight, _drape } = g.attributes
    const weights = skinWeight.clone()
    const rest = position.clone(),
      fold = g.morphAttributes.position[0]
    const joints = [3, i ? 30 : 7, i ? 31 : 8].map((j) => ({ j, m: new T.Matrix4() }))
    for (let j = 0; j < position.count; j++) {
      skinIndex.setXYZW(j, 3, 0, 0, 0)
      skinWeight.setXYZW(j, 1, 0, 0, 0)
    }
    const s = i ? -1 : 1,
      hand = bone(side + 'Hand')
    return (a, b, t) => {
      const amount = (key) => (key === 'spread' || key === 'T' || (i && key === 'point') ? 0 : 1)
      const closed = lerp(amount(a), amount(b), t)
      for (const j of joints)
        j.m
          .multiplyMatrices(inv, mesh.skeleton.bones[j.j].matrixWorld)
          .multiply(mesh.skeleton.boneInverses[j.j])
      const wrist = hand.getWorldPosition(V()).applyMatrix4(inv)
      function edge(k, u, x) {
        const f = (u - 0.34) / 0.66
        if (k === 'cover')
          return x.set(s * (0.252 - 0.079 * f), 0.914 + 0.05 * f, 0.124 + 0.137 * f)
        if (k === 'bow' || k === 'fold')
          return x.set(s * (0.231 - 0.036 * f), 0.755 - 0.062 * f, 0.016 + 0.212 * f)
        return x.set(s * (0.217 + 0.011 * f), 0.754 - 0.114 * f, wrist.z - 0.256 + 0.12 * f)
      }
      for (let k = 0; k < position.count; k++) {
        v.fromBufferAttribute(rest, k)
        const w = _drape.getY(k),
          u = _drape.getX(k)
        p.set(0, 0, 0)
        for (let l = 0; l < 3; l++) {
          const wt = weights.getComponent(k, l)
          if (wt === 0) continue
          const M = joints[l].m
          q.copy(v)
          if (closed) q.addScaledVector(target.fromBufferAttribute(fold, k), closed)
          p.addScaledVector(q.applyMatrix4(M), wt)
        }
        if (w > 0 && closed > 0) {
          const f = amount(a) ? (amount(b) ? t : 0) : 1
          edge(a, u, target).lerp(edge(b, u, q), f)
          target.x += s * (0.034 * _drape.getZ(k) + 0.004 * sin(32 * u))
          target.y += 0.006 * cos(u * 17)
          p.lerp(target, w * closed)
        }
        // A padded clearance around the obi. Smooth the contact over a
        // few centimetres so the inside of the sleeve does not flatten.
        const limit = 0.178 - 0.039 * sm(-p.z, 0.132, 0.21) - 0.176 * sm(p.z, 0.116, 0.175)
        const delta = s * p.x - limit
        p.x += s * (Math.sqrt(delta * delta + 0.00024) - delta) * 0.5 * (1 - sm(p.y, 1.19, 1.27))
        position.setXYZ(k, p.x, p.y, p.z)
      }
      position.needsUpdate = true
    }
  })
  return (a, b, t) => {
    inv.copy(chest.matrixWorld).invert().premultiply(bind)
    for (const render of pieces) render(a, b, t)
  }
}
