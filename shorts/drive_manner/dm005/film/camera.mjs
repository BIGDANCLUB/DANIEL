import * as T from 'three'
const V = (p) => new T.Vector3(...p)
export function shotCamera(q, name, u) {
  const K = q.kanamori.group,
    D = q.kowamote.group,
    S = q.extras.staff.root,
    B = q.extras.cycle.root
  const traffic = q.traffic.group
  function view(eye, at, fov, span, dyn = [], local = null, cy = 0.43, zoom = 0.06) {
    const world = (p) => (local ? q[local].localToWorld(V(p)) : V(p))
    return { eye: world(eye), at: world(at), fov, span, dyn, cy, zoom: 1 + zoom * u, local }
  }
  const k = (eye, at, fov, cy = 0.41, zoom = 0.06) => view(eye, at, fov, 4, [K], 'van', cy, zoom)
  const d = (eye, at, fov, cy = 0.42) => view(eye, at, fov, 4, [D], 'sedan', cy)
  const wide = [q.van, traffic],
    both = [q.van, q.sedan]
  switch (name) {
    case 'avenue':
    case 'loop':
      return view([23, 5.75, -3.1], [15, 1.02, 5.4], 41, 21, wide, null, 0.48)
    case 'shop':
    case 'same':
      return view([0.17, 1.38, 0.45], [6.1, 3.07, -0.68], 51, 13, name === 'same' ? [] : null, 'van', 0.46)
    case 'grin':
      return k([0.12, 1.42, 0.85], [-0.425, 1.38, 0.22], 43)
    case 'sight':
      return view([-0.27, 1.46, 0.32], [4.24, 2.1, 10.2], 35, 22, [], 'van', 0.46, 0.16)
    case 'sign':
      return view([-3.17, 2.03, 7.24], [-4.072, 2.35, 9.39], 31, 9, [], null, 0.45, 0.16)
    case 'turn':
      return view([2, 18, 6.1], [2, 0.12, 8.84], 54, 26, wide, null, 0.46, 0.15)
    case 'wrong':
      return view([0.09, 15.6, 14], [0.08, 0.14, 14.69], 54, 22, [q.van], null, 0.43)
    case 'hum':
      return k([-0.03, 1.375, 0.879], [-0.41, 1.36, 0.25], 42, 0.43)
    case 'approach':
      return view([-0.306, 1.486, 0.366], [0.058, 1.035, 5.77], 46, 17, null, 'van', 0.44, 0.1)
    case 'noses':
      return view([0.07, 11.75, 24.78], [0.07, 0.12, 25.1], 56, 18, both, null, 0.47, 0.29)
    case 'gap':
      return view([1.57, 2.09, 24.9], [0, 0.7, 25.35], 68, 9, [], null, 0.46, 0.1)
    case 'window':
      return view([-1.55, 1.28, 0.9], [-0.43, 1.126, -0.045], 42, 5, [D, q.glass.glass], 'sedan')
    case 'again':
      return d([0.016, 1.166, 0.58], [-0.45, 1.132, -0.02], 46)
    case 'shock':
      return k([-0.23, 1.425, 0.924], [-0.43, 1.37, 0.21], 43, 0.43, 0.16)
    case 'quiet':
      return d([0.23, 1.17, 0.59], [-0.46, 1.116, -0.04], 37)
    case 'arrow':
      return view([0.08, 10.85, 17.98], [0.08, 0.04, 17.98], 49, 15, [], null, 0.43, 0.09)
    case 'bow':
      return k([0.23, 1.36, 0.82], [-0.43, 1.325, 0.23], 44, 0.45)
    case 'glance':
      return k([0.44, 1.41, 0.35], [-0.43, 1.38, 0.21], 45, 0.41)
    case 'mirror':
      return view([-0.38, 1.466, 0.4], [-0.965, 1.2, 0.93], 31, 12, [], 'van', 0.45, 0.1)
    case 'passenger':
      return view([0.33, 1.466, 0.39], [0.965, 1.2, 0.93], 33, 12, [], 'van', 0.45, 0.13)
    case 'monitor':
      return view([-0.02, 1.214, 0.467], [0.026, 1.134, 0.922], 56, 19, [], 'van', 0.46, 0.1)
    case 'reverse':
      return view([-0.75, 1.43, 15.74], [0.12, 1.039, 20.5], 49, 18, [q.van], null, 0.48, 0.015)
    case 'waits':
      return view([0.19, 13.36, 19.3], [0.12, 0, 23.92], 63, 20, [q.van], null, 0.45)
    case 'wall':
      return view([-1.29, 2.81, 8.08], [0.26, 1.125, 12.17], 58, 14, [q.van], null, 0.48)
    case 'flow':
      return view([-5.85, 5.98, -3.51], [0, 1, 8.34], 44, 24, [traffic], null, 0.49, 0.11)
    case 'sweat':
      return k([0.2, 1.414, 0.73], [-0.43, 1.39, 0.22], 42, 0.44)
    case 'despair':
      return k([-0.28, 1.388, 0.862], [-0.433, 1.393, 0.243], 41, 0.41, 0.15)
    case 'watch':
      return view([0, 1.13, 0.11], [0, 1.22, 12], 49, 18, [], 'sedan', 0.46)
    case 'resolve':
      return k([0.02, 1.44, 0.888], [-0.425, 1.35, 0.235], 43, 0.41, 0.13)
    case 'engage':
    case 'disengage':
      return view([-0.57, 1.33, -5.82], [-0.045, 1.095, -2.46], 48, 12, [q.van], 'van', 0.45)
    case 'intrude':
      return view([-3, 10.5, 1.63], [0, 0, 9.36], 50, 22, wide, null, 0.47, 0.08)
    case 'flash':
      return view([0.5, 1.06, 4.58], [6.1, 0.85, 5.31], 43, 18, [traffic], null, 0.44, 0)
    case 'clearance':
    case 'release':
      return view([4.16, 14.5, 4.7], [4.16, 0, 7.52], 63, 23, wide, null, 0.47, 0.06)
    case 'startle':
      return k([-0.31, 1.41, 0.87], [-0.43, 1.4, 0.195], 47, 0.44, 0.13)
    case 'recover':
      return view([-3.1, 8.5, 0.44], [2.56, 0.04, 8.85], 64, 25, wide, null, 0.48, 0.05)
    case 'last':
      return view([1.09, 4.54, -3.47], [0.16, 1.1, 8.82], 44, 22, [traffic, B], null, 0.48)
    case 'bike':
      return view([3.21, 1.93, -2.51], [-0.1, 1.21, 8.68], 36, 22, [traffic, B], null, 0.47)
    case 'plea':
      return k([-1.39, 1.49, 0.73], [-0.445, 1.37, 0.21], 39, 0.42)
    case 'staff':
      return view([-0.46, 1.48, 13.96], [-3.76, 1.105, 11.26], 35, 15, [S], null, 0.44, 0.09)
    case 'recheck':
      return k([-0.34, 1.41, 0.931], [-0.43, 1.39, 0.23], 49)
    case 'guide':
      return view([0.8, 13.9, 0.73], [-0.66, 0.29, 9.76], 52, 25, [q.van, S], null, 0.47)
    case 'aligned':
      return view([5.85, 14.3, 2.19], [5.85, 0.12, 6.78], 52, 25, [S], null, 0.52)
    case 'lamp':
      return view([-0.57, 1.33, -5.82], [0.045, 1.095, -2.46], 48, 12, [q.van], 'van', 0.45)
    case 'relief':
      return k([0.33, 1.419, 0.7], [-0.42, 1.393, 0.234], 39)
    case 'tears':
      return k([-0.21, 1.398, 0.826], [-0.426, 1.411, 0.239], 44, 0.45, 0.13)
    case 'depart':
      return view([13.9, 2.54, 1.76], [6.4, 1.02, 5.34], 42, 22, wide, null, 0.43, 0.0)
    case 'look':
      return d([0.294, 1.19, 0.61], [-0.44, 1.095, -0.037], 44)
    case 'legal':
      return view([-3.71, 11.4, -0.61], [-3.71, 0.65, 7.25], 60, 23, [q.sedan, traffic], null, 0.47, 0.03)
    default:
      throw Error(name)
  }
}
