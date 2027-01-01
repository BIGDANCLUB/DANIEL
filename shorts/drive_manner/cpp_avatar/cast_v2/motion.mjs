import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { cast } from './look.mjs'
import { driverPlayer } from '../mobs/driver.mjs'
import { passenger } from '../husband/passenger.mjs'
import { poses, shrine } from '../shrine/player.mjs'
import { EVMAN, recolor } from '../../sa3d/look.mjs'
import { FRIEND_A, FRIEND_B, TEACHER } from '../../lot3d/look.mjs'

async function take(name, after) {
  const [dir, version] = cast[name]
  const src = new URL('../' + dir + '/out/' + name + '_v' + version + '.vrm', import.meta.url).href
  const dst = new URL('out/' + name + '_v' + (version + 1) + '.vrm', import.meta.url).href
  let reads = 0
  // Redirect the existing factory's VRM request in this page only.
  T.DefaultLoadingManager.setURLModifier((url) => {
    if (url !== src) return url
    reads++
    return after ? dst : src
  })
  let player, clips, seek
  if (name === 'priest') {
    player = await shrine('priest')
    clips = Object.fromEntries(poses.map((k) => [k, 12]))
    seek = (clip, f) => player.blend('stand', clip, f / 12, { aa: 0.32 })
  } else if (name === 'husband') {
    const car = new T.Group()
    car.userData = (await (await fetch('/cars3d/out/seats.json')).json()).cars.van
    player = await passenger(car)
    clips = { rearRight: 90 }
    seek = (_, f) => player.pose(f / 30, Math.sin(f / 45) ** 2)
  } else {
    const gltf = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(src)
    if (name.startsWith('mob')) {
      player = driverPlayer(gltf)
      const { fps, takes } = gltf.parser.json.extras.driver
      clips = Object.fromEntries(Object.entries(takes).map(([k, t]) => [k, t.length - 1]))
      seek = (clip, f) => player.pose(f / fps, Number(clip))
    } else {
      const mod = await import('../' + name + '/player.mjs')
      player = mod[name + 'Player'](gltf)
      clips = Object.fromEntries(Object.entries(player.takes).map(([k, t]) => [k, t.frames]))
      seek = (clip, f) => player.seek(clip, f / player.fps)
      player.vrm = gltf.userData.vrm
    }
  }
  T.DefaultLoadingManager.setURLModifier(null)
  if (reads !== 1) throw Error(name + ' wrong URL')
  const root = player.vrm.scene,
    bones = [],
    morphs = []
  root.traverse((o) => {
    if (o.isBone) bones.push(o)
    if (o.morphTargetInfluences) morphs.push(o)
  })
  return { root, bones, morphs, clips, seek, em: player.vrm.expressionManager }
}
function recolors(name, root) {
  const rules = { staff: [TEACHER], mob2: [FRIEND_A, FRIEND_B], husband: [EVMAN] }[name] ?? []
  return rules.map((rule) => {
    recolor(root, rule)
    const hits = []
    root.traverse((o) => {
      if (!o.isMesh) return
      const m = [o.material].flat()[0]
      if (Object.keys(rule).some((k) => new RegExp(k).test(o.name + '|' + m.name)))
        hits.push([o.name, m.name, m.color.toArray()])
    })
    if (!hits.length) throw Error(name + ' no recolor')
    return hits
  })
}
export async function motion() {
  const report = {}
  for (const name of Object.keys(cast)) {
    const a = await take(name, false),
      b = await take(name, true)
    const keys = Object.keys(a.em.expressionMap)
    let frames = 0,
      maxBone = 0,
      maxMorph = 0
    const compare = () => {
      for (const actor of [a, b]) actor.root.updateWorldMatrix(true, true)
      for (const [i, o] of a.bones.entries()) {
        const other = b.bones[i]
        if (o.name !== other.name) throw Error(name + ' bone')
        o.matrixWorld.elements.forEach(
          (x, j) => (maxBone = Math.max(maxBone, Math.abs(x - other.matrixWorld.elements[j]))),
        )
      }
      for (const [i, o] of a.morphs.entries()) {
        const other = b.morphs[i]
        if (o.name !== other.name) throw Error(name + ' morph')
        o.morphTargetInfluences.forEach(
          (x, j) => (maxMorph = Math.max(maxMorph, Math.abs(x - other.morphTargetInfluences[j]))),
        )
      }
    }
    for (const [clip, last] of Object.entries(a.clips)) {
      for (let f = 0; f <= last; f++) {
        a.seek(clip, f)
        b.seek(clip, f)
        compare()
        frames++
      }
    }
    for (const key of keys) {
      for (const { em } of [a, b]) {
        em.resetValues()
        em.setValue(key, 1)
        em.update()
      }
      compare()
    }
    const changed = recolors(name, a.root)
    if (JSON.stringify(changed) !== JSON.stringify(recolors(name, b.root))) throw Error(name + ' recolor')
    if (!frames || !a.bones.length || !a.morphs.length || maxBone !== 0 || maxMorph !== 0)
      throw Error(name + ' motion mismatch')
    report[name] = {
      clips: Object.keys(a.clips),
      frames,
      keys,
      maxBone,
      maxMorph,
      recoloredMeshes: changed.map((x) => x.length),
    }
    console.log(name, frames, maxBone, maxMorph)
  }
  await window.save('motion.json', report)
}
