import { audit } from './audit.mjs'
import { lens } from '/draft4_r3/lens.js'
import * as T from 'three'
import { createSet } from '/aori3d/stage.mjs'
import { headlamps, rearPane } from './action.mjs'
import { ease, sampleFilm } from '/aori3d/motion.mjs'
import { daylight } from '/highway3d/studio.mjs'
import { cabinMirrors } from '/merge3d/mirrors.mjs'
import { cast, driverFactory } from './cast.mjs'
import { camera } from './camera.mjs'
const json = (p) => fetch(new URL(p, import.meta.url)).then((r) => r.json())
async function art(name) {
  const im = new Image()
  im.src = new URL('.work/art/' + name + '.png', import.meta.url)
  await im.decode()
  return im
}
const V = (p) => new T.Vector3(...p)
export async function build(w, fps) {
  const h = (w * 16) / 9,
    y = Math.round((w * 458) / 1080),
    H = h - y
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  r.setSize(w, H, false)
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera(50, w / H, 0.014, 240)
  const [q, light, mouth, shots, cards] = await Promise.all([
    createSet({ driverFactory }),
    daylight(scene, r, w === 1080 ? 1536 : 768),
    json('.work/mouth.json'),
    json('shots.json'),
    json('captions.json'),
  ])
  const beam = headlamps(q.wagon),
    window = rearPane(q.wagon)
  const actors = cast(q, mouth),
    mirror = cabinMirrors({ kei: q.kei.root, van: q.wagon.root })
  const [header, result, ...subs] = await Promise.all(
    ['title', 'result', ...cards.map((c) => c.art)].map(art),
  )
  const bounce = new T.PointLight(0xffefdc, 0.12, 3.1)
  scene.add(q.root, bounce)
  scene.fog = new T.FogExp2(0xd5e8f4, 0.0064)
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.scale(w / 1080, w / 1080)
  ctx.imageSmoothingQuality = 'high'
  const l = lens(r, w, H)
  let cached = ''
  const D = q.driver.group,
    M = q.minase.group,
    P = q.officer.root,
    F = q.man.group
  const { lock, phone, dash } = actors.dev
  const glassParts = []
  q.kei.suspended.traverse((o) => {
    if (o.material?.name === 'Glass') glassParts.push(o)
  })
  const fixed = {
    recoil: [M],
    protest: [D],
    evidence: [F],
    listen: [D],
    lower: [F, window.pane],
    plead: [F, window.pane],
    shut: [F, window.pane],
    bow: [F, P, window.pane],
    snap: [D],
    check: [M],
    lock: [M, lock],
    accuse: [D, M, ...glassParts],
    finger: [D],
    pane: [D, ...glassParts],
    me: [M],
    call: [D, M, phone, ...glassParts],
    report: [M, phone],
    park: [D, ...glassParts],
    rec: [dash],
    defend: [D],
    ask: [P, ...glassParts],
    nod: [M, phone],
    turn: [P],
    fact: [P],
    why: [P],
    pen: [P],
    fold: [D],
    snub: [D],
    point: [D],
    freeze: [P],
    sigh: [P],
    retry: [P],
    interrupt: [D],
    watch: [F],
    asleep: [],
    family: [F],
  }
  // Replace store fascias with solid paint. The Aoba park sign is separate.
  q.road.traverse((o) => {
    if (o.material?.name?.startsWith('Fascia')) {
      const colors = [0x265979, 0x6b3b3b, 0x1e6869, 0xeb9159, 0x546682, 0xffdc88]
      o.material = new T.MeshStandardMaterial({ color: colors[+o.material.name.slice(-1)] })
    }
  })
  const glass = new Map()
  for (const car of [q.wagon.root, q.kei.root])
    car.traverse((o) => {
      const m = o.material
      if (['Windshield', 'Glass', 'Privacy'].includes(m?.name)) glass.set(m, m.opacity)
    })
  const at = (t) => shots.find((c) => c.start <= t && t < c.end)
  function stage(t) {
    const c = at(t),
      u = (t - c.start) / (c.end - c.start),
      sec = c.src[0] + u * (c.src[1] - c.src[0])
    const s = sampleFilm(sec)
    s.windowDrop = window.pose(c.name, u)
    beam(s)
    s.cut = { u, t, name: c.name }
    if (c.name === 'exit') {
      s.exitTime = 0.14 + u * 4.43
      s.door = 1.082 * ease(s.exitTime, 0.276, 1.39)
    }
    const lamps = q.pose(s)
    const open = actors.pose(c, t, u, s)
    return { c, s, u, lamps, open }
  }
  function paint(n, u, s) {
    const view = camera(q, s, n, u)
    const { local, span, above, feed, fill } = view
    const world = (p) => (local ? q[local].suspended.localToWorld(V(p)) : V(p))
    const target = world(view.at)
    cam.position.copy(world(view.eye))
    cam.up.set(0, above ? 0 : 1, above ? 1 : 0)
    cam.lookAt(target)
    cam.fov = view.fov
    cam.near = above ? 0.33 : feed ? 0.187 : 0.012
    cam.updateProjectionMatrix()
    cam.updateMatrixWorld()
    const center = target.clone()
    light.focus(center.toArray(), span)
    light.sun.position.copy(center).addScaledVector(V([-0.44, 1.274, -0.712]), 49)
    bounce.position.copy(cam.position)
    bounce.position.y += 0.153
    bounce.intensity = fill || 0
    r.toneMappingExposure = span < 7 ? 1.16 : 1.09
    const interior = ['family', 'inside', 'watch', 'husband', 'asleep'].includes(n)
    const mir = n === 'mirror' || n === 'loop'
    q.minase.group.visible = !above && !feed && !mir && !interior
    q.man.group.visible = !above && !feed && !mir
    q.driver.group.visible = !interior && (!above || s.seconds > 12.28)
    q.officer.root.visible = s.officer.visible && !interior
    q.traffic.group.visible = !interior && !fixed[n] && n !== 'gap'
    const dyn = fixed[n]
    if (dyn) {
      for (const person of [D, P, M, F]) person.visible = person.visible && dyn.includes(person)
    }
    if (n === 'look') D.visible = M.visible = F.visible = false
    if (n === 'reaction') D.visible = P.visible = F.visible = false
    if (['uneasy', 'flinch'].includes(n)) D.visible = F.visible = false
    if (['wheel', 'impatient', 'glare'].includes(n)) M.visible = false
    if (n === 'round' || n === 'gap') M.visible = F.visible = false
    if (n === 'round') D.visible = true
    if (feed === 'front') D.visible = false
    for (const [m, a] of glass)
      m.opacity =
        feed || mir ? 0.047 : ['lower', 'plead', 'shut', 'bow'].includes(n) && m.name === 'Privacy' ? 0.28 : a
    if (cached !== n || !dyn) {
      cam.layers.set(0)
      if (cached !== n) {
        scene.traverse((o) => {
          if (o.layers.mask !== 32) o.layers.set(0)
        })
      }
      r.autoClear = true
      r.shadowMap.autoUpdate = true
      if (mir) mirror.reflect(r, scene, 'kei')
      if (dyn) {
        r.autoClear = false
        dyn.forEach((root) =>
          root.traverse((o) => {
            if (o.layers.mask !== 32) o.layers.set(1)
          }),
        )
        scene.traverse((o) => {
          if (o.isLight) o.layers.enable(1)
        })
        l.bake(scene, cam, span <= 7 ? cam.position.distanceTo(target) : 0)
        r.shadowMap.autoUpdate = false
        cam.layers.set(1)
      } else r.render(scene, cam)
      if (mir) mirror.reset()
      cached = n
    }
    if (dyn) {
      const sky = scene.background
      scene.background = null
      l.draw(scene, cam)
      scene.background = sky
    }
    if (r.getContext().isContextLost()) throw Error('Lost context')
    const zoom = 1 + view.zoom * (view.zoom > 0 ? u : u - 1)
    ctx.drawImage(r.domElement, 540 * (1 - zoom), 458 + 731 * (1 - zoom), 1080 * zoom, 1462 * zoom)
  }
  function replay(u) {
    const image = r.domElement
    ctx.save()
    ctx.fillStyle = '#16202a'
    ctx.fillRect(0, 458, 1080, 1462)
    ctx.filter = 'blur(' + Math.round(w / 30) + 'px)'
    ctx.globalAlpha = 0.64
    ctx.drawImage(image, -90, 377, 1260, 1722)
    ctx.filter = 'none'
    ctx.globalAlpha = 1
    ctx.shadowColor = '#0c1524ad'
    ctx.shadowBlur = w / 22
    ctx.shadowOffsetY = w / 40
    ctx.fillStyle = '#0a1017'
    ctx.strokeStyle = '#7b8991'
    ctx.lineWidth = 7
    ctx.beginPath()
    ctx.roundRect(19, 774, 1042, 606, 69)
    ctx.fill()
    ctx.stroke()
    ctx.shadowColor = 'transparent'
    ctx.beginPath()
    ctx.roundRect(42, 798, 996, 557, 54)
    ctx.clip()
    ctx.drawImage(image, 0, 0.225 * H, w, 0.412 * H, 42, 798, 996, 557)
    ctx.fillStyle = '#151a24b9'
    ctx.fillRect(42, 1267, 996, 89)
    ctx.fillStyle = 'white'
    ctx.fillRect(101, 1294, 9, 32)
    ctx.fillRect(119, 1294, 9, 32)
    ctx.fillStyle = '#d8e4edaa'
    ctx.fillRect(168, 1305, 801, 7)
    ctx.fillStyle = '#fbbe32'
    ctx.fillRect(168, 1305, 801 * u, 7)
    ctx.beginPath()
    ctx.arc(168 + 801 * u, 1308, 13, 0, Math.PI * 2)
    ctx.fill()
    ctx.restore()
  }
  function inset(n, u, s, x, y, w, h) {
    ctx.save()
    ctx.beginPath()
    ctx.roundRect(x, y, w, h, 22)
    ctx.clip()
    ctx.translate(x + w / 2, y + h / 2)
    ctx.scale(w / 1080, w / 1080)
    ctx.translate(-540, -1189)
    paint(n, u, s)
    ctx.restore()
    ctx.strokeStyle = 'white'
    ctx.lineWidth = 7
    ctx.beginPath()
    ctx.roundRect(x, y, w, h, 22)
    ctx.stroke()
  }
  function frame(t) {
    const active = at(t),
      first = Math.ceil(active.start * fps - 1e-7) / fps
    if (cached !== active.name && fixed[active.name] && t > first) frame(first)
    const { c, s, u } = stage(t),
      n = c.name
    paint(n, u, s)
    if (n.endsWith('Record')) replay(u * (n === 'rearRecord' ? 0.55 : 0.61))
    if (n === 'look') {
      ctx.drawImage(canvas, 0, y + 0.23 * H, w, 0.51 * H, 0, 458, 1080, 727)
      inset('reaction', u, s, 0, 1184, 1080, 736)
    }
    if (n === 'exit') inset('inside', u, s, 30, 489, 425, 292)
    if (n === 'wide') inset('husband', u, s, 29, 490, 362, 310)
    ctx.drawImage(header, 0, 0)
    if (t >= cards.at(-1).start && n !== 'loop') {
      ctx.fillStyle = 'black'
      ctx.fillRect(0, 0, 1080, 450)
      ctx.drawImage(result, Math.round((1080 - result.width) / 2), Math.round(225 - result.height / 2))
    }
    for (const [i, c] of cards.entries())
      if (t >= c.start && t < c.end) {
        const im = subs[i]
        ctx.drawImage(
          im,
          Math.floor((1080 - im.width) / 2),
          c.n === '22b' && n === 'look'
            ? 1006
            : c.art.startsWith('talk')
              ? 1448
              : ['3', '5'].includes(c.n)
                ? 1650
                : 1480,
        )
      }
    return canvas.toDataURL('image/jpeg', 0.965).split(',')[1]
  }
  const bounds = await json('/aori3d/out/checks.json')
  frame.audit = () => audit(stage, q, shots, fps, mouth, bounds)
  return frame
}
