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
  // ハンドルをにぎる変形（wheelGrip）を左右に分ける。手を離したのに片方だけ残ると、指がぐにゃぐにゃになる。右手の分は、運転中に使わない spoonHold の場所に入れる
  const grips = []; S.traverse((o) => { const d = o.morphTargetDictionary; if (!d || d.wheelGrip === undefined || d.spoonHold === undefined || !/Neck.shoulders.arms/.test(o.name + ' ' + o.parent?.name)) return; const g = o.geometry = o.geometry.clone(), P = g.attributes.position, L = d.wheelGrip, Q = d.spoonHold; for (const k of Object.keys(g.morphAttributes)) { const A = g.morphAttributes[k], l = A[L].clone(), r = A[L].clone(); for (let i = 0; i < P.count; i++) (P.getX(i) > 0 ? r : l).setXYZ(i, 0, 0, 0); A[L] = l; A[Q] = r } grips.push([o, L, Q, d.seatDrape]) })
  if (!grips.length) throw Error('wheelGrip がない')
  const web = belt(spec, false), group = new T.Group(); group.name = 'MinaseDriver'; group.add(S, web); W.add(group); W.updateWorldMatrix(true, true)
  const c = spec.steering_center, H = spec.driver_hip, hand = (sd, d, ...x) => reach(R, W, sd, [H[0] + d[0], H[1] + d[1], H[2] + d[2]], ...x)
  for (const [sd, m] of [['left', 1], ['right', -1]]) reach(R, W, sd, [c[0] + .155 * m, c[1] + .05, c[2] - .09], [m, -1, -.2], [-.25 * m, .35, .9], [-m * .5, 1, 0], 1.1)
  // shape(手, 形)＝指の形。数字は [曲げ(付け根, 中, 先), 開き]。人さし指〜小指の順、最後が親指（3つの骨の角度）
  const FORM = {
    open: [[[.10, .18, .10], .10], [[.06, .14, .08], .02], [[.11, .20, .12], -.06], [[.17, .28, .16], -.16], [[0, 0, 0], [0, 0, 0], [0, 0, 0]]],
    soft: [[[.18, .32, .18], .03], [[.24, .40, .22], 0], [[.30, .46, .26], -.03], [[.36, .50, .28], -.08], [[0, -.10, 0], [0, -.10, 0], [0, -.10, 0]]],
    point: [[[.04, .05, .03], 0], [[1.35, 1.55, .85], 0], [[1.40, 1.55, .85], 0], [[1.42, 1.50, .80], 0], [[0, -.30, .40], [0, -.60, 0], [0, -.85, 0]]],
    peace: [[[.02, .04, .03], .16], [[.02, .04, .03], -.12], [[1.38, 1.55, .85], 0], [[1.40, 1.50, .80], 0], [[0, -.30, .40], [0, -.60, 0], [0, -.85, 0]]],
    fist: [[[1.35, 1.55, .85], 0], [[1.40, 1.60, .85], 0], [[1.42, 1.58, .85], 0], [[1.42, 1.50, .80], 0], [[0, -.30, .40], [0, -.60, 0], [0, -.85, 0]]],
  }
  const shape = (sd, name = 'open') => { const w = sd === 'left' ? -1 : 1, f = FORM[name]; for (const [i, n] of ['Index', 'Middle', 'Ring', 'Little'].entries()) for (const [q, m] of ['Proximal', 'Intermediate', 'Distal'].entries()) b(sd + n + m).rotation.set(0, q ? 0 : f[i][1] * w, f[i][0][q] * w); for (const [i, m] of ['Metacarpal', 'Proximal', 'Distal'].entries()) { const [x, y, z] = f[4][i]; b(sd + 'Thumb' + m).rotation.set(x, y * w, z * w) } }
  const bones = []; S.traverse((o) => { if (o.isBone) bones.push([o, o.quaternion.clone()]) }); const G = glide(S), lips = []; S.traverse((o) => { if (o.morphTargetDictionary && /(lip|mouth|tongue|teeth)/i.test(o.name + ' ' + o.parent?.name)) lips.push(o) })
  // look＝[うなずき, 横, かしげ]。act(hand, k)＝手の動き（前の姿勢から約0.5秒でつなぐ）
  function pose({ t, k = 9, voice = REST, face = {}, look = [0, 0, 0], act }) {
    const put = () => { for (const [o, q] of bones) o.quaternion.copy(q); W.updateWorldMatrix(true, true) }; const turn = () => { b('head').rotation.x += look[0]; b('neck').rotation.y += look[1] * .3; b('head').rotation.y += look[1] * .7; b('head').rotation.z += look[2] }
    put(); if (act && k < .5) G.save(); turn(); S.updateMatrixWorld(true); const off = { left: 0, right: 0 }; if (act) { act((sd, ...x) => { off[sd] = 1; hand(sd, ...x) }, k, shape); if (k < .5) G.blend(smooth(k, 0, .5)) }
    em.resetValues(); const e = { ...base, blink: 0, ...face }; for (const q of VOW) e[q] = (voice.w[q] ?? 0) * .95; if (voice.amp > .03) e.press = 0; for (const [q, x] of Object.entries(e)) if (em.getExpression(q)) em.setValue(q, x); em.update(); { const q = act ? smooth(k, 0, .5) : 0; for (const [o, L, Q, D] of grips) { o.morphTargetInfluences[L] = o.morphTargetInfluences[D] = 1 - q * off.left;   /* 左手は「電話を持つ形」（seatDrape）も外す */ o.morphTargetInfluences[Q] = 1 - q * off.right } }
    if (voice.amp <= .03 && !face.keep) for (const o of lips) for (const q of ['notice', 'surprised', 'sad', 'angry', 'happy', 'worried', 'firm']) { const i = o.morphTargetDictionary[q]; if (i !== undefined && !(q === 'surprised' && face.gasp)) o.morphTargetInfluences[i] = 0 }
    group.updateMatrixWorld(true)
  }
  return { group, S, bone: b, pose, names: Object.keys(em.expressionMap ?? {}) }
}
