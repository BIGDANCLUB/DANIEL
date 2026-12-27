// 水無瀬を、ほかの車（mob2_compact など World に運転席の寸法がある車）の運転席に座らせる。14〜16話で使用。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { belt } from '../cars3d/pose.js'
import { reach } from '../dm006/film/props.mjs'
import { glide, smooth } from './glide.mjs'
const VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }
export async function minaseDriver(car, file = './out/minase_v6.vrm') {
  const g = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(new URL(file, import.meta.url).href), S = g.scene, vrm = g.userData.vrm, em = vrm.expressionManager, W = car.getObjectByName('World'), spec = W.userData, b = (k) => vrm.humanoid.getRawBoneNode(k) ?? S.getObjectByName(k), R = { getObjectByName: b }
  vrm.humanoid.autoUpdateHumanBones = false; vrm.lookAt?.update(0); let base = {}
  for (const [k, a] of g.parser.json.extras.minasePerformance.takes.Drive.tracks) { if (k[0] === '$') base[k.slice(1)] = a[a.length === 1 ? 0 : 36]; else if (k === '@hips') b('hips').position.fromArray(a); else b(k).quaternion.fromArray(a, a.length === 4 ? 0 : 144) } b('head').rotation.y = 0; base.lookRight = 0
  S.position.fromArray(spec.driver_hip).sub(b('hips').position); S.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
  const web = belt(spec, false), group = new T.Group(); group.name = 'MinaseDriver'; group.add(S, web); W.add(group); W.updateWorldMatrix(true, true)
  const c = spec.steering_center, H = spec.driver_hip, hand = (sd, d, ...x) => reach(R, W, sd, [H[0] + d[0], H[1] + d[1], H[2] + d[2]], ...x)
  for (const [sd, m] of [['left', 1], ['right', -1]]) reach(R, W, sd, [c[0] + .155 * m, c[1] + .05, c[2] - .09], [m, -1, -.2], [-.25 * m, .35, .9], [-m * .5, 1, 0], 1.1)
  // open()＝自然に開いた手（指を1本ずつ少しずらし、親指はハンドルをにぎる形から戻す）。※手のひらをカメラに向けると親指の付け根に穴が見えるので、甲か横を見せる
  const open = (sd, curl = 1) => { const w = sd === 'left' ? -1 : 1; for (const [f, z, y] of [['Index', .10, .09], ['Middle', .07, .02], ['Ring', .12, -.05], ['Little', .18, -.14]]) { b(sd + f + 'Proximal').rotation.set(0, y * w, z * curl * w); b(sd + f + 'Intermediate').rotation.set(0, 0, z * 1.9 * curl * w); b(sd + f + 'Distal').rotation.set(0, 0, z * 1.1 * curl * w) } for (const f of ['Metacarpal', 'Proximal', 'Distal']) b(sd + 'Thumb' + f).rotation.set(0, 0, 0) }
  const bones = []; S.traverse((o) => { if (o.isBone) bones.push([o, o.quaternion.clone()]) }); const G = glide(S), lips = []; S.traverse((o) => { if (o.morphTargetDictionary && /(lip|mouth|tongue|teeth)/i.test(o.name + ' ' + o.parent?.name)) lips.push(o) })
  // look＝[うなずき, 横, かしげ]。act(hand, k)＝手の動き（前の姿勢から約0.5秒でつなぐ）
  function pose({ t, k = 9, voice = REST, face = {}, look = [0, 0, 0], act }) {
    const put = () => { for (const [o, q] of bones) o.quaternion.copy(q); W.updateWorldMatrix(true, true) }; const turn = () => { b('head').rotation.x += look[0]; b('neck').rotation.y += look[1] * .3; b('head').rotation.y += look[1] * .7; b('head').rotation.z += look[2] }
    put(); if (act && k < .5) G.save(); turn(); S.updateMatrixWorld(true); if (act) { act(hand, k, open); if (k < .5) G.blend(smooth(k, 0, .5)) }
    em.resetValues(); const e = { ...base, blink: 0, ...face }; for (const q of VOW) e[q] = (voice.w[q] ?? 0) * .95; if (voice.amp > .03) e.press = 0; for (const [q, x] of Object.entries(e)) if (em.getExpression(q)) em.setValue(q, x); em.update()
    if (voice.amp <= .03) for (const o of lips) for (const q of ['notice', 'surprised', 'sad', 'angry', 'happy', 'worried', 'firm']) { const i = o.morphTargetDictionary[q]; if (i !== undefined && !(q === 'surprised' && face.gasp)) o.morphTargetInfluences[i] = 0 }
    group.updateMatrixWorld(true)
  }
  return { group, S, bone: b, pose, names: Object.keys(em.expressionMap ?? {}) }
}
