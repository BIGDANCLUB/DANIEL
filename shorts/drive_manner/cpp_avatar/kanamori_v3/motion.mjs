import * as T from 'three'
import { kanamori } from '../../oneway3d/cast.mjs'

// Run the same actor factory as fumi3d and gas3d. The local reviewer switches
// the response at the VRM URL for this second load only.
export async function motion(poses) {
  const spec = (await (await fetch('/cars3d/out/seats.json')).json()).cars.van
  const entries = []
  for (let i = 0; i < 2; i++) {
    const car = new T.Group()
    car.userData = spec
    if (i) await window.useV3()
    entries.push(await kanamori(car))
  }
  let maxJoint = 0,
    maxMorph = 0
  const list = entries.map(({ actor }) => {
    const bones = [],
      morphs = []
    actor.traverse((o) => {
      if (o.isBone) bones.push(o)
      if (o.morphTargetInfluences) morphs.push(o)
    })
    return { bones, morphs }
  })
  function compare() {
    for (const { actor } of entries) actor.updateWorldMatrix(true, true)
    const [a, b] = list
    for (const [k, bone] of a.bones.entries()) {
      if (bone.name !== b.bones[k].name) throw Error(bone.name)
      const m = b.bones[k].matrixWorld.elements
      bone.matrixWorld.elements.forEach((x, j) => (maxJoint = Math.max(maxJoint, Math.abs(x - m[j]))))
    }
    for (const [k, o] of a.morphs.entries()) {
      o.morphTargetInfluences.forEach(
        (x, j) => (maxMorph = Math.max(maxMorph, Math.abs(x - b.morphs[k].morphTargetInfluences[j]))),
      )
    }
  }
  for (let f = 0; f < 90; f++) {
    for (const entry of entries)
      entry.pose(
        { seconds: 7 + f / 30, turnHead: 0.8 * Math.sin(f / 42) },
        { aa: 0.63 * Math.abs(Math.sin(f / 5)) },
      )
    compare()
  }
  for (const pose of Object.values(poses)) {
    for (const { vrm } of entries) {
      vrm.humanoid.resetNormalizedPose()
      vrm.humanoid.setNormalizedPose(pose.bones)
      vrm.expressionManager.resetValues()
      for (const [k, v] of Object.entries(pose.expressions)) vrm.expressionManager.setValue(k, v)
      vrm.update(0)
    }
    compare()
  }
  const keys = Object.keys(entries[0].vrm.expressionManager.expressionMap)
  for (const key of keys) {
    for (const { vrm } of entries) {
      const em = vrm.expressionManager
      em.resetValues()
      em.setValue(key, 1)
      em.update()
    }
    compare()
    if (!list[1].morphs.some((o) => o.morphTargetInfluences.some((v) => v > 0)))
      throw Error('Inactive ' + key)
  }
  if (keys.length !== 17 || maxMorph !== 0 || maxJoint !== 0)
    throw Error(JSON.stringify({ keys, maxMorph, maxJoint }))
  await window.save('motion.json', { poses: Object.keys(poses), keys, frames: 90, maxJoint, maxMorph })
}
