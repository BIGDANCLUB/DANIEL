// 一歩ずつ歩く：足は着いた場所から動かない。止まった姿勢から歩き出し、両足をそろえて止まる。
// plan(k, t0, D, v) … D＝進む距離（root の正面が＋。負なら後ろ歩き）。返す d＝体の位置、feet＝足首の前後と高さ
import * as T from 'three'
const { sin, cos, PI, abs, sqrt, atan2, acos, max, min, floor, round, sign } = Math, sm = (x) => { x = min(1, max(0, x)); return x * x * (3 - 2 * x) }, sm5 = (x) => { x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10) }
export function plan(k, t0, D, v, step = .60) {
  const A = abs(D), R = .30, Tm = A / v + R, N = max(2, round(A / step)), dt = Tm / (N + 1), q = min(Tm, max(0, k - t0)), r = R / Tm, u = q / Tm
  const f = u < r ? u * u / (2 * r) : u > 1 - r ? 1 - r - (1 - u) * (1 - u) / (2 * r) : u - r / 2, d = D * f / (1 - r), p = (j) => j < 1 ? 0 : D * min(j, N) / N
  const J = min(N + 1, floor(q / dt) + 1), w = q >= Tm ? 1 : q / dt - (J - 1), foot = (odd) => { const mine = (J % 2 === 1) === odd; if (mine) { const a = p(J - 2), b = p(J), e = sm5(w); return { z: a + (b - a) * e, lift: abs(b - a) > .01 ? sin(PI * w) ** 1.5 : 0, w, len: abs(b - a), on: true } } const last = p(J - 1); return { z: last, lift: 0, w: 0, len: 0, on: false } }
  const env = sm(min(u, 1 - u) / .16); return { d, feet: { right: foot(true), left: foot(false) }, phase: PI * q / dt, env, moving: q > 0 && q < Tm, end: t0 + Tm, dir: sign(D) }
}
export function legs(root, bone) {
  root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), at = (n) => bone(n).getWorldPosition(new T.Vector3()).applyMatrix4(inv), L = ['left', 'right'].map((s) => { const h = at(s + 'UpperLeg'), k = at(s + 'LowerLeg'), a = at(s + 'Foot'); return { s, h, a: h.distanceTo(k), b: k.distanceTo(a), ankle: a.y } }), hips = bone('hips'), X = new T.Vector3(1, 0, 0), q = new T.Quaternion(), swing = (n, r) => bone(n).quaternion.premultiply(q.setFromAxisAngle(X, r))
  return { step(P, { arms = 1, height = 1 } = {}) {
    if (!P.moving) return; const drop = P.env * (.030 + .010 * cos(2 * P.phase)); hips.position.y -= drop
    for (const l of L) {
      const f = P.feet[l.s]; let z = f.z - P.d, lift = 0, toe = 0
      if (f.on && f.len > .01) { const g = min(1, f.len / .9); lift = .105 * height * f.lift * g; toe = P.dir * g * (.50 * sin(PI * min(1, f.w * 1.35)) * (1 - f.w) - .22 * sm((f.w - .55) / .3) * (1 - sm((f.w - .88) / .12))) }
      const back = sm((-P.dir * z - .16) / .30) * P.env; if (!f.on) { lift += .055 * back; toe += .42 * back * P.dir }
      const h = l.h.y - drop - (l.ankle + lift), r = min(sqrt(z * z + h * h), l.a + l.b - .0006), A = acos(min(1, (l.a * l.a + r * r - l.b * l.b) / (2 * l.a * r))), K = PI - acos(max(-1, (l.a * l.a + l.b * l.b - r * r) / (2 * l.a * l.b))), up = -atan2(z, h) - A
      bone(l.s + 'UpperLeg').rotation.set(up, 0, 0); bone(l.s + 'LowerLeg').rotation.set(K, 0, 0); bone(l.s + 'Foot').rotation.set(-(up + K) + toe, 0, 0)
    }
    const s = sin(P.phase) * P.env * P.dir; if (arms) { swing('leftUpperArm', -.34 * s * arms); swing('rightUpperArm', .34 * s * arms) } bone('spine').rotation.y += .04 * s; bone('chest').rotation.y -= .08 * s; bone('spine').rotation.x += .03 * P.env * P.dir; root.updateMatrixWorld(true)
  },
  // その場で向きを変える時の、小さな足ぶみ。q＝0〜1
  turn(q) { if (q <= 0 || q >= 1) return; const n = 2, w = q * n, i = floor(w), u = w - i, l = L[i % 2], lift = .055 * sin(PI * u) ** 1.4, h = l.h.y - (l.ankle + lift), r = min(h, l.a + l.b - .0006), A = acos(min(1, (l.a * l.a + r * r - l.b * l.b) / (2 * l.a * r))), K = PI - acos(max(-1, (l.a * l.a + l.b * l.b - r * r) / (2 * l.a * l.b))); bone(l.s + 'UpperLeg').rotation.set(-A, 0, 0); bone(l.s + 'LowerLeg').rotation.set(K, 0, 0); bone(l.s + 'Foot').rotation.set(A - K + .25 * sin(PI * u), 0, 0); root.updateMatrixWorld(true) } }
}
