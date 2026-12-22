import * as T from 'three'
const vec = (...a) => new T.Vector3(...a)
const round = (x) => +(x * 1000).toFixed(2)
const mm = (p) => p.toArray().map(round)
function geoNumber(o) {
  for (; o; o = o.parent) if (/^\d\d/.test(o.name)) return parseInt(o.name)
  return -1
}
function surface(m, partIds) {
  const result = [],
    mat = new T.MeshBasicMaterial({ side: T.DoubleSide })
  const p = vec()
  m.player.actor.traverse((o) => {
    if (
      !o.isSkinnedMesh ||
      !partIds.includes(geoNumber(o)) ||
      [o.material].flat()[0].name.includes('Contour')
    )
      return
    const coords = new Float32Array(o.geometry.attributes.position.count * 3)
    for (let k = 0; k < coords.length / 3; k++)
      o.getVertexPosition(k, p)
        .applyMatrix4(o.matrixWorld)
        .sub(m.hip)
        .toArray(coords, 3 * k)
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.BufferAttribute(coords, 3))
    g.setIndex(o.geometry.index)
    result.push(new T.Mesh(g, mat))
  })
  return result
}
function beltTest(m, lap) {
  const body = surface(m, lap ? [10, 17] : [8, 9, 10, 11])
  const belt = m.player.webbing.getObjectByName(lap ? 'Lap' : 'Shoulder')
  const ray = new T.Raycaster()
  const attr = belt.geometry.attributes.position
  const samples = []
  for (let j = 0; j < attr.count; j += 2) {
    const p = vec().fromBufferAttribute(attr, j),
      q = vec().fromBufferAttribute(attr, j + 1)
    const mid = p.clone().lerp(q, 0.5)
    const normal = lap ? vec(0, 1, 0.66) : vec(0, T.MathUtils.smoothstep(mid.y, 0.434, 0.55) * 6, 1)
    normal.normalize()
    const values = [0, 0.5, 1].map((t) => {
      const v = p.clone().lerp(q, t)
      ray.set(v.addScaledVector(normal, 0.5), normal.clone().negate())
      const hit = ray.intersectObjects(body, false)[0]
      return hit ? round(hit.distance - 0.5) : null
    })
    samples.push([j / 2, ...mm(mid), ...values])
  }
  return samples
}
function handTest(m) {
  const v = vec(),
    a = vec(...m.spec.steering_axis),
    center = vec(...m.spec.steering_center)
  const rad = m.spec.steering_radius
  const stats = {}
  m.player.actor.traverse((o) => {
    if (!o.isSkinnedMesh || [o.material].flat()[0].name.includes('Contour')) return
    const id = geoNumber(o)
    if (![11, 12, 17].includes(id)) return
    const attr = o.geometry.attributes
    for (let j = 0; j < attr.position.count; j++) {
      o.getVertexPosition(j, v).applyMatrix4(o.matrixWorld).sub(center)
      const z = v.dot(a)
      const d = Math.hypot(Math.sqrt(Math.max(0, v.lengthSq() - z * z)) - rad, z) - 0.0168
      if (d > 0.14) continue
      const name =
        id === 12
          ? o.skeleton.bones[attr.skinIndex.getX(j)].name.replace(
              /(Metacarpal|Intermediate|Proximal|Distal)$/,
              '',
            )
          : id === 11
            ? 'Sleeve'
            : 'Thigh'
      const h = stats[name] ?? (stats[name] = { min: 1, under: 0, n: 0 })
      h.min = Math.min(h.min, round(d) / 1000)
      if (d < -0.0001) h.under++
      h.n++
    }
  })
  for (const h of Object.values(stats)) h.min = round(h.min)
  return stats
}
function inspect(m) {
  m.player.pose(0, 0)
  m.world.updateMatrixWorld(true)

  m.player.actor.traverse((o) => {
    if (o.isSkinnedMesh) {
      o.skeleton.update()
    }
  })
  const grip = handTest(m)
  const shoulder = beltTest(m, false),
    lap = beltTest(m, true)
  return { grip, shoulder, lap }
}

function must(test, message) {
  if (!test) throw new Error(message)
}
function eachVertex(actor, ids, visit) {
  const p = vec()
  actor.traverse((o) => {
    const id = geoNumber(o)
    if (!o.isSkinnedMesh || !ids.includes(id)) return
    for (let j = 0; j < o.geometry.attributes.position.count; j++) {
      o.getVertexPosition(j, p).applyMatrix4(o.matrixWorld)
      visit(p, id)
    }
  })
}
function headroom(m) {
  const { actor, bone, pose } = m.player
  pose(0, 0)
  const head = bone('head')
  const origin = head.matrixWorld.clone().invert()
  const shell = [],
    p = vec()
  // Hair, glasses and ears are rigidly bound to head. Work in head-local
  // space so a moving iris does not change the clearance sample.
  eachVertex(actor, [3, 4, 6, 7], (v) => shell.push(...v.applyMatrix4(origin).toArray()))
  const fixtures = m.shell.filter((o) => ['Cab', 'Coachwork', 'Trim', 'Greenhouse'].includes(o.name))
  const up = vec(0, 1, 0),
    right = vec(-1, 0, 0)
  const ray = new T.Raycaster()
  let roof = Infinity,
    glass = Infinity,
    arm = Infinity,
    shoe = Infinity
  const outside = (p, direction) => {
    ray.set(p, direction)
    return ray.intersectObjects(fixtures, true)[0]?.distance ?? Infinity
  }
  const outer = vec(1, 0, 0)
  eachVertex(actor, [11, 12, 18], (v, id) => {
    if (id === 18) shoe = Math.min(shoe, v.y - m.spec.floor_y)
    else if (v.x < outer.x) outer.copy(v)
  })
  arm = outside(outer, right)
  let drift = 0
  const takes = []
  for (const cut of [m.player.id + 7, 12]) {
    let peak = 0,
      end = 0,
      left = Infinity,
      rightmost = -Infinity
    for (let j = 0; j <= 45; j++) {
      const t = j / 30
      const { face, yaw } = pose(t, cut)
      if (face.aa > peak) peak = face.aa
      if (face.aa > 0.005) end = t
      left = Math.min(left, yaw)
      rightmost = Math.max(rightmost, yaw)
      for (const side of ['left', 'right']) {
        const target = vec(...m.player.data.grip[side].wrist).add(m.hip)
        drift = Math.max(
          drift,
          bone(side + 'Hand')
            .getWorldPosition(vec())
            .distanceTo(target),
        )
      }
      const highest = vec(0, -1, 0),
        side = vec(1, 0, 0)
      for (let k = 0; k < shell.length; k += 3) {
        p.fromArray(shell, k).applyMatrix4(head.matrixWorld)
        if (p.y > highest.y) highest.copy(p)
        if (p.x < side.x) side.copy(p)
      }
      roof = Math.min(roof, outside(highest, up))
      glass = Math.min(glass, outside(side, right))
      must(face.aa >= 0 && face.aa <= 1, 'vowel out of range')
      if (j === 0 || j === 45) must(face.aa === 0, 'lips did not close')
    }
    must(peak > 0.97, 'weak vowel')
    takes.push({
      cut,
      framesWithEndpoints: 46,
      peakAa: +peak.toFixed(4),
      lastVowelSeconds: +end.toFixed(3),
      yawDegrees: [left, rightmost].map((x) => +((x * 180) / Math.PI).toFixed(2)),
    })
  }
  return {
    roof: round(roof),
    windowOrFrame: round(glass),
    sleeveOrHandToTrim: round(arm),
    floor: round(shoe),
    wristDrift: round(drift),
    takes,
  }
}

export function test(m) {
  const { player } = m
  const { vrm, actor } = player
  const em = vrm.expressionManager
  const names = Object.keys(em.expressionMap)
  must(names.length === 23, 'expression count')
  for (const name of names) {
    em.resetValues()
    em.setValue(name, 1)
    em.update()
    let moved = false
    actor.traverse((o) => {
      for (const v of o.morphTargetInfluences || []) {
        must(Number.isFinite(v), name)
        if (v > 0.01) moved = true
      }
    })
    must(moved, name + ' has no active binding')
  }
  const { grip, shoulder, lap } = inspect(m)
  const nearest = (rows) => Math.min(...rows.flatMap((r) => r.slice(4)).filter((v) => v !== null))
  const rim = {}
  for (const [key, value] of Object.entries(grip)) {
    if (!/^(left|right)(Hand|Thumb|Index|Middle|Ring|Little)$/.test(key)) continue
    rim[key] = value.min
    must(Math.abs(value.min) < 1, key + ' contact outside 1 mm')
  }
  must(Object.keys(rim).length === 12, 'hand coverage')
  const room = headroom(m)
  const report = {
    model: m.spec.model,
    loadedExpressions: names,
    minimumRimDistancesMm: rim,
    webbingMm: { shoulder: nearest(shoulder), lap: nearest(lap) },
    clearanceMm: room,
  }
  for (const d of Object.values(report.webbingMm))
    must(d > 0 && Number.isFinite(d), 'belt crosses clothing')
  for (const d of [room.roof, room.windowOrFrame, room.sleeveOrHandToTrim])
    must(d > 0 && Number.isFinite(d), 'cabin clearance')
  must(Math.abs(room.floor) < 1 && room.wristDrift < 0.01, 'feet or wrists shifted')
  return report
}
