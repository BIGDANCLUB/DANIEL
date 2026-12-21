import { dashcam } from '/aori3d/stage.mjs'
const shot = (eye, at, fov, span = 5, fill = 0.065, zoom = 0.044) => ({ eye, at, fov, span, fill, zoom })
const kei = (...a) => ({ ...shot(...a), local: 'kei' })
const van = (...a) => ({ ...shot(...a), local: 'wagon' })
const above = (x, z, h, fov) => ({ ...shot([x, h, z], [x, 0, z], fov, 20, 0, 0), above: true })
export function camera(q, s, n, u) {
  const k = s.kei,
    w = s.wagon,
    d = s.driver
  switch (n) {
    case 'loop':
    case 'mirror':
      return kei([-0.244, 1.319, 0.161], [0, 1.435, 0.553], 42, 14, 0.06, 0.061)
    case 'uneasy':
      return kei([0.045, 1.33, 0.51], [-0.328, 1.183, 0.04], 52, 3, 0.081)
    case 'signal':
      return kei([0.95, 1.329, -3.766], [0.195, 0.895, -1.55], 49, 7, 0.06, 0.06)
    case 'yieldLeft':
      return above(-0.23, k.z - 2.57, 11.9, 54)
    case 'flash':
      return { ...dashcam(q.kei, 'rear'), feed: 'rear', fov: 50, span: 12, zoom: 0.038 }
    case 'dazzle':
      return kei([-0.46, 1.221, -1.6], [-0.57, 0.896, -4.86], 67, 9, 0.08, 0.075)
    case 'crowd':
      return above(0.052, k.z - 2.53, 10.72, 54)
    case 'wheel':
      return van([0.19, 1.27, 0.616], [-0.183, 1.028, 0.502], 49, 3, 0.071)
    case 'impatient':
      return van([-0.176, 1.397, 0.762], [-0.36, 1.191, 0.048], 55, 3, 0.1)
    case 'inside':
    case 'family':
    case 'watch':
      return van([0.06, 1.25, -0.091], [0.004, 1.09, -0.837], 102, 4, 0.19)
    case 'asleep':
      return van([-0.072, 1.041, -0.228], [0.38, 0.924, -0.649], 67, 4, 0.142)
    case 'husband':
      return van([0.065, 1.28, -0.19], [-0.315, 1.246, -0.876], 47, 4, 0.154)
    case 'rearClose':
    case 'frontClose':
    case 'rearRecord':
    case 'rear':
    case 'frontRecord':
    case 'brake': {
      const rear = n.startsWith('rear'),
        feed = rear ? 'rear' : 'front',
        a = dashcam(q.kei, feed)
      return {
        ...a,
        feed,
        fov: n.endsWith('Record')
          ? rear
            ? 68
            : 61
          : rear
            ? 78
            : n === 'frontClose'
              ? 54 - 6 * u
              : 52 - 6 * u,
        span: 14,
        zoom: 0,
      }
    }
    case 'pass':
      return above(-1.56, k.z - 3.47, 13.34, 55)
    case 'merge':
      return above(-1.43 + 0.96 * u, (k.z + w.z) * 0.5 - 1.46, 14.7, 61)
    case 'beside':
      return kei([2.68, 2.17, 4.4], [-1.64, 1.04, -0.88 + u], 49, 16, 0.03)
    case 'glare':
      return van([1.21, 1.395, 0.485], [-0.348, 1.212, 0.064], 28, 5, 0.157, 0.085)
    case 'dive':
      return shot([6.91, 2.41, (k.z + w.z) * 0.5 - 2.92], [0.6, 0.74, (k.z + w.z) * 0.5], 52, 14, 0.04, 0)
    case 'flinch':
      return kei([-0.233, 1.316, 0.606], [-0.321, 1.199, 0.028], 47, 3, 0.093, 0.14)
    case 'gap':
      return shot([6.21, 3.14, 2.24], [0.574, 0.487, 2.224], 44, 13, 0, -0.053)
    case 'exit':
      return van([-3.148, 1.57, -1.074], [-0.806, 1.025, -0.031], 49, 7, 0.13)
    case 'round':
      return { ...shot([0.55, 8.75, 5.47], [0.55, 0, 5.47], 44, 12, 0.03), above: true }
    case 'stride':
      return shot([3.49, 1.713, -2.06], [2.01, 1.02, d.worldZ], 38, 8, 0.05)
    case 'check':
      return kei([-0.262, 1.343, 0.586], [-0.332, 1.164, 0.037], 61, 3, 0.1)
    case 'lock':
      return kei([-0.429, 1.139, 0.19], [-0.583, 0.912, 0.158], 43, 3, 0.038)
    case 'accuse':
      return shot([3.23, 1.691, -1.21], [1.599, 1.11, 0.052], 43, 7, 0.07)
    case 'finger':
      return shot([1.287, 1.449, -0.792], [1.706, 1.213, 0.069], 55, 4, 0.081)
    case 'pane':
      return kei([-0.204, 1.314, 0.051], [1.32, 1.191, 0.052], 41, 5, 0.095)
    case 'recoil':
      return kei([0.125, 1.344, 0.443], [-0.32, 1.171, 0.04], 55, 3, 0.079, -0.052)
    case 'protest':
      return shot([1.445, 1.473, -0.998], [1.882, 1.25, 0.061], 47, 4, 0.092)
    case 'me':
      return kei([0.153, 1.332, 0.213], [-0.324, 1.2, 0.029], 51, 3, 0.07, 0.081)
    case 'call':
      return kei([-0.218, 1.211, 0.093], [0.002, 1.158, 0.118], 71, 4, 0.051)
    case 'report':
      return kei([0.123, 1.337, 0.573], [-0.222, 1.198, 0.063], 55, 4, 0.092)
    case 'park':
      return kei([-0.171, 1.296, 0.238], [8.321, 1.743, 1.541], 40, 11, 0.08, 0.055)
    case 'rec':
      return kei([0.091, 1.331, 0.382], [0.136, 1.366, 0.58], 43, 3, 0.026, 0.19)
    case 'evidence':
      return van([1.453, 1.647, -4.281], [0.145, 1.225, -1.661], 42, 6, 0.045, 0.077)
    case 'patrol':
      return shot([6.32, 7.546, -14.24], [0.763, 0.639, -4.96], 58, 21, 0)
    case 'walk':
      return shot([3.267, 1.674, 1.167], [2.35, 1.015, s.officer.z], 36, 10, 0.041)
    case 'rush':
      return shot([5.78, 1.82, -0.58], [2.182, 1.147, -0.075], 52, 7, 0.077)
    case 'wagon':
      return shot([4.52, 1.8, -1.12], [1.87, 1.207, 1.563], 48, 8, 0.12)
    case 'defend':
      return shot([2.74, 1.464, -0.648], [2.131, 1.304, 0.486], 35, 5, 0.135, 0.088)
    case 'blame':
      return shot([5.171, 2.05, 0.444], [1.744, 1.16, -0.281], 51, 7, 0.066)
    case 'ask':
      return kei([-0.099, 1.306, 0.13], [1.276, 1.21, -0.152], 39, 5, 0.118)
    case 'nod':
      return kei([0.311, 1.341, 0.25], [-0.321, 1.204, 0.056], 45, 4, 0.097)
    case 'bow':
      return van([-2.04, 1.52, 0.519], [-0.949, 1.35, -0.737], 48, 5, 0.181, 0.053)
    case 'listen':
      return shot([2.916, 1.588, -0.736], [2.124, 1.33, 0.53], 36, 5, 0.098)
    case 'turn':
      return shot([1.503, 1.725, 0.032], [2.301, 1.404, -1.016], 38, 5, 0.132)
    case 'fact':
      return shot([2.707, 1.651, 0.512], [2.32, 1.415, -0.931], 32, 5, 0.111)
    case 'why':
      return shot([1.926, 1.621, 0.118], [2.327, 1.514, -0.96], 29, 5, 0.076, 0.069)
    case 'pen':
    case 'freeze':
      return shot([2.009, 1.626, -0.488], [2.309, 1.19, -0.68], 38, 4, 0.045)
    case 'fold':
      return shot([2.736, 1.549, -0.691], [2.12, 1.14, 0.495], 43, 6, 0.14)
    case 'snub':
      return shot([2.019, 1.504, -0.673], [2.059, 1.24, 0.5], 40, 4, 0.103, 0.073)
    case 'point':
      return shot([2.369, 1.701, -1.022], [1.829, 1.204, 0.437], 49, 5, 0.101)
    case 'lower':
      return van([-1.97, 1.473, -0.251], [-0.497, 1.338, -0.719], 49, 5, 0.21, 0.073)
    case 'plead':
      return van([-1.205, 1.49, -0.402], [-0.482, 1.341, -0.741], 45, 3, 0.172, 0.058)
    case 'snap':
      return shot([2.261, 1.413, -0.649], [2.084, 1.288, 0.485], 43, 5, 0.118, 0.081)
    case 'shut':
      return van([-1.48, 1.475, -0.285], [-0.407, 1.318, -0.705], 48, 4, 0.212, -0.11)
    case 'sigh':
      return shot([3.113, 1.644, 0.362], [2.329, 1.414, -0.986], 35, 5, 0.11)
    case 'retry':
      return shot([1.837, 1.673, 0.291], [2.325, 1.482, -0.97], 28, 5, 0.101)
    case 'interrupt':
      return shot([1.842, 1.419, -0.389], [2.147, 1.247, 0.437], 53, 5, 0.098, 0.1)
    case 'look':
      return shot([1.392, 1.629, -0.019], [2.269, 1.544, -0.995], 32, 4, 0.084)
    case 'reaction':
      return kei([0.181, 1.349, 0.157], [-0.322, 1.259, 0.037], 51, 4, 0.08)
    case 'wide':
      return shot([5.497, 2.353, -2.411], [1.58, 1.09, 0.53], 48, 11, 0.045, -0.064)
    default:
      throw Error(n)
  }
}
