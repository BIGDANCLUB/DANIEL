// 完成のお披露目：顔 → 全身 → 網目（数つき）→ 網目の顔 → 表情 → 一周。 frame(i) で1コマ。
import * as T from 'three'
import { load, stage, finish } from './studio.mjs'
import { wire, parts } from './wire.mjs'
export const FPS = 30, SPIN = [['spinF', 7.2], ['spinB', 5.4], ['endF', 2.4]], CUTS = [['face', 3.2], ['body', 2.8], ['wbody', 3.6], ['wface', 2.8], ['smile', 1.5], ['surprise', 1.4], ['worry', 1.4], ['talk', 1.7], ['turn', 6.0], ['last', 2.4]], ALL = CUTS, TOTAL = CUTS.reduce((a, c) => a + c[1], 0)
const ss = (x, a, b) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }, mix = (a, b, k) => a + (b - a) * k, { sin, PI } = Math
export async function open({ file = '/cpp_avatar/out/minase_v8.vrm', w = 1080, h = 1920, ss: S = 1.5, spin }) {
  const CUTS = spin ? SPIN : ALL
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(w * S, h * S); r.shadowMap.enabled = true; r.shadowMap.type = T.VSMShadowMap; r.toneMapping = T.NoToneMapping
  const A = new T.Scene(), B = new T.Scene(); stage(A); stage(B, ['#7d93d0', '#2f4588']); const a = await load(r, file), b = await load(r, file, false); A.add(a.S); B.add(b.S); const num = parts(b.S).合計; wire(b.S, { width: 1.25 })
  const cam = new T.PerspectiveCamera(22, w / h, .05, 30), P = [a, b].map((m) => { const q = []; m.S.traverse((o) => { if (o.isBone) q.push([o, o.quaternion.clone()]) }); return { ...m, q, b: (k) => m.vrm.humanoid.getRawBoneNode(k) ?? m.S.getObjectByName(k), em: m.vrm.expressionManager } })
  const O = new OffscreenCanvas(w, h), X = O.getContext('2d')
  function pose(m, t, { turn = 0, look = [0, 0, 0], face = {}, sway = 1 }) {
    for (const [o, q] of m.q) o.quaternion.copy(q); const rot = (k, x, y, z) => { const o = m.b(k); if (o) { o.rotation.x += x; o.rotation.y += y; o.rotation.z += z } }, br = sin(t * 1.7)
    rot('leftUpperArm', .10, .10, -1.24 + .01 * br); rot('rightUpperArm', .10, -.10, 1.24 - .01 * br); rot('leftLowerArm', 0, -.22, 0); rot('rightLowerArm', 0, .22, 0); rot('leftHand', 0, 0, -.06); rot('rightHand', 0, 0, .06)
    for (const [i, n] of ['Index', 'Middle', 'Ring', 'Little'].entries()) for (const [j, p] of ['Proximal', 'Intermediate', 'Distal'].entries()) { const c = (.16 + .05 * i) * [1, 1.25, .8][j]; rot('left' + n + p, 0, 0, -c); rot('right' + n + p, 0, 0, c) }
    rot('chest', .012 * br, .02 * sin(t * .8), 0); rot('spine', 0, 0, .008 * sin(t * .9)); rot('neck', look[0] * .35, look[1] * .4, look[2] * .4); rot('head', look[0] * .65 + .008 * br, look[1] * .6, look[2] * .6)
    for (const [k, a, p] of [['HairNape', .018, 0], ['HairMid', .03, .6], ['HairEnds', .045, 1.2]]) rot(k, a * sway * sin(t * 1.6 - p), 0, a * .8 * sway * sin(t * 1.25 - p)); for (let i = 0; i < 8; i++) { rot('Skirt' + i, .012 * sway * sin(t * 1.5 + i), 0, .012 * sway * sin(t * 1.3 + i * .8)) } rot('leftPendant', .08 * sway * sin(t * 3.1), 0, .06 * sin(t * 2.7)); rot('rightPendant', .08 * sway * sin(t * 3.0 + .5), 0, .06 * sin(t * 2.6 + .4))
    m.S.rotation.y = turn; if (m.info.light) { m.info.light.uTime.value = t; m.info.light.uSway.value = sway } m.em.resetValues(); for (const [k, v] of Object.entries(face)) if (m.em.getExpression(k)) m.em.setValue(k, v); m.em.update(); m.S.updateMatrixWorld(true)
  }
  const at = (y, d, el = 0, fov = 22, x = 0) => { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.set(x, y + d * sin(el), d * Math.cos(el)); cam.lookAt(x, y, 0) }
  const label = (rows, k) => { X.save(); X.globalAlpha = k; X.textBaseline = 'middle'; rows.forEach(([n, t], i) => { const y = 1500 + i * 92; X.fillStyle = '#ffffffcc'; X.fillRect(96, y - 32, 5, 64); X.fillStyle = '#fff'; X.font = '600 58px "Noto Sans CJK JP", sans-serif'; X.fillText(n, 126, y); const W = X.measureText(n).width; X.font = '400 40px "Noto Sans CJK JP", sans-serif'; X.fillText(t, 126 + W + 20, y + 4) }); X.restore() }
  function draw(i) {
    const t = i / FPS; let u = t, n = 0; while (n < CUTS.length - 1 && u >= CUTS[n][1]) u -= CUTS[n++][1]; const [id, D] = CUTS[n], k = u / D, bl = (c) => { const x = Math.abs(u - c) / .10; return x < 1 ? 1 - x * x : 0 }; let m = P[0], sc = A, txt = null
    if (id === 'face') { pose(m, t, { turn: -.18 + .30 * k, look: [.10 * (1 - ss(u, .5, 1.3)), 0, .04], face: { blink: Math.max(1 - ss(u, .55, .95), bl(2.3)), smile: ss(u, 1.6, 2.2) * .9 } }); at(mix(1.505, 1.515, k), mix(.92, 1.05, k), .02) }
    if (id === 'body') { pose(m, t, { turn: mix(-.55, .25, ss(k, 0, 1)), look: [0, .10, 0], face: { smile: .5, blink: bl(1.6) } }); at(mix(.80, .83, k), mix(5.0, 4.7, k), .02) }
    if (id === 'wbody') { m = P[1]; sc = B; pose(m, t, { turn: .25 + 2.6 * k }); at(.80, 4.85, .04); const c = ss(u, .2, 1.2); txt = [[[Math.round(num.部品 * c).toLocaleString(), '部品'], [Math.round(num.四角 * c).toLocaleString(), '四角の面'], [Math.round(num.三角 * c).toLocaleString(), '三角の面']], ss(u, .1, .4)] }
    if (id === 'wface') { m = P[1]; sc = B; pose(m, t, { turn: mix(-.9, .5, ss(k, 0, 1)), face: { blink: bl(1.4) } }); at(1.51, 1.05, .05) }
    if (id === 'smile') { const e = ss(u, .1, .45); pose(m, t, { turn: .35, look: [-.03, -.12, .10 * e], face: { closedSmile: 0, openSmile: e * .85, smilingEyes: e } }); at(1.515, .98, .03) }
    if (id === 'surprise') { const e = ss(u, .1, .28); pose(m, t, { turn: -.35, look: [-.05 * e, .1, -.03], face: { surprised: e } }); at(1.515, .98, .02) }
    if (id === 'worry') { const e = ss(u, .1, .45); pose(m, t, { turn: .15, look: [.05 * e, .1 * e, -.08 * e], face: { worried: e, blink: bl(1.0) } }); at(1.515, .98, .02) }
    if (id === 'talk') { const v = Math.max(0, sin(u * 15)) * .7 * (1 - ss(u, 1.35, 1.6)), q = Math.max(0, sin(u * 9.5 + 1)) * .5; pose(m, t, { turn: -.65, look: [.03 * sin(u * 5), .28, .04], face: { aa: v, ou: q * (1 - v), happy: .35, blink: bl(.8) } }); at(1.515, .98, .03) }
    if (id === 'turn') { pose(m, t, { turn: 2 * PI * ss(k, -.05, 1.05), face: { smile: .5, blink: bl(1.0) + bl(5.2) }, sway: 1.5 }); at(.82, 4.7, .03) }
    if (id === 'spinF') { pose(m, t, { turn: 2 * PI * ss(k, -.12, 1.12), face: { smile: .55, blink: bl(.9) + bl(5.9) }, sway: 1.7 }); at(1.44, 1.72, .03) }
    if (id === 'spinB') { pose(m, t, { turn: 2 * PI * ss(k, -.12, 1.12), face: { smile: .5, blink: bl(.8) }, sway: 1.7 }); at(.82, 4.7, .03) }
    if (id === 'endF') { pose(m, t, { turn: mix(.30, -.22, ss(k, 0, 1)), look: [.02, -.06 * k, .08 * ss(u, .3, 1.0)], face: { smile: .5, openSmile: .5 * ss(u, .7, 1.2), blink: bl(.45) } }); at(1.505, mix(1.02, .94, k), .02) }
    if (id === 'last') { pose(m, t, { turn: .12 * (1 - ss(k, 0, 1)), look: [.02, 0, .08 * ss(u, .2, .9)], face: { closedSmile: ss(u, .5, .9) } }); at(mix(1.49, 1.51, k), mix(1.25, 1.12, k), .02) }
    r.render(sc, cam); X.drawImage(finish(r.domElement, w, h, sc === A ? .15 : .05), 0, 0); if (txt) label(...txt); return O
  }
  return { draw, num }
}
let L; export async function frames({ from, step, to, ...o }) { L ??= await open(o); const out = []; for (let i = from; i < to; i += step) out.push(i); globalThis.showOne = async (i) => { const b = await L.draw(i).convertToBlob({ type: 'image/jpeg', quality: .95 }); return new Promise((k) => { const f = new FileReader(); f.onload = () => k(f.result.split(',')[1]); f.readAsDataURL(b) }) }; return { list: out, num: L.num, total: Math.round((o.spin ? SPIN.reduce((a, c) => a + c[1], 0) : TOTAL) * FPS) } }
