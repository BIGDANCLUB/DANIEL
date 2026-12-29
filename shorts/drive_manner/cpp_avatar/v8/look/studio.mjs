// 見え方の確認。shots('/cpp_avatar/…glb', [{ cam:[横°,縦°], at:[高さ], dist, face:{表情}, pose:{骨:[x,y,z]} }])
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { applyLook } from './look.mjs'
import { wire as wireOn, parts } from './wire.mjs'
export async function load(renderer, file, look = true, opt = {}) {
  const g = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p, { autoUpdateHumanBones: false })).loadAsync(file), S = g.scene, vrm = g.userData.vrm; let info = {}; if (look) info = applyLook(S, opt); S.traverse((o) => { o.frustumCulled = false }); return { S, vrm, g, info }
}
export function stage(scene, bg = ['#f4f6fb', '#b9c6e6']) {
  const c = document.createElement('canvas'); c.width = 4; c.height = 512; const x = c.getContext('2d'), q = x.createLinearGradient(0, 0, 0, 512); q.addColorStop(0, bg[0]); q.addColorStop(1, bg[1]); x.fillStyle = q; x.fillRect(0, 0, 4, 512); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; scene.background = t
  const key = new T.DirectionalLight('#fff4ea', 2.15); key.position.set(-1.3, 3.0, 2.6); key.target.position.set(0, 1.1, 0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -.9, right: .9, top: 1, bottom: -1.2, near: 2.2, far: 6 }); key.shadow.bias = -.0006; key.shadow.normalBias = .003; key.shadow.blurSamples = 14; key.shadow.intensity = .72; key.shadow.radius = 3.5
  const back = new T.DirectionalLight('#cfdcff', .8); back.position.set(1.8, 2.2, -2.4); const fill = new T.HemisphereLight('#e6e8ff', '#cfc4cc', 1.6); scene.add(key, key.target, back, fill)
  const floor = new T.Mesh(new T.CircleGeometry(3, 64), new T.ShadowMaterial({ color: '#3a4b86', opacity: .22 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor); return { key, back, fill }
}
export function finish(canvas, w, h, glow = .16) { // 縮めて、明るい所をにじませる
  const o = new OffscreenCanvas(w, h), x = o.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(canvas, 0, 0, w, h); if (glow) { const b = new OffscreenCanvas(w, h), y = b.getContext('2d'); y.filter = `blur(${w / 60}px) brightness(.95) contrast(1.25)`; y.drawImage(o, 0, 0); x.globalCompositeOperation = 'screen'; x.globalAlpha = glow; x.drawImage(b, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1 } return o
}
export async function shots({ file = '/cpp_avatar/out/minase_v7.vrm', list, w = 640, h = 860, cols = 3, name = 'look', look = true, wire = false, ss = 2, opt = {} }) {
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w * ss, h * ss); r.shadowMap.enabled = true; r.shadowMap.type = T.VSMShadowMap; r.toneMapping = T.NoToneMapping
  const scene = new T.Scene(); stage(scene, wire ? ['#6f86c4', '#33498c'] : undefined); const m = await load(r, [file].flat()[0], look, opt); scene.add(m.S); for (const f of [file].flat().slice(1)) { const q = await load(r, f, look, opt); m.S.add(q.S); (m.info.miss ??= []).push(...q.info.miss ?? []); (m.more ??= []).push(q.S) } const n = parts(m.S); if (wire) wireOn(m.S); const cam = new T.PerspectiveCamera(22, w / h, .05, 20), rows = Math.ceil(list.length / cols), O = new OffscreenCanvas(w * cols, h * rows), X = O.getContext('2d')
  const bone = (k) => m.vrm?.humanoid.getRawBoneNode(k) ?? m.S.getObjectByName(k), morphs = (k, v) => { if (m.vrm?.expressionManager.getExpression(k)) m.vrm.expressionManager.setValue(k, v); else m.S.traverse((o) => { const i = o.morphTargetDictionary?.[k]; if (i !== undefined) o.morphTargetInfluences[i] = v }) }
  const T0 = performance.now(), rest = []; m.S.traverse((o) => { if (o.isBone) rest.push([o, o.quaternion.clone()]) }); const base = { leftUpperArm: [0, 0, -1.15], rightUpperArm: [0, 0, 1.15], leftLowerArm: [0, -.12, 0], rightLowerArm: [0, .12, 0] }
  for (const [i, s] of list.entries()) { for (const [o, q] of rest) o.quaternion.copy(q)
    for (const [k, v] of Object.entries({ ...base, ...s.pose })) if (m.vrm) bone(k)?.rotation.set(...v); else m.S.traverse((o) => { if (o.name === k && !o.isMesh) o.rotation.set(...v) }); m.vrm?.expressionManager.resetValues(); if (!m.vrm) m.S.traverse((o) => o.morphTargetInfluences?.fill(0)); for (const [k, v] of Object.entries(s.face ?? {})) morphs(k, v); m.vrm?.expressionManager.update(); m.S.updateMatrixWorld(true)
    const [a, b] = s.cam ?? [0, 0], A = a * Math.PI / 180, B = b * Math.PI / 180, d = s.dist ?? 1.1, y = s.at ?? 1.53; cam.fov = s.fov ?? 22; cam.updateProjectionMatrix(); cam.position.set((s.x ?? 0) + d * Math.sin(A) * Math.cos(B), y + d * Math.sin(B), d * Math.cos(A) * Math.cos(B)); cam.lookAt(s.x ?? 0, y, s.z ?? 0)
    r.render(scene, cam); X.drawImage(finish(r.domElement, w, h, s.glow), (i % cols) * w, Math.floor(i / cols) * h)
  }
  const b = await O.convertToBlob({ type: 'image/jpeg', quality: .92 }); const u = await new Promise((k) => { const f = new FileReader(); f.onload = () => k(f.result); f.readAsDataURL(b) }); return { [name]: u, 見つからない: m.info.miss, 秒: Math.round((performance.now() - T0) / 100) / 10, 数: n }
}
