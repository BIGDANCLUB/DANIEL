// Work in the car's coordinate system. Intersect skinned triangles against
// the actual shoulder webbing, also when it is hidden behind another lock.
// Ignore edging tubes and outline hulls. These are drawn a second time.
import { Vector3, Matrix4, Box3, Ray } from 'three'
// The original car has a small overlap at the top of the backrest.
// Isolate it by testing the unoccupied car, without a character in the scene.
export async function checkSeat() {
  const { GLTFLoader } = await import('three/examples/jsm/loaders/GLTFLoader.js')
  const { belt } = await import('/cars3d/pose.js')
  const file = '/cars3d/out/kei_mint.glb'
  const { scene } = await new GLTFLoader().loadAsync(file)
  const car = scene.getObjectByName('Car')
  const strap = belt(car.userData, false)
  car.add(strap)
  const backrest = crossings(
    car.getObjectByName('Cabin'),
    strap.children[0],
    (o) => {
      if (o.isMesh && ['Hide', 'Thread'].includes(o.material.name)) return o.material.name
    },
    0.42,
  )
  return { file, driver: false, coordinates: 'belt-local metres from driver_hip', backrest }
}
export function contact(actor, band) {
  const rows = crossings(
    actor,
    band,
    (o) => {
      if (!o.isSkinnedMesh) return
      const name = o.name + ' ' + o.parent.name
      const section = /(\d+)\s*_+\s*(Hair|Fringe|Rib|Neck|Arm|High)/i.exec(name)
      if (!section || /Contour|outline|linework/i.test(o.material.name)) return
      return section[1] + ' ' + section[2]
    },
    0.276,
  )
  if (!Object.keys(rows).some((k) => k.includes('Hair'))) throw Error('No hair to check')
  return rows
}
function crossings(root, band, classify, minHeight) {
  root.updateWorldMatrix(true, true)
  band.updateWorldMatrix(true, false)
  const inv = band.matrixWorld.clone().invert()
  const pos = band.geometry.attributes.position,
    ii = band.geometry.index.array
  const ray = new Ray(),
    hit = new Vector3()
  const point = (i) => new Vector3().fromBufferAttribute(pos, i)
  const border = new Box3()
  const triangles = []
  for (let i = 0; i < ii.length; i += 3) {
    const tri = [point(ii[i]), point(ii[i + 1]), point(ii[i + 2])]
    const box = new Box3().setFromPoints(tri)
    if (box.max.y < minHeight) continue
    border.union(box)
    triangles.push({ tri, box })
  }
  function cross(ab, s) {
    for (let i = 0; i < 3; i++) {
      ray.origin.copy(ab[i])
      ray.direction.subVectors(ab[(i + 1) % 3], ab[i])
      if (
        ray.intersectTriangle(s[0], s[1], s[2], false, hit) &&
        hit.distanceToSquared(ray.origin) <= ray.direction.lengthSq()
      )
        return true
    }
    return false
  }
  const rows = {}
  const box = new Box3()
  root.traverse((o) => {
    const key = classify(o)
    if (!key) return
    const raw = o.geometry.attributes.position
    const m = new Matrix4().multiplyMatrices(inv, o.matrixWorld)
    const pp = Array.from({ length: raw.count }, (_, i) =>
      o.getVertexPosition(i, new Vector3()).applyMatrix4(m),
    )
    const index = o.geometry.index.array
    let count = 0
    const extent = new Box3()
    for (let i = 0; i < index.length; i += 3) {
      const a = pp[index[i]],
        b = pp[index[i + 1]],
        c = pp[index[i + 2]]
      box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c)
      if (!box.intersectsBox(border)) continue
      for (const target of triangles) {
        if (!box.intersectsBox(target.box)) continue
        const f = [a, b, c]
        if (cross(f, target.tri) || cross(target.tri, f)) {
          count++
          extent.expandByPoint(hit)
          break
        }
      }
    }
    const result = (rows[key] ??= { tested: 0, intersections: 0, areas: [] })
    result.tested += index.length / 3
    result.intersections += count
    if (count) result.areas.push([extent.min, extent.max].map((v) => v.toArray().map((x) => +x.toFixed(6))))
  })
  return rows
}
