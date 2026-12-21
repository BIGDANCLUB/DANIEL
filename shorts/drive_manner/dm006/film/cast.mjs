import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { galmomPlayer } from '/cpp_avatar/galmom/player.mjs'
import { ease as E } from '/aori3d/motion.mjs'
import { seatbelt, reach, devices, notepad } from './props.mjs'
const { sin, cos, PI } = Math
const blink = (t, ...times) => Math.max(0, ...times.map((v) => 1 - E(Math.abs(t - v), 0.016, 0.109)))
export async function driverFactory(car) {
  const gltf = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync('/cpp_avatar/galmom/out/galmom_v1.vrm')
  const player = galmomPlayer(gltf)
  const group = gltf.scene,
    belt = seatbelt(car.userData)
  group.traverse((o) => {
    if (!o.isMesh) return
    o.castShadow = true
    o.frustumCulled = false
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  car.add(group, belt)
  const bone = (k) => group.getObjectByName(k)
  function pose(s) {
    const { name: n, u, t } = s.cut || { name: '', u: 0, t: 0 },
      d = s.driver,
      f = s.seconds
    group.position.set(0, 0, 0)
    group.rotation.set(0, 0, 0)
    belt.visible = f < 11.8
    const face = {
      angry: 0.93,
      blink: blink(
        t,
        1.84,
        3.37,
        7.19,
        12.2,
        15.44,
        17.52,
        20.59,
        26.64,
        29.44,
        31.28,
        35,
        42.43,
        44.77,
        47,
        50.78,
        52.43,
      ),
      happy: 0,
      rant: 0,
      lookRight: 0,
      lookLeft: 0,
    }
    let clip = 'Drive',
      a = f % 3
    if (f >= 11.8 && f < 14.28) {
      clip = 'ExitCar'
      a = s.exitTime ?? 4.28
    } else if (f >= 14.28) {
      group.position.set(d.x, 0, d.z)
      group.rotation.y = d.yaw
      clip = 'Rant'
      a = 0
      if (f > 21.52 && f < 29) {
        const jab = ['accuse', 'finger', 'pane'].includes(n)
        clip = jab ? 'Point' : n === 'me' || n === 'call' || n === 'report' ? 'Rant' : 'FoldArms'
        a =
          n === 'accuse'
            ? 0.08 + u * 0.83
            : n === 'finger'
              ? 0.91 + u * 0.81
              : n === 'pane'
                ? 0.51 + u * 1.43
                : clip === 'Rant'
                  ? 0.5 + (((f - 23.26) * 2) % 2.3)
                  : 2
        group.rotation.y = jab ? -1.045 : -1.54
      }
      if (f >= 29) {
        let x = 2.1,
          z = 0.52,
          yaw = 2.96
        clip = 'Rant'
        a = 0.51 + ((f - 29) % 2.2)
        if (n === 'rush') {
          z = 0.986 - 0.466 * E(u, 0, 0.9)
          a = 0.12 + u * 1.52
        }
        if (n === 'wagon') {
          yaw = 0.19
          clip = 'Point'
          a = 0.14 + 1.53 * u
        }
        if (['blame', 'point'].includes(n)) {
          yaw = -1.3
          clip = 'Point'
          a = 0.17 + u * 1.49
        }
        if (['ask', 'nod', 'turn', 'fact', 'why', 'pen', 'fold', 'snub', 'asleep'].includes(n)) {
          clip = 'FoldArms'
          a = n === 'fold' ? u * 1.45 : n === 'snub' ? 1.45 + u * 1.24 : n === 'asleep' ? 2.67 : 0.04
          if (['ask', 'nod'].includes(n)) {
            x = 2.54
            z = 1.48
            a = 2.4
          }
        }
        if (n === 'interrupt' || n === 'look' || n === 'wide') a = 0.24 + f - 46.03
        if (['sigh', 'retry'].includes(n)) {
          clip = 'FoldArms'
          a = 2.2
        }
        group.position.set(x - s.wagon.x, 0, z - s.wagon.z)
        group.rotation.y = yaw
      }
    }
    player.seek(clip, a, face)
    const neck = bone('neck').rotation,
      head = bone('head').rotation
    // One quick step per foot. The planted shoe rolls off the ground
    // only when the other foot is taking the weight.
    if (n === 'rush') {
      const shift = 0.466 * E(u, 0, 0.9)
      for (const [side, start] of [
        ['right', 0],
        ['left', 0.4],
      ]) {
        const v = E(u, start, start + 0.5)
        const lift = Math.sin(PI * v)
        const advance = 0.466 * v - shift
        const bend = 0.73 * lift + 0.105
        const pitch = -Math.atan2(advance, 0.68) - bend * 0.55
        bone(side + 'UpperLeg').rotation.x = pitch
        bone(side + 'LowerLeg').rotation.x = bend
        bone(side + 'Foot').rotation.x = -bend - pitch + 0.18 * lift
      }
      group.position.y -= 0.003 + 0.046 * sin((PI * shift) / 0.466) ** 2
    }
    if (clip === 'Drive') {
      const glare = E(f, 5.84, 6.5) - E(f, 7.14, 7.73)
      head.y = 0.78 * glare + 0.044 * sin(t * 6)
      neck.y = 0.49 * glare
      head.x += 0.035 * sin(t * 9) + 0.067 * glare
      head.z += -0.103 * glare + 0.037 * cos(t * 6)
      for (const j of ['Proximal', 'Intermediate', 'Distal']) {
        const finger = bone('leftIndex' + j)
        finger.rotateZ(0.59 * (0.5 + 0.5 * cos((2 * PI * (u - 0.11)) / 0.36)) * (n === 'wheel' ? 1 : 0))
      }
      if (glare) {
        player.vrm.expressionManager.setValue('lookLeft', 0.77 * glare)
        player.vrm.expressionManager.update()
      }
    } else if (f > 14.28 && f < 21.6) {
      const cycle = (d.distance / 1.02) * 2 * PI
      for (const [k, m] of [
        ['left', 1],
        ['right', -1],
      ]) {
        const swing = m * sin(cycle) * d.walk
        const knee = 0.57 * Math.max(0, m * cos(cycle)) * d.walk
        bone(k + 'UpperLeg').rotation.x = -0.375 * swing - 0.48 * knee
        bone(k + 'LowerLeg').rotation.x = knee
        bone(k + 'Foot').rotation.x = 0.28 * swing - 0.52 * knee
        bone(k + 'UpperArm').rotation.x = 0.43 * swing
        bone(k + 'LowerArm').rotation.y = -0.38 * m
      }
      group.position.y -= 0.036 * sin(cycle) ** 2 * d.walk
      head.x += 0.03 * cos(cycle * 2)
    } else if (f > 21.6) {
      const snub = n === 'snub' ? E(u, 0.05, 0.6) : n === 'asleep' ? 1 : 0
      head.y += snub * 0.88 + 0.056 * sin(8 * t)
      neck.y += snub * 0.27
      head.x += -0.19 * snub + (f < 29 ? 0.11 : -0.07) + 0.049 * sin(10 * t)
      head.z += 0.038 * cos(11 * t)
      if (n === 'rush' || n === 'interrupt') bone('spine').rotation.x += 0.1 * E(u, 0, 0.58)
    }
  }
  return { group, pose, bone, player, belt }
}
const vowels = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
export function cast(q, mouth) {
  const m = q.minase,
    p = q.officer,
    k = q.driver,
    b = m.bone,
    pb = (n) => p.root.getObjectByName(n)
  const parts = [m.actor, k.group, p.root].map((root) => {
    const list = []
    let toon = 0
    root.traverse((o) => {
      if (o.morphTargetDictionary?.aa != null) list.push(o)
      if ([o.material].flat().some((m) => m?.isMToonMaterial)) toon++
    })
    if (!toon || !list.length) throw Error('VRM material or viseme missing')
    return list
  })
  function lips(who, index, t) {
    const i = Math.floor(t * 100 + 1e-6)
    const x = mouth[i],
      w = { aa: 0, ee: 0, ih: 0, oh: 0, ou: 0 }
    if (x && x[0] === who && x[2]) {
      for (let j = -3; j <= 3; j++) {
        const v = mouth[i + j],
          key = vowels[v?.[1]]
        if (!key || v[0] !== who) continue
        w[key] += (v[2] * (4 - Math.abs(j))) / 16
      }
    }
    const amp = Object.values(w).reduce((a, b) => a + b, 0)
    if (index === 1) {
      for (const a of Object.values(vowels)) w[a] *= 0.43
      w.rant = 0.57 * amp
      w.angry = 1 - amp
    } else {
      w.press = 1 - amp
    }
    for (const mesh of parts[index])
      for (const [key, n] of Object.entries(mesh.morphTargetDictionary))
        mesh.morphTargetInfluences[n] = w[key] ?? 0
    return amp
  }
  const dev = devices(q),
    note = notepad(p.root)
  const rest = []
  m.actor.traverse((o) => {
    if (o.isBone && /(Arm|Hand|Thumb|Index|Middle|Ring|Little)/.test(o.name))
      rest.push([o, o.quaternion.clone()])
  })
  function pose(c, t, u, s) {
    const { name: n } = c,
      f = s.seconds
    for (const [o, r] of rest) o.quaternion.copy(r)
    dev.pose(n, u, f)
    const look = n === 'look' || n === 'wide'
    const check = n === 'check' || n === 'lock',
      call = dev.phone.visible
    const me = n === 'me',
      panic = n === 'flinch',
      shock = panic ? E(u, 0.01, 0.32) : 0
    const nod = n === 'nod' ? sin(PI * E(u, 0.04, 0.77)) : 0
    const eyes = m.vrm.expressionManager
    const turn = check
      ? -0.84 * E(f, 21.52, 21.77)
      : call && n !== 'park'
        ? 0.95
        : look
          ? 1.79
          : f >= 21.6
            ? 1.43
            : f < 3
              ? 0.58
              : 0
    const head = b('head').rotation,
      neck = b('neck').rotation
    head.set(
      0.035 -
        (me ? 0.16 : 0) -
        (f < 3 ? 0.06 : 0) +
        (check ? 0.32 : 0) +
        0.17 * shock -
        0.106 * (f < 3 || look) +
        0.026 * cos(9 * t) +
        0.24 * nod,
      0.659 * turn + 0.044 * sin(5 * t),
      (me ? -0.137 * E(u, 0.24, 0.69) : 0.035) + 0.024 * sin(8 * t),
    )
    neck.set(0.079 * shock + 0.1 * nod, 0.341 * turn, 0.025 * sin(8 * t))
    const close = Math.max(
      blink(t, 1.48, 4.1, 9.11, 14.61, 17.37, 20.92, 22.36, 26.63, 34.91, 49.18, 53.14),
      nod,
      panic ? blink(u, 0.23) : 0,
    )
    const values = {
      blink: close,
      sad: look ? 0.52 : 0.32,
      notice: panic || me ? 0.39 : look ? 0.06 : 0.29,
      lookLeft: turn > 0 ? 0.68 : 0,
      lookRight: turn < 0 ? 0.84 : 0,
      lookUp: check ? 0 : look ? 0.47 : f < 3 ? 0.59 : 0.23,
      lookDown: check ? 0.87 : 0,
      surprised: me ? 0.99 : panic ? 0.62 : 0,
      relaxed: look ? 0.72 : 0,
    }
    for (const [key, v] of Object.entries(values)) eyes.setValue(key, v)
    if (call || n === 'lock') eyes.setValue('wheelGrip', 0)
    eyes.update()
    if (n === 'lock') {
      reach(
        m.actor,
        q.kei.suspended,
        'right',
        [-0.538, 0.99, 0.084],
        [-1, -1, -0.3],
        [-0.34, -0.48, 0.86],
        [1, 0.3, 0.3],
        0.78,
        true,
      )
      const finger = b('rightIndexDistal')
      // Place the fingertip against the central locking switch on the beat.
      const tap = E(u, 0.02, 0.33) - E(u, 0.46, 0.94)
      const axis = new T.Vector3(-0.34, -0.48, 0.86).normalize()
      const tip = q.kei.suspended.worldToLocal(finger.localToWorld(new T.Vector3(-0.019, 0, 0)))
      const target = new T.Vector3(
        -0.583 + 0.032 * (1 - tap),
        0.92 + 0.016 * (1 - tap),
        0.177 - 0.032 * (1 - tap),
      )
      const wrist = q.kei.suspended.worldToLocal(b('rightHand').getWorldPosition(new T.Vector3()))
      wrist.add(target).sub(tip)
      reach(
        m.actor,
        q.kei.suspended,
        'right',
        wrist.toArray(),
        [-1, -1, -0.3],
        axis.toArray(),
        [1, 0.3, 0.3],
        0.78,
        true,
      )
    }
    if (call) {
      const low = n === 'nod' ? 0.052 : 0
      dev.phone.position.y -= low
      for (const digit of ['Metacarpal', 'Proximal', 'Distal']) b('leftThumb' + digit).rotation.set(0, 0, 0)
      const local = (x, y, z) => new T.Vector3(x, y, z).applyQuaternion(dev.phone.quaternion)
      reach(
        m.actor,
        q.kei.suspended,
        'left',
        local(-0.054, -0.046, -0.022).add(dev.phone.position).toArray(),
        [0.72, -1, -0.37],
        local(1, 0.22, -0.032).toArray(),
        local(-0.25, 1, 0.19).toArray(),
        0.68,
      )
    }
    if (f >= 30.12) {
      const window = n === 'ask' || n === 'nod'
      const face = look ? E(f, 46.8, 47.18) : n === 'turn' ? 1 - E(u, 0.07, 0.84) : 0
      const lift = n === 'sigh' ? sin(PI * u) : 0
      p.player.seek(window ? 'Window' : 'Stand', window ? 1 + 0.08 * sin(5 * t) : 0.73, {
        blink: Math.max(blink(t, 30.13, 33.28, 36.28, 40.67, 43.47, 47.2, 49.03, 52.94), lift ** 2),
        troubled: look ? 0.98 : 0.23 + lift * 0.51,
        firm: look ? 0.04 : 0.45,
        sad: look ? 0.32 : 0,
        lookDown: window ? 0.35 : n === 'freeze' ? 0.65 : 0.24,
        lookRight: face * 0.8,
      })
      p.root.position.set(window ? 1.89 : 2.32, 0.004, window ? -0.11 : -0.99)
      p.root.rotation.y = window ? -1.5 : -0.17 - 0.67 * face
      pb('head').rotation.x +=
        0.04 + 0.12 * face + 0.17 * lift + 0.034 * sin(9 * t) + (n === 'freeze' ? 0.32 : 0)
      pb('neck').rotation.y -= face * 0.34
      pb('head').rotation.y -= face * 0.48
      pb('head').rotation.z += 0.034 * sin(4 * t) + 0.092 * face
      pb('spine').rotation.x += 0.028 * lift + (look ? 0.061 * E(u, 0.2, 0.95) : 0)
      const frozen = n === 'freeze' ? Math.min(0.19, u) : 0
      const writing = n === 'blame' || n === 'rush' || n === 'freeze' || n === 'point'
      note(n === 'freeze' ? 43.04 + frozen * 0.68 : writing ? f : 43.17, !window, writing ? 0.003 : 0.034)
    } else note(0, false, 0)
    if (n === 'wide') q.man.pose(f, 1 + 1.52 * E(u, 0.05, 0.73))
    const speech = ['minase', 'kirara', 'police'].map((v, i) => lips(v, i, t))
    q.root.updateMatrixWorld(true)
    return speech
  }
  return { pose, dev }
}
