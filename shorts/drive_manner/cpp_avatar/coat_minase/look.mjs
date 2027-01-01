import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { applyLook as v8 } from '../v8/look/look.mjs'
import { fitBelt } from '../fitted_belt.mjs'
import { minase } from '../minase8.mjs'
import { applyShape } from '../v7hands/shapes.mjs'
import { stride } from '../kimono_minase/motion.mjs'
import { plan } from '../../omairi3d/gait.mjs'

const url = new URL('./out/coat_minase_v1.vrm', import.meta.url).href
function winter(root) {
  root.traverse((o) => {
    if (!o.isMesh || o.userData.line) return
    o.frustumCulled = false
    const m = o.material
    if (m.name !== 'Knit') return
    const wool = /Melton|Facing|Sleeves|Hood/.test(o.name),
      scarf = /Check|Tassels/.test(o.name)
    const u = m.userData.u
    m.side = T.DoubleSide
    m.roughness = wool || scarf ? 0.94 : 0.67
    u.uRim.value = wool ? 0.102 : 0.042
    u.uShade.value.set(...(wool ? [0.86, 0.84, 0.99] : [0.81, 0.78, 0.97]))
    u.uSpec.value = wool ? 0.09 : 0.19
    u.uLit.value.set(-0.24, 0.78)
    for (const c of o.children)
      if (c.userData.line) c.material.color.set(wool ? 0x876d58 : scarf ? 0x3e1524 : 0x231728)
  })
}
export function applyLook(root) {
  const style = v8(root)
  winter(root)
  return style
}

export async function coatMinase() {
  const g = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(url)
  const actor = g.scene,
    vrm = g.userData.vrm,
    em = vrm.expressionManager
  vrm.humanoid.autoUpdateHumanBones = false
  const bone = (k) => vrm.humanoid.getRawBoneNode(k)
  const { light } = applyLook(actor)
  const step = stride(actor, bone),
    base = bone('hips').position.clone()
  const joints = []
  bone('hips').traverse((o) => {
    if (o.isBone) joints.push(o)
  })
  const hems = ['BodiceMelton', 'BodiceFacing'].map((k) => {
    const p = actor.getObjectByName(k).geometry.attributes.position
    return { p, rest: p.array.slice() }
  })
  function pose(key = 'stand', face = {}, P, amount = 1) {
    for (const o of joints) o.quaternion.identity()
    bone('hips').position.copy(base)
    for (const s of [1, -1]) {
      const side = s === 1 ? 'left' : 'right',
        arm = bone(side + 'UpperArm'),
        fore = bone(side + 'LowerArm')
      arm.rotation.set(-0.035, -s * 0.065, -s * 1.22, 'ZXY')
      fore.rotation.set(0, -s * 0.19, -s * 0.21)
      if (key === 'raise' || key === 'reach') {
        const high = key === 'raise'
        const turn = new T.Quaternion().setFromEuler(
          new T.Euler(0, -s * (high ? 1.19 : 1.35), s * (high ? 1.04 + 0.075 * s : -0.1), 'YZX'),
        )
        arm.quaternion.slerp(turn, amount)
        fore.quaternion.slerp(
          new T.Quaternion().setFromEuler(new T.Euler(0, -s * (high ? 0.29 : 0.21), 0.08 * s)),
          amount,
        )
        applyShape(bone, side, 'soft', high ? 'fist' : 'open', amount)
      } else applyShape(bone, side, 'soft')
    }
    if (!['stand', 'raise', 'reach', 'walk'].includes(key)) throw Error('Unknown coat pose ' + key)
    if (key === 'walk') {
      P ??= plan(0.89, 0, 1.8, 0.9, 0.45)
      step(P)
    }
    // In the hips frame, reach over the leading knee while keeping the back loose.
    actor.updateWorldMatrix(true, true)
    const knees = ['left', 'right'].map(
      (side) => bone('hips').worldToLocal(bone(side + 'LowerLeg').getWorldPosition(new T.Vector3())).z,
    )
    for (const { p, rest } of hems) {
      for (let i = 0; i < p.count; i++) {
        const y = rest[i * 3 + 1],
          z = rest[i * 3 + 2]
        const front = z > 0.012
        const advance = front ? Math.max(0, ...knees) : Math.min(0, ...knees)
        const flare = T.MathUtils.smoothstep(0.97 - y, 0, 0.39)
        const weight = T.MathUtils.smoothstep(Math.abs(z - 0.012), 0, 0.09)
        p.setZ(i, z + advance * 0.87 * flare * weight)
      }
      p.needsUpdate = true
    }
    em.resetValues()
    for (const [k, v] of Object.entries(face)) em.setValue(k, v)
    em.update()
    actor.updateWorldMatrix(true, true)
  }
  pose()
  return { actor, vrm, bone, pose, light, walk: (P, face) => pose('walk', face, P) }
}

export async function coatDriver(car) {
  // minase8 reads the URL before the first await.
  const old = globalThis.MINASE_V8
  let loading
  try {
    globalThis.MINASE_V8 = url
    loading = minase(car)
  } finally {
    if (old === undefined) delete globalThis.MINASE_V8
    else globalThis.MINASE_V8 = old
  }
  const d = await loading
  winter(d.S)
  const W = car.getObjectByName('World'),
    web = d.group.children[1]
  // Fit only the upright part. The folded lap is farther forward than the buckle.
  const pieces = []
  d.S.traverse((o) => {
    if (!o.isSkinnedMesh || o.userData.line || !o.name.startsWith('Bodice')) return
    const g = o.geometry
    if (o.morphTargetDictionary?.seatDrape === undefined) {
      pieces.push(o)
      return
    }
    const index = g.index.array,
      subset = []
    for (let i = 0; i < index.length; i += 3)
      if (g.attributes.position.getY(index[i]) > 1.046) subset.push(index[i], index[i + 1], index[i + 2])
    const item = Object.create(o)
    item.geometry = Object.create(g)
    item.geometry.setIndex(subset)
    pieces.push(item)
  })
  web.children.push(...web.children.splice(0, 3))
  fitBelt(W, { traverse: (fn) => pieces.forEach(fn) }, W.userData.driver_hip, web)
  // Keep both original lap anchors. Raise the middle over the folded coat.
  const path = new T.CatmullRomCurve3(
    [
      [-246, -133, -36],
      [-223, -32, 58],
      [-201, 56, 130],
      [-163, 92, 173],
      [-113, 119, 187],
      [-58, 122, 189],
      [0, 118, 190],
      [69, 122, 189],
      [121, 118, 186],
      [164, 89, 170],
      [198, 55, 127],
      [236, 3, 44],
    ].map((p) => new T.Vector3(...p).multiplyScalar(0.001)),
  )
  const band = web.children[0].geometry,
    attr = band.attributes.position,
    edges = [[], []]
  for (let i = 0; i <= 64; i++) {
    const t = i / 64,
      p = path.getPointAt(t)
    const across = new T.Vector3(-Math.cos(t * Math.PI) * 0.78, 1, 0.23)
      .cross(path.getTangentAt(t))
      .normalize()
    for (let j = 0; j < 2; j++) {
      const q = p.clone().addScaledVector(across, j ? 0.0192 : -0.0192)
      edges[j].push(q)
      attr.setXYZ(i * 2 + j, q.x, q.y, q.z)
    }
  }
  attr.needsUpdate = true
  band.computeVertexNormals()
  band.computeBoundingSphere()
  edges.forEach((edge, i) => {
    const o = web.children[i + 1]
    o.geometry.dispose()
    o.geometry = new T.TubeGeometry(new T.CatmullRomCurve3(edge), 64, 0.00117, 5)
  })
  return d
}
