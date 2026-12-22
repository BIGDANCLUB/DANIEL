import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { belt } from '../cars3d/pose.js'
import { finish } from '../highway3d/studio.mjs'
import { fade, driverIds } from './motion.mjs'

export const files = {
  van: '../cpp_avatar/kanamori/out/kanamori_v2.vrm',
  kei: '../cpp_avatar/out/minase_v6.vrm',
  ...Object.fromEntries(driverIds.map((id) => [id, '../cpp_avatar/mobs/out/' + id + '_v1.vrm'])),
}
const url = (s) => new URL(s, import.meta.url).href
const V = (...args) => new T.Vector3(...args)
const q = (x, y, z) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z))
const wave = (t, a, b, d = 0.25) => fade(t, a, a + d) - fade(t, b, b + d)

function kanamori(bone, poses) {
  for (const [k, b] of Object.entries(poses.drive.bones)) bone(k).quaternion.fromArray(b.rotation)
  for (const s of [-1, 1]) {
    const b = (k) => bone((s < 0 ? 'right' : 'left') + k)
    b('UpperLeg').rotation.set(-1.856, 0, 0.033 * s)
    const calf = q(-0.695, 0, 0.025 * s)
    b('LowerLeg').quaternion.copy(b('UpperLeg').quaternion).invert().multiply(calf)
    b('Foot')
      .quaternion.copy(calf)
      .invert()
      .multiply(q(-0.14, 0.049 * s, 0))
  }
}

function minase(bone, data) {
  const values = {}
  for (const [k, a] of data.extras.minasePerformance.takes.Drive.tracks) {
    if (k[0] === '$') values[k.slice(1)] = a[a.length === 1 ? 0 : 36]
    else if (k === '@hips') bone('hips').position.fromArray(a)
    else bone(k).quaternion.fromArray(a, a.length === 4 ? 0 : 144)
  }
  // Frame 36 already looks out of the right window in the source take.
  // Keep the grip and drape, key the head and gaze here instead.
  bone('head').rotation.y = 0
  values.lookRight = 0
  return values
}

// A configurable overlay on the actual left cuff. The source bracelet and
// its moving parent (leftLowerArm) stay intact. The old hands are under it.
async function wrist(bone) {
  const face = finish((await new GLTFLoader().loadAsync(url('./out/gold_watch.glb'))).scene)
  const unit = 1.8 / 1224,
    tilt = 0.638
  const n = V(0, Math.cos(tilt), Math.sin(tilt))
  face.name = 'WorkingDial'
  face.position.set((461.75 - 306) * unit, 0, 0).addScaledVector(n, (23.46 + 9.06) * unit)
  face.rotation.x = tilt - Math.PI / 2
  bone('leftLowerArm').add(face)
  const hands = ['Hour', 'Minute', 'Second'].map((name) => face.getObjectByName(name))
  function setTime(seconds) {
    for (const [i, period] of [43200, 3600, 60].entries())
      hands[i].rotation.z = (-(seconds % period) * Math.PI * 2) / period
  }
  return { face, hands, setTime }
}

// Keep the provisional build independent of the separately produced avatars.
// The mob module handles the actual finger rotations, belt curves and face rig.
async function mobPlayer(id, model, car, file) {
  const { driverPlayer } = await import('../cpp_avatar/mobs/driver.mjs')
  const world = car.getObjectByName('World')
  const player = driverPlayer(model, world.userData)
  const i = Number(id.at(-1))
  if (player.id !== i) throw Error('Wrong actor for ' + id)
  world.add(player.group)
  const pose = (t, { faces = {}, reaction } = {}) => {
    // In the silent edit only the glance and brow changes play. For a recorded
    // line pass reaction={cut:8|9|10|12,seconds:...} or explicit viseme weights.
    const together = t >= 20.25 && t < 21.74
    const watch = t >= 13.2 && t < 20.25
    const cut = together ? 12 : watch ? 7 + i : 0
    const elapsed = together ? t - 20.25 : watch ? Math.min(t - 13.2, 0.64) : t
    const speaking = reaction && (reaction.cut === 7 + i || reaction.cut === 12)
    if (speaking) return player.pose(reaction.seconds, reaction.cut, faces[id])
    return player.pose(elapsed, cut, { aa: 0, ...faces[id] })
  }
  return { ...player, pose, source: file }
}

function expression(id, t) {
  if (id === 'van') {
    const left = wave(t, 13.42, 14.27, 0.33) + 0.51 * wave(t, 19.28, 19.75, 0.25)
    const panic = wave(t, 28.51, 36.21, 0.21) + wave(t, 40.07, 46.52, 0.3)
    return {
      yaw: 0.535 * left,
      pitch: -0.026 * panic,
      face: {
        happy: 0.53 * wave(t, 1, 5.6) + 0.73 * wave(t, 13, 15),
        angry: 0.82 * wave(t, 18.55, 25.67),
        lookLeft: 0.72 * left,
        lookUp: 0.42 * wave(t, 28.5, 28.9, 0.11),
        surprised: 0.9 * panic,
        sad: 0.81 * fade(t, 84, 88),
      },
    }
  }
  if (id === 'kei') {
    const right = wave(t, 5.92, 6.46, 0.25) + 0.37 * wave(t, 30, 31.17, 0.3)
    return {
      yaw: -0.446 * right,
      pitch: 0,
      face: {
        lookRight: 0.65 * right,
        notice: 0.49 * right,
        worried: 0.74 * wave(t, 28, 32),
        closedSmile: 0.97 * fade(t, 77.48, 78.54),
        press: 1,
      },
    }
  }
  const i = driverIds.indexOf(id)
  const stop = wave(t, 13.5, 21.47, 0.27)
  return {
    yaw: -0.53 * stop + 0.085 * wave(t, 20.28, 21.44, 0.12) * Math.sin(11 * t),
    pitch: 0.035 * stop,
    face: {
      angry: stop * (i === 0 ? 0.42 : 0.94),
      surprised: i === 0 ? 0.78 * stop : 0,
      lookRight: 0.58 * stop,
      press: 1,
    },
  }
}

async function castOne(id, car, file, poses) {
  const model = await new GLTFLoader()
    .register((parser) => new VRMLoaderPlugin(parser))
    .loadAsync(url(file))
  const actor = model.scene,
    vrm = model.userData.vrm,
    em = vrm.expressionManager
  const bone = (k) => vrm.humanoid.getRawBoneNode(k) ?? actor.getObjectByName(k)
  if (driverIds.includes(id)) return mobPlayer(id, model, car, file)
  const spec = car.getObjectByName('Car').userData
  vrm.lookAt?.update(0)
  const values = id === 'kei' ? minase(bone, model.parser.json) : {}
  if (id === 'van') kanamori(bone, poses)
  actor.position.fromArray(spec.driver_hip).sub(bone('hips').position)
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  const group = new T.Group()
  group.name = { van: 'KanamoriV2', kei: 'MinaseV6' }[id] ?? id + 'VRM'
  const webbing = belt(spec, id === 'van')
  webbing.name = 'SeatBelt'
  group.add(actor, webbing)
  car.add(group)
  const watch = id === 'van' ? await wrist(bone) : null
  const head = bone('head'),
    neck = bone('neck'),
    h = head.rotation.clone(),
    n = neck.rotation.clone()
  function pose(t, { watchTime, faces } = {}) {
    const { yaw, pitch, face } = expression(id, t)
    head.rotation.copy(h)
    neck.rotation.copy(n)
    head.rotation.y += 0.74 * yaw
    neck.rotation.y += 0.26 * yaw
    head.rotation.x += pitch
    em.resetValues()
    const blink = 1 - fade(Math.abs(((t + 0.68 + (id === 'kei' ? 1.13 : 0)) % 3.97) - 3.43), 0.013, 0.095)
    const e = { ...values, ...face, blink, aa: 0, ih: 0, ou: 0, ee: 0, oh: 0, ...faces?.[id] }
    if (e.aa || e.ih || e.ou || e.ee || e.oh || e.haa) e.press = 0
    for (const [key, value] of Object.entries(e)) if (em.getExpression(key)) em.setValue(key, value)
    em.update()
    // During silent previews expressions may raise brows but not part the lips.
    actor.traverse((o) => {
      const d = o.morphTargetDictionary
      if (!d) return
      const part = o.name + ' ' + o.parent?.name
      // Minase's closedSmile closes the eyes as well. Soften just that part
      // on the ramp, without changing her timed blinks or a caller's override.
      if (
        id === 'kei' &&
        faces?.kei?.closedSmile == null &&
        d.closedSmile !== undefined &&
        /(irises|eyelids)/i.test(part)
      )
        o.morphTargetInfluences[d.closedSmile] = 0.2 * e.closedSmile
      if (!/(lip|mouth|tongue|teeth)/i.test(part)) return
      const voice = Math.min(
        1,
        ['aa', 'oh', 'ou', 'ih', 'ee', 'haa'].reduce((v, k) => v + (e[k] || 0), 0),
      )
      if (id === 'van' && d.relaxed !== undefined && d.sad !== undefined) {
        const tension = 0.65 * wave(t, 18, 27) + 0.76 * wave(t, 28, 48) + 0.9 * fade(t, 81, 91)
        for (const k of ['angry', 'happy', 'surprised']) if (k in d) o.morphTargetInfluences[d[k]] = 0
        o.morphTargetInfluences[d.relaxed] = (1 - voice) * (1 - tension)
        o.morphTargetInfluences[d.sad] = (1 - voice) * tension
        return
      }
      if (voice > 0) return
      for (const k of ['notice', 'surprised', 'sad', 'angry', 'happy', 'worried', 'firm']) {
        const i = o.morphTargetDictionary[k]
        if (i !== undefined) o.morphTargetInfluences[i] = 0
      }
    })
    watch?.setTime(watchTime ?? 11 * 3600 + 55 * 60 + t + 211 * fade(t, 50, 83))
  }
  return { group, actor, bone, webbing, watch, pose, vrm, source: file }
}

export function background(template, root, index, precise = false) {
  const group = template.clone()
  const data = root.getObjectByName('World').userData
  const [w, , l] = data.size
  if (precise) group.position.fromArray(data.standin_origin)
  else if (data.radius > 0.37) {
    const k = w / 2 / 1.216
    group.position.set(-0.6 * k, 1.132 * k, (l - 0.19) * 0.5 - 1.283 * k)
    group.scale.setScalar(k)
  } else group.position.set(-w * 0.2235, 0, root.name === 'wagon' ? 0.025 : 0)
  group.name = precise ? 'StandIn' : 'BackgroundDriver'
  group.traverse((o) => {
    if (o.material?.name === 'Shirt') {
      o.material = o.material.clone()
      o.material.color.setHex([0x545f74, 0x7fb8cb, 0x657760, 0xc8baa2, 0x62454c][index % 5])
    }
  })
  root.add(group)
  return group
}

// Articulate just the provisional head. The embedded belt, arms and hands
// stay planted in the driver's seat and no extra driver is placed underneath.
function standIn(id, car, template) {
  const i = driverIds.indexOf(id)
  const group = background(template, car, i, true)
  const head = new T.Group()
  head.name = 'LookRight'
  head.position.set(0, 1.054, 0.069)
  const parts = []
  group.traverse((o) => {
    if (['Skin', 'Hair'].includes(o.material?.name)) parts.push(o)
  })
  group.add(head)
  for (const body of parts) {
    const g = body.geometry,
      p = g.attributes.position,
      idx = g.index.array
    const keep = [],
      move = []
    for (let j = 0; j < idx.length; j += 3) {
      const tri = [idx[j], idx[j + 1], idx[j + 2]]
      // Remove only the two flat eye marks baked into the original hair mesh.
      const hair = body.material.name === 'Hair'
      if (hair && tri.every((k) => Math.abs(p.getY(k) - 1.179) < 0.006 && p.getZ(k) > 0.191)) continue
      const chosen = hair || tri.every((k) => p.getY(k) > 1.031)
      ;(chosen ? move : keep).push(...tri)
    }
    if (move.length) {
      const copy = body.clone()
      copy.geometry = g.clone()
      copy.geometry.setIndex(move)
      copy.position.sub(head.position)
      if (copy.material.name === 'Hair') {
        copy.material = copy.material.clone()
        copy.material.color.setHex([0x241e22, 0x5a3023, 0xa9abaa][i])
      }
      head.add(copy)
    }
    body.geometry = g.clone()
    body.geometry.setIndex(keep)
    body.visible = keep.length > 0
  }
  const dark = new T.MeshStandardMaterial({ color: 0x3b2522 })
  const add = (geo, x, y, z, material = dark) => {
    const m = new T.Mesh(geo, material)
    m.position.set(x, y, z).sub(head.position)
    head.add(m)
    return m
  }
  const ivory = new T.MeshStandardMaterial({ color: 0xf7eee1, roughness: 0.63 })
  const eyes = []
  const brows = []
  const curved = (pts, r) =>
    add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map((p) => V(...p))), 10, r, 6, false), 0, 0, 0)
  for (const s of [-1, 1]) {
    const x = 0.039 * s
    // Place eyelids on the curved cheek and keep the pupils attached when the
    // stand-in looks sideways. The three brow shapes share the same pivot.
    const eye = new T.Group()
    eye.position.set(x, 1.177, 0.1955).sub(head.position)
    eye.rotation.order = 'YXZ'
    eye.rotation.y = 0.46 * s
    head.add(eye)
    const dot = (mat, x, y, z, w, h, d) => {
      const mesh = new T.Mesh(new T.SphereGeometry(1, 16, 10), mat)
      mesh.position.set(x, y, z)
      mesh.scale.set(w, h, d)
      eye.add(mesh)
    }
    dot(dark, 0, 0.001, -0.001, 0.0195, 0.0113, 0.0065)
    dot(ivory, 0, 0, 0.0001, 0.0188, 0.0093, 0.0064)
    dot(dark, -0.003, 0.0005, 0.0058, 0.0071, 0.0087, 0.0028)
    dot(ivory, -0.0054, 0.0036, 0.0084, 0.0016, 0.0016, 0.0009)
    eyes.push(eye)
    const brow = add(new T.SphereGeometry(1, 14, 7), x, 1.195, 0.194)
    brow.scale.set(0.0235, [0.0033, 0.0039, 0.006][i], 0.0049)
    brow.rotation.order = 'YXZ'
    brow.rotation.y = 0.48 * s
    brows.push(brow)
    if (i === 0) {
      add(new T.TorusGeometry(0.031, 0.0023, 7, 32), s * 0.041, 1.176, 0.208).rotation.y = s * 0.14
      curved(
        [
          [s * 0.071, 1.181, 0.203],
          [s * 0.091, 1.181, 0.156],
          [s * 0.1, 1.172, 0.071],
        ],
        0.0024,
      )
    }
    if (i === 1) add(new T.SphereGeometry(0.054, 12, 9), s * 0.072, 1.16, 0.064).scale.set(0.69, 2.31, 1.68)
  }
  if (!i) add(new T.BoxGeometry(0.023, 0.0034, 0.006), 0, 1.176, 0.212)
  curved(
    [
      [-0.024, 1.111, 0.192],
      [0, 1.116, 0.198],
      [0.024, 1.111, 0.192],
    ],
    0.00235,
  )
  return {
    group,
    actor: group,
    source: '../merge3d/out/driver.glb',
    pose(t) {
      const { yaw, pitch } = expression(id, t)
      head.rotation.set(pitch, yaw, 0)
      const upset = wave(t, [14.27, 15.86, 14.72][i], 21.51, 0.23)
      for (let j = 0; j < 2; j++) {
        const s = 2 * j - 1
        eyes[j].rotation.z = s * upset * [0.05, 0.235, 0.153][i]
        eyes[j].scale.y = 0.83 + upset * [0.49, -0.11, -0.28][i]
        brows[j].rotation.z = s * (0.06 + upset * [0.052, 0.29, 0.21][i])
        brows[j].position.y = 1.195 - head.position.y + upset * [0.008, 0.002, -0.002][i]
      }
    },
  }
}

export async function seatCast(cars, template, mobs = {}) {
  const { poses } = await (await fetch(url('../cpp_avatar/kanamori/out/poses.json'))).json()
  const people = {}
  for (const id of ['van', 'kei', ...driverIds]) {
    const mob = driverIds.includes(id)
    const file = mob ? (mobs === true ? files[id] : mobs[id]) : files[id]
    people[id] = file ? await castOne(id, cars[id], file, poses) : standIn(id, cars[id], template)
  }
  return people
}
