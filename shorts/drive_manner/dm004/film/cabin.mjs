import * as T from 'three'

// Dimensions in mm from the seated hip joint. The first three components
// trace the shoulder, knit and buckle. The last two roll the strap across
// the curved surface without changing the strap width.
const fit = [
  [-222, 644, -304, 0.36, -0.19],
  [-137, 493, -103, 0.36, -0.19],
  [-86, 409, 7, 0.35, -0.19],
  [-63, 370, 52, 0.38, -0.1],
  [-46, 340, 90, 0.37, -0.13],
  [-29, 313, 124, 0.43, -0.18],
  [-16, 296, 138, 0.55, -0.18],
  [0, 278, 145, 0.79, -0.09],
  [14, 260, 145, 0.77, 0.03],
  [28, 240, 138, 0.68, 0.08],
  [43, 220, 120, 0.48, 0.01],
  [58, 200, 101, 0.37, -0.4],
  [80, 172, 85, 0.51, -0.53],
  [136, 98, 68, 0.69, -0.51],
  [235, 3, 44, 0.69, -0.72],
]
// Apply the pressure in seated coordinates to the knit and its outline.
// Keep the full strap width supported, blending out towards the side seams.
function pressure(y) {
  return T.MathUtils.smoothstep(y, 173, 254) * (1 - T.MathUtils.smoothstep(y, 285, 354))
}

function tailor(actor, belt) {
  const local = belt.matrixWorld.clone().invert()
  actor.traverse((o) => {
    if (!o.isSkinnedMesh || !o.name.startsWith('12__Rib_knit')) return
    const g = o.geometry
    const { position, skinIndex, skinWeight } = g.attributes
    const toBelt = local.clone().multiply(o.matrixWorld)
    const shade = g.attributes.color
    o.skeleton.update()
    for (let i = 0; i < position.count; i++) {
      const p = o.getVertexPosition(i, new T.Vector3()).applyMatrix4(toBelt).multiplyScalar(1000)
      const weight = pressure(p.y) * T.MathUtils.smoothstep(p.z, 45, 93)
      if (!weight) continue
      const d = Math.abs(p.x + (p.y - 278) * 0.75) * 0.8
      const valley = 1 - T.MathUtils.smoothstep(d, 20, 49)
      const ridge = Math.exp(-(((d - 53) / 24) ** 2))
      const dz = weight * (0.006 * ridge - 0.021 * valley)
      const factor = 1 - weight * (0.68 * valley - 0.095 * ridge)
      shade.setXYZ(i, factor * shade.getX(i), factor * shade.getY(i), factor * shade.getZ(i))
      // Transform the offset back through this vertex's weighted skin matrix.
      const skin = new T.Matrix4().multiplyScalar(0)
      for (let j = 0; j < 4; j++) {
        const index = skinIndex.getComponent(i, j)
        const w = skinWeight.getComponent(i, j)
        if (!w) continue
        for (let k = 0; k < 16; k++) skin.elements[k] += w * o.skeleton.boneMatrices[index * 16 + k]
      }
      skin.premultiply(o.bindMatrixInverse).premultiply(toBelt).multiply(o.bindMatrix)
      const delta = new T.Vector3(0, 0, dz).applyMatrix3(new T.Matrix3().setFromMatrix4(skin).invert())
      const vertex = new T.Vector3().fromBufferAttribute(position, i).add(delta)
      position.setXYZ(i, vertex.x, vertex.y, vertex.z)
    }
    position.needsUpdate = true
    g.computeVertexNormals()
    shade.needsUpdate = true
  })
}

function strapEdges() {
  const curve = (get) => new T.CatmullRomCurve3(fit.map(get), false, 'catmullrom')
  const seam = curve(([x, y, z]) => new T.Vector3(x, y, z).multiplyScalar(0.001))
  const roll = curve(([, , , y, z]) => new T.Vector3(1, y, z))
  const edges = [[], []]
  for (let i = 0; i <= 224; i++) {
    const u = i / 224,
      p = seam.getPoint(u),
      across = roll.getPoint(u).normalize()
    for (const side of [0, 1]) {
      const edge = p.clone().addScaledVector(across, side ? 0.0195 : -0.0195)
      edge.z -= 0.018 * pressure(edge.y * 1000)
      edges[side].push(edge)
    }
  }
  return edges
}

function webbing(belt) {
  const [strap, left, right] = belt.children
  const edges = strapEdges()
  const points = [],
    indices = []
  for (let i = 0; i < edges[0].length; i++) {
    points.push(edges[0][i], edges[1][i])
    const j = 2 * i
    if (j) indices.push(j - 2, j - 1, j, j, j - 1, j + 1)
  }
  const geo = new T.BufferGeometry().setFromPoints(points)
  geo.setIndex(indices)
  geo.computeVertexNormals()
  strap.geometry = geo
  strap.material = strap.material.clone()
  strap.material.color.setHex(0x343440)
  for (const [i, edge] of [left, right].entries())
    edge.geometry = new T.TubeGeometry(new T.CatmullRomCurve3(edges[i]), 224, 0.00082, 6)
}

// Match the 172 mm circle and 31 mm leather grip of the VRM Drive pose.
// Recess the side spokes below the little fingers. Work in wheel space
// so that the grip follows the steering column when the car turns.
function wheel(q) {
  const rig = q.drives.kei.car.userData
  const axis = new T.Vector3().fromArray(rig.steering_axis)
  const up = axis.clone().cross(new T.Vector3(1, 0, 0))
  const p = new T.Vector3()
  q.kei.getObjectByName('SteeringWheel').traverse((o) => {
    if (!o.isMesh) return
    const attr = o.geometry.attributes.position
    for (let i = 0; i < attr.count; i++) {
      p.fromBufferAttribute(attr, i)
      const y = p.dot(up),
        z = p.dot(axis),
        a = Math.atan2(y, Math.abs(p.x))
      const r = Math.hypot(p.x, y),
        u = 1 - T.MathUtils.smoothstep(Math.abs(a), 0.4, 0.72)
      if (!u) continue
      if (['Seal', 'Thread'].includes(o.material.name) && r > 0.15) {
        // The raised seams would lie under the fingers.
        const k = 0.172008 / r
        p.x *= k
        p.addScaledVector(up, y * (k - 1)).addScaledVector(axis, -z)
      } else if (o.material.name === 'Trim' && r > 0.15) {
        const k = 1 - (u * (r - 0.172008) * (1 - 0.01535 / (0.0153 + 0.0012 * Math.cos(a) ** 12))) / r
        p.x *= k
        p.addScaledVector(up, y * (k - 1)).addScaledVector(
          axis,
          u * ((z - 0.003 * Math.cos(2 * a)) * 0.96 - z),
        )
      } else {
        p.addScaledVector(up, -0.025 * u * T.MathUtils.smoothstep(Math.abs(p.x), 0.075, 0.139))
      }
      attr.setXYZ(i, p.x, p.y, p.z)
    }
    attr.needsUpdate = true
  })
}
export function fitCabin(q) {
  portraitLight(q.people.minase.actor)
  tailor(q.people.minase.actor, q.people.minase.seat.children[1])
  webbing(q.people.minase.seat.children[1])
  wheel(q)
}

// A soft fill on the existing blush and the two painted iris highlights.
// Use the same UVs on the eyelid covers, so the colour follows the blink.
function portraitLight(actor) {
  const seen = new Set()
  actor.traverse((o) => {
    for (const m of [o.material].flat()) {
      if (!m?.isMToonMaterial || m.isOutline || seen.has(m)) continue
      seen.add(m)
      const iris = m.name.includes('violet slate iris')
      if (!iris && !m.name.includes('complexion')) continue
      const tint = iris
        ? `
        float glint = smoothstep(0.53,0.95,sampledDiffuseColor.r);
        col += vec3(0.22,0.24,0.27)*glint;
      `
        : `
        vec2 cheek = (vec2(abs(vUv.x-0.5),vUv.y)-vec2(0.282,0.552))/vec2(0.118,0.064);
        col=mix(col,vec3(1.0,0.30,0.29),0.16*exp(-dot(cheek,cheek)));
      `
      const output = 'gl_FragColor = vec4( col, diffuseColor.a );'
      const ix = m.fragmentShader.lastIndexOf(output)
      if (ix < 0) throw Error('Missing MToon colour output')
      m.fragmentShader = m.fragmentShader.slice(0, ix) + tint + m.fragmentShader.slice(ix)
      m.needsUpdate = true
    }
  })
}
