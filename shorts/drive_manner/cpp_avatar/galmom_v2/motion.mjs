import { poses } from '../kimono_kirara/kimono.mjs'

function compare(entries, kimono) {
  const list = entries.map(({ actor }) => {
    const bones = [],
      morphs = [],
      cloth = []
    actor.traverse((o) => {
      if (o.isBone) bones.push(o)
      if (o.morphTargetInfluences) morphs.push(o)
      if (kimono && o.isSkinnedMesh && !/^\d/.test(o.name) && !/^\d/.test(o.parent.name)) cloth.push(o)
    })
    return { bones, morphs, cloth }
  })
  let frames = 0,
    maxJoint = 0,
    maxMorph = 0,
    maxCloth = 0
  const difference = (x, y) => {
    if (x.length !== y.length) throw Error('length')
    let m = 0
    for (let j = 0; j < x.length; j++) m = Math.max(m, Math.abs(x[j] - y[j]))
    return m
  }
  function check() {
    frames++
    for (const { actor } of entries) actor.updateMatrixWorld(true)
    for (const type of ['bones', 'morphs', 'cloth']) {
      const a = list[0][type],
        b = list[1][type]
      if (a.length !== b.length) throw Error(type)
      for (let i = 0; i < a.length; i++) {
        const x = a[i],
          y = b[i]
        if (x.name !== y.name) throw Error(x.name)
        if (type === 'bones')
          maxJoint = Math.max(maxJoint, difference(x.matrixWorld.elements, y.matrixWorld.elements))
        if (type === 'morphs')
          maxMorph = Math.max(maxMorph, difference(x.morphTargetInfluences, y.morphTargetInfluences))
        if (type === 'cloth')
          maxCloth = Math.max(
            maxCloth,
            difference(x.geometry.attributes.position.array, y.geometry.attributes.position.array),
          )
      }
    }
  }
  let clips
  if (kimono) {
    clips = poses
    for (const key of poses) {
      for (const e of entries) e.pose(key)
      check()
    }
    for (const [a, b] of [
      ['raise', 'fold'],
      ['stand', 'drive'],
      ['drive', 'lean'],
    ]) {
      for (let i = 0; i <= 20; i++) {
        for (const e of entries) e.blend(a, b, i / 20, { aa: 0.6, angry: 0.28 })
        check()
      }
    }
    for (let i = 0; i <= 15; i++) {
      for (const e of entries) e.walk(i / 10, 0, 1, 0.8, { happy: 0.5 })
      check()
    }
  } else {
    clips = Object.keys(entries[0].takes)
    for (const name of clips) {
      const { takes, fps } = entries[0]
      for (let i = 0; i <= takes[name].frames; i++) {
        const [a, b] = entries.map((e) => e.seek(name, i / fps))
        if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(name)
        check()
      }
    }
  }
  const keys = Object.keys(entries[0].vrm.expressionManager.expressionMap)
  for (const k of keys) {
    for (const { vrm } of entries) {
      const em = vrm.expressionManager
      em.resetValues()
      em.setValue(k, 1)
      em.update()
    }
    if (!list[1].morphs.some((o) => o.morphTargetInfluences.some((v) => v > 0))) throw Error('Inactive ' + k)
    check()
  }
  if (maxJoint !== 0 || maxMorph !== 0 || maxCloth !== 0 || !list[0].bones.length || keys.length !== 19)
    throw Error(JSON.stringify({ maxJoint, maxMorph, maxCloth, keys }))
  return {
    frames,
    clips,
    keys,
    maxJoint,
    maxMorph,
    ...(kimono && { maxCloth, cloth: list[0].cloth.map((o) => o.name) }),
  }
}

export async function test(actors) {
  const ordinary = compare(await actors(false), false)
  const kimono = compare(await actors(true), true)
  await window.save('motion.json', { ordinary, kimono })
}
