import * as T from 'three'

// The original pane is a 28 x 28 curved grid. Sample each column up to
// the moving top edge, preserving the door contour at all intermediate heights.
export function sideGlass(sedan) {
  let glass
  sedan.getObjectByName('Door_R').traverse((o) => {
    if (o.material?.name === 'Glass') glass = o
  })
  const g = (glass.geometry = glass.geometry.clone())
  const p = g.attributes.position,
    normals = g.attributes.normal
  const n = Math.sqrt(p.count)
  if (n !== 28) throw Error('Unexpected luxury_sedan window topology')
  const initial = [p.array.slice(), normals.array.slice()]
  const trim = new T.Mesh(
    new T.BufferGeometry(),
    new T.MeshStandardMaterial({
      name: 'Cut edge',
      color: 0x779698,
      metalness: 0.43,
      roughness: 0.19,
      side: T.DoubleSide,
    }),
  )
  const row = new T.Float32BufferAttribute(new Float32Array(n * 6), 3)
  const ids = []
  for (let i = 2; i < 2 * n; i += 2) ids.push(i - 2, i - 1, i, i, i - 1, i + 1)
  trim.geometry.setIndex(ids)
  trim.geometry.setAttribute('position', row)
  trim.frustumCulled = false
  glass.add(trim)
  function set(amount) {
    const u = T.MathUtils.clamp(amount, 0, 1)
    glass.visible = u < 0.99999
    trim.visible = u > 0.001 && glass.visible
    for (const [k, a] of [p, normals].entries()) {
      const old = initial[k]
      for (let y = 0; y < n; y++) {
        const t = y * (1 - u),
          f = Math.floor(t),
          w = t - f
        for (let i = 0; i < n * 3; i++) {
          const left = f * n * 3 + i,
            right = Math.min(n - 1, f + 1) * n * 3 + i
          a.array[y * n * 3 + i] = old[left] + w * (old[right] - old[left])
        }
      }
      a.needsUpdate = true
    }
    for (let i = 0; i < n; i++) {
      const j = (n - 1) * n + i
      row.setXYZ(2 * i, p.getX(j), p.getY(j), p.getZ(j))
      row.setXYZ(2 * i + 1, p.getX(j) + 0.002, p.getY(j) - 0.0043, p.getZ(j))
    }
    row.needsUpdate = true
    trim.geometry.computeVertexNormals()
  }
  return { glass, set }
}

export function reverseLights(van) {
  const mat = new T.MeshStandardMaterial({
    name: 'Reverse LED',
    color: 0xbfc6c7,
    metalness: 0.54,
    roughness: 0.18,
  })
  for (const s of [-1, 1]) {
    const surround = new T.Mesh(
      new T.BoxGeometry(0.172, 0.036, 0.017),
      new T.MeshStandardMaterial({ color: 0x474a50, metalness: 0.85, roughness: 0.21 }),
    )
    const housing = new T.Mesh(new T.BoxGeometry(0.156, 0.024, 0.007), mat)
    housing.position.set(s * 0.463, 1.027, -2.451)
    housing.rotation.y = -s * 0.087
    surround.position.copy(housing.position)
    surround.rotation.copy(housing.rotation)
    housing.position.z -= 0.008
    van.add(surround, housing)
  }
  return (on) => {
    mat.emissive.setHex(on ? 0xf1fcff : 0)
    mat.emissiveIntensity = on ? 4.12 : 0
  }
}

// A real mirrored camera texture in the van's existing 342 mm dashboard surround.
// Guide lines are ribbons on the ground, rendered in a separate camera layer.
export function rearMonitor(van, width = 1024) {
  const height = Math.round(width * 0.533)
  const buffer = new T.WebGLRenderTarget(width, height, { type: T.HalfFloatType, samples: 2 })
  const camera = new T.PerspectiveCamera(77, width / height, 0.035, 400)
  camera.position.set(0, 0.941, -2.519)
  camera.rotation.x = -0.412
  camera.layers.enable(5)
  camera.name = 'ReversingCamera'
  van.add(camera)
  const screen = new T.Mesh(
    new T.PlaneGeometry(0.331, 0.176),
    new T.MeshBasicMaterial({ name: 'Rear LCD', map: buffer.texture, color: 0xebf1f4 }),
  )
  screen.name = 'RearMonitor'
  screen.rotation.set(0.21, Math.PI, 0, 'XYZ')
  screen.position.set(0.026, 1.12986 + 0.04 * Math.sin(0.21), 0.95436 - 0.04 * Math.cos(0.21))
  const uv = screen.geometry.attributes.uv
  for (let j = 0; j < 4; j++) uv.setX(j, 1 - uv.getX(j))
  van.add(screen)
  const ribbons = []
  function ribbon(color, coords) {
    const g = new T.BufferGeometry(),
      f = []
    const p = new T.Float32BufferAttribute(new Float32Array(coords.length * 3), 3)
    for (let j = 2; j < coords.length; j += 2) f.push(j - 2, j - 1, j, j, j - 1, j + 1)
    g.setAttribute('position', p)
    g.setIndex(f)
    const mesh = new T.Mesh(
      g,
      new T.MeshBasicMaterial({
        color,
        side: T.DoubleSide,
        depthTest: false,
        depthWrite: false,
        transparent: true,
        opacity: 0.92,
      }),
    )
    mesh.layers.set(5)
    mesh.frustumCulled = false
    mesh.renderOrder = 100
    van.add(mesh)
    ribbons.push({ p, coords })
  }
  for (let s of [-1, 1]) {
    const a = []
    for (let i = 0; i <= 48; i++) {
      const d = 0.51 + i * 0.079,
        w = 0.016 + 0.005 * d
      a.push([s - w, d], [s + w, d])
    }
    ribbon(0xffcb04, a)
    for (const [d, c, l] of [
      [0.57, 0xff1205, 0.98],
      [1.07, 0xffcd03, 0.26],
      [2, 0xffcd03, 0.34],
      [3.45, 0x0aed6f, 0.99],
    ]) {
      const q = []
      for (let i = 0; i <= 15; i++) {
        const x = s * (1 - (l * i) / 15)
        q.push([x, d - 0.016 - 0.006 * d], [x, d + 0.016 + 0.006 * d])
      }
      ribbon(c, q)
    }
  }
  function set(s) {
    screen.visible = s.reverse
    // A bicycle model predicts the two corners of the bumper as the driver steers.
    const k = Math.tan(s.steering) / 3
    for (const { p, coords } of ribbons) {
      coords.forEach(([x, d], j) => {
        const a = -k * d,
          b = Math.sin(a),
          c = Math.cos(a)
        p.setXYZ(
          j,
          x * c + (k ? (1 - c) / k : 0) - 1.04 * b,
          0.022,
          -1.465 + (k ? b / k : -d) - 1.04 * c - x * b,
        )
      })
      p.needsUpdate = true
    }
  }
  function update(renderer, scene) {
    if (!screen.visible) return
    const old = renderer.getRenderTarget()
    const auto = renderer.shadowMap.autoUpdate
    try {
      screen.visible = false
      renderer.setRenderTarget(buffer)
      renderer.shadowMap.autoUpdate = false
      renderer.shadowMap.needsUpdate = true
      renderer.render(scene, camera)
    } finally {
      renderer.setRenderTarget(old)
      screen.visible = true
      renderer.shadowMap.autoUpdate = auto
    }
  }
  return { screen, camera, set, buffer, update, dispose: () => buffer.dispose() }
}
