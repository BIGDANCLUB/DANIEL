// すべらない歩き。足は着いた場所に固定し、体だけが前へ進む（2本の骨の逆算）。
// walker(root, bone) → step(d)：d = 歩いた距離(m)。root の +Z が進む向き。体の位置は呼ぶ側が d だけ進める。
import * as T from 'three'
const { sin, cos, PI, abs, sqrt, atan2, acos, max, min, floor } = Math, sm = (x) => { x = min(1, max(0, x)); return x * x * (3 - 2 * x) }
export function walker(root, bone, { stride = 1.32, on = .60 } = {}) {
  root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), at = (n) => bone(n).getWorldPosition(new T.Vector3()).applyMatrix4(inv)
  const legs = ['left', 'right'].map((s, i) => { const h = at(s + 'UpperLeg'), k = at(s + 'LowerLeg'), a = at(s + 'Foot'); return { s, o: i * .5, h, a: h.distanceTo(k), b: k.distanceTo(a), ankle: a.y } }), hips = bone('hips'), X = new T.Vector3(1, 0, 0), q = new T.Quaternion()
  const swing = (n, r) => bone(n).quaternion.premultiply(q.setFromAxisAngle(X, r))
  return { stride, step(d, amp = 1) {
    const p = d / stride * 2 * PI, drop = .034 * amp + .014 * amp * cos(2 * p + .5), y0 = hips.position.y; hips.position.y = y0 - drop
    for (const L of legs) {
      const c = d / stride + L.o, k = floor(c), f = c - k, half = stride * on / 2; let z, lift = 0, toe = 0           // z：腰から見た足首の前後
      if (f < on) { z = half - f * stride; toe = f < .10 ? -.30 * (1 - f / .10) : f > .44 ? .62 * sm((f - .44) / (on - .44)) : 0; lift = f > .44 ? .085 * sm((f - .44) / (on - .44)) : 0 }   // 着いている足（かかとから上がる）
      else { const u = (f - on) / (1 - on), g = sm(u); z = -half + 2 * half * g; lift = .085 * (1 - u) + .075 * sin(PI * min(1, u * 1.05)); lift = max(0, lift * (1 - sm((u - .7) / .3))); toe = .62 * (1 - sm(u / .45)) - .30 * sm((u - .6) / .4) }
      z *= amp; lift *= amp; toe *= amp; const h = L.h.y - drop - (L.ankle + lift), r = min(sqrt(z * z + h * h), L.a + L.b - .0008), A = acos(min(1, (L.a * L.a + r * r - L.b * L.b) / (2 * L.a * r))), K = PI - acos(max(-1, (L.a * L.a + L.b * L.b - r * r) / (2 * L.a * L.b)))
      const up = -atan2(z, h) - A; bone(L.s + 'UpperLeg').rotation.set(up, 0, 0); bone(L.s + 'LowerLeg').rotation.set(K, 0, 0); bone(L.s + 'Foot').rotation.set(-(up + K) + toe, 0, 0)
    }
    const s = sin(p + .55); swing('leftUpperArm', .40 * s * amp); swing('rightUpperArm', -.40 * s * amp); bone('spine').rotation.y += .03 * s * amp; bone('chest').rotation.y -= .08 * s * amp; bone('spine').rotation.x += .03 * amp; root.updateMatrixWorld(true)
  }, legs }
}
// 確かめ：着いている足首が、地面に対して何mm動くか
export function slipTest(w, speed = 1.35) { return w.stride / speed }
