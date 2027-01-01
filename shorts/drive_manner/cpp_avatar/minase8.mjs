// 水無瀬 v8 の運転席の演技（使い方は minase.mjs と同じ。手は v7＝アニメ調。ユーザー決定・2026-12-27「新しい手で決定」）。
// 14〜16話は minase_driver.mjs（v6）のまま。使い方：const mi = await minase(car); mi.pose({ t, k, voice, face, look, right: 'cover' })
// right / left＝手の形の名前（open point peace fist cover wave soft）。書かない手はハンドルをにぎる。k＝その動きが始まってからの秒（0.5秒でなめらかにつなぐ）
import * as T from 'three'
import { minaseDriver } from './minase_driver.mjs'
import { applyLook } from './v8/look/look.mjs'
import { applyShape } from './v7hands/shapes.mjs'
import { reachHand } from './v7hands/performance.mjs'
import { wheelGoal } from './v7hands/grip.mjs'
import { fitBelt } from './fitted_belt.mjs'
// 顔の骨からの [横, 高さ, 前], 指の向き, 親指の向き（右手。左手は鏡写し）
const GOAL = { cheek: [.100, -.098, .094, [.20, 1, -.14], [.35, .1, -1]], cover: [.081, -.079, .148, [.665, .75, -.16], [-.72, .65, -.26]], soft: [.151, -.065, .177, [.12, .86, .39], [.05, .55, -1]], open: [.145, -.004, .107, [-.05, 1, -.13], [1, 0, -.15]], fist: [.136, .006, .128, [-.26, 1, -.12], [1, 0, .015]], point: [.139, -.009, .117, [.10, 1, -.09], [1, 0, .01]], peace: [.133, -.011, .120, [-.16, 1, -.21], [1, 0, .09]], wave: [.136, -.004, .104, [-.21, 1, -.12], [1, 0, .13]] }
export async function minase(car) {
  const d = await minaseDriver(car, globalThis.MINASE_V8 ?? './out/minase_v8.vrm'), W = car.getObjectByName('World'), spec = W.userData; W.updateWorldMatrix(true, true)
  const LK = applyLook(d.S).light, day = car.userData.minaseLight ?? {}; LK.uScene.value = day.scene ?? .20; LK.uRing.value = 1.4; LK.uBlush.value = 1.7; LK.uKeyC.value.set(...(day.key ?? [1.62, 1.33, 1.14])); LK.uAmb.value.set(...(day.amb ?? [.74, .62, .60])); const kd = new T.Vector3()
  d.S.traverse((o) => { if (o.isMesh) o.frustumCulled = false })
  // シートに髪や頭が入らないよう、体を少し前へ（car.userData.minaseForward＝m）。手はハンドルの上のまま
  const FW = car.userData.minaseForward ?? 0, WG = (sd) => { return wheelGoal(sd, spec) }
  const head = W.worldToLocal(d.bone('head').getWorldPosition(new T.Vector3())).sub(new T.Vector3(...spec.driver_hip))
  const goal = (sd, name, t) => { const m = sd === 'left' ? 1 : -1, [x, y, z, f, th] = GOAL[name], w = name === 'wave' ? Math.sin(t * 13) : 0, flip = (v) => [-m * v[0], v[1], v[2]]; return [[m * (x - .006 * w), head.y + y + .003 * w, head.z + z + (car.userData.minaseForward ?? 0)], name === 'cover' ? [.7 * m, -1, 1] : [.34 * m, -1, 1], flip(name === 'wave' ? [w * .25 - .09, 1, -.13] : f), flip(name === 'wave' ? [1, 0, .18 * w] : th)] }
  const pose = ({ t, right, left, ...o }) => { kd.set(-.55, .85, .9).transformDirection(W.matrixWorld); LK.uKeyD.value.copy(kd); LK.uTime.value = t; return d.pose({ t, ...o, act: (reach) => { for (const [sd, name] of [['right', right], ['left', left]]) { reachHand(d.bone, reach, sd, name ? goal(sd, name, t) : WG(sd)); applyShape(d.bone, sd, name === 'cheek' ? 'soft' : name ?? 'wheel') } } }) }
  pose({ t: 0 }); W.updateWorldMatrix(true, true); fitBelt(W, d.S, spec.driver_hip, d.group.children[1]); d.group.position.z += FW; d.group.updateMatrixWorld(true)
  return { ...d, pose, light: LK }
}
