import { audit } from './audit.mjs'
import { incident, whiteId } from './incident.mjs'
import { reflect, watchMirror } from './mirror.mjs'
import * as T from 'three'
import { createSet } from '/oneway3d/stage.mjs'
import { daylight } from '/highway3d/studio.mjs'
import { lens } from '/draft4_r3/lens.js'
import { cast } from './cast.mjs'
import { shotCamera } from './camera.mjs'
const json = (p) => fetch(new URL(p, import.meta.url)).then((r) => r.json())
async function art(name) {
  const im = new Image()
  im.src = new URL('.work/art/' + name + '.png', import.meta.url)
  await im.decode()
  return im
}
export async function build(w, fps) {
  const h = (w * 16) / 9,
    y = Math.round((w * 458) / 1080),
    H = h - y
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  r.setSize(w, H, false)
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera(50, w / H, 0.014, 190)
  const [q, light, mouth, shots, cards] = await Promise.all([
    createSet({ version: 'v2', hazards: false, detail: 14, monitorWidth: w }),
    daylight(scene, r, w === 1080 ? 1536 : 768),
    json('.work/mouth.json'),
    json('shots.json'),
    json('captions.json'),
  ])
  const actors = cast(q, mouth)
  const updateIncident = incident(shots)
  const [header, result, ...subs] = await Promise.all(
    ['title', 'result', ...cards.map((c) => c.art)].map(art),
  )
  const bounce = new T.PointLight(0xffefd9, 0.18, 3)
  scene.add(q.root, bounce)
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  const l = lens(r, w, H)
  r.shadowMap.autoUpdate = false
  const K = q.kanamori.group,
    D = q.kowamote.group,
    S = q.extras.staff.root
  q.road.traverse((o) => {
    if (/^Fascia/.test(o.material?.name)) {
      o.material = new T.MeshStandardMaterial({ color: 0xffdb95, roughness: 0.45 })
    }
    if (/^Arcade_.*_[4-8]$/.test(o.name) || ['WestIn', 'WestOut', 'EastIn', 'EastOut'].includes(o.name))
      o.visible = false
  })
  q.road.getObjectByName('Direction204').position.z += 2.08
  // Blank corner board, with two contrasting painted borders.
  for (const [h, z, color] of [
    [0.87, 11.423, 0x164351],
    [0.78, 11.401, 0xffbb36],
    [0.59, 11.379, 0x008080],
  ]) {
    const strip = new T.Mesh(new T.BoxGeometry(6.24, h, 0.018), new T.MeshStandardMaterial({ color }))
    strip.position.set(9.62, 3.37, z)
    q.road.add(strip)
  }
  let cached, mirrorImage
  function stage(c, t) {
    const { name, src } = c,
      u = (t - c.start) / (c.end - c.start),
      sec = src[0] + u * (src[1] - src[0])
    const s = q.sample(sec)
    updateIncident(s, t)
    s.lean = 0
    s.chin = 0
    const pov = ['shop', 'same', 'sight', 'approach', 'monitor', 'passenger', 'mirror', 'staff'].includes(
      name,
    )
      ? 'van'
      : null
    const lamps = q.pose(s, { pov, kowamoteFace: { angry: 0.47 } })
    if (name === 'staff') q.extras.staff.pose(37.18 + 1.6 * u)
    const open = actors(c, t, u, s)
    if (name === 'plea' || name === 'staff' || name === 'recheck' || name === 'guide') {
      q.van.getObjectByName('Door_R').traverse((o) => {
        if (o.material?.name === 'Glass') o.visible = false
      })
    } else
      q.van.getObjectByName('Door_R').traverse((o) => {
        if (o.material?.name === 'Glass') o.visible = true
      })
    q.traffic.group.visible = [
      'avenue',
      'loop',
      'turn',
      'flow',
      'intrude',
      'flash',
      'clearance',
      'recover',
      'release',
      'last',
      'bike',
      'monitor',
      'passenger',
      'mirror',
      'wall',
      'shop',
      'sight',
      'depart',
      'legal',
      'staff',
      'guide',
      'aligned',
    ].includes(name)
    q.sedan.visible = ![
      'lamp',
      'depart',
      'shop',
      'same',
      'grin',
      'sight',
      'avenue',
      'loop',
      'sign',
      'turn',
      'wrong',
      'hum',
      'staff',
      'recheck',
    ].includes(name)

    q.van.visible = name !== 'loop' && name !== 'legal'
    q.extras.root.visible = sec > 34.5
    S.visible = [
      'staff',
      'recheck',
      'guide',
      'aligned',
      'lamp',
      'same',
      'relief',
      'tears',
      'depart',
    ].includes(name)
    q.extras.cycle.root.visible = ['last', 'bike', 'plea'].includes(name)
    for (const car of q.traffic.group.children) if (Math.abs(car.position.x) > 34) car.visible = false
    const white = q.traffic.group.children.find((car) => car.visible && car.userData.vehicleID === whiteId)
    if (name === 'flash') {
      // The high beams belong only to this car. Clone the shared projector material.
      white.traverse((o) => {
        if (o.material?.name !== 'Projector') return
        if (!o.userData.restBeam) {
          o.userData.restBeam = o.material
          o.material = o.material.clone()
        }
        o.material.emissive.setHex(s.flash ? 0xe5f6ff : 0)
        o.material.emissiveIntensity = s.flash ? 12 : 0
      })
    }
    return { s, u, lamps, open, white }
  }
  function draw(c, t, init = false) {
    const { name } = c,
      fresh = cached !== name
    const first = Math.ceil(c.start * fps - 1e-7) / fps
    if (!init && fresh && t > first) draw(c, first, true)
    const { s, u, lamps, white } = stage(c, t)
    const { eye, at, fov, span, dyn, local, cy: up, zoom } = shotCamera(q, name, u)
    const cy = 1 - up
    cam.position.copy(eye)
    cam.up.set(0, eye.y > 9 ? 0 : 1, eye.y > 9 ? 1 : 0)
    cam.lookAt(at)
    if (eye.y > 8) {
      K.visible = D.visible = false
    }
    if (!local && name !== 'staff' && name !== 'gap' && name !== 'avenue' && name !== 'depart') {
      K.visible = D.visible = false
    }
    if (local === 'van' && name !== 'approach') D.visible = false
    if (local === 'sedan') K.visible = false
    if (fresh || !dyn) {
      cam.fov = fov
      cam.near = eye.y > 9 ? 0.3 : 0.016
      cam.updateProjectionMatrix()
      cam.projectionMatrix.elements[9] = 2 * cy - 1
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
      cam.updateMatrixWorld()
      bounce.position.copy(eye)
      bounce.position.y += 0.13
      bounce.intensity = span <= 5 ? 0.185 : local ? 0.085 : 0
      r.toneMappingExposure = span <= 5 ? 1.18 : 1.09
      light.focus(at.toArray(), span)
      light.sun.position.copy(at).addScaledVector(new T.Vector3(0.46, 1.42, -0.81), 46)
      cam.layers.set(0)
      scene.traverse((o) => {
        if (o.layers.mask !== 32) o.layers.set(0)
      })
      r.shadowMap.needsUpdate = true
      r.autoClear = true
      const restore = ['mirror', 'passenger'].includes(name)
        ? reflect(q, scene, r, name === 'mirror' ? -1 : 1)
        : null
      if (name === 'watch') mirrorImage = watchMirror(q, scene, r, bounce, w)
      if (name === 'monitor') q.monitor.update(r, scene)
      if (dyn) {
        r.autoClear = false
        dyn.forEach((d) =>
          d.traverse((o) => {
            if (o.layers.mask !== 32) o.layers.set(1)
          }),
        )
        scene.traverse((o) => {
          if (o.isLight) o.layers.enable(1)
        })
        l.bake(scene, cam, span <= 5 ? eye.distanceTo(at) : 0)
        cam.layers.set(1)
      } else r.render(scene, cam)
      if (restore) restore()
      cached = name
    }
    if (dyn && (fresh || dyn.length)) {
      const sky = scene.background
      scene.background = null
      l.draw(scene, cam)
      scene.background = sky
    }
    if (r.getContext().isContextLost()) throw Error('Lost context')
    ctx.drawImage(r.domElement, w * (1 - zoom) * 0.5, y + H * (1 - zoom) * cy, w * zoom, H * zoom)
    ctx.save()
    ctx.scale(w / 1080, w / 1080)
    if (name === 'watch') mirrorImage(ctx, u)
    if (['sweat', 'despair', 'resolve', 'shock', 'startle', 'tears'].includes(name)) {
      const point = q.kanamori.actor.getObjectByName('head').getWorldPosition(new T.Vector3()).project(cam)
      const x = 540 * (1 + point.x * zoom),
        py = 458 + 1462 * (cy + ((1 - point.y) / 2 - cy) * zoom)
      for (let i = 0; i < 3; i++) {
        const tear = name === 'tears'
        const v = (u * 0.83 + i * 0.37) % 1
        ctx.save()
        ctx.translate(
          x + (tear ? (i === 1 ? -192 : 71) : [77, 107, 51][i]),
          py + (tear ? -65 : -130) + v * 165,
        )
        ctx.scale(
          (i === 0 ? 1 : 0.73) * Math.sin(Math.PI * v) ** 0.5,
          (i === 0 ? 1 : 0.73) * Math.sin(Math.PI * v) ** 0.5,
        )
        ctx.fillStyle = '#98e7ffeb'
        ctx.lineWidth = 3
        ctx.strokeStyle = '#314559'
        ctx.beginPath()
        ctx.moveTo(0, -35)
        ctx.bezierCurveTo(-3, -17, -17, -3, -15, 7)
        ctx.bezierCurveTo(-11, 28, 16, 21, 15, 5)
        ctx.quadraticCurveTo(12, -6, 0, -35)
        ctx.fill()
        ctx.stroke()
        ctx.fillStyle = 'white'
        ctx.beginPath()
        ctx.ellipse(-5, 3, 4, 8, 0.26, 0, Math.PI * 2)
        ctx.fill()
        ctx.restore()
      }
    }
    // Highlights are locked to each physical lamp centre.
    const flares = []
    if (lamps.vanLamps.left && ['avenue', 'turn'].includes(name))
      flares.push([q.van, 0.666, 1.049, -2.466, 33, 0])
    if (lamps.sedanLamps.left && name === 'legal') flares.push([q.sedan, 0.697, 0.627, 2.62, 35, 0])
    if (s.van.reverse && ['reverse', 'lamp', 'wall', 'engage', 'disengage'].includes(name))
      for (const k of [-1, 1]) flares.push([q.van, k * 0.463, 1.027, -2.461, 47, 1])
    if (name === 'intrude' && s.van.reverse)
      for (const k of [-1, 1]) flares.push([q.van, k * 0.463, 1.027, -2.461, 18, 1])
    if (name === 'flash' && s.flash)
      for (const k of [-1, 1]) flares.push([white, k * 0.61, 0.6, 2.435, 120, 2])
    for (const [root, dx, dy, dz, radius, white] of flares) {
      const p = root.localToWorld(new T.Vector3(dx, dy, dz)).project(cam)
      const x = 540 * (1 + p.x * zoom),
        y0 = 458 + 1462 * (cy + ((1 - p.y) / 2 - cy) * zoom)
      const g = ctx.createRadialGradient(x, y0, 0, x, y0, radius)
      if (white === 2) {
        g.addColorStop(0, '#ffffff')
        g.addColorStop(0.25, '#ffffff')
        g.addColorStop(0.48, '#e1f6ffba')
        g.addColorStop(1, '#a9deff00')
        ctx.save()
        ctx.globalCompositeOperation = 'lighter'
        ctx.fillStyle = g
        ctx.fillRect(x - radius, y0 - radius, radius * 2, radius * 2)
        ctx.translate(x, y0)
        ctx.scale(1.75, 0.07)
        ctx.fillRect(-radius, -radius, radius * 2, radius * 2)
        ctx.restore()
        continue
      }
      g.addColorStop(0, '#fffdda')
      g.addColorStop(0.23, white ? '#edffffda' : '#ffb609')
      g.addColorStop(1, white ? '#7feaff00' : '#ff880000')
      ctx.fillStyle = g
      ctx.fillRect(x - radius, y0 - radius, radius * 2, radius * 2)
    }
    ctx.drawImage(header, 0, 0)
    if (t >= shots.at(-2).end - 2.4 && name !== 'loop') {
      ctx.fillStyle = 'black'
      ctx.fillRect(0, 0, 1080, 450)
      ctx.drawImage(result, Math.round((1080 - result.width) / 2), Math.round(225 - result.height / 2))
    }
    for (const [i, c] of cards.entries())
      if (t >= c.start && t < c.end) {
        const im = subs[i]
        ctx.drawImage(im, Math.floor((1080 - im.width) / 2), c.art.startsWith('talk') ? 450 : 555)
      }
    ctx.restore()
  }
  function frame(t) {
    draw(
      shots.find((c) => c.start <= t && t < c.end),
      t,
    )
    return canvas.toDataURL('image/jpeg', 0.964).split(',')[1]
  }
  frame.audit = () => audit(stage, q, shots, fps, mouth, json)
  return frame
}
