// 見くらべ用：人物の顔・上半身、車の大写しを、本番と同じ光で並べる
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { daylight, finish, contact } from '../highway3d/studio.mjs'
export async function people({ list, w = 420, h = 560, file = 'people', dist = 1.0, ay = -.05, fov = 32, yaw = .35 }) {
  const cv = document.createElement('canvas'); cv.width = w * list.length; cv.height = h; const x = cv.getContext('2d'), R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(w, h, false); R.toneMappingExposure = 1.06
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(fov, w / h, .02, 400), light = await daylight(scene, R, 1280)
  for (const [i, f] of list.entries()) {
    let a, extra; if (f === 'minase') { const m = await (await import('../cpp_avatar/minase8.mjs')).loadMinase?.() ; a = m?.actor ?? m?.scene } else { const g = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(new URL(f, import.meta.url).href); a = g.scene; const H = g.userData.vrm.humanoid; for (const s of ['left', 'right']) H.getRawBoneNode(s + 'UpperArm').rotation.z = (s === 'left' ? -1 : 1) * 1.2; g.userData.vrm.humanoid.autoUpdateHumanBones = false; a.userData.head = H.getRawBoneNode('head') }
    a.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false } }); scene.add(a); a.updateMatrixWorld(true)
    const p = (a.userData.head ?? a.getObjectByName('head')).getWorldPosition(new T.Vector3()); cam.position.set(p.x + Math.sin(yaw) * dist, p.y + .07, p.z + Math.cos(yaw) * dist); cam.lookAt(p.x, p.y + .07 + ay, p.z); light.focus([p.x, p.y, p.z], 2); R.render(scene, cam); x.drawImage(R.domElement, i * w, 0); scene.remove(a)
  }
  return { [file]: cv.toDataURL('image/jpeg', .93) }
}
export async function cars({ list, w = 760, h = 520, file = 'cars', eye = [3.0, 1.35, 4.6], at = [0, .75, .9], fov = 34 }) {
  const cv = document.createElement('canvas'); cv.width = w * 2; cv.height = h * Math.ceil(list.length / 2); const x = cv.getContext('2d'), R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(w, h, false); R.toneMappingExposure = 1.06
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(fov, w / h, .02, 400), light = await daylight(scene, R, 2048), fl = new T.Mesh(new T.PlaneGeometry(60, 60), new T.MeshStandardMaterial({ color: 0x6d7072, roughness: .95 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl); light.focus([0, .6, 0], 5)
  for (const [i, f] of list.entries()) { const g = finish((await new GLTFLoader().loadAsync(new URL(f, import.meta.url).href)).scene); scene.add(g); cam.position.set(...eye); cam.lookAt(...at); R.render(scene, cam); x.drawImage(R.domElement, (i % 2) * w, Math.floor(i / 2) * h); scene.remove(g) }
  return { [file]: cv.toDataURL('image/jpeg', .93) }
}
// 1台を、いろいろな向きで（塗装の見せ方 cars_v2/paint.mjs をかけた姿と、かけない姿）
export async function look({ file: f, out = 'look', w = 700, h = 440, views = [[-4.9, 1.7, 6.3, 0, .8, .4, 25], [-9.2, 1.24, 0, 0, .95, 0, 21], [-5.4, 2.0, -6.4, 0, .9, -.2, 24], [2.6, .95, 5.2, .2, .75, 1.6, 34]], plain = false, opt = {} }) {
  const { applyCarLook } = await import('../cars_v2/paint.mjs'), cv = document.createElement('canvas'); cv.width = w * 2; cv.height = h * Math.ceil(views.length / 2); const x = cv.getContext('2d'), R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(w, h, false); R.toneMappingExposure = 1.06
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, w / h, .02, 400), light = await daylight(scene, R, 2048), fl = new T.Mesh(new T.PlaneGeometry(60, 60), new T.MeshStandardMaterial({ color: 0x6d7072, roughness: .95 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl); light.focus([0, .6, 0], 5)
  const g = finish((await new GLTFLoader().loadAsync(new URL(f, import.meta.url).href)).scene); contact(g, 0, 0, 2.3 * 1.5, 4.9 * 1.25, .008, .8); if (!plain) await applyCarLook(g, opt); scene.add(g)
  views.forEach((v, i) => { cam.position.set(v[0], v[1], v[2]); cam.lookAt(v[3], v[4], v[5]); cam.fov = v[6]; cam.updateProjectionMatrix(); R.render(scene, cam); x.drawImage(R.domElement, (i % 2) * w, Math.floor(i / 2) * h) })
  return { [out]: cv.toDataURL('image/jpeg', .94) }
}
