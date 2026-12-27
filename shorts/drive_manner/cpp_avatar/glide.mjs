// 動きをなめらかにつなぐ道具。姿勢Aから姿勢Bへ、骨の向きを少しずつ変える（手や首が瞬間移動しない）。
import * as T from 'three'
export const smooth = (k, a = 0, b = .4) => { const u = Math.min(1, Math.max(0, (k - a) / (b - a))); return u * u * u * (u * (u * 6 - 15) + 10) }
export const nudge = (k) => k <= 0 ? 0 : k / .11 * Math.exp(1 - k / .11)          // うなずき：0から始まり、ふわっと戻る
export const mix = (a, b, q) => a.map((v, i) => v + (b[i] - v) * q)
export function glide(root) {
  const bones = []; root.traverse((o) => { if (o.isBone) bones.push([o, new T.Quaternion(), new T.Vector3()]) })
  return { save() { for (const [o, q, p] of bones) { q.copy(o.quaternion); p.copy(o.position) } }, blend(k) { for (const [o, q, p] of bones) { o.quaternion.copy(q.clone().slerp(o.quaternion, k)); o.position.lerpVectors(p, o.position, k) } root.updateMatrixWorld(true) } }
}
// 小物を手に持たせる：手から見た小物の位置を覚えて、手が動いたら一緒に動かす
export const grip = (hand, prop) => new T.Matrix4().copy(hand.matrixWorld).invert().multiply(prop.matrixWorld)
export function carry(hand, prop, rel) { new T.Matrix4().copy(prop.parent.matrixWorld).invert().multiply(hand.matrixWorld).multiply(rel).decompose(prop.position, prop.quaternion, prop.scale); prop.updateMatrixWorld(true) }
export function between(a, b, q) { const p = [a, b].map((m) => { const o = [new T.Vector3(), new T.Quaternion(), new T.Vector3()]; m.decompose(...o); return o }); return new T.Matrix4().compose(p[0][0].lerp(p[1][0], q), p[0][1].slerp(p[1][1], q), p[0][2]) }
