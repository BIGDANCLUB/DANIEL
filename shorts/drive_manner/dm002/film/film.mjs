import * as T from 'three'
import { queue } from '/highway3d/queue.mjs'
import { finish, model, daylight } from '/highway3d/studio.mjs'
import { lens } from '/draft4_r3/lens.js'
import { cast } from './cast.mjs'
import { markers, flash } from './props.mjs'
const V = (...p) => new T.Vector3(...p),
  PI = Math.PI
const json = (p) => fetch(new URL(p, import.meta.url)).then((r) => r.json())
const art = async (name) => {
  const im = new Image()
  im.src = new URL('.work/art/' + name + '.png', import.meta.url)
  await im.decode()
  return im
}
const S = (a, b, u) => T.MathUtils.smoothstep(u, a, b)
export async function build(w, fps) {
  const h = (w * 16) / 9,
    y = Math.round((w * 458) / 1080),
    H = h - y
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  r.setSize(w, H, false)
  r.autoClear = false
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera(50, w / H, 0.014, 190)
  const [q, high, light, { poses }, mouth, shots, lines] = await Promise.all([
    queue(),
    model('highway'),
    daylight(scene, r, w === 1080 ? 2048 : 1024),
    json('/cpp_avatar/kanamori/out/poses.json'),
    json('.work/mouth.json'),
    json('shots.json'),
    json('timing.json'),
  ])
  const [header, card1, card2, ...subs] = await Promise.all(
    ['title', 'score0', 'score1', ...lines.map((_, i) => 'talk' + String(i).padStart(2, '0'))].map(art),
  )
  scene.add(finish(high), q.root)
  const actor = cast(q, poses, mouth, scene)
  const sign = markers(scene),
    amber = flash(q.van)
  q.debris.position.x = 4.76 + 0.809
  const bounce = new T.PointLight(0xfff1df, 0.89, 2.8)
  bounce.position.set(0.022, 1.492, -0.39)
  q.van.add(bounce)
  const lens0 = lens(r, w, H)
  r.shadowMap.autoUpdate = false
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  const shot = Object.fromEntries(shots.map((a) => [a.name, a]))
  const { van, patrol, mint, grass } = q
  function stage(n, u, t) {
    const is = (...l) => l.includes(n)
    // Replay the middle of #4 with the same steering, driver poses and zoom.
    // The captions in frame() still follow the officer's line in #15.
    if (is('replay')) {
      u = 0.21 + 0.68 * u
      t = T.MathUtils.lerp(shot.cross.start, shot.cross.end, u)
    }
    let x = 1.76,
      z = -13.01,
      yaw = 0,
      flat = 0,
      flow = 0,
      response = 0
    const past = is(
      'flat',
      'exit',
      'signal',
      'call',
      'arrive',
      'walk',
      'shake',
      'stern',
      'excuse',
      'slump',
      'moving',
      'side',
      'check',
      'late',
      'tears',
      'result',
    )
    const rolling = is('moving', 'side', 'check', 'late', 'tears', 'result')
    if (is('cross', 'replay', 'witness')) {
      const v = is('witness') ? 1 : u
      x += 3 * S(0, 1, v)
      z += 5.79 * v
      yaw = 0.48 * Math.sin(PI * v)
    } else if (is('pass', 'shock', 'smirk', 'run', 'metal', 'hit', 'jolt', 'stop') || past) {
      x = 4.76
      if (is('pass')) z = -7.22 + 4.28 * u
      if (is('shock')) z = -2.94 + 2.15 * u
      if (is('smirk')) z = -0.79 + 1.85 * u
      if (is('run')) z = 1.06 + 3.56 * u
      if (is('metal')) z = 4.62 + 0.56 * u
      if (is('hit')) {
        z = 5.18 + 1.36 * u
        flat = 0.09 * S(0.48, 1, u)
      }
      if (is('jolt')) {
        z = 6.54 + 2.83 * u
        flat = 0.09 + 0.5 * u
      }
      if (is('stop')) {
        z = 12.03 - 2.66 * (1 - u) ** 2
        flat = 0.59 + 0.41 * S(0, 0.92, u)
      }
      if (past) {
        z = 12.03
        flat = 1
      }
      if (is('arrive', 'walk', 'shake', 'stern', 'excuse', 'slump') || rolling) response = 1
      if (rolling)
        flow = is('moving')
          ? 9.44 + 5.53 * u
          : is('side')
            ? 14.97 + 5.9 * u
            : is('result')
              ? 22 + 8.9 * u
              : 21
    }
    const sec = t - shot.stop.start
    q.pose({ x, z, yaw, flat, flow, seconds: sec, response })
    amber((past || is('stop')) && sec % 0.72 < 0.36)
    if (response) patrol.position.z = is('arrive') ? -5.1 - 6.91 * (1 - u) ** 2 : -5.1
    if (is('jolt', 'hit')) q.rig.set(flat, sec, { hazard: false, alert: is('jolt') })
    // The fixed cabin and the driver move together in the dashboard camera.
    if (is('jolt')) {
      q.rig.body.rotation.set(0, 0, 0)
      q.rig.body.position.y = 0
    }
    if (is('cross', 'replay')) q.rig.drive.turn(0.17 * Math.cos(PI * u))
    else q.rig.drive.turn(0)
    const { K, M, P, door, dial, jolt } = actor(n, t, u)
    sign.g.visible = past && !is('flat', 'exit')
    sign.animate(t)
    bounce.visible = is('golf')
    const view = (eye, at, fov, cy = 0.52, dynamic = [], span = 16, focus = false, zoom = 1 + 0.052 * u) => ({
      eye,
      at,
      fov,
      cy,
      dynamic,
      span,
      focus,
      zoom,
    })
    const local = (e, a, f, cy, dyn = [K], span = 4) =>
      view([e[0] + x, e[1], e[2] + z], [a[0] + x, a[1], a[2] + z], f, cy, dyn, span, true)
    const close = (e, a, f, cy, dyn = [K]) => view(e, a, f, cy, dyn, 6, true)
    const hazard = [...['Liftgate', 'Door_L', 'Door_R', 'Nose'].map((k) => van.getObjectByName(k))]
    switch (n) {
      case 'jam':
      case 'loop':
        return view(
          [4.83, 15.94, -24.05],
          [1.23, 0, -6.18],
          57,
          0.5,
          [],
          36,
          false,
          1.03 + 0.03 * (n === 'jam' ? u : u - 1),
        )
      case 'delay':
        return local([0.27, 1.46, 0.82], [-0.392, 1.345, 0.238], 58, 0.57)
      case 'early':
      case 'late': {
        const at = dial.getWorldPosition(V()),
          dir = dial.getWorldDirection(V())
        const up = V(0, 1, 0).applyQuaternion(dial.getWorldQuaternion(new T.Quaternion()))
        return {
          ...close(
            at.clone().addScaledVector(dir, 0.098).addScaledVector(up, 0.012).toArray(),
            at.toArray(),
            45,
            0.55,
            [],
          ),
          up,
          span: 0.75,
        }
      }
      case 'golf':
        return local([0.673, 1.56, -0.292], [0.002, 1.094, -0.819], 82, 0.535, [], 3)
      case 'scheme':
        return local([0.166, 1.434, 0.806], [-0.437, 1.412, 0.18], 48, 0.57)
      case 'cross':
      case 'replay':
        // Look along +Z from behind the patrol car, as in the opening overhead.
        return view([10.8, 24.5, -32.6], [3, 0.58, -10.35], 42, 0.54, [van], 36)
      case 'pass':
        return view([1.75, 1.235, -4.827], [4.752, 1.18, -4.238], 62, 0.54, [van], 10)
      case 'shock':
        return close([1.881, 1.283, -4.453], [1.4, 1.251, -5.03], 53, 0.57, [M])
      case 'smirk':
        return local([-0.719, 1.35, 0.921], [-0.423, 1.398, 0.177], 54, 0.55)
      case 'run':
        return view([5.98, 2.46, 10.2], [4.49, 1.128, 3.14], 54, 0.52, [van], 19)
      case 'metal':
        return close([5.87, 0.159, 7.994], [5.569, 0.051, 7.535], 47, 0.54, [])
      case 'hit':
        return view([6.24, 0.21, 8.09], [5.594, 0.151, 7.535], 56, 0.54, [van], 2)
      case 'jolt':
        return {
          ...local([-0.436, 1.454, 1.047], [-0.434, 1.29, 0.248], 79, 0.47),
          tilt: 0.013 * jolt,
          zoom: 1.06 + 0.05 * u,
        }
      case 'stop':
        return view([6.19, 2.1, 3.69], [4.56, 0.98, 9.59], 51, 0.55, [van], 12)
      case 'flat':
        return close([6.404, 0.229, 13.85], [5.586, 0.24, 13.56], 67, 0.568, [])
      case 'exit':
        return view([8.56, 2.58, 10.42], [5.81, 1.109, 12.34], 46, 0.47, [K, ...hazard], 8)
      case 'signal':
        return view([5.49, 0.76, -2.01], [5.13, 0.379, -0.32], 54, 0.62, [sign.g, ...hazard], 14)
      case 'call':
        return view([9.61, 1.77, 5.59], [7.984, 1.321, 7.041], 41, 0.52, [K, ...hazard], 12)
      case 'arrive':
        return view([6.79, 1.75, 0.84], [4.83, 0.95, -6.67], 44, 0.55, [patrol], 16)
      case 'walk':
        return view([11.38, 2.07, 6.56], [8, 1.13, 6.199], 58, 0.52, [grass, K], 9)
      case 'shake':
        return view([10.01, 1.68, 5.67], [8.09, 1.374, 7.02], 38, 0.5, [K, hazard[0]], 8)
      case 'stern':
        return close([8.77, 1.65, 6.59], [7.98, 1.479, 5.51], 36, 0.56, [grass])
      case 'excuse':
        return view([9.87, 1.7, 5.78], [8.054, 1.239, 6.83], 52, 0.55, [K, grass, hazard[0]], 9)
      case 'witness':
        return view(
          [3.73, 3.17, -15.81],
          [1.83, 1, -20.27],
          49,
          0.56,
          [],
          10,
          false,
          1 + 0.23 * S(0, 0.82, u),
        )
      case 'slump':
        return view([9.96, 1.88, 5.92], [8, 1.19, 6.74], 49, 0.52, [K, grass, hazard[0]], 7)
      case 'moving':
      case 'side': {
        const side = is('side'),
          base = -5.05 + flow
        const eye = [1.54, 1.246, base + 0.229]
        return {
          ...view(
            eye,
            side ? [4.85, 1.18, base + 0.62] : [4.5, 1.16, base + 4.12],
            side ? 67 : 77,
            0.53,
            [van, K, high.getObjectByName('Rail'), high.getObjectByName('Fittings')],
            15,
            false,
            1,
          ),
          follow: true,
        }
      }
      case 'check':
        return view([9.12, 1.92, 5.23], [7.94, 1.319, 7.02], 42, 0.51, [K, hazard[0]], 8)
      case 'tears':
        return close([7.94, 1.58, 5.91], [8.003, 1.569, 6.995], 42, 0.633)
      case 'result':
        return view(
          [8.88, 14.95, -0.63],
          [3.72, 0.8, 18.78],
          54,
          0.56,
          [mint, q.yellow, ...q.units, ...q.distantCars, ...hazard],
          29,
        )
    }
    throw Error(n)
  }
  let cached
  function frame(t, initial = false) {
    const s = shots.find((s) => t >= s.start && t < s.end),
      u = (t - s.start) / (s.end - s.start)
    const first = Math.ceil(s.start * fps - 1e-8) / fps
    if (!initial && cached !== s.name && t > first) frame(first, true)
    const { eye, at, fov, cy, dynamic, span, focus, zoom, up, tilt = 0, follow } = stage(s.name, u, t)
    const fresh = cached !== s.name
    if (fresh || follow || s.name === 'smirk' || s.name === 'jolt') {
      cam.position.fromArray(eye)
      cam.up.copy(up || V(0, 1, 0))
      cam.lookAt(...at)
      cam.fov = fov
      cam.near = span < 1 ? 0.003 : span > 20 ? 0.21 : 0.013
      cam.updateProjectionMatrix()
      cam.projectionMatrix.elements[9] = 2 * cy - 1
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
    }
    if (fresh) {
      light.focus(at, span)
      scene.traverse((o) => {
        o.layers.set(0)
      })
      dynamic.forEach((obj) => obj.traverse((o) => o.layers.set(1)))
      scene.traverse((o) => {
        if (o.isLight) o.layers.enable(1)
      })
      cam.layers.set(0)
      r.shadowMap.needsUpdate = true
      r.toneMappingExposure = focus ? 1.21 : 1.075
      lens0.bake(scene, cam, focus ? cam.position.distanceTo(V(...at)) : 0)
      cam.layers.set(1)
      cached = s.name
    }
    if (fresh || dynamic.length) {
      const sky = scene.background
      scene.background = null
      lens0.draw(scene, cam)
      scene.background = sky
    }
    if (r.getContext().isContextLost()) throw Error('WebGL context lost')
    ctx.drawImage(r.domElement, (w * (1 - zoom)) / 2, y + H * ((1 - zoom) * cy + tilt), w * zoom, H * zoom)
    ctx.save()
    ctx.scale(w / 1080, w / 1080)
    ctx.drawImage(header, 0, 0)
    const i = lines.findIndex((l) => l.start <= t && t < l.end)
    if (i >= 0) {
      const line = lines[i]
      ctx.globalAlpha = Math.min(1, (t - line.start + 1 / fps) * 15, (line.end - t) * 12)
      ctx.drawImage(subs[i], 0, 0, 1080, 156, 0, 450, 1080, 156)
      if (line.reveal && t >= line.reveal) {
        ctx.globalAlpha *= Math.min(1, (t - line.reveal + 1 / fps) * 15)
        ctx.drawImage(subs[i], 0, 156, 1080, 204, 0, 606, 1080, 204)
      }
    }
    if (s.name === 'result')
      for (const [j, im] of [card1, card2].entries()) {
        const a = u - 0.32 * j
        if (a < 0) continue
        const k = 1 + 0.14 * (1 - S(0, 0.046, a))
        ctx.drawImage(
          im,
          (1080 - im.width * k) / 2,
          612 + 213 * j - (im.height * k) / 2,
          im.width * k,
          im.height * k,
        )
      }
    ctx.restore()
    return canvas.toDataURL('image/jpeg', 0.974).split(',')[1]
  }
  return frame
}
