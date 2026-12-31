import * as T from 'three'

// Vehicle accessory. Coordinates relative to the wagon driver's hip.
// The outer anchor stays put as the upper portion follows the leaning torso.
export function webbing(actor) {
  const belt = new T.Group()
  belt.name = 'DriverBelt'
  belt.visible = false
  actor.add(belt)
  function strip(anchors, lap = false) {
    const n = 64,
      points = anchors.map(() => new T.Vector3())
    const path = new T.CatmullRomCurve3(points)
    const g = new T.BufferGeometry(),
      p = new T.BufferAttribute(new Float32Array((n + 1) * 4 * 3), 3)
    const colors = [],
      ix = []
    for (let i = 0; i <= n; i++)
      for (let j = 0; j < 4; j++) {
        const c = new T.Color(j === 0 || j === 3 ? 0x55515e : 0x252331)
        colors.push(c.r, c.g, c.b)
        const k = i * 4 + j
        if (i && j) ix.push(k - 5, k - 1, k - 4, k - 4, k - 1, k)
      }
    g.setIndex(ix)
    g.setAttribute('position', p)
    g.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
    const obj = new T.Mesh(
      g,
      new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false }),
    )
    obj.frustumCulled = false
    belt.add(obj)
    return (lean) => {
      anchors.forEach(([x, y, z, d = 0, dy = 0], i) =>
        points[i].set(x, y + dy * lean, z + d * lean).multiplyScalar(0.001),
      )
      const normal = new T.Vector3()
      for (let i = 0; i <= n; i++) {
        const t = i / n,
          mid = path.getPoint(t)
        if (lap) normal.set(-Math.cos(t * Math.PI), 0.94, 0.16)
        else normal.set(0, Math.max(0, 1 - 2 * t), Math.min(1, 2.6 * t))
        normal.cross(path.getTangent(t)).normalize()
        for (const [j, x] of [-0.021, -0.019, 0.019, 0.021].entries())
          p.setXYZ(i * 4 + j, mid.x + x * normal.x, mid.y + x * normal.y, mid.z + x * normal.z)
      }
      p.needsUpdate = true
    }
  }
  const top = strip([
    [-365, 719, -332],
    [-159, 447, -74, 87],
    [-124, 451, 9, 97, -12],
    [-106, 436, 71, 102, -20],
    [-93, 390, 115, 104, -35],
    [-68, 327, 154, 86, -45],
    [-17, 268, 201, 58, -55],
    [48, 203, 169, 42, -32],
    [108, 142, 161, 20, -12],
    [162, 97, 137],
    [218, 22, 67],
  ])
  const lap = strip(
    [
      [-233, 0, 22],
      [-172, 91, 118],
      [-107, 105, 162],
      [0, 107, 177],
      [126, 102, 149],
      [218, 22, 67],
    ],
    true,
  )
  return (on, hip, lean) => {
    belt.visible = on
    if (!on) return
    belt.position.copy(hip.position)
    top(lean)
    lap(lean)
  }
}
