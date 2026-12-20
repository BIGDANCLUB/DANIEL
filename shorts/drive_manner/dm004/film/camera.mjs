import * as T from 'three'
const V = (a) => new T.Vector3(...a)
export function camera(q, actors, { name, u }) {
  const { K, M, P, D } = actors
  const { van, kei } = q
  const view = (eye, at, fov, span, cy = 0.55, dyn = null, zoom = 1 + 0.045 * u) => ({
    eye: V(eye),
    at: V(at),
    fov,
    span,
    cy,
    dyn,
    zoom,
  })
  const local = (c, e, a, ...args) =>
    view(c.localToWorld(V(e)).toArray(), c.localToWorld(V(a)).toArray(), ...args)
  const portrait = (e, a, f = 43, actors = [K], z = 1 + 0.068 * u) => view(e, a, f, 5, 0.58, actors, z)
  switch (name) {
    case 'above':
    case 'loop':
      return view([5.2, 20, -25.4], [2.33, 0, -3.6], 60, 36, 0.52, null, 1 + 0.112 * u)
    case 'recheck':
    case 'check':
    case 'return':
      return local(kei, [-0.49, 1.257, 0.59], [-0.36, 1.229, 0.054], 44, 4, 0.565, [M])
    case 'mirror':
      return local(kei, [-0.33, 1.282, 0.111], [-0.82, 1.106, 0.548], 32, 9, 0.58, [])
    case 'zip':
      return view([4.8, 15.2, -2.81], [2.78, 0.6, 11.1], 63, 29, 0.53)
    case 'close':
      return view([-6.53, 4.05, 10.52], [1.8, 0.84, 10.52], 54, 14, 0.54)
    case 'surprise':
      return local(kei, [-0.215, 1.243, 0.64], [-0.339, 1.232, 0.065], 42, 4, 0.565, [M], 1 + 0.11 * u)
    case 'slow':
      return local(kei, [0.21, 6.59, -7.3], [-1.71, 0.88, 0.49], 53, 14, 0.53)
    case 'grin':
    case 'smirk':
      return local(van, [0.166, 1.434, 0.806], [-0.437, 1.412, 0.18], name === 'grin' ? 53 : 39, 4, 0.575, [
        K,
      ])
    case 'stop':
      return local(van, [-0.145, 1.529, 1.108], [0.4, 0.92, 5.49], 53, 11, 0.55)
    case 'impact':
      return view([5.47, 1.24, 46.49], [1.79, 0.51, 46.46], 45, 8, 0.55)
    case 'shock':
      return local(
        van,
        [-0.095, 1.446, 0.89],
        [-0.428, 1.37, 0.18],
        54,
        4,
        0.57,
        [K, q.people.kanamori.seat.children[1]],
        1 + 0.09 * Math.sin(Math.PI * u),
      )
    case 'warn':
      return view([4.42, 16, -12], [2.71, 0, 10], 60, 32, 0.51)
    case 'flash':
      return view([5.04, 8.31, 35.15], [1.67, 0.85, 45.65], 41, 13, 0.57)
    case 'park':
      return view([6.75, 9.21, 44.18], [4.4, 0.58, 57.7], 52, 20, 0.52)
    case 'triangle':
      return view([5.55, 0.64, 45.27], [5.05, 0.32, 46.83], 41, 6, 0.58, null, 1 + 0.123 * u)
    case 'safe':
      return view([11.98, 3.17, 47.27], [7.64, 0.98, 50.23], 49, 12, 0.56, [K, D])
    case 'call':
      return portrait([10.03, 1.79, 50.84], [8.11, 1.31, 49.29], 49, [K, D])
    case 'phone':
      return portrait([8.92, 1.64, 50.31], [8.18, 1.536, 49.23], 40)
    case 'dent':
      return local(van, [0.96, 0.466, 3.22], [0.57, 0.285, 2.446], 40, 3.8, 0.52, [], 1 + 0.18 * u)
    case 'loss':
      return portrait([9.44, 1.86, 51.04], [8.12, 1.39, 49.46], 44)
    case 'despair':
      return portrait([8.29, 1.46, 50.52], [8.15, 1.44, 49.43], 35)
    case 'merge':
      return view([5.18, 14.6, 1.2], [2.86, 0, 15.8], 63, 29, 0.54)
    case 'pass':
      // Shoot across the wheel from the right window. The left shoulder
      // stays in the windshield as the car rolls past the guardrail.
      return local(kei, [-0.623, 1.272, 0.108], [0.377, 1.162, 0.938], 106, 15, 0.518, null, 1)
    case 'pair':
      return view([11.44, 1.93, 50.83], [7.93, 1.27, 49.99], 53, 9, 0.56, [K, P])
    case 'admit':
      return portrait([8.82, 1.78, 51.09], [8.16, 1.41, 49.31], 38)
    case 'cop':
      return portrait([8.99, 1.66, 49.61], [7.73, 1.45, 50.88], 38, [P])
    case 'excuse':
      return portrait([8.28, 1.68, 50.56], [8.1, 1.5, 49.26], 38)
    case 'firm':
      return portrait([8.47, 1.59, 49.92], [7.71, 1.51, 50.88], 38, [P])
    case 'drop':
      return portrait([9.66, 1.83, 51.53], [8.09, 1.19, 49.46], 45)
    case 'regret':
      return portrait([8.65, 1.41, 50.45], [8.225, 1.43, 49.51], 39, [K], 1 + 0.085 * u)
  }
  throw Error(name)
}
