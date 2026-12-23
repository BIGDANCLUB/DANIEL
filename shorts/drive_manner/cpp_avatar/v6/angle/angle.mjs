// 顔を見る角度で、水無瀬の顔の形を少し変える。正面と真横は①、斜めはかわいい顔（morph「slant」）。
// 毎コマ、ポーズを決めた後・描く前に slant(actor, headBone, camera) を呼ぶ。
import * as T from 'three'
const q = new T.Quaternion(), v = new T.Vector3(), h = new T.Vector3()
const step = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }
export const weight = (deg) => step(7, 24, Math.abs(deg)) * (1 - step(58, 80, Math.abs(deg)))
// 頭から見たカメラの向き（0 = 正面）
export function yaw(head, camera) {
  head.getWorldPosition(h); head.getWorldQuaternion(q)
  camera.getWorldPosition(v).sub(h).applyQuaternion(q.invert())
  return (Math.atan2(v.x, v.z) * 180) / Math.PI
}
export function set(actor, w) {
  actor.traverse((o) => { const i = o.morphTargetDictionary?.slant; if (i !== undefined) o.morphTargetInfluences[i] = w })
}
export function slant(actor, head, camera) { const w = weight(yaw(head, camera)); set(actor, w); return w }
