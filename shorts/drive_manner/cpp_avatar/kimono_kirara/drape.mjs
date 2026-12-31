import { seatFit } from './seat.mjs'
import * as T from 'three'
const V = (...v) => new T.Vector3(...v)
const { sin, cos, PI, abs, max, min } = Math,
  { lerp, smoothstep: sm } = T.MathUtils
const signed = (a, b) => Math.sign(a) * abs(a) ** b
// Stations of the seated wrap, hip-local metres. The two edges go around
// the knee at different radii and meet in a sloping opening on the calf.
const lap = [
  [0, 0.146, 0.084, 0.111, 0.084, -0.112],
  [0.12, 0.168, 0.083, 0.146, -0.025, -0.044],
  [0.25, 0.176, 0.088, 0.215, -0.048, 0.02],
  [0.45, 0.18, 0.105, 0.308, -0.05, 0.15],
  [0.57, 0.189, 0.098, 0.349, -0.049, 0.24],
  [0.67, 0.194, 0.069, 0.383, -0.041, 0.279],
  [0.76, 0.198, 0.018, 0.411, -0.049, 0.298],
  [0.88, 0.201, -0.061, 0.448, -0.107, 0.332],
  [1, 0.207, -0.132, 0.479, -0.15, 0.336],
]
function station(t) {
  let i = 1
  while (lap[i][0] < t) i++
  const a = lap[i - 1],
    b = lap[i]
  return a.map((x, k) => lerp(x, b[k], (t - a[0]) / (b[0] - a[0])))
}
export function tailor(actor, bone) {
  const fit = seatFit(actor)
  const hips = bone('hips'),
    inv = new T.Matrix4()
  const at = (k) => bone(k).getWorldPosition(V()).applyMatrix4(inv)
  const geometry = (k) => actor.getObjectByName(k).geometry
  const cloth = geometry('Susoyo').attributes.position,
    rest = cloth.clone()
  // These surfaces have a single hips weight. Restore the bind translation
  // after evaluating in the moving pelvis coordinate frame.
  const base = hips.position.clone()
  function put(p, i, x, y, z) {
    p.setXYZ(i, x + base.x, y + base.y, z + base.z)
  }
  function skirt(sit) {
    const [L, R] = ['left', 'right'].map((s) => [at(s + 'UpperLeg'), at(s + 'LowerLeg'), at(s + 'Foot')])
    for (let j = 0; j <= 76; j++) {
      const t = j / 76,
        [, w, yf, zf, yb, zb] = station(t),
        y = rest.getY(j * 145) - base.y
      function center([hip, knee, ankle]) {
        const a = y > knee.y ? hip : knee,
          b = y > knee.y ? knee : ankle
        return lerp(a.z, b.z, Math.max(0, Math.min(1, (a.y - y) / max(0.001, a.y - b.y))))
      }
      const l = center(L),
        r = center(R),
        amp = sm(t, 0.05, 0.44),
        spread = abs(l - r)
      for (let k = 0; k <= 144; k++) {
        const i = j * 145 + k,
          q = (k / 144 - 0.5) * 2 * PI,
          xx = signed(sin(q), 0.7),
          zz = signed(cos(q), 0.73),
          front = (1 + zz) / 2
        const f = 0.004 * sin(13 * q + 2 * t) + 0.002 * cos(21 * q - 2 * t)
        const travel = amp * ((l + r) / 2 + (l - r) * xx * 0.39 + zz * 0.31 * spread)
        const z = rest.getZ(i) - base.z + travel
        const crease = (0.005 * sin(9 * q + 23 * t) + 0.002 * sin(18 * q - 30 * t)) * sm(t, 0.42, 0.84)
        const lift = sm(t, 0.64, 1) * max(0, max(L[2].y, R[2].y) + 0.712)
        const hemLift = lift * (0.65 + 0.35 * front) + 0.019 * sm(spread, 0, 0.18) * sm(t, 0.64, 1)
        put(
          cloth,
          i,
          lerp(rest.getX(i), xx * (w + f * t), sit),
          lerp(y + hemLift, lerp(yb, yf, front) + crease + 0.011 * sin(3 * q) * t ** 6, sit),
          lerp(z, lerp(zb, zf, front) + f * zz * t, sit),
        )
      }
    }
    cloth.needsUpdate = true
  }
  // Compress both layers where the forearms press together.
  const forearms = ['LeftSleeve', 'RightSleeve'].map((name) => {
    const p = geometry(name).attributes.position
    return { p, source: p.clone() }
  })
  let lastFold = 0
  function tuck(fold) {
    if (lastFold === fold) return
    lastFold = fold
    for (const { p, source } of forearms) {
      for (let i = 0; i < p.count; i++) {
        const x = source.getX(i),
          d = abs(x)
        const scale = 1 - 0.24 * fold * sm(d, 0.344, 0.424) * (1 - sm(d, 0.48, 0.511))
        p.setXYZ(
          i,
          x,
          1.186 + (source.getY(i) - 1.186) * scale,
          -0.013 + (source.getZ(i) + 0.013) * scale,
        )
      }
      p.needsUpdate = true
    }
  }
  function sleeve(s, sit, fold) {
    const side = s > 0 ? 'left' : 'right'
    const p = geometry((s > 0 ? 'Left' : 'Right') + 'Tamoto').attributes.position
    const a = at(side + 'UpperArm'),
      b = at(side + 'LowerArm'),
      c = at(side + 'Hand')
    const lift = sm(c.y, -0.07, 0.35)
    for (let k = 0; k <= 40; k++) {
      const u = k / 40
      const v = lerp(0.36, 0.75, fold)
      const root =
        u < 0.36
          ? a.clone().lerp(b, v + ((1 - v) * u) / 0.36)
          : b.clone().lerp(c, (lerp(0.66, 0.18, fold) * (u - 0.36)) / 0.64)
      const down = 1 - sm(c.y, -0.063, 0.118)
      root.z -= down * (0.02 + 0.022 * u)
      root.x += s * 0.02 * (1 - u)
      const x0 = root.x * s,
        y0 = root.y,
        z0 = root.z
      const swing = (c.z - 0.05) * 0.4
      const bx = lerp(0.244, max(0.394, s * c.x + 0.032), u)
      const bz = lerp(-0.153 + swing, 0.041 + swing, u) + 0.105 * lift
      for (let j = 0; j <= 72; j++) {
        const t = j / 72,
          edge = sin(PI * u),
          drop = sm(t, 0, 0.56),
          flare = sm(t, 0, 0.3)
        const slide = sm(t, 0, 0.21)
        const carDrop = sm(t, 0, 0.32)
        const spread = lerp(sm(t, 0, 0.35), sm(t, 0, 0.61), lift)
        const x = lerp(lerp(x0, bx, spread), lerp(x0, 0.238 + 0.019 * u, carDrop), sit)
        const z = lerp(lerp(z0, bz, drop), lerp(z0, 0.106 + 0.237 * u, sm(t, 0, 0.42)), sit)
        const y =
          lerp(
            y0,
            lerp(-0.542 + 0.102 * lift, -0.032 + 0.028 * sin(PI * u) + 0.006 * sin(6 * PI * u), sit),
            t,
          ) +
          0.042 * (1 - edge) ** 4 * t ** 5
        const f = 0.013 * sin(4 * PI * u + 0.9 * t) * flare
        for (let d = 0; d < 2; d++) {
          const l = (d === 0 ? 1 : -1) * (0.033 - 0.019 * t) * Math.pow(max(0, edge * sin(PI * t)), 0.43)
          const width = lerp(0.68, 0.23, sit)
          let X = x + (f - l) * width,
            Z = z + (f + l) * (0.78 - 0.52 * sit)
          X = max(X, lerp(0.227, 0.232, sm(-y, 0.02, 0.18)) * sm(t, 0, 0.1))
          Z -= down * 0.092 * slide
          if (fold > 0) {
            const folded = sm(t, 0, 0.26)
            X = lerp(X, lerp(x0, 0.207 + 0.122 * (1 - u), folded) + (f + l) * 0.55, fold)
            Z = lerp(Z, lerp(z0, 0.038 + 0.166 * u, sm(t, 0.008, 0.195)), fold)
          }
          put(p, d * 41 * 73 + j * 41 + k, s * X, y, Z)
        }
      }
    }
    p.needsUpdate = true
  }
  return ({ sit, fold, lean }) => {
    inv.copy(hips.matrixWorld).invert()
    skirt(sit)
    fit(inv, actor.parent?.name === 'Car' ? sit : 0, lean)
    tuck(fold)
    for (const s of [1, -1]) sleeve(s, sit, fold)
  }
}
