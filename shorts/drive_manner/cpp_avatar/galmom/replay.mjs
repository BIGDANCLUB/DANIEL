import * as T from 'three'
import { galmomPlayer } from './player.mjs'
import { applyPose } from '../kanamori/v2/faces.mjs'
import { performances } from './shots.mjs'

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
  check(Math.abs(standing - 1.6) < 0.005, 'Standing height')
  let bottom = 10
  sample(actor, '18', (p) => (bottom = Math.min(bottom, p.y)))
  check(Math.abs(bottom) < 0.002, 'Sole alignment')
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
  // The sill is tested in the strip occupied by the closed pane. Sample
  // the moving clothes and hair, not just the head and elbow pivots.
  const pane = new T.Box3().setFromObject(car.getObjectByName(spec.driver_window.node))
  const windowFit = { aboveSill: 10, belowHeader: 10, vertices: 0 }
  for (let i = 0; i <= player.takes.Window.frames; i++) {
    const controls = player.seek('Window', i / player.fps)
    const sill = Math.max(pane.min.y, pane.max.y + controls.window * spec.driver_window.open_delta[1])
    for (const part of ['04', '05', '06', '11', '12', '14'])
      sample(actor, part, (p) => {
        if (p.x < pane.min.x || p.x > pane.max.x || p.z < pane.min.z || p.z > pane.max.z) return
        windowFit.vertices++
        windowFit.aboveSill = Math.min(windowFit.aboveSill, p.y - sill)
        windowFit.belowHeader = Math.min(windowFit.belowHeader, pane.max.y - p.y)
      })
  }
  check(
    windowFit.vertices > 0 && windowFit.aboveSill > 0 && windowFit.belowHeader > 0,
    JSON.stringify(windowFit),
  )
  const headTrack = []
  for (let i = 0; i < 32; i++) {
    player.seek('ExitCar', i / 10)
    height()
    if (i % 3 === 0) headTrack.push(crown.toArray().map((x) => +x.toFixed(3)))
  }
  player.seek('Window', 2.38)
  const windowHead = player.vrm.humanoid.getRawBoneNode('head').getWorldPosition(vec())
  check(windowHead.x < pane.min.x && windowHead.y > pane.min.y && windowHead.y < pane.max.y, 'Open window')
  player.seek('ExitCar', 4.8)
  const ground = [10, 10]
  sample(actor, '18', (p) => {
    const k = Number(p.z > 0)
    ground[k] = Math.min(ground[k], p.y)
  })
  console.log(
    JSON.stringify({ standing, seatHip, seatHeight, headroom, shoes, knees, hands, ground, windowFit }),
  )
  check(headroom > 0.025 && shoes > spec.floor_y && knees > 0.01, 'Check vertical fit')
  check(
    hands.every((x) => x < 0.002) && ground.every((v) => Math.abs(v) < 0.002),
    'Check hand and shoe contacts',
  )
  return {
    standing,
    bottom,
    windowFit,
    seatHip,
    windowHead: windowHead.toArray(),
    seatHeight,
    headroom,
    shoesToFloor: shoes - spec.floor_y,
    kneesToRim: knees,
    handToRim: hands,
    headTrack,
    ground,
  }
}

// Extract normalized poses and check each one with Kanamori's unmodified
// pose assembler. Hips.position is the offset from rest required by three-vrm.
export function poses(actor, car) {
  const { vrm, seek } = galmomPlayer(actor)
  const spec = car.getObjectByName('Car').userData
  const poses = {}
  const names = Object.keys(vrm.humanoid.humanBones)
  const snapshot = () => names.map((key) => vrm.humanoid.getRawBoneNode(key).matrixWorld.clone())
  const list = {
    stand: { clip: 'Point', t: 0 },
    drive: { clip: 'Drive', t: 0 },
    window: performances.Window,
    exitCar: performances.Step,
    point: performances.Point,
    foldArms: performances.FoldArms,
    rant: performances.Rant,
    phone: performances.Phone,
  }
  for (const [name, { clip, t }] of Object.entries(list)) {
    const vehicle = seek(clip, t)
    const bones = vrm.humanoid.getNormalizedPose()
    check(Object.keys(bones).length === 52, 'Pose length')
    for (const b of Object.values(bones)) if (b.position.every((x) => Math.abs(x) < 1e-8)) delete b.position
    const expressions = {}
    for (const key of Object.keys(vrm.expressionManager.expressionMap)) {
      const f = vrm.expressionManager.getValue(key)
      if (f > 1e-8) expressions[key] = f
    }
    const preset = (poses[name] = { bones, expressions, clip, seconds: t, vehicle })
    const before = snapshot()
    seek('Drive', 0.5)
    applyPose(vrm, preset, {})
    snapshot().forEach((m, i) => {
      check(
        m.elements.every((x, k) => Math.abs(x - before[i].elements[k]) < 1e-6),
        'Pose mismatch ' + name + ' ' + names[i],
      )
    })
    for (const [key, f] of Object.entries(expressions))
      check(Math.abs(vrm.expressionManager.getValue(key) - f) < 1e-6, key)
  }
  return {
    model: 'galmom_v1.vrm',
    units: 'metres',
    localRotations: 'xyzw',
    frame: 'VRM 1.0 normalized humanoid, +Y up, +Z forward. Driving poses in Car space.',
    steeringWheel: { center: spec.steering_center, axis: spec.steering_axis, radius: spec.steering_radius },
    poses,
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
  const peakAngleDegrees = {}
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
    const previous = bones.map(() => new T.Quaternion())
    let peak = 0
    for (let i = 0; i <= take.frames; i++) {
      const t = i / player.fps
      const { door, window, wheel } = player.seek(clip.name, t)
      if (clip.name === 'ExitCar') check(Math.abs(door - extras.doorRadians[i]) < 1e-6, 'Door sync')
      if (clip.name === 'Window') check(Math.abs(window - extras.windowFraction[i]) < 1e-6, 'Window sync')
      if (clip.name === 'Drive') check(Math.abs(wheel - extras.wheelRadians[i]) < 1e-6, 'Steering sync')
      mixer.setTime(t)
      glb.scene.updateMatrixWorld(true)
      for (const [number, [a, b]] of bones.entries()) {
        const old = previous[number]
        if (i) peak = Math.max(peak, T.MathUtils.radToDeg(old.angleTo(a.quaternion.clone().normalize())))
        old.copy(a.quaternion).normalize()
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
    peakAngleDegrees[clip.name] = +peak.toFixed(3)
    check(peak < 20, 'Excessive angle change in ' + clip.name)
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
    peakAngleDegrees,
    seconds,
    rotationError,
    translationError,
    weightError,
    fit: fitTest,
  }
}
