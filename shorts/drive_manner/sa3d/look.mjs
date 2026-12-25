// 人物の見た目の試し
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
export const load = (p) => new GLTFLoader().register((q) => new VRMLoaderPlugin(q)).loadAsync(new URL(p, import.meta.url).href)
export async function info({ file }) { const g = await load(file), o = {}; g.scene.traverse((m) => { if (m.isMesh) { const x = [m.material].flat()[0]; o[m.name] = [x.name, x.color?.getHexString(), !!x.map, m.geometry.attributes.position.count].join() } }); return { mesh: o, bones: Object.keys(g.userData.vrm.humanoid.humanBones).length } }
const G = [.036, .098]
export async function board({ list, w = 420, h = 760 }) {
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); r.setClearColor(0xe8edf0); const cv = document.createElement('canvas'); cv.width = w * list.length * 2; cv.height = h; const x = cv.getContext('2d')
  let i = 0
  for (const [file, rules] of list) {
    const g = await load(file), s = new T.Scene(); s.add(g.scene, new T.HemisphereLight(0xffffff, 0xcccccc, 2.2)); const d = new T.DirectionalLight(0xffffff, 1.6); d.position.set(1, 2, 3); s.add(d)
    recolor(g.scene, rules === 'ev' ? EVMAN : rules); if (rules === 'ev') { const hd = g.userData.vrm.humanoid.getRawBoneNode('head'); g.scene.updateMatrixWorld(true); const e = new T.Vector3(), c2 = hd.getWorldPosition(new T.Vector3()); console.log('head', c2.toArray().map((v) => +v.toFixed(3)).join()); for (const o of ['21']) g.scene.traverse((m) => { if (m.isMesh && m.name.startsWith(o)) { const b = new T.Box3().setFromBufferAttribute(m.geometry.attributes.position); console.log(m.name, b.min.toArray().map((v) => +v.toFixed(3)).join(), b.max.toArray().map((v) => +v.toFixed(3)).join()) } }); roundGlasses(hd, G[0], G[1]) } const b = (n) => g.userData.vrm.humanoid.getRawBoneNode(n); b('leftUpperArm').rotation.z -= 1.2; b('rightUpperArm').rotation.z += 1.2
    for (const [eye, at, fov] of [[[0, 1.0, 5], [0, .92, 0], 23], [[.45, 1.62, 1.3], [0, 1.58, 0], 24]]) { const c = new T.PerspectiveCamera(fov, w / h, .05, 50); c.position.set(...eye); c.lookAt(...at); r.render(s, c); x.drawImage(r.domElement, w * i++, 0) }
  }
  return { look: cv.toDataURL('image/jpeg', .92) }
}
export function recolor(root, rules) {      // 値は [r,g,b] のかけ算（1より大きくて可）
  root.traverse((o) => { if (!o.isMesh) return; for (const [k, v] of Object.entries(rules)) { const one = [o.material].flat()[0].name; if (!new RegExp(k).test(o.name + '|' + one)) continue; if (v === null) { o.visible = false; continue }
    const f = (m) => { const n = m.clone(); n.color?.setRGB(...v); if (n.shadeColorFactor) n.shadeColorFactor.setRGB(v[0] * .74, v[1] * .70, v[2] * .70); return n }; o.material = Array.isArray(o.material) ? o.material.map(f) : f(o.material) } })
}
export const EVMAN = { '^0[456].*\\|(Husband \\| black satin|Black silk)': [3.6, 2.15, 1.25], '^(09|10|11).*\\|(Tailoring|Two sided fabric)': [1.75, 1.22, .42], '^07': [3.2, 1.9, 1.1] }
export function roundGlasses(head, y = .0, z = .0) {
  const g = new T.Group(), m = new T.MeshStandardMaterial({ color: 0x3b2a1e, roughness: .35, metalness: .1 }), lens = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .10, depthWrite: false })
  for (const s of [1, -1]) { const r = new T.Mesh(new T.TorusGeometry(.0275, .0021, 10, 48), m), l = new T.Mesh(new T.CircleGeometry(.0265, 32), lens); r.position.set(s * .0345, 0, 0); l.position.copy(r.position); r.rotation.y = l.rotation.y = s * .10; const t = new T.Mesh(new T.CylinderGeometry(.0017, .0017, .098, 8), m); t.rotation.x = Math.PI / 2; t.rotation.z = -s * .10; t.position.set(s * .0665, .006, -.050); g.add(r, l, t) }
  const b = new T.Mesh(new T.CylinderGeometry(.0018, .0018, .016, 8), m); b.rotation.z = Math.PI / 2; b.position.set(0, .006, .002); g.add(b); g.position.set(0, y, z); g.traverse((o) => { if (o.isMesh) o.material.toneMapped = false }); head.add(g); return g
}
