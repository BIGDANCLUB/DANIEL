// Local seconds in each cut. Angles in radians, belt in metres relative to the seat.
export const cars = ['mob1_sedan', 'mob2_compact', 'kei_truck']
export const duration = 1.5
const smooth = (x, a, b) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)))
  return t * t * (3 - 2 * t)
}
const curve = (t, a, b, c, d) => smooth(t, a, b) * (1 - smooth(t, c, d))

// Separate the startled look from the vowel, so the brows remain tense
// when the jaw closes. The group reaction is only a small shake of the head.
export function reaction(id, t, cut = 7 + id) {
  const together = cut === 12
  if (cut === 0)
    return { yaw: 0, pitch: 0, roll: 0, face: { blink: curve(t % 4.11, 2.01, 2.08, 2.11, 2.2) } }
  const a = together ? 0.14 : [0, 0.23, 0.16, 0.26][id]
  const peak = a + [0, 0.152, 0.114, 0.156][id]
  const end = together ? 0.98 : [0, 1.08, 0.91, 1.18][id]
  const open =
    smooth(t, a, peak) *
    (1 - 0.24 * smooth(t, peak + 0.065, end - 0.21)) *
    (1 - smooth(t, end - 0.21, end))
  const turn = together ? 1 : curve(t, 0.012, 0.292, 1.15, 1.484)
  const hold = together ? 1 : curve(t, 0.006, 0.128, 1.06, 1.347)
  const strong = curve(t, a - 0.122, peak - 0.044, end + 0.035, end + 0.32)
  const glance = hold * [0, 0.75, 0.72, 0.93][id]
  const bend = together
    ? 0.097 * curve(t, 0.13, 0.305, 1.03, 1.308) * Math.sin((t - 0.23) * 10.87 + id * 0.328)
    : 0
  const lift = curve(t, a - 0.04, peak + 0.02, end - 0.31, end + 0.1)
  const start = [0, 1.263, 1.137, 1.301][id]
  const blink = together && id !== 2 ? 0 : curve(t, start, start + 0.065, start + 0.092, start + 0.183)
  return {
    // Maintain the line of sight into the neighbouring lane across the cut.
    yaw: [0, -0.544, -0.615, -0.577][id] * turn + bend,
    pitch: [0, -0.061, -0.038, 0.061][id] * lift,
    roll: [0, 0.019, -0.05, 0.015][id] * strong,
    face: {
      haa: strong,
      aa: open,
      angry: 0.52 * (1 - strong) * turn,
      lookRight: glance * (together ? 0.46 : 1),
      blink,
    },
  }
}

export function beltPaths(id) {
  const shoulder = id === 3 ? -0.253 : id === 2 ? -0.316 : -0.349
  const latch = id === 3 ? 0.251 : 0.271
  const z = (a, b, c) => [0, a, b, c][id]
  const strap = [
    [shoulder, 0.522, -0.172],
    [-0.218, 0.552, -0.091],
    [-0.153, 0.552, 0.013],
    [-0.14, 0.547, 0.058],
    [-0.125, z(0.533, 0.527, 0.53), z(0.118, 0.103, 0.105)],
    [-0.11, 0.493, z(0.143, 0.141, 0.15)],
    [-0.084, 0.446, z(0.14, 0.146, 0.153)],
    [-0.045, 0.39, z(0.154, 0.167, 0.164)],
    [-0.013, 0.343, z(0.164, 0.165, 0.175)],
    [0.018, 0.301, z(0.15, 0.151, 0.165)],
    [0.064, 0.245, z(0.127, 0.131, 0.15)],
    [0.11, 0.19, z(0.1, 0.116, 0.139)],
    [0.153, 0.15, 0.104],
    [0.21, 0.073, 0.076],
    [latch, 0.034, 0.009],
  ]
  const rise = z(-0.01, -0.014, -0.02)
  const lap = [
    [-0.227, -0.036, -0.032],
    [-0.196, 0.053, 0.063],
    [-0.161, 0.128, 0.132],
    [-0.116, 0.168 + rise, 0.169],
    [-0.071, 0.173 + rise, 0.18],
    [0.053, 0.173 + rise, 0.183],
    [0.108, 0.17 + rise, 0.174],
    [0.162, 0.136, 0.141],
    [0.22, 0.062, 0.065],
    [latch, 0.034, 0.009],
  ]
  return { width: 0.045, strap, lap }
}
