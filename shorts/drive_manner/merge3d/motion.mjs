export const contactSpan = 5.0232
export const compression = 0.019
export const lateral = 0.52
export const period = 0.72

export const timing = {
  brake: 4.88,
  impact: 6,
  approachSpeed: 1.25,
  thanks: 15.1,
  roadside: 24,
}
const { brake, impact, approachSpeed, thanks, roadside } = timing
const sat = (t) => Math.max(0, Math.min(1, t))
const ease = (a, b, x) => {
  const u = sat((x - a) / (b - a))
  return u * u * (3 - 2 * u)
}
// Integral of a velocity change with constant acceleration, so braking
// reaches a stop without a jump in either position or velocity.
function ramp(t, a, b) {
  if (t <= a) return 0
  if (t >= b) return t - (a + b) / 2
  return (t - a) ** 2 / (2 * (b - a))
}
function move(t, a, b, c, d) {
  return (ramp(t, a, b) - ramp(t, c, d)) / ((c + d - a - b) / 2)
}
const forward = (t, speed, start, full) => speed * ramp(t, start, full)

// A path is indexed by rear-axle Z. The centre sits one rear overhang
// ahead on its tangent. Integrate the rolling distance along the actual curve.
function path(x0, x1, a, b, rear, base) {
  const n = 512,
    length = [0]
  const at = (u) => x0 + (x1 - x0) * u ** 3 * (10 + u * (-15 + 6 * u))
  for (let j = 1; j <= n; j++)
    length[j] = length[j - 1] + Math.hypot((b - a) / n, at(j / n) - at((j - 1) / n))
  return (z) => {
    const u = sat((z - a) / (b - a)),
      i = Math.min(n - 1, Math.floor(u * n))
    const slope = ((x1 - x0) * 30 * u * u * (1 - u) ** 2) / (b - a)
    const yaw = Math.atan(slope)
    const curvature = ((x1 - x0) * 60 * u * (1 - u) * (1 - 2 * u)) / (b - a) ** 2 / (1 + slope ** 2) ** 1.5
    return {
      x: at(u) + rear * Math.sin(yaw),
      z: z + rear * (Math.cos(yaw) - 1),
      yaw,
      turn: Math.atan(base * curvature),
      distance: z + length[i] + (u * n - i) * (length[i + 1] - length[i]) - u * (b - a),
    }
  }
}

const vanX = 1.75 - lateral / 2,
  sedanX = 1.75 + lateral / 2
const pullVan = path(vanX, 5.05, 23, 44, 1.465, 3)
const pullSedan = path(sedanX, 5.05, 26, 46, 1.392, 2.823)
const pullLuxury = path(sedanX, 5.05, 26, 46, 1.458, 3.129)
const firstIn = path(5.25, 1.75, 3.5, 15, 1.217, 2.459)
const secondIn = path(5.25, 1.75, -0.96, 10.52, 1.161, 2.189)
const initialVanZ = -impact * approachSpeed - 0.98 * 3.2
const keiStart = -8.81

export function sample(seconds, { luxury = false, thanks: showThanks = !luxury } = {}) {
  if (!Number.isFinite(seconds)) throw TypeError('Expected seconds')
  const t = Math.max(0, seconds)
  const dt = t - impact
  const pushed = 0.39,
    pressTime = (2 * compression) / (approachSpeed - pushed)
  const damage = dt < 0 ? 0 : 1 - (1 - sat(dt / pressTime)) ** 2
  const push = dt < 0 ? 0 : pushed * (dt - ramp(dt, 0, 0.44))
  const vanZ =
    dt < 0
      ? initialVanZ + approachSpeed * t + 0.98 * (t - ramp(t, 1.9, 4.5))
      : push + compression * damage - 0.19 * ease(pressTime, 0.69, dt) + 48.0852 * move(t, 8, 10, 21.5, 23.5)
  const sedanZ =
    contactSpan -
    1.28 * (brake + 0.32 - t + ramp(t, brake, brake + 0.64)) +
    push +
    50.7 * move(t, 7.45, 9.25, 21.3, 23.2)
  const van = pullVan(vanZ),
    sedan = (luxury ? pullLuxury : pullSedan)(sedanZ)
  van.distance -= initialVanZ
  sedan.distance -= contactSpan - 1.28 * (brake + 0.32)
  const keiZ =
    keiStart + 1.35 * (t - ramp(t, 4.59, 5.99)) + forward(t, 2.47, 8.66, 10.08) + forward(t, 2.83, 18.5, 21)
  const kei = secondIn(keiZ)
  kei.distance -= keiStart
  const leadZ = 3.04 + 2.13 * t + forward(t, 2.68, 7.3, 11.1)
  const lead = firstIn(leadZ)
  lead.distance -= 3.04
  const following =
    2.05 * (t - ramp(t, 2.51, 3.75)) + forward(t, 2.47, 9.3, 10.7) + forward(t, 2.83, 18.5, 21)
  const give = { x: 1.77, z: -17.69 + following, distance: following }
  const first = t < thanks || !showThanks
  const courtesy = first
    ? { signal: t < 14.3 ? 'right' : 'off', phase: t }
    : { signal: t < thanks + 2 * period ? 'both' : 'off', phase: t - thanks, count: 2 }
  const shock = dt < 0 ? 0 : Math.exp(-5 * dt) * Math.sin(19 * dt)
  return {
    seconds: t,
    damage,
    shock,
    van: {
      ...van,
      brake: (t >= impact + 0.085 && t < 8) || t >= 21.5,
      signal: t >= 6.8 ? 'both' : 'off',
      phase: t - 6.8,
    },
    sedan: {
      ...sedan,
      brake: (t >= brake && t < 7.45) || t >= 21.3,
      signal: t >= 6.56 ? 'both' : 'off',
      phase: t - 6.56,
    },
    kei: { ...kei, ...courtesy, brake: t >= 4.59 && t < 8.66 },
    give: { ...give, brake: t >= 2.51 && t < 9.3 },
    lead: { ...lead, signal: t < 5.82 ? 'right' : 'off', phase: t + 0.16 },
    following,
    ahead: leadZ - 3.04,
    ramp: keiZ - keiStart - forward(t, 2.47, 13.4, 15.3) - forward(t, 2.83, 18.5, 21),
    passing: 1.61 * t + forward(t, 2.53, 9.3, 14.6),
    opposing: 9 * t,
    roadside: t >= roadside,
  }
}
