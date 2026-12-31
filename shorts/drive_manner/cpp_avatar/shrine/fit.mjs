import * as T from 'three'
import { MeshBVH } from '/lib/three-mesh-bvh/src/index.js'
import { poses } from './player.mjs'

// Compare deformed triangles in the same space, including corrective shapes.
function worldMesh(o) {
  const g = new T.BufferGeometry()
  const xyz = new Float32Array(o.geometry.attributes.position.count * 3)
  const v = new T.Vector3()
  for (let j = 0; j < xyz.length / 3; j++)
    o.getVertexPosition(j, v)
      .applyMatrix4(o.matrixWorld)
      .toArray(xyz, 3 * j)
  g.setAttribute('position', new T.BufferAttribute(xyz, 3))
  g.setIndex(o.geometry.index.clone())
  g.boundsTree = new MeshBVH(g)
  g.computeBoundingBox()
  return g
}
const mm = (x) => Math.round(x * 10000) / 10
export function measure(player) {
  const results = {}
  for (const pose of ['stand', ...poses]) {
    player.pose(pose)
    const surfaces = {},
      hands = []
    player.actor.traverse((o) => {
      if (!o.isSkinnedMesh || o.userData.line) return
      if (/^12/.test(o.parent.name) || ['Hands', 'Nails'].includes(o.name)) hands.push(worldMesh(o))
      if (
        /^(Hakama|KariginuPanels|Kariginu|Kosode|ObiHimo|LeftSode|RightSode|LeftTabiZori|RightTabiZori)$/.test(
          o.name,
        )
      )
        surfaces[o.name] = worldMesh(o)
    })
    if (!hands.length) throw Error('Hands not found')
    const entry = (results[pose] = {})
    const feet = [surfaces.LeftTabiZori, surfaces.RightTabiZori]
    for (const [key, g] of Object.entries(surfaces)) {
      const isFoot = feet.includes(g)
      const parts = isFoot ? [surfaces.Hakama] : hands
      let gap = 0.061
      for (const part of parts) {
        const bvh = g.boundsTree
        if (
          bvh.bvhcast(part.boundsTree, new T.Matrix4(), {
            intersectsTriangles: (a, b) => {
              if (!a.intersectsTriangle(b)) return false
              entry[key + 'At'] = a.a.toArray().map(mm)
              return true
            },
          })
        ) {
          gap = 0
          break
        }
        const pt = new T.Vector3()
        const v = part.attributes.position
        for (let j = 0; j < v.count; j++) {
          const hit = bvh.closestPointToPoint(pt.fromBufferAttribute(v, j), {}, 0, gap)
          if (hit) gap = Math.min(gap, hit.distance)
        }
      }
      entry[key] = mm(gap)
    }
    entry.floor = feet.map((f) => mm(f.boundingBox.min.y))
  }
  return results
}

// Refit the same triangle hierarchies for the whole sweep.
export function sweep(player, steps = 10) {
  const parts = {},
    hands = []
  player.actor.traverse((o) => {
    if (!o.isSkinnedMesh || o.userData.line) return
    if (/^12/.test(o.parent.name) || ['Hands', 'Nails'].includes(o.name)) hands.push(o)
    else if (
      /^(Hakama|KariginuPanels|Kariginu|Kosode|ObiHimo|LeftSode|RightSode|LeftTabiZori|RightTabiZori)$/.test(
        o.name,
      )
    )
      parts[o.name] = o
  })
  if (!hands.length) throw Error('No hands')
  const geo = new Map()
  for (const o of [...hands, ...Object.values(parts)]) geo.set(o, worldMesh(o))
  const pt = new T.Vector3(),
    identity = new T.Matrix4()
  const report = {},
    all = ['stand', ...poses]
  for (let i = 0; i < all.length; i++)
    for (const to of all.slice(i + 1)) {
      const from = all[i],
        faults = {}
      for (let t = 0; t <= steps; t++) {
        player.blend(from, to, t / steps)
        for (const [o, g] of geo) {
          const pos = g.attributes.position
          for (let j = 0; j < pos.count; j++)
            o.getVertexPosition(j, pt)
              .applyMatrix4(o.matrixWorld)
              .toArray(pos.array, 3 * j)
          g.boundsTree.refit()
          g.computeBoundingBox()
        }
        if (!player.shaku) {
          for (const key of ['LeftSode', 'RightSode'])
            for (const name of ['ObiHimo', 'Hakama']) {
              const g = geo.get(parts[key]),
                h = geo.get(parts[name])
              if (
                g.boundingBox.intersectsBox(h.boundingBox) &&
                g.boundsTree.bvhcast(h.boundsTree, identity, {
                  intersectsTriangles: (a, b) => a.intersectsTriangle(b),
                })
              ) {
                ;(faults[key + name] ??= []).push(t)
              }
            }
        }
        for (const [name, o] of Object.entries(parts)) {
          const g = geo.get(o)
          for (const other of name.includes('Tabi') ? [parts.Hakama] : hands) {
            const h = geo.get(other)
            if (
              g.boundingBox.intersectsBox(h.boundingBox) &&
              g.boundsTree.bvhcast(h.boundsTree, identity, {
                intersectsTriangles: (a, b) => a.intersectsTriangle(b),
              })
            ) {
              ;(faults[name] ??= []).push(t)
              break
            }
          }
        }
      }
      if (Object.keys(faults).length) report[from + '-' + to] = faults
    }
  return report
}
