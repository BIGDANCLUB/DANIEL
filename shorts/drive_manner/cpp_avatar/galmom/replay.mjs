import * as T from 'three'
import { galmomPlayer } from './player.mjs'

function check(pass, message) {
  if (!pass) throw Error(message)
}
const vec = () => new T.Vector3()
function sample(actor, id, callback, step = 1) {
  const p = vec()
  actor.scene.traverse((o) => {
    if (!o.isSkinnedMesh || !o.name.startsWith(id) || o.material.name === 'Contour') return
    for (let i = 0; i < o.geometry.attributes.position.count; i += step)
      callback(o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld), o, i)
  })
}
function fit(actor, car) {
  const spec = car.getObjectByName('Car').userData
  const player = galmomPlayer(actor)
  const crown = vec()
  const height = () => {
    crown.y = 0
    sample(actor, '05', (p) => {
      if (p.y > crown.y) crown.copy(p)
    })
    return crown.y
  }
  player.seek('Point', 0)
  const standing = height()
  player.seek('Drive', 0)
  const seatHip = player.vrm.humanoid.getRawBoneNode('hips').getWorldPosition(vec()).toArray()
  check(
    seatHip.every((x, i) => Math.abs(x - spec.driver_hip[i]) < 1e-5),
    'Hip anchor',
  )
  car.updateMatrixWorld(true)
  const grip = new T.Vector3().fromArray(spec.steering_center)
  const gripInv = new T.Quaternion().setFromUnitVectors(
    new T.Vector3().fromArray(spec.steering_axis),
    new T.Vector3(0, 0, 1),
  )
  const rim = (p) => {
    const v = p.clone().sub(grip).applyQuaternion(gripInv)
    return Math.hypot(Math.hypot(v.x, v.y) - spec.steering_radius, v.z) - 0.016
  }
  let shoes = 1,
    knees = 1
  const hands = [1, 1]
  sample(actor, '18', (p) => (shoes = Math.min(shoes, p.y)))
  sample(actor, '17', (p) => (knees = Math.min(knees, rim(p))))
  sample(actor, '12', (p) => {
    const k = Number(p.x > grip.x)
    hands[k] = Math.min(hands[k], Math.abs(rim(p)))
  })
  const seatHeight = height()
  const ray = new T.Raycaster(crown, new T.Vector3(0, 1, 0))
  const roof = ray
    .intersectObject(car.getObjectByName('Frame'))
    .find((hit) => hit.object.material.name === 'Liner')
  const headroom = roof?.distance
  const headTrack = []
  for (let i = 0; i < 32; i++) {
    player.seek('ExitCar', i / 10)
    height()
    if (i % 3 === 0) headTrack.push(crown.toArray().map((x) => +x.toFixed(3)))
  }
  player.seek('Window', 2.38)
  const windowHead=player.vrm.humanoid.getRawBoneNode('head').getWorldPosition(vec())
  const pane=new T.Box3().setFromObject(car.getObjectByName(spec.driver_window.node))
  check(windowHead.x < pane.min.x && windowHead.y > pane.min.y && windowHead.y < pane.max.y,'Open window')
  player.seek('ExitCar', 4.8)
  const ground = [10, 10]
  sample(actor, '18', (p) => {
    const k = Number(p.z > 0)
    ground[k] = Math.min(ground[k], p.y)
  })
  console.log(JSON.stringify({standing,seatHip,seatHeight,headroom,shoes,knees,hands,ground}))
  check(headroom > 0.025 && shoes > spec.floor_y && knees > 0.01, 'Check vertical fit')
  check(
    hands.every((x) => x < 0.002) && ground.every((v) => Math.abs(v) < 0.002),
    'Check hand and shoe contacts',
  )
  return {
    standing,
    seatHip,
    windowHead:windowHead.toArray(),
    seatHeight,
    headroom,
    shoesToFloor: shoes - spec.floor_y,
    kneesToRim: knees,
    handToRim: hands,
    headTrack,
    ground,
  }
}

export function replay(actor, glb, car) {
  const player = galmomPlayer(actor)
  const vrm = player.vrm
  const names = Object.keys(actor.parser.json.extensions.VRMC_vrm.humanoid.humanBones)
  check(names.length === 52, 'Expected 52 bones')
  const bones = names.map((k) => [vrm.humanoid.getRawBoneNode(k), glb.scene.getObjectByName(k)])
  const expressions = Object.keys(vrm.expressionManager.expressionMap)
  const tests = {}
  for (const name of expressions) {
    player.seek('Point', 0, { [name]: 1 })
    let count = 0
    actor.scene.traverse((o) => {
      if (!o.isSkinnedMesh || !o.morphTargetDictionary) return
      for (const [key, id] of Object.entries(o.morphTargetDictionary)) {
        if (key === name || (name === 'blink' && key.startsWith('blink'))) {
          check(o.morphTargetInfluences[id] > 0.999, 'Failed expression ' + name)
          count++
        }
      }
    })
    check(count, 'Empty expression ' + name)
    tests[name] = count
  }
  let worst,
    rotationError = 0,
    translationError = 0,
    weightError = 0
  const morphMeshes = (asset) => {
    const list = []
    asset.scene.traverse((o) => {
      if (o.isSkinnedMesh && o.morphTargetInfluences) list.push(o)
    })
    return list
  }
  const vrmMeshes = morphMeshes(actor),
    glbMeshes = morphMeshes(glb)
  const frames = {}
  const seconds = {}
  check(glb.animations.length === Object.keys(player.takes).length, 'Clip count')
  for (const clip of glb.animations) {
    const take = player.takes[clip.name]
    check(Math.abs(clip.duration - take.frames / player.fps) < 1e-5, 'Clip duration ' + clip.name)
    seconds[clip.name] = +clip.duration.toFixed(3)
    const extras = glb.parser.json.animations.find((a) => a.name === clip.name).extras
    if (clip.name === 'ExitCar') {
      check(extras?.fps === player.fps && extras.doorRadians.length === take.frames + 1, 'Door keys')
    }
    const mixer = new T.AnimationMixer(glb.scene)
    const action = mixer.clipAction(clip)
    action.setLoop(T.LoopOnce, 1)
    action.clampWhenFinished = true
    action.play()
    frames[clip.name] = take.frames + 1
    for (let i = 0; i <= take.frames; i++) {
      const t = i / player.fps
      const {door,window,wheel} = player.seek(clip.name, t)
      if (clip.name === 'ExitCar') check(Math.abs(door - extras.doorRadians[i]) < 1e-6, 'Door sync')
      if(clip.name==='Window')check(Math.abs(window-extras.windowFraction[i])<1e-6,'Window sync')
      if(clip.name==='Drive')check(Math.abs(wheel-extras.wheelRadians[i])<1e-6,'Steering sync')
      mixer.setTime(t)
      glb.scene.updateMatrixWorld(true)
      for (const [a, b] of bones) {
        const x = a.quaternion.clone().normalize().angleTo(b.quaternion.clone().normalize())
        if (x > rotationError) worst = [clip.name, i, a.name]
        rotationError = Math.max(rotationError, x)
        translationError = Math.max(translationError, a.position.distanceTo(b.position))
      }
      for (let j = 0; j < glbMeshes.length; j++)
        for (let k = 0; k < glbMeshes[j].morphTargetInfluences.length; k++) {
          weightError = Math.max(
            weightError,
            Math.abs(vrmMeshes[j].morphTargetInfluences[k] - glbMeshes[j].morphTargetInfluences[k]),
          )
        }
    }
    mixer.stopAllAction()
  }
  check(
    rotationError < 1e-4 && translationError < 1e-5 && weightError < 1e-4,
    JSON.stringify({ rotationError, translationError, weightError }),
  )
  const fitTest = fit(actor, car)
  return {
    worst,
    rig: names.length,
    expressions: tests,
    framesPerFormat: frames,
    seconds,
    rotationError,
    translationError,
    weightError,
    fit: fitTest,
  }
}

