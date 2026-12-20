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
    case 'check':
      return local(kei, [-0.625, 1.283, 0.762], [-0.356, 1.15, 0.07], 47, 4, 0.582, [M])
    case 'recheck':
      return local(kei, [-0.506, 1.28, 0.777], [-0.352, 1.146, 0.07], 48, 4, 0.58, [M])
    case 'zip':
      return view([4.8, 20.8, -12.4], [2.78, 0.6, 2.85], 67, 35, 0.54)
    case 'close':
      return view([-5.8, 6.56, 10.52], [1.8, 0.84, 10.52], 51, 15, 0.54)
    case 'surprise':
      return local(kei, [-0.037, 1.27, 0.746], [-0.332, 1.158, 0.065], 47, 4, 0.58, [M], 1 + 0.07 * u)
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
      return view([4.42, 26, -12], [2.71, 0, 16], 63, 47, 0.53)
    case 'flash':
      return view([6.9, 14.2, 36.6], [1.67, 0.85, 46.15], 41, 16, 0.57)
    case 'park':
      return view([6.75, 9.21, 44.18], [4.4, 0.58, 57.7], 52, 20, 0.52)
    case 'triangle':
      return view([5.55, 0.64, 45.27], [5.05, 0.32, 46.83], 41, 6, 0.58, null, 1 + 0.123 * u)
    case 'exit':
      return local(q.sedan, [-4.57, 1.32, -1.91], [-1.15, 1.02, 0.08], 43, 8, 0.565)
    case 'safe':
      return view([11.98, 3.17, 47.27], [7.64, 0.98, 50.23], 49, 12, 0.56, [K, D])
    case 'stare':
      return portrait([8.72, 1.36, 49.22], [7.86, 1.51, 50.32], 44, [D], 1 + 0.14 * u)
    case 'flinch':
      return portrait([8.52, 1.79, 50.34], [8.19, 1.55, 49.21], 39, [K], 1 + 0.115 * u)
    case 'question':
      return portrait([8.22, 1.55, 49.34], [7.85, 1.68, 50.32], 37, [D], 1 + 0.106 * u)
    case 'attention':
      return view([9.82, 1.64, 51.56], [8.0, 0.95, 49.35], 53, 6, 0.54, [K, D], 1 + 0.026 * u)
    case 'confess':
      return portrait([8.65, 1.76, 50.54], [8.18, 1.47, 49.25], 41)
    case 'call':
      return portrait([10.03, 1.79, 50.84], [8.11, 1.31, 49.29], 49, [K, D])
    case 'phone':
      return portrait([8.92, 1.64, 50.31], [8.18, 1.536, 49.23], 40)
    case 'dent':
      return local(van, [0.96, 0.466, 3.22], [0.57, 0.285, 2.446], 40, 3.8, 0.52, [], 1 + 0.18 * u)
    case 'scuff':
      return local(q.sedan, [-0.64, 0.49, -3.2], [-0.36, 0.38, -2.46], 38, 3.8, 0.56, [], 1 + 0.12 * u)
    case 'scratch':
      return local(q.sedan, [-1.07, 0.54, -3.44], [-0.37, 0.375, -2.46], 39, 4, 0.55, [], 1 + 0.34 * u)
    case 'pale':
      return portrait([8.32, 1.65, 50.42], [8.14, 1.49, 49.33], 40, [K], 1 + 0.155 * u)
    case 'loss':
      return portrait([9.44, 1.86, 51.04], [8.12, 1.39, 49.46], 44)
    case 'despair':
      return portrait([8.29, 1.46, 50.52], [8.15, 1.49, 49.43], 35)
    case 'merge':
      return view([4.4, 40 - 3 * u, 18 + 10 * u], [2.6, 0, 29 + 8 * u], 82, 56, 0.565, null, 1 + 0.065 * u)
    case 'pass':
      return local(kei, [0.895, 1.267, 0.54], [-0.32, 1.158, 0.232], 44, 4, 0.535, null, 1 + 0.017 * u)
    case 'shoulder':
      return local(kei, [0.3, 1.277, 0.156], [3.34, 1.028, 5.27], 72, 16, 0.54, null, 1)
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
