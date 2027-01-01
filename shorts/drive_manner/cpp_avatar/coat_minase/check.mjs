import * as T from 'three'
import { MeshBVH } from '/lib/three-mesh-bvh/src/index.js'
import { plan } from '../../omairi3d/gait.mjs'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { coatDriver } from './look.mjs'

const I = new T.Matrix4(),
  v = new T.Vector3()
export async function check(m, brief) {
  const faults = {}
  function prepare(root, origin, web) {
    const pieces = {}
    function add(o, key, filter = () => true) {
      const g = new T.BufferGeometry()
      const a = o.geometry.attributes.position
      const p = new T.BufferAttribute(new Float32Array(a.count * 3), 3)
      g.setAttribute('position', p)
      const index = o.geometry.index.array
      const faces = []
      for (let j = 0; j < index.length; j += 3)
        if (filter(a, index[j])) faces.push(index[j], index[j + 1], index[j + 2])
      g.setIndex(faces)
      pieces[key] = {
        g,
        update(time) {
          // Include the same pre-skinning sway as the v8 hair shader.
          if (o.geometry.attributes.aL) {
            const uv = o.geometry.attributes.uv
            for (let i = 0; i < p.count; i++) {
              const x = a.getX(i),
                y = a.getY(i),
                z = a.getZ(i),
                u = uv.getY(i),
                w = Math.atan2(x, -z - 0.02)
              const amp = u * u * (0.0022 + 0.0108 * T.MathUtils.smoothstep(1.46 - y, 0, 0.34))
              T.Mesh.prototype.getVertexPosition.call(o, i, v)
              v.x +=
                amp * (Math.sin(time * 1.45 + w * 1.6 - u * 2.4) + 0.35 * Math.sin(time * 3.1 + w * 3))
              v.z += amp * 0.8 * Math.sin(time * 1.15 + w * 1.9 - u * 2)
              o.applyBoneTransform(i, v)
                .applyMatrix4(o.matrixWorld)
                .sub(origin)
                .toArray(p.array, 3 * i)
            }
          } else
            for (let i = 0; i < p.count; i++)
              o.getVertexPosition(i, v)
                .applyMatrix4(o.matrixWorld)
                .sub(origin)
                .toArray(p.array, 3 * i)
          if (!g.boundsTree) g.boundsTree = new MeshBVH(g)
          else g.boundsTree.refit()
          g.computeBoundingBox()
        },
      }
    }
    root.traverse((o) => {
      if (!o.isSkinnedMesh || o.userData.line) return
      const k = o.name
      if (k.includes('arms')) add(o, 'Hands', (a, i) => Math.abs(a.getX(i)) > 0.554)
      if (/Nails/.test(k)) add(o, 'Nails')
      if (/^(Lengths|HairInner|Fringe|Face|Hood|Bodice.*|Denim|Sleeves)$/.test(k)) add(o, k)
      if (k === 'Sleeves')
        for (const s of [-1, 1]) add(o, 'cap' + s, (a, i) => a.getX(i) * s > 0 && a.getX(i) * s < 0.2)
    })
    for (const key of [
      'Hands',
      'Nails',
      'Face',
      'Lengths',
      'HairInner',
      'Fringe',
      'Denim',
      'Hood',
      'BodiceCheck',
      'BodiceTassels',
      'BodiceMelton',
      'BodiceFacing',
      'Sleeves',
    ])
      if (!pieces[key]) throw Error('Missing ' + key)
    if (web) {
      add(web.children[0], 'lap')
      add(web.children[3], 'diagonal')
    }
    return (label, t) => {
      for (const p of Object.values(pieces)) p.update(t * 0.113)
      function test(a, b, need = false) {
        const g = pieces[a].g,
          h = pieces[b].g
        let point = null
        if (g.boundingBox.intersectsBox(h.boundingBox))
          g.boundsTree.bvhcast(h.boundsTree, I, {
            intersectsTriangles(x, y) {
              if (!x.intersectsTriangle(y)) return false
              point = x.a.toArray().map((f) => Math.round(f * 1000))
              return true
            },
          })
        if (!!point !== need) {
          const id = label + ' ' + a + ' ' + b
          faults[id] ??= { point, frames: [] }
          faults[id].frames.push(t)
        }
      }
      const torso = ['BodiceMelton', 'BodiceFacing']
      for (const k of ['Hands', 'Nails'])
        for (const f of [...torso, 'Sleeves', 'Face', 'BodiceTassels', 'Hood']) test(k, f)
      for (const k of torso) test('Denim', k)
      for (const k of ['Lengths', 'HairInner', 'Fringe', 'Face'])
        for (const f of ['BodiceCheck', 'BodiceTassels', 'Hood']) test(k, f)
      for (const s of [-1, 1]) test('cap' + s, 'BodiceMelton', true)
      if (web)
        for (const k of Object.keys(pieces).filter(
          (k) => k.startsWith('Bodice') || ['Sleeves', 'Hood', 'Lengths', 'HairInner'].includes(k),
        ))
          for (const band of ['lap', 'diagonal']) test(band, k)
    }
  }
  const verify = prepare(m.actor, new T.Vector3())
  m.pose()
  verify('stand', 0)
  const N = brief ? 1 : 16
  for (const key of ['reach', 'raise'])
    for (let i = 1; i <= N; i++) {
      m.pose(key, {}, null, i / N)
      verify(key, i)
    }
  for (let i = 0; i <= N * 3; i++) {
    m.walk(plan(brief ? 0.89 : (i / (N * 3)) * 2.3, 0, 1.8, 0.9, 0.45))
    verify('walk', i)
  }
  const car = (await new GLTFLoader().loadAsync('/exit3d/out/mob2_compact.glb')).scene
  const d = await coatDriver(car)
  const hip = d.bone('hips').getWorldPosition(new T.Vector3())
  const p = d.group.children[1].getObjectByName('FittedBelt').geometry.attributes.position
  const sample = []
  for (let k = 25; k <= 75; k += 5) {
    const pos = new T.Vector3().fromBufferAttribute(p, k * 7 + 3)
    const origin = pos.clone().add(hip)
    origin.z = hip.z + 0.42
    const ray = new T.Raycaster(origin, new T.Vector3(0, 0, -1))
    const outer = ray.intersectObjects(
      d.S.children.filter((x) => x.name.startsWith('Bodice')),
      false,
    )[0]
    sample.push(
      [pos.x, pos.y, outer ? outer.point.z - hip.z : null, pos.z].map((f) =>
        f === null ? null : Math.round(f * 1000),
      ),
    )
  }
  console.log('chest (mm)', JSON.stringify(sample))
  const drive = prepare(d.S, hip, d.group.children[1])
  for (let i = 0; i < N; i++) drive('drive', i * 3)
  return faults
}
