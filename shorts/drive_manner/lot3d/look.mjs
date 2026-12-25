import * as T from 'three'
import { load, recolor, roundGlasses } from '../sa3d/look.mjs'
export const FILE = { teacher: '../cpp_avatar/staff/out/staff_v2.vrm', friend: '../cpp_avatar/mobs/out/mob2_v1.vrm', friend2: '../cpp_avatar/mobs/out/mob2_v1.vrm' }
export async function info({ file }) { const g = await load(file), o = {}; g.scene.traverse((m) => { if (m.isMesh) o[m.name] = [m.material].flat()[0].name }); return { mesh: o } }
export async function board({ list, w = 400, h = 720 }) {
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); r.setClearColor(0xe8edf0); const cv = document.createElement('canvas'); cv.width = w * list.length * 2; cv.height = h; const x = cv.getContext('2d'); let i = 0
  for (const [file, rules, gl] of list) { const g = await load(file), s = new T.Scene(); s.add(g.scene, new T.HemisphereLight(0xffffff, 0xcccccc, 2.2)); const d = new T.DirectionalLight(0xffffff, 1.6); d.position.set(1, 2, 3); s.add(d); recolor(g.scene, rules); const b = (n) => g.userData.vrm.humanoid.getRawBoneNode(n); b('leftUpperArm').rotation.z -= 1.2; b('rightUpperArm').rotation.z += 1.2; if (gl) roundGlasses(b('head'), ...gl)
    for (const [eye, at, fov] of [[[0, 1, 5], [0, .85, 0], 22], [[.42, 1.52, 1.35], [0, 1.44, 0], 24]]) { const c = new T.PerspectiveCamera(fov, w / h, .05, 50); c.position.set(...eye); c.lookAt(...at); r.render(s, c); x.drawImage(r.domElement, w * i++, 0) } }
  return { look: cv.toDataURL('image/jpeg', .92) }
}
export const TEACHER = { 'Forest green': [17, 2.9, .5], '^0[4567].*\\|(Haakari \\| black satin|Black silk)': [2.1, 1.45, 1.05] }
const HAIR = '^0[67].*\\|mob2 \\| (Hair|Crown highlights|Two sided)', COAT = '^(09|10|11).*\\|mob2 \\| (Tailoring|Two sided)'
export const FRIEND_A = { [HAIR]: [4.6, 5.6, 4.2], [COAT]: [2.7, .46, .56], '^17.*Tailoring': [9, 9, 10] }
export const FRIEND_B = { [HAIR]: [.36, .34, .55], [COAT]: [2.5, 1.12, .16], '^17.*Tailoring': [2.6, 2.9, 4.6] }
export const GLASSES_B = [.034, .094]
export async function trio() { return board({ list: [[FILE.teacher, TEACHER], [FILE.friend, FRIEND_A], [FILE.friend, FRIEND_B, GLASSES_B]], w: 330, h: 594 }) }
