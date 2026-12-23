import { cameraFor } from '/exit3d/views.mjs'
const portrait = (local, eye, at, fov, fill = 0.164) => ({ local, eye, at, fov, fill, inner: true })
const van = (x, y, z, aim, fov) => portrait('van', [x, y, z], [-0.438, aim, 0.24], fov)
export function shot(q, s, n, u) {
  switch (n) {
    case 'front':
      return van(-0.4, 1.492, 0.976, 1.355, 54 - 3 * u)
    case 'plead':
      return van(0.265, 1.476, 0.804, 1.379, 46 - 3 * u)
    case 'temper':
      return van(-0.278, 1.471, 0.866, 1.407, 48 - 5 * u)
    case 'rage':
      return van(0.027, 1.466, 0.786, 1.407, 46 - 4 * u)
    case 'squint':
      return van(-0.36, 1.491, 0.907, 1.405, 44 + 3 * u)
    case 'panic':
      return van(0.036, 1.49, 0.88, 1.404, 46 - 4 * u)
    case 'frantic':
      return van(-0.424, 1.482, 0.96, 1.411, 40 - 4 * u)
    case 'shock':
      return van(-0.172, 1.488, 0.926, 1.378, 53 - 6 * u)
    case 'despair':
      return van(-0.403, 1.484, 0.886, 1.424, 41 - 3 * u)
    case 'regret':
      return van(-0.014, 1.484, 0.95, 1.371, 53 - 3 * u)
    case 'tears':
      return van(-0.393, 1.486, 0.914, 1.402, 44 - 3 * u)
    case 'minase':
      return portrait('kei', [-0.236, 1.269, 0.678], [-0.335, 1.159, 0.094], 54 - 3 * u, 0.128)
    case 'notice':
      return portrait('kei', [-0.313, 1.266, 0.642], [-0.334, 1.201, 0.1], 47 - 3 * u, 0.124)
    case 'worried':
      return portrait('kei', [-0.168, 1.264, 0.669], [-0.342, 1.173, 0.11], 51 - 4 * u, 0.135)
    case 'relief':
      return portrait('kei', [-0.27, 1.268, 0.636], [-0.334, 1.17, 0.103], 55 - 3 * u, 0.122)
    case 'beside':
      // 列の横でじりじり進む黒いミニバン（左ウインカー）を、列とのあいだの前から見る
      return { eye: [3.62, 1.95, s.van.z + 9.6 - u], at: [2.75, 0.95, s.van.z], fov: 45 - 3 * u, radius: 24 }
    case 'mintExit':
      return { eye: [6.46, 12.7, -1.8 + u * 4], at: [6.15, 0.55, s.kei.z + 1.5], fov: 46 - 3 * u, radius: 33 }
    case 'lonely':
      return { eye: [5.8, 14.7, s.van.z - 16 - u * 4], at: [1.5, 0.6, s.van.z + 2.4], fov: 48, radius: 38 }
  }
  const v = cameraFor(q, s, n, u)
  if (n.startsWith('blink')) v.fov -= 3
  if (n === 'mirror') v.fov = 38 - 10 * u
  if (n === 'opening') v.at[2] -= 8
  if (n === 'tail') v.eye[2] = v.at[2] = s.van.z + 3
  if (n === 'stop') {
    v.eye[2] = v.at[2] = -13.1
    v.eye[1] = 35 - u * 3
  }
  if (n === 'mint') {
    v.eye = [-2.1, 11.86, 8.54]
    v.fov = 55 - 3 * u
    v.at[2] = 1.31
  }
  if (n === 'twelve') {
    v.fov = 46 - 5 * u
    v.at[1] -= 1.35
  }
  if (n === 'fly' || n === 'brakes') v.at[2] -= 1.9
  if (n.startsWith('flash')) {
    v.at[1] -= 0.38
    const strength = { A: 6, B: 5, C: 4, D: 10, E: 5, F: 9, G: 6 }[n.at(-1)]
    v.fov -= strength * (0.55 + 0.45 * u)
  }
  if (n === 'warning') {
    v.at = [-3.7, 1.12, 32]
    v.fov = 25 - 3 * u
  }
  return v
}
