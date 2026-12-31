import * as T from 'three'
import { MeshBVH } from '/lib/three-mesh-bvh/src/index.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { poses } from './kimono.mjs'
import { plan, legs } from '../../omairi3d/gait.mjs'
const id = new T.Matrix4(),
  v = new T.Vector3()
export async function check(k, lastCutOnly = false) {
  const { actor, vrm, bone } = k
  const parts = [],
    data = []
  const wagon = (
    await new GLTFLoader().loadAsync(new URL('../../pickup3d/out/wagon_empty.glb', import.meta.url).href)
  ).scene
  wagon.updateMatrixWorld(true)
  for (const group of [actor, wagon])
    group.traverse((o) => {
      if (!o.isMesh || !o.geometry.index) return
      const name = o.isSkinnedMesh ? (o.name.startsWith('mesh') ? o.parent.name : o.name) : o.parent.name
      let key = name
      if (o.isSkinnedMesh && /^12/.test(o.parent.name)) key = 'hand'
      if (!o.isSkinnedMesh && !['Cabin', 'SteeringWheel', 'Cockpit'].includes(name)) return
      const g = new T.BufferGeometry(),
        pos = new T.BufferAttribute(new Float32Array(3 * o.geometry.attributes.position.count), 3)
      g.setIndex(o.geometry.index.clone())
      g.setAttribute('position', pos)
      let frame = -1
      function update(f) {
        if (frame === f || (frame >= 0 && !o.isSkinnedMesh)) return
        frame = f
        for (let j = 0; j < pos.count; j++)
          o.getVertexPosition(j, v)
            .applyMatrix4(o.matrixWorld)
            .toArray(pos.array, j * 3)
        if (!g.boundsTree) g.boundsTree = new MeshBVH(g)
        else g.boundsTree.refit()
        g.computeBoundingBox()
      }
      parts.push({ key, g, update })
    })
  let frame = 0
  const events = {}
  function test(a, b) {
    for (const x of parts.filter((o) => a.test(o.key)))
      for (const y of parts.filter((o) => b.test(o.key))) {
        x.update(frame)
        y.update(frame)
        if (
          x.g.boundingBox.intersectsBox(y.g.boundingBox) &&
          x.g.boundsTree.bvhcast(y.g.boundsTree, id, {
            intersectsTriangles: (a, b) => {
              if (!a.intersectsTriangle(b)) return false
              const j = x.key + '/' + y.key
              events[j] ??= { n: 0, first: frame, point: a.a.toArray().map((x) => Math.round(x * 1000)) }
              events[j].n++
              return true
            },
          })
        )
          continue
      }
  }
  for (let i = 0; i <= 60; i++) {
    k.blend('raise', 'fold', i / 60)
    frame++
    test(/hand/, /Obi|Tamoto|Susoyo|Kosode|Sleeve/)
    test(/Tamoto/, /Susoyo|Obi|Musubi/)
    test(/LeftTamoto/, /RightTamoto/)
    test(/LeftSleeve/, /RightSleeve/)
  }
  data.push(['last cut', JSON.stringify(events)])
  if (lastCutOnly) return data
  for (const a in events) delete events[a]
  for (const key of poses) {
    if (key === 'drive') wagon.getObjectByName('Car').add(actor)
    k.pose(key)
    frame++
    test(/Tabi|Shin/, /Susoyo/)
    test(/hand/, /Obi|Tamoto|Susoyo|Kosode|Sleeve/)
    test(/Tamoto/, /Susoyo|Obi|Musubi/)
    test(/LeftTamoto/, /RightTamoto/)
    if (key === 'drive' || key === 'lean') {
      test(/^(?!Cabin|SteeringWheel|Cockpit)/, /Cabin|Cockpit/)
      test(/Tamoto|Sleeve|Susoyo/, /SteeringWheel/)
      data.push([
        key,
        ...['hips', 'leftHand', 'rightHand'].map((n) =>
          bone(n)
            .getWorldPosition(v)
            .toArray()
            .map((q) => Math.round(1000 * q)),
        ),
      ])
    }
    data.push([key, JSON.stringify(events)])
    for (const a in events) delete events[a]
  }
  for (let i = 1; i < 8; i++) {
    k.blend('drive', 'lean', i / 8)
    frame++
    test(/^(?!Cabin|SteeringWheel|Cockpit)/, /Cabin|Cockpit/)
    test(/Tamoto|Sleeve|Susoyo/, /SteeringWheel/)
    for (const [n, x] of [
      ['leftHand', -0.167],
      ['rightHand', -0.555],
    ]) {
      if (
        bone(n)
          .getWorldPosition(v)
          .distanceTo(new T.Vector3(x, 1.029, 0.453)) > 0.001
      )
        throw Error('grip')
    }
  }
  data.push(['lean sequence', JSON.stringify(events)])
  for (const a in events) delete events[a]
  actor.removeFromParent()
  k.pose('stand')
  const gait = legs(actor, bone)
  for (let i = 0; i <= 84; i++) {
    k.pose('stand')
    gait.step(plan(i / 30, 0, 2.04, 0.82, 0.34))
    k.refit()
    frame++
    test(/Tabi|Shin/, /Susoyo/)
    test(/hand/, /Obi|Tamoto|Susoyo|Kosode|Sleeve/)
    test(/Tamoto/, /Susoyo|Obi|Musubi/)
  }
  data.push(['gait/85', JSON.stringify(events)])
  for (const a in events) delete events[a]
  for (let i = 0; i <= 84; i++) {
    k.walk(i / 30, 0, 2.04, 0.82)
    frame++
    test(/Tabi|Shin/, /Susoyo/)
    test(/hand/, /Obi|Tamoto|Susoyo|Kosode|Sleeve/)
    test(/Tamoto/, /Susoyo|Obi|Musubi/)
  }
  data.push(['walk/85', JSON.stringify(events)])
  for (const x of vrm.expressionManager.expressions) {
    k.pose('stand', { [x.expressionName]: 1 })
    if (!x.binds.some((b) => b.primitives?.some((o) => o.morphTargetInfluences[b.index] > 0.01)))
      throw Error(x.expressionName)
  }
  if (data.some((row) => row.length === 2 && row[1] !== '{}')) throw Error(JSON.stringify(data))
  return data
}
