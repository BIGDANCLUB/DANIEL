import { audit } from './audit.mjs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { officer } from '/cpp_avatar/police/shots.mjs'
import { vehicle } from '/highway3d/traffic.mjs'
import { daylight } from '/highway3d/studio.mjs'
import { createSet } from '/slope3d/stage.mjs'
import { streetReflection } from '/slope3d/streetlight.mjs'
import { lens } from '/draft4_r3/lens.js'
import { cast } from './cast.mjs'
import { fittings } from './props.mjs'
const V = (...p) => new T.Vector3(...p)
const S = (a, b, u) => T.MathUtils.smoothstep(u, a, b)
const json = (p) => fetch(new URL(p, import.meta.url)).then((r) => r.json())
async function art(name) {
  let im = new Image()
  im.src = new URL('.work/art/' + name + '.png', import.meta.url)
  await im.decode()
  return im
}
// Use the original bones and morphs in cast.mjs. A second vrm.update()
// would overwrite those poses with the normalized rig's rest pose.
async function loadDriver(van) {
  const loader = new GLTFLoader().register((parser) => new VRMLoaderPlugin(parser))
  return loader.loadAsync(
    van ? '/cpp_avatar/kanamori/out/kanamori_v2.vrm' : '/cpp_avatar/out/minase_v4.vrm',
  )
}

export async function build(w, fps) {
  const h = (w * 16) / 9,
    y = Math.round((w * 458) / 1080),
    H = h - y
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  r.setSize(w, H, false)
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera(50, w / H, 0.01, 190)
  const [q, light, { poses }, mouth, shots, cards] = await Promise.all([
    createSet({ actors: true, distant: false, loadDriver }),
    daylight(scene, r, w === 1080 ? 2048 : 1024),
    json('/cpp_avatar/kanamori/out/poses.json'),
    json('.work/mouth.json'),
    json('shots.json'),
    json('captions.json'),
  ])
  scene.add(q.root)
  scene.fog.density = 0.005
  light.focus([0, 2, -8], 34)
  streetReflection(scene, r, q, 128)
  const bounce = new T.PointLight(0xfff3e3, 1, 3)
  scene.add(bounce)
  const shot = Object.fromEntries(shots.map((s) => [s.name, s]))
  const [patrol, police] = await Promise.all([vehicle('patrol'), officer(null, './out/police_v2.vrm')])
  scene.add(patrol)
  // All three VRMs also contain an unlit fallback. Fail early if it
  // replaced the lit face, or the screen-space jaw line was dropped.
  for (const root of [q.minase, q.kanamori, police.root]) {
    let skin = false, jaw = false
    root.traverse((o) => {
      for (const m of [o.material].flat()) {
        if (!m?.isMToonMaterial) continue
        if (!m.isOutline && m.outlineWidthMode === 'none') skin = true
        if (m.isOutline && m.outlineWidthMode === 'screenCoordinates' &&
            Math.abs(m.outlineWidthFactor - 0.00127) < 1e-6) jaw = true
      }
    })
    if (!skin || !jaw) throw Error('Missing MToon face or jaw on ' + root.name)
  }
  const actor = cast(q, poses, mouth, scene, shot, patrol, police),
    equip = fittings(q)
  const [header, card1, card2, rec, tel, ...subs] = await Promise.all(
    ['title', 'score0', 'score1', 'rec', 'tel', ...cards.map((c) => c.art)].map(art),
  )
  const { van, kei, road, motion } = q
  const hit = cards.find((c) => c.art === 'hit').start
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  r.shadowMap.autoUpdate = false
  r.autoClear = false
  const glass = []
  for (const car of [van, kei])
    car.traverse((o) => {
      if (['Privacy', 'Glass', 'Windshield'].includes(o.material?.name))
        glass.push([o.material, o.material.opacity])
    })
  const lens0 = lens(r, w, H)
  function stage(n, t, u) {
    if (n === 'rearreplay') {
      n = 'rear'
      t = Math.round(0.64 * shot.rear.end * fps) / fps
      u = t / shot.rear.end
    }
    if (n === 'frontreplay') {
      n = 'cutin'
      t = Math.round((shot.cutin.start + 0.47 * (shot.cutin.end - shot.cutin.start)) * fps) / fps
      u = (t - shot.cutin.start) / (shot.cutin.end - shot.cutin.start)
    }
    const is = (...names) => names.includes(n)
    let p = { driver: true }
    const distance = is('rear', 'anger', 'glance', 'cutin', 'brake') ? u * (is('brake') ? 2.1 : 7.6) : 0
    road.position.set(0, 0.075 * distance, -distance)
    if (is('rear', 'mirror', 'anger', 'glance', 'loop')) {
      p.keiZ = is('mirror') ? -65 : is('glance') ? -61 : is('anger') ? -70 : -76
      p.z = p.keiZ - (is('mirror') ? 5.29 : 5.71)
      p.showVan = !is('loop')
      p.keiDriver = !is('mirror', 'rear', 'loop')
      p.signalColor = 'green'
    }
    if (is('cutin', 'brake')) {
      p.keiZ = is('brake') ? -49.4 : -57
      p.z = p.keiZ + 6.09 - 1.03 * S(0.36, 1, u)
      p.x = 1.75 - 2.04 * (1 - S(-0.18, 0.65, u))
      p.travel = u * 10
      p.signalColor = 'green'
      if (is('brake')) p.showVan = false
    }
    if (is('grade')) {
      p.z = motion.start - 0.79 * (1 - S(-0.48, 0.65, u))
      p.keiZ = -16.87 - 1.68 * (1 - S(-0.42, 0.88, u))
    }
    if (is('neutral')) p.neutral = true
    if (t >= shot.exit.start && !is('loop')) {
      let elapsed = motion.impact + 3
      if (is('exit')) elapsed = 0
      if (is('foot')) elapsed = 0.1 + 0.64 * u
      if (is('approach', 'lock', 'dial', 'help'))
        elapsed = 0.74 + (0.06 * (t - shot.approach.start)) / (shot.behind.start - shot.approach.start)
      if (is('behind', 'empty', 'turn', 'chase', 'impact')) {
        const rate = (motion.impact - 0.8) / (hit - shot.behind.start)
        elapsed = motion.impact + (t - hit) * (t < hit ? rate : 1)
      }
      p = motion.sample(elapsed)
      if (is('exit')) p.door = 0.945 * S(-0.45, 0.16, u)
    }
    if (is('chase', 'impact', 'crease')) p.showKei = false
    if (is('rear', 'loop', 'cutin', 'lock')) p.keiDriver = false
    q.pose(p)
    if (is('cutin')) van.rotation.y = 0.235 * (1 - S(0.08, 0.68, u))
    equip(n, u)
    for (const [m, a] of glass)
      m.opacity = is('rear', 'mirror', 'empty', 'approach', 'behind', 'turn', 'exit') ? 0.126 : a
    for (const o of road.getObjectByName('World').children)
      if (/^(West|Convex0|PedestrianRailR)/.test(o.name))
        o.visible = !is('grade') && !(is('chase', 'impact') && o.name.startsWith('West'))
    const arriving = is('arrive')
    patrol.visible = t >= shot.arrive.start && !is('loop')
    if (patrol.visible) {
      // Come down alongside the stationary kei. Ease to a full stop uphill of the line.
      const remaining = arriving ? Math.max(0, 1 - u / 0.86) : 0
      const z = motion.start - 0.2 - 6.9 * remaining ** 2
      q.terrain.place(patrol, -0.73, z)
      patrol.travel(q.terrain.distance(z) - q.terrain.distance(motion.start - 7.1))
      patrol.beacon(t - shot.arrive.start)
    }
    const { K, M, shadow } = actor(n, t, u)
    const view = (e, a, fov, cy = 0.52, dyn = [], span = 14, blur = false, zoom = 1 + 0.052 * u) => ({
      e: V(...e),
      a: V(...a),
      fov,
      cy,
      dyn,
      span,
      blur,
      zoom,
    })
    const local = (car, e, a, ...args) =>
      view(car.localToWorld(V(...e)).toArray(), car.localToWorld(V(...a)).toArray(), ...args)
    const close = (e, a, f, cy = 0.57, dy = [K]) => view(e, a, f, cy, dy, 5, true)
    const interior = (e, a, f, cy = 0.57) => local(kei, e, a, f, cy, [M], 4, true)
    const people = [K, shadow]
    switch (n) {
      case 'rear':
      case 'loop':
      case 'cutin': {
        const front = is('cutin'),
          mount = front ? q.recorders.front : q.recorders.rear
        let e = mount.getWorldPosition(V()),
          a = mount.getWorldDirection(V()).multiplyScalar(5).add(e)
        const v = view(
          e.toArray(),
          a.toArray(),
          front ? 69 : 77,
          front ? 0.59 : 0.51,
          front ? [road, van] : is('rear') ? [road] : [],
          26,
          false,
          1,
        )
        return v
      }
      case 'anger':
        return local(van, [0.166, 1.434, 0.806], [-0.437, 1.412, 0.18], 51, 0.57, [K], 4, true)
      case 'mirror':
        return local(kei, [-0.283, 1.46, -0.046], [-0.006, 1.426, 0.55], 30, 0.51, [], 19)
      case 'glance':
        return interior([0.136, 1.283, 0.576], [-0.35, 1.248, 0.038], 53, 0.58)
      case 'brake':
        return interior([-0.21, 1.227, 0.65], [-0.338, 1.16, 0.086], 63, 0.55)
      case 'grade':
        return view(
          [-13.53, 3.48, -13.51],
          [1.75, 2.26, -13.51],
          65,
          0.49,
          [van, kei],
          30,
          false,
          1.018 + 0.03 * u,
        )
      case 'signal':
        return view([-0.92, 2.86, -10.68], [1.22, 2.35, 3], 41, 0.48, [], 29, false, 1 + 0.16 * u)
      case 'neutral':
        return local(van, [-0.43, 1.203, 0.748], [-0.438, 1.141, 0.926], 49, 0.5, [], 1.9, true)
      case 'exit':
        return view([-2.39, 2.06, -12.63], [0.56, 1.7, -10.16], 51, 0.56, [...people, van], 10)
      case 'foot':
        return view([-1.37, 1.05, -11.63], [0.697, 1.024, -11.32], 45, 0.5, [...people, van], 8)
      case 'approach':
        return local(kei, [-0.31, 1.245, 0.31], [-1.01, 1.227, 3.17], 53, 0.59, [...people, van], 16)
      case 'lock':
        return local(kei, [-0.329, 1.087, 0.149], [-0.587, 0.972, 0.205], 48, 0.51, [], 2, true)
      case 'dial':
        return local(kei, [-0.142, 1.228, 0.316], [-0.022, 1.17, 0.636], 47, 0.49, [], 2, true)
      case 'help':
        return interior([-0.524, 1.284, 0.617], [-0.338, 1.237, 0.045], 63, 0.58)
      case 'behind':
        return local(kei, [-0.33, 1.36, 0.55], [-0.69, 1.23, 4.49], 58, 0.59, [van, ...people], 17)
      case 'empty':
        return view([-2.76, 2.17, -9.67], [1.09, 1.29, -7.84], 60, 0.57, [van], 11)
      case 'turn':
        return close([-3.06, 2.52, -12.8], [-4.91, 2.396, -13.21], 42, 0.59)
      case 'chase': {
        const z = K.position.z,
          y = q.terrain.height(z)
        return view(
          [-6.55, y + 2.02, z - 3.12],
          [-4.4, y + 1.09, z],
          49,
          0.57,
          [...people, van],
          23,
          false,
          1,
        )
      }
      case 'impact':
        return view(
          [-7.36, 4.83, -7.22],
          [-3.67, 1.2, -1.64],
          56,
          0.53,
          [van, ...people, road.getObjectByName('WBeam')],
          26,
          false,
          1 + 0.055 * u,
        )
      case 'crease':
        return view([0.64, 1.24, 8.34], [1.673, 0.556, 7.615], 58, 0.5, [], 6, true, 1 + 0.1 * u)
      case 'report':
        return view([-2.29, 2.99, -13.03], [-4.97, 2.02, -12.57], 54, 0.48, people, 10, true)
      case 'safe':
        return view([-2.98, 2.396, -9.82], [-4.97, 2.057, -12.57], 49, 0.57, people, 10)
      case 'call':
        return close([-4.123, 2.56, -11.95], [-4.93, 2.419, -12.57], 51, 0.59)
      case 'loss':
        return view([-5.37, 2.76, -14.14], [-3.81, 2.17, -10.69], 54, 0.55, people, 25)
      case 'lamp':
        return local(kei, [0.152, 1.445, 0.565], [0.194, 1.426, 0.749], 53, 0.57, [], 2.3, true)
      case 'calm':
        return interior([0.094, 1.302, 0.521], [-0.337, 1.238, 0.045], 54, 0.58)
      case 'arrive':
        return view([-2.87, 2.97, -3.35], [-0.41, 1.51, -10.62], 53, 0.54, [patrol], 19)
      case 'question':
        return view([-2.36, 2.68, -12.66], [-5.07, 1.98, -11.9], 57, 0.53, [...people, police.root], 9)
      case 'officer':
        return close([-4.63, 2.41, -12.27], [-5.2, 2.3, -11.25], 36, 0.574, [police.root])
      case 'startle':
        return view(
          [-4.62, 2.45, -11.62],
          [-5.01, 2.42, -12.5],
          39,
          0.59,
          [K],
          5,
          true,
          1 + 0.12 * S(0, 0.36, u),
        )
      case 'sink':
        return view([-3.94, 2.64, -10.78], [-4.97, 2.18, -12.57], 59, 0.55, people, 9, true)
      case 'tears':
        return close([-4.367, 2.319, -11.46], [-4.89, 2.344, -12.31], 45, 0.635)
    }
    throw Error(n)
  }
  let cached
  function frame(t, initial = false) {
    const s = shots.find((s) => t >= s.start && t < s.end),
      n = s.name,
      u = (t - s.start) / (s.end - s.start)
    const first = Math.ceil(s.start * fps - 1e-8) / fps
    if (!initial && cached !== n && t > first) frame(first, true)
    const { e, a, fov, cy, dyn, span, blur, zoom } = stage(n, t, u)
    if (['anger', 'glance', 'brake'].includes(n)) dyn.push(road)
    const fresh = cached !== n || ['chase', 'impact'].includes(n)
    if (fresh) {
      cam.position.copy(e)
      cam.lookAt(a)
      cam.fov = fov
      cam.near = span < 3 ? 0.003 : span > 20 ? 0.07 : 0.014
      cam.updateProjectionMatrix()
      cam.projectionMatrix.elements[9] = 2 * cy - 1
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
      cam.updateMatrixWorld()
      light.focus(a.toArray(), span)
      bounce.position.copy(cam.position)
      bounce.intensity =
        { neutral: 0.007, lamp: 0.056, empty: 2.3, lock: 0.081, dial: 0.096, exit: 1.36 }[n] ?? 0
      scene.traverse((o) => o.layers.set(0))
      cam.layers.set(0)
      r.shadowMap.needsUpdate = true
      r.toneMappingExposure =
        { mirror: 1.37, neutral: 1.53, lamp: 1.53, behind: 1.44, approach: 1.46, empty: 1.38 }[n] ??
        (blur ? 1.21 : 1.09)
      if (n === 'mirror') {
        r.autoClear = true
        q.recorders.reflect(r, scene, cam)
        r.autoClear = false
      } else q.recorders.release()
      dyn.forEach((d) => d.traverse((o) => o.layers.set(1)))
      scene.traverse((o) => {
        if (o.isLight) o.layers.enable(1)
      })
      lens0.bake(scene, cam, blur ? e.distanceTo(a) : 0)
      cam.layers.set(1)
      cached = n
    }
    if (fresh || (dyn.length && !n.endsWith('replay'))) {
      if (dyn.includes(road)) r.shadowMap.needsUpdate = true
      const sky = scene.background
      scene.background = null
      lens0.draw(scene, cam)
      scene.background = sky
    }
    if (r.getContext().isContextLost()) throw Error('Lost context')
    ctx.drawImage(r.domElement, w * (1 - zoom) * 0.5, y + H * (1 - zoom) * cy, w * zoom, H * zoom)
    ctx.save()
    ctx.scale(w / 1080, w / 1080)
    // The results occupy the headline band, leaving the face and dialogue clear.
    if (n === 'sink' || n === 'tears') {
      const im = n === 'sink' ? card1 : card2
      ctx.fillStyle = 'black'
      ctx.fillRect(0, 0, 1080, 450)
      ctx.fillStyle = '#ffda16'
      ctx.fillRect(0, 450, 1080, 8)
      ctx.drawImage(im, Math.round((1080 - im.width) / 2), Math.round(225 - im.height / 2))
    } else ctx.drawImage(header, 0, 0)
    if (['rear', 'loop', 'cutin', 'rearreplay', 'frontreplay'].includes(n)) ctx.drawImage(rec, 46, 1637)
    if (n === 'mirror') {
      const v = Math.exp(-(((u - 0.47) / 0.085) ** 2))
      ctx.save()
      ctx.globalCompositeOperation = 'screen'
      for (const x of [221, 813]) {
        const g = ctx.createRadialGradient(x, 1250, 3, x, 1250, 242)
        g.addColorStop(0, 'rgba(255,250,215,' + v + ')')
        g.addColorStop(1, 'rgba(255,255,230,0)')
        ctx.fillStyle = g
        ctx.fillRect(0, 500, 1080, 1350)
      }
      ctx.restore()
    }
    if (n === 'report' || n === 'safe') ctx.drawImage(tel, 53, 1489)
    for (const [i, c] of cards.entries()) {
      if (t < c.start || t >= c.end) continue
      const im = subs[i]
      ctx.drawImage(
        im,
        (1080 - im.width) / 2,
        c.art.startsWith('talk') ? 450 : c.art === 'hit' ? 1110 : 612,
      )
    }
    ctx.restore()
    return canvas.toDataURL('image/jpeg', 0.975).split(',')[1]
  }
  frame.audit = () => audit(q, scene, stage, shots, fps, patrol, police.root, mouth)
  return frame
}
