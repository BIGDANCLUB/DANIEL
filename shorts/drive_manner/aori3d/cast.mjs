import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { belt } from '../cars3d/pose.js'
import { ease } from './motion.mjs'

function prepare(root) {
  root.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
}

export async function minase(car) {
  const model = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('../cpp_avatar/out/minase_v4.vrm', import.meta.url).href)
  const actor = model.scene,
    bone = (k) => actor.getObjectByName(k)
  const vrm = model.userData.vrm,
    em = vrm.expressionManager
  vrm.update(0)
  prepare(actor)
  const values = {},
    lips = []
  actor.traverse((o) => {
    if (o.morphTargetDictionary?.press !== undefined) lips.push(o)
  })
  for (const [k, data] of model.parser.json.extras.minasePerformance.takes.Drive.tracks) {
    if (k[0] === '$') values[k.slice(1)] = data[data.length === 1 ? 0 : 36]
    else if (k === '@hips') bone('hips').position.fromArray(data)
    else bone(k).quaternion.fromArray(data, data.length === 4 ? 0 : 4 * 36)
  }
  actor.position.fromArray(car.userData.driver_hip).sub(bone('hips').position)
  const group = new T.Group()
  group.name = 'Minase'
  group.add(actor, belt(car.userData, false))
  car.add(group)
  const head = bone('head'),
    neck = bone('neck'),
    h = head.rotation.clone(),
    n = neck.rotation.clone()
  function pose(s) {
    const t = s.seconds
    const startle = ease(t, 9.94, 10.12) - ease(t, 10.84, 11.59)
    const passenger = ease(t, 19.49, 21.03)
    const mirror = ease(t, 0.09, 0.68) - ease(t, 3.57, 4.36)
    head.rotation.copy(h)
    neck.rotation.copy(n)
    head.rotation.y = 0.025 + 0.43 * mirror + 0.906 * passenger
    neck.rotation.y += 0.15 * mirror + 0.47 * passenger
    head.rotation.x += 0.16 * startle - 0.1 * mirror - 0.063 * passenger
    neck.rotation.x += 0.105 * startle
    em.resetValues()
    for (const [k, v] of Object.entries(values)) em.setValue(k, v)
    em.setValue('blink', 1 - ease(Math.abs(((t + 0.37) % 4.1) - 3.7), 0.016, 0.115))
    em.setValue('lookLeft', 0.57 * mirror + 0.64 * passenger)
    em.setValue('lookUp', 0.54 * mirror + 0.3 * passenger)
    em.setValue('notice', 0.58 * startle + 0.32 * passenger)
    em.setValue('sad', 0.33 * passenger)
    em.setValue('press', 1)
    em.update()
    // Keep Notice on the brows and lids only. No lines are spoken in this review.
    for (const o of lips) {
      for (const key of ['notice', 'sad']) o.morphTargetInfluences[o.morphTargetDictionary[key]] = 0
    }
  }
  return { group, actor, vrm, pose, bone }
}

export async function police() {
  const { root, player } = await officer(null, './out/police_v2.vrm')
  const joint = (k) => root.getObjectByName(k)
  prepare(root)
  // Anchor each shoe in the support phase. The swing leg lifts and bends at
  // the knee. The VRM's Walk take supplies the upper body over one stride.
  function pose(s) {
    const a = s.officer
    root.visible = a.visible
    if (!a.visible) return
    const phase = a.distance / 1.16,
      t = s.seconds
    const f = 0.7 + 1.4 * (phase % 1)
    const blink = 1 - ease(Math.abs(t - 29.76), 0.02, 0.12)
    player.seek('Walk', f, { blink, firm: 0.41, troubled: 0.123 })
    root.position.set(a.x, 0.004, a.z)
    root.rotation.y = a.yaw
    const hips = joint('hips')
    hips.position.set(
      0.018 * Math.sin(phase * Math.PI * 2) * a.walk,
      0.95 - (0.035 + 0.021 * Math.cos(4 * Math.PI * phase)) * a.walk,
      -0.003,
    )
    for (const side of ['left', 'right']) {
      const u = (phase + (side === 'right' ? 0.5 : 0)) % 1
      const swing = Math.max(0, Math.sin((u - 0.5) * 2 * Math.PI))
      const z = (u < 0.5 ? 0.29 - u * 1.16 : -0.29 + 0.58 * ease(u, 0.5, 1)) * a.walk
      const high = hips.position.y - 0.101 - 0.127 * swing * a.walk
      const len = Math.min(0.85, Math.hypot(high, z))
      const bend = Math.acos((len * len - 0.421 ** 2 - 0.429 ** 2) / (2 * 0.421 * 0.429))
      const pitch = -Math.atan2(z, high) - bend * 0.51
      joint(side + 'UpperLeg').rotation.set(pitch, 0, 0)
      joint(side + 'LowerLeg').rotation.set(bend, 0, 0)
      joint(side + 'Foot').rotation.set(-bend - pitch + 0.41 * swing * a.walk, 0, 0)
      const sign = side === 'left' ? 1 : -1
      joint(side + 'UpperArm').rotation.set(0.77 * z, 0, -1.419 * sign)
      joint(side + 'LowerArm').rotation.set(0, -0.223 * sign, -0.055 * sign)
    }
    joint('head').rotation.set(0.062, -0.32 * ease(t, 28.47, 30.38), -0.034)
    joint('neck').rotation.x = 0.062 * ease(t, 29.88, 30.44)
  }
  return { root, player, pose }
}
