import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { tokudaPlayer } from './player.mjs'
import { belt } from '../mobs/driver.mjs'
import { illuminate } from '../v4/light.mjs'
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene(),
  sun = new T.DirectionalLight(),
  sky = new T.HemisphereLight()
scene.add(sun, sun.target, sky)
const px = 1.55 / 1740
const urls = {
  vrm: './out/tokuda_v1.vrm',
  v1: './.tmp/v1/tokuda_v1.vrm',
  glb: './out/tokuda_v1.glb',
  car: '../../exit3d/out/mob2_compact.glb',
  minase: '../out/minase_v6.vrm',
  kanamori: '../kanamori/out/kanamori_v2.vrm',
  kirara: '../galmom/out/galmom_v1.vrm',
  mob: '../mobs/out/mob2_v1.vrm',
}
let player, previous
const loaded = new Map()
async function load(key) {
  if (!loaded.has(key)) {
    const loader = new GLTFLoader()
    if (urls[key].endsWith('.vrm')) loader.register((p) => new VRMLoaderPlugin(p))
    const model = await loader.loadAsync(new URL(urls[key], import.meta.url).href)
    model.scene.traverse((o) => {
      if (o.isSkinnedMesh) o.frustumCulled = false
    })
    scene.add(model.scene)
    model.userData.vrm?.update(0)
    if (key === 'vrm') player = tokudaPlayer(model)
    if (key === 'v1') previous = tokudaPlayer(model)
    loaded.set(key, model)
  }
  return loaded.get(key)
}
function stand(model, face = {}) {
  const vrm = model.userData.vrm
  if (vrm) {
    vrm.humanoid.resetNormalizedPose()
    for (const s of [-1, 1]) {
      const side = s === 1 ? 'left' : 'right',
        bone = (k) => vrm.humanoid.getNormalizedBoneNode(side + k)
      bone('UpperArm').rotation.z = -s * 1.32
      bone('LowerArm').rotation.set(-0.076, 0, -s * 0.014)
      bone('Hand').rotation.set(-0.36 * s, -s * 0.048, -s * 0.04)
      for (const [n, d] of ['Index', 'Middle', 'Ring', 'Little'].entries()) {
        for (const [k, a] of [
          ['Proximal', 0.165],
          ['Intermediate', 0.25],
          ['Distal', 0.15],
        ])
          bone(d + k).rotation.z = -s * (a + 0.024 * n)
      }
    }
    vrm.expressionManager.resetValues()
    for (const [k, f] of Object.entries(face)) vrm.expressionManager.setValue(k, f)
    vrm.update(0)
  }
  model.scene.updateMatrixWorld(true)
}
function camera(w, h, span, y, yaw, x = 0, z = 0, pitch = 0) {
  const a = span * px * 0.5,
    b = (a * w) / h
  const c = new T.OrthographicCamera(-b, b, a, -a, 0.01, 20)
  const target = new T.Vector3(x, 1830 - y, z).multiplyScalar(px)
  const r = T.MathUtils.degToRad(yaw),
    p = T.MathUtils.degToRad(pitch)
  c.position
    .set(-Math.sin(r) * Math.cos(p), Math.sin(p), Math.cos(r) * Math.cos(p))
    .multiplyScalar(4)
    .add(target)
  c.lookAt(target)
  return c
}
const stage = new T.Group()
scene.add(stage)
let webbing
function addBelt(car) {
  if (!webbing) {
    webbing = belt(car.getObjectByName('World').userData, 2, {
      width: 0.042,
      strap: [
        [-0.32, 0.538, -0.166],
        [-0.204, 0.504, -0.056],
        [-0.151, 0.516, 0.07],
        [-0.123, 0.482, 0.16],
        [-0.081, 0.405, 0.217],
        [-0.038, 0.345, 0.256],
        [0.062, 0.257, 0.27],
        [0.139, 0.208, 0.281],
        [0.18, 0.158, 0.205],
        [0.22, 0.064, 0.08],
        [0.247, 0.028, 0.022],
      ],
      lap: [
        [-0.21, 0.015, 0.018],
        [-0.191, 0.139, 0.141],
        [-0.149, 0.228, 0.211],
        [-0.07, 0.258, 0.254],
        [0.05, 0.258, 0.257],
        [0.138, 0.229, 0.227],
        [0.19, 0.103, 0.135],
        [0.247, 0.028, 0.022],
      ],
    })
  }
  stage.add(webbing)
}
function itemView(model, key) {
  model.scene.traverse((o) => {
    if (o.isSkinnedMesh) o.visible = false
  })
  const p = player.props[key]
  p.scale.setScalar(1)
  p.position.set(0, 0, 0)
  p.quaternion.identity()
}
function box(x, y, z, sx, sy, sz, color) {
  const obj = new T.Mesh(new T.BoxGeometry(sx, sy, sz), new T.MeshBasicMaterial({ color }))
  obj.position.set(x, y, z)
  stage.add(obj)
}
function shade(x, z, w, d) {
  const c = canvas(128, 128),
    a = c.createRadialGradient(64, 64, 0, 64, 64, 64)
  a.addColorStop(0, 'rgba(65,56,47,.23)')
  a.addColorStop(1, 'rgba(65,56,47,0)')
  c.clearRect(0, 0, 128, 128)
  c.fillStyle = a
  c.fillRect(0, 0, 128, 128)
  const material = new T.MeshBasicMaterial({
    map: new T.CanvasTexture(c.canvas),
    transparent: true,
    depthWrite: false,
  })
  const mesh = new T.Mesh(new T.PlaneGeometry(w, d), material)
  mesh.rotation.x = -Math.PI / 2
  mesh.position.set(x, 0.0005, z)
  return mesh
}
const shadows = [
  shade(0, 0.04, 0.83, 0.57),
  shade(-0.086, 0.055, 0.237, 0.385),
  shade(0.086, 0.055, 0.237, 0.385),
]
export async function draw({
  w = 420,
  h = 460,
  y = 258,
  span = 387,
  yaw = 0,
  pitch = 0,
  x = 0,
  z = 0,
  asset = 'vrm',
  face = {},
  motion = 'Stand',
  time = 0,
  prop,
  raise = 0,
  eye,
  look,
  fov = 42,
  table = false,
  floor = false,
  png = false,
  bg = 0xffffff,
} = {}) {
  stage.clear()
  const model = await load(asset)
  if (eye) await load('car')
  for (const m of loaded.values()) m.scene.visible = m === model
  if (asset === 'v1') previous.seek(motion, time, face)
  else if (asset === 'vrm') {
    player.seek(motion, time, face)
    model.scene.traverse((o) => {
      if (o.isSkinnedMesh) o.visible = true
    })
    if (prop) itemView(model, prop)
    if (raise) {
      const { humanoid } = player.vrm
      for (const s of [-1, 1]) {
        const b = (k) => humanoid.getNormalizedBoneNode((s === 1 ? 'left' : 'right') + k)
        b('Shoulder').rotation.z = s * 0.24 * raise
        b('UpperArm').rotation.z = s * (-1.39 + 2.31 * raise)
        b('LowerArm').rotation.z = s * 0.16
      }
      player.vrm.update(0)
    }
    if (motion === 'Walk') z += (time * 0.8) / px
    if (motion === 'Drive' || motion === 'TypeSeated') {
      x += -0.377 / px
      z += 0.067 / px
    }
  } else stand(model, face)
  if (table) {
    box(-0.21, 0.849, 0.507, 0.73, 0.039, 0.28, 0xd2c2a9)
    box(-0.21, 0.815, 0.507, 0.72, 0.031, 0.27, 0x536d68)
    box(-0.21, 0.404, 0.507, 0.72, 0.801, 0.27, 0xdddcd3)
  }
  if (floor) stage.add(...shadows)
  illuminate(sun, sky, eye ? 'cabin' : 'day')
  let cam = camera(w, h, span, y, yaw, x, z, pitch)
  if (eye) {
    const car = loaded.get('car').scene
    car.visible = true
    if (motion === 'Drive') addBelt(car)
    cam = new T.PerspectiveCamera(fov, w / h, 0.009, 30)
    cam.position.fromArray(eye)
    cam.lookAt(...look)
    sky.intensity = 1.73
  }
  renderer.setSize(w, h)
  renderer.setClearColor(bg)
  renderer.render(scene, cam)
  return renderer.domElement.toDataURL(png ? 'image/png' : 'image/jpeg', 0.96)
}

function canvas(w, h) {
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  const g = c.getContext('2d')
  g.fillStyle = '#f3f3ec'
  g.fillRect(0, 0, w, h)
  g.imageSmoothingQuality = 'high'
  return g
}
async function photo(src) {
  const im = new Image()
  im.src = src
  await im.decode()
  return im
}
function label(g, txt, x, y, size = 18) {
  g.fillStyle = '#393a2c'
  g.font = '600 ' + size + 'px "Noto Sans CJK JP",sans-serif'
  g.textAlign = 'center'
  g.fillText(txt, x, y)
}
export async function overlay(kind, small = false) {
  const body = kind === 'body',
    cols = body ? 4 : 2,
    n = body ? 24 : 8,
    w = ((body ? 225 : 396) / (small ? 1.8 : 1)) | 0,
    h = Math.round((w * 16) / 9),
    row = body ? h : (w * 1.18) | 0,
    head = small ? 26 : 42,
    g = canvas((w * 3 + 8) * cols + 8, ((row + head) * n) / cols + 8)
  for (let i = 0; i < n; i++) {
    const yaw = (i * 360) / n,
      a = (yaw * Math.PI) / 180,
      l = 8 + (i % cols) * (3 * w + 8),
      top = 8 + (row + head) * Math.floor(i / cols)
    const ref = await photo('/art/tokuda3d/spin/' + kind + '/' + String(yaw).padStart(3, '0') + '.png')
    const span = body ? 1920 : 578,
      y = body ? 960 : 90 + (span * 600) / 1920
    const sample = await photo(
      await draw({ yaw, span, y, w, h, x: body ? 0 : -6 * Math.cos(a), z: body ? 0 : 13, png: true }),
    )
    const dy = body ? 0 : Math.round((280 * h) / 1920)
    for (const [j, text] of ['原画', 'VRM', '50%'].entries())
      label(g, (!j ? yaw + '°  ' : '') + text, l + w * (j + 0.5), top + head * 0.71, head * 0.48)
    for (const [j, im, opacity] of [
      [0, ref, 1],
      [1, sample, 1],
      [2, ref, 1],
      [2, sample, 0.5],
    ]) {
      g.globalAlpha = opacity
      g.drawImage(im, 0, (dy * im.height) / h, im.width, (row * im.height) / h, l + j * w, top + head, w, row)
    }
    g.globalAlpha = 1
  }
  return g.canvas.toDataURL('image/jpeg', 0.96)
}

export async function clothCheck(quick = false) {
  const { MeshBVH } = await import('/lib/three-mesh-bvh/build/index.module.js')
  const asset = await load('vrm')
  const meshes = []
  asset.scene.traverse((o) => {
    if (o.isSkinnedMesh) meshes.push(o)
  })
  // Ink shells also follow the clothing, so any sign of overlap here is conservative.
  const shell = (name, contour = false) => {
    const o = meshes.find(
      (m) =>
        m.parent.name.startsWith(name) &&
        (m.material.name === 'Contour') === contour &&
        (contour || m.material.name === 'Tunic folds'),
    )
    if (!o) throw Error(meshes.map((m) => m.parent.name + ' ' + m.material.name).join(','))
    const geo = o.geometry.clone(),
      pos = geo.attributes.position,
      bvh = new MeshBVH(geo),
      v = new T.Vector3()
    function update() {
      for (let i = 0; i < pos.count; i++) {
        o.getVertexPosition(i, v)
        pos.setXYZ(i, v.x, v.y, v.z)
      }
      bvh.refit()
    }
    return { bvh, update }
  }
  const shirt = shell('14'),
    pants = shell('17', true),
    none = new T.Matrix4()
  function intersections() {
    shirt.update()
    pants.update()
    let count = 0
    const box = new T.Box3()
    shirt.bvh.bvhcast(pants.bvh, none, {
      intersectsTriangles(a, b) {
        if (a.intersectsTriangle(b)) {
          count++
          box.expandByPoint(a.a)
        }
        return false
      },
    })
    if (count)
      return {
        count,
        at: box
          .getCenter(new T.Vector3())
          .sub(player.vrm.humanoid.getRawBoneNode('hips').position)
          .toArray()
          .map((v) => Math.round(v * 1000)),
      }
  }
  const failures = {},
    samples = {}
  for (const [name, take] of Object.entries(player.takes)) {
    if (quick && !['Stand', 'Walk', 'Drive', 'TypeSeated'].includes(name)) continue
    samples[name] = 0
    for (let i = 0; i <= take.frames; i += quick ? (name === 'Walk' ? 3 : 45) : 1) {
      player.seek(name, i / player.fps)
      samples[name]++
      const r = intersections()
      if (r) (failures[name] ??= []).push([i, r.count, ...r.at])
    }
  }
  return { samples, failures }
}
export async function contacts() {
  const m = await load('vrm')
  const meshes = []
  m.scene.traverse((o) => {
    if (o.isSkinnedMesh) meshes.push(o)
  })
  const points = (id, inv = new T.Matrix4()) => {
    const result = [],
      v = new T.Vector3()
    for (const o of meshes)
      if (
        o.parent.name.startsWith(id) &&
        o.material.name !== 'Contour' &&
        (id !== '12' || o.material.name === 'Sunlit skin')
      ) {
        for (let i = 0; i < o.geometry.attributes.position.count; i++)
          result.push(o.getVertexPosition(i, v).applyMatrix4(inv).clone())
      }
    return result
  }
  const mm = (x) => Math.round(x * 10000) / 10
  const spec = (await load('car')).scene.getObjectByName('World').userData
  const r = {}
  player.seek('Stand', 0)
  r.heightMm = mm(Math.max(...points('07').map((v) => v.y)) - Math.min(...points('18').map((v) => v.y)))
  let through = 0,
    overlap = 0
  for (let i = 0; i < player.takes.Type.frames; i++) {
    player.seek('Type', i / player.fps)
    const inv = player.props.Phone.matrixWorld.clone().invert()
    const hands = points('12', inv)
    const inside = hands.filter((p) => Math.abs(p.x) < 0.037 && Math.abs(p.y) < 0.074 && Math.abs(p.z) < 0.0048)
    through = Math.max(through, inside.length)
    overlap = Math.max(overlap, ...hands.slice(0, hands.length / 2).map((v) => v.x))
  }
  r.maxHandVerticesInsidePhone = through
  r.fingerOverlapMm = mm(overlap)
  player.seek('Drive', 1)
  const shoes = points('18'),
    hair = points('07').concat(points('05'))
  r.floorGapMm = mm(Math.min(...shoes.map((p) => p.y)) - spec.floor_y)
  r.hairTopMm = mm(Math.max(...hair.map((p) => p.y)))
  r.wristsMm = ['leftHand', 'rightHand'].map((k) =>
    player.vrm.humanoid.getRawBoneNode(k).getWorldPosition(new T.Vector3()).toArray().map(mm),
  )
  const axis = new T.Vector3(...spec.steering_axis),
    center = new T.Vector3(...spec.steering_center)
  function gap(p) {
    const r = p.clone().sub(center),
      off = r.dot(axis)
    return Math.hypot(off, r.addScaledVector(axis, -off).length() - spec.steering_radius) - 0.016
  }
  r.steeringGapMm = {}
  for (const [n, label] of Object.entries({ 12: 'hands', 11: 'sleeves', 14: 'shirt', 17: 'trousers' }))
    r.steeringGapMm[label] = mm(Math.min(...points(n).map(gap)))
  return r
}
export async function check() {
  const { replay } = await import('./replay.mjs')
  const a = await load('vrm'),
    b = await load('glb')
  const result = replay(a, b, player)
  result.contact = await contacts()
  const foot = player.vrm.humanoid.getRawBoneNode('leftFoot')
  const planted = []
  for (let i = 0; i <= 18; i++) {
    player.seek('Walk', i / 30)
    planted.push(foot.getWorldPosition(new T.Vector3()).z)
  }
  result.stanceDriftMm = +(1000 * (Math.max(...planted) - Math.min(...planted))).toFixed(4)
  if (result.stanceDriftMm > 1) throw Error('Stride exceeds reach ' + result.stanceDriftMm)
  // Test the README path as well as the baked Walk. The root owns the
  // forward displacement in this version, so compare in scene coordinates.
  const { walker } = await import('../../sa3d/walk.mjs')
  const bone = (key) => player.vrm.humanoid.getNormalizedBoneNode(key)
  player.seek('Stand', 0)
  const walk = walker(a.scene, bone, { stride: 0.8 })
  const feet = ['leftFoot', 'rightFoot'].map((k) => player.vrm.humanoid.getRawBoneNode(k))
  let delta = 0
  for (let i = 0; i <= 60; i++) {
    a.scene.position.z = 0
    player.seek('Walk', i / 30)
    const expected = feet.map((f) => f.getWorldPosition(new T.Vector3()))
    player.seek('Stand', 0)
    const distance = (i * 0.8) / 30
    a.scene.position.z = distance
    walk.step(distance)
    player.vrm.update(0)
    a.scene.updateMatrixWorld(true)
    player.updateProps()
    feet.forEach((f, k) => {
      delta = Math.max(delta, f.getWorldPosition(new T.Vector3()).distanceTo(expected[k]))
    })
  }
  a.scene.position.z = 0
  result.liveWalkerDeviationMm = delta * 1000
  if (delta > 0.0001) throw Error('Baked walk and live walk disagree ' + delta)
  for (const key of Object.keys(player.props)) {
    for (const joint of ['leftHand', 'rightHand', 'leftLowerArm']) {
      player.attach(key, joint)
      player.seek('Stand', 1)
      if (player.props[key].scale.x !== 1) throw Error(key + ' attachment')
    }
    player.attach(key, null)
    player.seek('Fan', 0.9)
    if (player.props[key].scale.x !== 0) throw Error(key + ' hiding')
    player.attach(key)
  }
  return result
}
const items = [
  ['Bag', 'エコバッグ', 250, 623, -27, 7],
  ['Phone', 'スマホ', 0, 228, 22, 6],
  ['Receipts', 'レシート', -80, 302, -15, 4],
  ['Ticket', '駐車券', 0, 124, 20, 28],
  ['Gum', 'ガム', 0, 106, 26, 24],
  ['Sprouts', 'もやし', 0, 328, 20, 5],
  ['Candy', 'あめ', 0, 82, -16, 16],
]
function entries(name) {
  if (name === 'props')
    return [
      4,
      460,
      490,
      [
        ...items.map(([prop, title, y, span, yaw, pitch]) => [title, { prop, y: 1830 + y, span, yaw, pitch }]),
        ['ひじ掛け', { motion: 'Fan', time: 1.2, y: 850, span: 1575, yaw: -13 }],
      ],
    ]
  if (name === 'actions')
    return [
      4,
      480,
      692,
      [
        ['立ち姿　Stand', {}],
        ['歩き　Walk', { yaw: 53, time: 0.49 }],
        ['レジに置く　Pay', { time: 0.79, table: true, yaw: -30, pitch: 11, span: 1600, y: 760 }],
        ['手を出す　Pay', { time: 1.89, table: true, yaw: 32, pitch: 8, span: 1600, y: 760 }],
        ['レシート　Fan', { time: 1.02, span: 1610, y: 774 }],
        ['スマホ　Type', { time: 0.87, span: 1350, y: 640, pitch: 10 }],
        ['座って入力　TypeSeated', { time: 0.62, yaw: 38, y: 927, pitch: 8, z: 180, span: 1600 }],
        ['大笑い　Laugh', { time: 1.47, y: 729, span: 1580 }],
        ['がく然　Shock', { time: 1.1, pitch: 4, span: 1480, y: 704 }],
        ['運転　Drive', { time: 1.2, yaw: 58, span: 1645, y: 934, z: 243 }],
        ['両腕を上げる', { raise: 1, span: 2200, y: 807 }],
        ['肩とそで', { raise: 1, span: 1610, y: 477, yaw: 140 }],
      ].map(([title, c]) => [title, { motion: title.split('　')[1] || 'Stand', span: 1950, y: 962, ...c }]),
    ]
  if (name === 'expressions') {
    const opts = [
      'neutral',
      'aa',
      'ih',
      'ou',
      'ee',
      'oh',
      'blink',
      'blinkLeft',
      'blinkRight',
      'lookUp',
      'lookDown',
      'lookLeft',
      'lookRight',
      'angry',
      'happy',
      'sad',
      'surprised',
      'relaxed',
      'smug',
      'scheme',
      'scheme_glint',
      'scheme + scheme_glint',
      'typing',
      'laugh',
      'pale',
      'pale_marks',
      'pale + pale_marks',
    ]
    for (const mood of ['smug', 'typing', 'pale'])
      for (const vowel of ['aa', 'ih', 'ou', 'ee', 'oh']) opts.push(mood + ' + ' + vowel)
    return [
      8,
      351,
      362,
      opts.flatMap((title) =>
        [0, 38].map((yaw) => [
          title + (yaw ? '   38°' : ''),
          {
            yaw,
            y: 257,
            span: 388,
            face: title === 'neutral' ? {} : Object.fromEntries(title.split(' + ').map((k) => [k, 1])),
          },
        ]),
      ),
    ]
  }
  if (name === 'before_after') {
    const poses = [
      ['正面', {}],
      ['45°', { yaw: 45 }],
      ['90°', { yaw: 90 }],
      ['180°', { yaw: 180 }],
      ['typing', { face: { typing: 1 } }],
      ['smug', { face: { smug: 1 } }],
    ]
    return [
      4,
      576,
      576,
      poses.flatMap(([title, opt]) =>
        ['v1', 'vrm'].map((asset) => [
          title + (asset === 'v1' ? '　修正前 v1' : '　修正後 v1.1'),
          { asset, span: 364, y: 250, z: 12, ...opt },
        ]),
      ),
    ]
  }
  if (name === 'compare_cast')
    return [
      5,
      524,
      1312,
      [
        ['水無瀬 v6', 'minase'],
        ['キララ v1', 'kirara'],
        ['得田さん v1.1', 'vrm'],
        ['金森 v2', 'kanamori'],
        ['モブ 2', 'mob'],
      ].map(([title, asset]) => [title, { asset, span: 2240, y: 785, pitch: 1 }]),
    ]
  if (name === 'driving') {
    return [
      2,
      976,
      622,
      [
        ['正面', [-0.49, 1.31, 2.45], [-0.34, 1.054, 0.166], 30],
        ['運転席側', [-1.59, 1.17, 0.54], [-0.38, 1.052, 0.196], 40],
        ['助手席から', [0.34, 1.24, 0.529], [-0.385, 1.068, 0.204], 55],
        ['両手とハンドル', [-0.425, 1.152, 0.812], [-0.381, 1.103, 0.159], 62],
        ['運転席から', [-0.4, 1.27, 0.255], [-0.37, 0.753, 0.62], 78],
        ['停車中の入力', [0.34, 1.24, 0.529], [-0.385, 1.068, 0.204], 55],
      ].map(([title, eye, look, fov], i) => [
        title,
        { motion: i === 5 ? 'TypeSeated' : 'Drive', time: 0.83, eye, look, fov, bg: 0xeceee9 },
      ]),
    ]
  }
  throw Error('Unknown sheet ' + name)
}
export async function sheet(name, small = false) {
  const [cols, width, height, shots] = entries(name),
    scale = small ? 0.51 : 1
  const w = Math.round(width * scale),
    h = Math.round(height * scale),
    head = Math.round(scale * 55),
    gutter = 6
  const g = canvas((w + gutter) * cols + gutter, (h + head + gutter) * Math.ceil(shots.length / cols) + gutter)
  for (const [j, [title, opt]] of shots.entries()) {
    const x = gutter + (j % cols) * (w + gutter),
      y = gutter + Math.floor(j / cols) * (h + gutter + head)
    label(g, title, x + w / 2, y + head * 0.67, Math.round(23 * scale))
    const img = await photo(await draw({ w, h, ...opt, png: true }))
    g.drawImage(img, x, y + head, w, h)
  }
  return g.canvas.toDataURL('image/jpeg', 0.96)
}
