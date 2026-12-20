import { audit } from './audit.mjs'
import * as T from 'three'
import { createSet } from '/merge3d/stage.mjs'
import { daylight } from '/highway3d/studio.mjs'
import { lens } from '/draft4_r3/lens.js'
import { action } from './motion.mjs'
import { camera } from './camera.mjs'
import { cast } from './cast.mjs'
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
    createSet({ lettering: false, thanks: false, distant: false }),
    daylight(scene, r, w === 1080 ? 1536 : 768),
    json('.work/mouth.json'),
    json('shots.json'),
    json('captions.json'),
  ])
  const shot = Object.fromEntries(shots.map((s) => [s.name, s]))
  const sample = action(q, shot, cards)
  const actors = cast(q, mouth, shot)
  const [header, result, tel, ...subs] = await Promise.all(
    ['title', 'result', 'tel', ...cards.map((c) => c.art)].map(art),
  )
  const bounce = new T.PointLight(0xfff0dd, 0.22, 3)
  scene.add(q.root, bounce)
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  const lens0 = lens(r, w, H)
  r.shadowMap.autoUpdate = false
  const { K, M, P, D } = actors
  const castFlags = [K, M, P].map((root) => {
    let skin = false,
      jaw = false
    root.traverse((o) => {
      for (const m of [o.material].flat()) {
        if (!m?.isMToonMaterial) continue
        if (!m.isOutline && m.outlineWidthMode === 'none') skin = true
        if (m.isOutline && m.outlineWidthMode === 'screenCoordinates') jaw = true
      }
    })
    if (!skin || !jaw) throw Error('Missing MToon')
    return { skin, jaw }
  })
  const glass = new Map()
  q.kei.traverse((o) => {
    const m = o.material
    if (m && ['Windshield', 'Glass'].includes(m.name)) glass.set(m, m.opacity)
  })
  let cached, flashback
  function arrow(on, high) {
    ctx.save()
    ctx.translate(882, high ? 765 : 1618)
    ctx.fillStyle = '#121620e8'
    ctx.strokeStyle = '#e2edf8'
    ctx.lineWidth = 5
    ctx.beginPath()
    ctx.roundRect(-102, -70, 204, 140, 35)
    ctx.fill()
    ctx.stroke()
    ctx.fillStyle = on ? '#50ff87' : '#405951'
    if (on) {
      ctx.shadowColor = '#49fa74'
      ctx.shadowBlur = 13
    }
    ctx.beginPath()
    for (const [x, y] of [
      [-66, -20],
      [4, -20],
      [4, -51],
      [69, 0],
      [4, 51],
      [4, 20],
      [-66, 20],
    ])
      ctx.lineTo(x, y)
    ctx.closePath()
    ctx.fill()
    ctx.restore()
  }
  // At high viewing angles a recessed amber lens can be hidden by
  // the tailgate. Keep its flare attached to the emitting lens in 3D.
  function indicators(a, lamps, zoom, cy) {
    const keys = a.name === 'merge' ? ['kei'] : ['van', 'sedan']
    ctx.save()
    ctx.globalCompositeOperation = 'screen'
    for (const k of keys) {
      const [x, y0, z] =
        k === 'kei' ? [0.548, 0.894, -1.677] : k === 'van' ? [0.666, 1.049, -2.466] : [0.58, 0.768, -2.457]
      for (const sign of [1, -1]) {
        if (!lamps[k][sign === 1 ? 'left' : 'right']) continue
        const p = q[k].localToWorld(new T.Vector3(x * sign, y0, z)).project(cam)
        if (p.z > 1 || p.z < 0) continue
        const cx = 540 * (1 + p.x * zoom)
        const py = 458 + 1462 * (cy + ((1 - p.y) / 2 - cy) * zoom)
        const radius = k === 'kei' ? 32 : k === 'van' ? 54 : 42
        const g = ctx.createRadialGradient(cx, py, 0, cx, py, radius)
        g.addColorStop(0, '#ffffb5')
        g.addColorStop(0.16, '#ffac06')
        g.addColorStop(0.42, '#ff7500ad')
        g.addColorStop(1, '#ff590000')
        ctx.fillStyle = g
        ctx.fillRect(cx - radius, py - radius, radius * 2, radius * 2)
      }
    }
    ctx.restore()
  }
  function recollection() {
    if (flashback) return
    const prev = shot.smirk
    draw(prev, Math.ceil(prev.start * fps) / fps)
    flashback = document.createElement('canvas')
    flashback.width = w
    flashback.height = w
    flashback.getContext('2d').drawImage(canvas, 0, 0.68 * w, w, w, 0, 0, w, w)
    cached = null
  }

  function draw(cut, t, init = false) {
    const a = sample(cut, t),
      { s, n, name, u } = a
    const pov = name === 'mirror' ? 'kei' : name === 'stop' ? 'van' : null
    if (n === 21) recollection()
    const fresh = cached !== name
    const first = Math.ceil(cut.start * fps - 1e-7) / fps
    if (!init && fresh && t > first) draw(cut, first, true)
    const lamps = q.pose(s, { pov })
    actors.pose(a)
    for (const k of ['van', 'sedan', 'kei', 'give', 'lead']) q[k].visible = true
    q.van.visible = n !== 23
    for (const { car, lane } of q.flows) {
      car.visible = lane !== 'ramp' || car.position.z < 16
      if (name === 'close' && lane === 'passing') car.visible = false
    }
    if (name === 'close') q.kei.visible = false
    if ((n >= 12 && n <= 15) || (n >= 18 && n <= 22)) q.kei.visible = false
    if (n === 3 || n === 1 || n === 23 || name === 'merge') {
      q.people.minase.seat.visible = false
      q.people.kanamori.seat.visible = false
    }
    if (n === 23) {
      q.sedan.visible = false
      q.lead.visible = false
    }
    const { eye, at, fov, span, cy, dyn, zoom } = camera(q, actors, a)
    // A cabin plate is static in car space, but its origin moves in world space.
    // The live actor and the depth-tested belt share the same camera transform.
    cam.position.copy(eye)
    cam.lookAt(at)
    bounce.position.copy(eye)
    bounce.position.y += 0.18
    if (fresh || !dyn) {
      cam.fov = fov
      cam.near = span > 19 ? 0.26 : span > 6 && pov === null ? 0.053 : 0.014
      cam.updateProjectionMatrix()
      cam.projectionMatrix.elements[9] = 2 * cy - 1
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
      cam.updateMatrixWorld()
      bounce.intensity = dyn?.length ? 0.23 : name === 'dent' ? 0.18 : pov ? 0.2 : 0
      r.toneMappingExposure = dyn ? 1.18 : 1.09
      for (const [m, opacity] of glass) m.opacity = name === 'pass' ? 0.04 : opacity
      if (name === 'pass') {
        bounce.intensity = 0.15
        r.toneMappingExposure = 1.32
      }
      light.focus(at.toArray(), span)
      cam.layers.set(0)
      scene.traverse((o) => o.layers.set(0))
      r.shadowMap.needsUpdate = true
      r.autoClear = true
      if (name === 'mirror') q.mirrors.reflect(r, scene, 'kei', ['right'])
      if (dyn) {
        r.autoClear = false
        dyn.forEach((d) => d.traverse((o) => o.layers.set(1)))
        scene.traverse((o) => {
          if (o.isLight) o.layers.enable(1)
        })
        lens0.bake(scene, cam, dyn.length ? eye.distanceTo(at) : 0)
        cam.layers.set(1)
      } else r.render(scene, cam)
      cached = name
    }
    if (dyn && (fresh || dyn.length)) {
      const sky = scene.background
      scene.background = null
      lens0.draw(scene, cam)
      scene.background = sky
    }
    if (r.getContext().isContextLost()) throw Error('Lost context')
    ctx.drawImage(r.domElement, w * (1 - zoom) * 0.5, y + H * (1 - zoom) * cy, w * zoom, H * zoom)
    ctx.save()
    ctx.scale(w / 1080, w / 1080)
    if (n === 22 && t >= cards.at(-1).start) {
      ctx.fillStyle = 'black'
      ctx.fillRect(0, 0, 1080, 450)
      ctx.fillStyle = '#ffda16'
      ctx.fillRect(0, 450, 1080, 8)
      ctx.drawImage(result, (1080 - result.width) / 2, 225 - result.height / 2)
    } else ctx.drawImage(header, 0, 0)
    if (name === 'merge' || name === 'flash' || name === 'park') indicators(a, lamps, zoom, cy)
    if (n === 2 || n === 16) arrow(lamps.kei.right, name === 'merge')
    if (n === 21 && u < 0.53) {
      ctx.save()
      ctx.globalAlpha = Math.min(1, (0.53 - u) * 11)
      ctx.translate(800, 1607)
      ctx.rotate(-0.065)
      ctx.fillStyle = 'black'
      ctx.fillRect(-216, -216, 432, 432)
      ctx.strokeStyle = '#ffda16'
      ctx.lineWidth = 9
      ctx.strokeRect(-207, -207, 414, 414)
      ctx.drawImage(flashback, -201, -201, 402, 402)
      ctx.restore()
    }
    if (n === 14) ctx.drawImage(tel, 59, 1550)
    for (const [i, c] of cards.entries())
      if (t >= c.start && t < c.end) {
        const im = subs[i]
        ctx.drawImage(im, (1080 - im.width) / 2, c.art.startsWith('talk') ? 450 : c.n === 8 ? 800 : 555)
      }
    ctx.restore()
  }
  function frame(t) {
    draw(
      shots.find((s) => s.start <= t && t < s.end),
      t,
    )
    return canvas.toDataURL('image/jpeg', 0.964).split(',')[1]
  }
  frame.audit = () => audit(q, actors, shots, sample, fps, mouth, castFlags)
  return frame
}
