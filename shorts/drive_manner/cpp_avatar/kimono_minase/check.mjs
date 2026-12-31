import * as T from 'three'
import { MeshBVH } from '/lib/three-mesh-bvh/src/index.js'
import { poses } from './kimono.mjs'
import { plan } from '../../omairi3d/gait.mjs'
const mm = (x) => Math.round(x * 1000)
export function check(m, brief = false) {
  const faults = {},
    pieces = {},
    v = new T.Vector3(),
    I = new T.Matrix4()
  const torso = ['Obi', 'Obijime', 'Ohashori', 'Susomawashi'],
    arms = ['LeftSode', 'RightSode'],
    feet = ['LeftTabiZori', 'RightTabiZori']
  for (const name of [
    ...torso,
    ...arms,
    ...feet,
    'Kosode',
    'Hands',
    'Nails',
    'Kinchaku',
    'L',
    'R',
    'Face',
  ]) {
    const o = m.actor.getObjectByName(name.length === 1 ? 'Hands' : name),
      g = new T.BufferGeometry()
    const xyz = new T.BufferAttribute(new Float32Array(o.geometry.attributes.position.count * 3), 3)
    g.setAttribute('position', xyz)
    if (name.length === 1) {
      g.setIndex(
        Array.from(o.geometry.index.array).filter(
          (i) => o.geometry.attributes.position.getX(i) > 0 === (name === 'L'),
        ),
      )
    } else g.setIndex(o.geometry.index.clone())
    pieces[name] = {
      g,
      update() {
        for (let j = 0; j < xyz.count; j++)
          o.getVertexPosition(j, v)
            .applyMatrix4(o.matrixWorld)
            .toArray(xyz.array, 3 * j)
        if (!g.boundsTree) g.boundsTree = new MeshBVH(g)
        else g.boundsTree.refit()
        g.computeBoundingBox()
      },
    }
  }
  function test(key, t) {
    for (const p of Object.values(pieces)) p.update()
    function pair(n, k) {
      const g = pieces[n].g,
        h = pieces[k].g
      if (!g.boundingBox.intersectsBox(h.boundingBox)) return
      g.boundsTree.bvhcast(h.boundsTree, I, {
        intersectsTriangles(a, b, i, j) {
          if (!a.intersectsTriangle(b)) return false
          const id = key + ' ' + n + ' ' + k
          faults[id] ??= { at: a.a.toArray().map(mm), vertex: h.index.getX(j * 3), frames: [] }
          faults[id].frames.push(t)
          return true
        },
      })
    }
    for (const f of feet) pair(f, 'Susomawashi')
    for (const s of arms) for (const k of torso) pair(s, k)
    for (const h of ['Hands', 'Nails']) for (const k of [...torso, ...arms, 'Kosode']) pair(h, k)
    pair(...arms)
    pair('L', 'R')
    pair('Hands', 'Face')
    if (m.kinchaku.visible) for (const k of [...torso, ...arms]) pair('Kinchaku', k)
  }
  for (const key of poses) {
    m.pose(key)
    test(key, 0)
  }
  if (!brief) {
    m.bag()
    let slip = 0
    for (let i = 0; i <= 96; i++) {
      const P = plan((i / 96) * 2.3, 0, 1.44, 0.72, 0.36)
      m.walk(P)
      for (const side of ['left', 'right']) {
        const f = P.feet[side]
        if (f.on) continue
        const p = m.bone(side + 'Foot').getWorldPosition(v)
        slip = Math.max(slip, Math.abs(p.z + 0.00500994 + P.d - f.z), Math.abs(p.y - 0.12147015))
      }
      test('gait', i)
    }
    m.bag(false)
    console.log('Max planted error (mm)', slip * 1000)
    if (slip > 0.00001) faults.slip = slip
  }
  for (const [i, a] of poses.entries())
    for (const b of poses.slice(i + 1)) {
      if (brief && !(b === 'cover' && (a === 'bow' || a === 'fold'))) continue
      for (let j = 1; j < 20; j++) {
        m.blend(a, b, j / 20)
        test(a + '-' + b, j)
      }
    }
  return faults
}
