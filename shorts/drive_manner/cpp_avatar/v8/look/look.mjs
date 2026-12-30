// 水無瀬 v8 の見え方（参考動画の画風：青紫の影・赤みのにじむ境目・束ごとの髪のつや・筆で描いたような目・少し本物寄りの布）。
// applyLook(root, { outline }) … GLB / VRM の材質を、名前（SPEC.md）で見分けて入れかえる。骨・表情・影・霧・ライトはそのまま使える。
import * as T from 'three'
const C = (h) => new T.Color(h)
// lit＝明るい側の境目 [始まり, 終わり]、bleed＝境目ににじむ色、shade＝影の色みの倍率、rim＝ふちの光、spec＝つやの強さ
export const STYLE = {
  Skin: { kind: 0, tint: [1.0, .82, .735], body: 1, lit: [-.16, .40], bleed: [.28, .07, .03], shade: [1.0, .84, .84], rim: .04, rough: .66, spec: .08, line: '#a8584f', w: 1 },
  FaceSkin: { kind: 0, tint: [1.0, .82, .735], face: 1, lit: [-.30, .30], bleed: [.22, .07, .03], shade: [1.0, .85, .84], rim: .03, rough: .75, spec: .03, line: '#a8584f', w: .8, round: .5 },
  Nail: { kind: 0, lit: [-.2, .3], bleed: [.1, .02, .02], shade: [.9, .82, .98], rim: .1, rough: .3, spec: .5 },
  MouthIn: { kind: 3, glow: .35 }, Tongue: { kind: 0, lit: [-.4, .5], bleed: [.1, 0, 0], shade: [.9, .8, .9], rim: 0, rough: .35, spec: .5 }, Teeth: { kind: 3, glow: .55 },
  EyeWhite: { kind: 3, glow: .42 }, Iris: { kind: 4, glow: .75 }, EyeShine: { kind: 5 }, Lash: { kind: 3, glow: .5 }, Brow: { kind: 3, glow: .5 }, LidLine: { kind: 3, glow: .5 },
  Hair: { kind: 1, lit: [-.25, .55], bleed: [.02, .01, .05], shade: [.90, .84, 1.0], rim: .07, rough: .60, spec: .05, line: '#0c0a12', w: .45 },
  HairInner: { kind: 1, lit: [-.2, .6], bleed: [0, 0, 0], shade: [.7, .68, 1], rim: .05, rough: .7, spec: .25, line: '#0c0a12', w: .5 },
  Knit: { kind: 2, lit: [-.12, .62], bleed: [.07, 0, .01], shade: [.80, .68, 1.0], rim: .12, rough: .82, spec: .5, line: '#3d0b16', w: .9 },
  Trim: { kind: 2, lit: [-.12, .42], bleed: [0, 0, .02], shade: [.80, .80, 1.1], rim: .20, rough: .75, spec: .6, line: '#0b0f22', w: .8 },
  Skirt: { kind: 2, lit: [-.05, .85], bleed: [0, 0, .02], shade: [.70, .72, 1.08], rim: .12, rough: .7, spec: .6, line: '#0b0f22', w: 1 },
  SkirtInner: { kind: 2, lit: [0, .7], bleed: [0, 0, 0], shade: [.7, .7, 1], rim: 0, rough: .9, spec: .2 },
  Belt: { kind: 2, lit: [-.1, .4], bleed: [0, 0, .01], shade: [.8, .8, 1.1], rim: .15, rough: .42, spec: 1, line: '#0b0f22', w: .8 },
  Leather: { kind: 2, lit: [-.1, .4], bleed: [.02, .01, 0], shade: [.8, .76, 1], rim: .18, rough: .4, spec: 1, line: '#1c0f0a', w: 1 }, Sole: { kind: 2, lit: [-.1, .4], bleed: [0, 0, 0], shade: [.8, .78, 1], rim: .1, rough: .7, spec: .5, line: '#140a07', w: .8 },
  Metal: { kind: 6, rough: .26, line: '#4a3110', w: .6 }, Gem: { kind: 7, rough: .08, line: '#0c1c4a', w: .5 },
}
const OLD = [[/Face$|Ears/, 'FaceSkin'], [/underlayer/, 'HairInner'], [/Hair|Fringe/, 'Hair'], [/Neck|Legs/, 'Skin'], [/knit|High/, 'Knit'], [/piping/, 'Trim'], [/skirt/i, 'Skirt'], [/Buckle/, 'Metal'], [/belt/i, 'Belt'], [/boot/, 'Leather'], [/Sclera/, 'EyeWhite'], [/Iris/, 'Iris'], [/eyelid/, 'Lash'], [/Brow/, 'Brow'], [/Lips/, 'FaceSkin'], [/drops/, 'Gem']]
export const styleName = (mesh, mat) => { const n = (mat.name || '').replace(/[._ ].*$/, ''); if (STYLE[n]) return n; const s = mesh.name + ' ' + (mesh.parent?.name ?? ''); return OLD.find(([r]) => r.test(s.replace(/_/g, ' ')))?.[1] }
// 顔用の光：車の中など、場面の光が届かない所で使う。scene＝場面の光を残す割合、dir＝世界での光の向き、key＝光の色、amb＝影の側の色
export const LIGHT = () => ({ uScene: { value: 1 }, uKeyD: { value: new T.Vector3(-.4, .75, .8) }, uKeyC: { value: new T.Color(0, 0, 0) }, uAmb: { value: new T.Color(0, 0, 0) }, uTime: { value: 0 }, uSway: { value: 1 }, uRing: { value: 1 }, uBlush: { value: 1 } })
// 毛束の向き（UV の V の向き）を頂点ごとに持たせる
function strands(g) {
  if (g.attributes.aT || !g.attributes.uv) return; const P = g.attributes.position, U = g.attributes.uv, I = g.index, N = g.attributes.normal, A = new Float32Array(P.count * 3), p = [0, 1, 2].map(() => new T.Vector3()), e1 = new T.Vector3(), e2 = new T.Vector3()
  for (let i = 0; i < (I ? I.count : P.count); i += 3) {
    const v = [0, 1, 2].map((k) => I ? I.getX(i + k) : i + k); v.forEach((q, k) => p[k].fromBufferAttribute(P, q)); e1.subVectors(p[1], p[0]); e2.subVectors(p[2], p[0])
    const a = U.getX(v[1]) - U.getX(v[0]), b = U.getY(v[1]) - U.getY(v[0]), c = U.getX(v[2]) - U.getX(v[0]), d = U.getY(v[2]) - U.getY(v[0]), D = a * d - b * c; if (Math.abs(D) < 1e-12) continue
    const t = e2.multiplyScalar(a).addScaledVector(e1, -c).multiplyScalar(Math.sign(D)); for (const q of v) { A[q * 3] += t.x; A[q * 3 + 1] += t.y; A[q * 3 + 2] += t.z }
  }
  const t = e1, n = e2; for (let i = 0; i < P.count; i++) { t.fromArray(A, i * 3); n.fromBufferAttribute(N, i); t.addScaledVector(n, -t.dot(n)); if (t.lengthSq() < 1e-16) t.set(0, -1, 0); t.normalize().toArray(A, i * 3) }
  g.setAttribute('aT', new T.BufferAttribute(A, 3))
  // 束ごとの幅（m）と、束ごとの乱数。細い筋を、どの束でも同じ太さで入れるため
  const m = new Map(), id = new Int32Array(P.count); for (let i = 0; i < P.count; i++) { const k = [P.getX(i), P.getY(i), P.getZ(i)].map((v) => Math.round(v * 2e5)).join(); if (!m.has(k)) m.set(k, m.size); id[i] = m.get(k) }
  const f = Int32Array.from({ length: m.size }, (_, i) => i), root = (x) => { while (f[x] !== x) x = f[x] = f[f[x]]; return x }, n3 = I ? I.count : P.count, at = (i) => I ? I.getX(i) : i; for (let i = 0; i < n3; i += 3) { const a = root(id[at(i)]), b = root(id[at(i + 1)]); f[b] = a; f[root(id[at(i + 2)])] = a }
  const W = new Map(), a = new T.Vector3(), b = new T.Vector3(); for (let i = 0; i < n3; i++) { const p0 = at(i), p1 = at(i % 3 === 2 ? i - 2 : i + 1), du = Math.abs(U.getX(p0) - U.getX(p1)), dv = Math.abs(U.getY(p0) - U.getY(p1)); if (du < .02 || dv > .02) continue; const w = a.fromBufferAttribute(P, p0).distanceTo(b.fromBufferAttribute(P, p1)) / du, r = root(id[p0]); (W.get(r) ?? W.set(r, []).get(r)).push(w) }
  const L = new Float32Array(P.count * 2), V = new Map(); for (const [r, w] of W) { w.sort((x, y) => x - y); V.set(r, Math.min(.12, w[Math.floor(w.length * .85)])) } for (let i = 0; i < P.count; i++) { const r = root(id[i]); L[i * 2] = V.get(r) ?? .02; L[i * 2 + 1] = (Math.sin(r * 12.9898) * 43758.5453 % 1 + 1) % 1 } g.setAttribute('aL', new T.BufferAttribute(L, 2))
}
// 顔の光は、細かい凹凸をひろわないよう、丸い球の向きに寄せる
function round(g, k) {
  if (g.userData.round) return; g.userData.round = 1; g.computeBoundingBox(); const b = g.boundingBox, c = b.getCenter(new T.Vector3()); c.z = b.min.z * .6 + b.max.z * .4; const P = g.attributes.position, N = g.attributes.normal, p = new T.Vector3(), n = new T.Vector3()
  for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i).sub(c); const f = T.MathUtils.smoothstep(p.z, 0, .05) * T.MathUtils.smoothstep(p.y, -.115, -.05) * k; p.y *= .55; p.normalize(); n.fromBufferAttribute(N, i).multiplyScalar(1 - f).addScaledVector(p, f).normalize(); N.setXYZ(i, n.x, n.y, n.z) } N.needsUpdate = true
}
// 髪の光は、束ごとの丸みではなく、頭全体の丸み（下は背中側の円柱）で受ける。大きくなめらかな面に見える
export const SMOOTH = { hair: .72 }
function sleek(g, k) {
  if (g.userData.sleek) return; g.userData.sleek = 1; const P = g.attributes.position, N = g.attributes.normal, p = new T.Vector3(), n = new T.Vector3()
  for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i); n.fromBufferAttribute(N, i); const y = p.y; p.sub(p.set(p.x, y, p.z).clone().set(0, Math.min(y, 1.545), -.012)); if (y < 1.545) p.y = 0; p.z *= 1.05; p.normalize(); const f = k * (n.dot(p) > -.15 ? 1 : 0); n.multiplyScalar(1 - f).addScaledVector(p, f).normalize(); N.setXYZ(i, n.x, n.y, n.z) } N.needsUpdate = true
}
const PARS = /* glsl */`
uniform vec3 uBleed, uShade; uniform vec2 uLit; uniform float uRim, uSpec, uGlow, uScene; uniform vec3 uKeyD, uKeyC, uAmb;
#ifdef HAIR
varying vec3 vT;
float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }
varying vec2 vL; varying float vPy;
// 細い筋：太さ 4mm・1.3mm・0.45mm・0.2mm の重なり。遠くでちらつかないよう、細かい物から消す
float vn(float x) { float f = fract(x); f = f * f * (3. - 2. * f); return mix(h1(floor(x)), h1(floor(x) + 1.), f); }
vec2 fine(vec2 uv, float bend) { float x = (uv.x + bend) * vL.x, a = 0., w = 0., g = 0.; float s[4]; s[0] = 250.; s[1] = 760.; s[2] = 2200.; s[3] = 5000.; float k[4]; k[0] = .34; k[1] = .30; k[2] = .24; k[3] = .18; for (int i = 0; i < 4; i++) { float c = x * s[i] + vL.y * 91. * float(i + 1), q = k[i] * (1. - smoothstep(.35, .9, fwidth(c))), n = vn(c); a += q * n; w += k[i]; g += q * pow(n, 7.); } return vec2(a / w, g / w); }
#endif
void RE_Direct_Anime(const in IncidentLight l, const in vec3 gp, const in vec3 N, const in vec3 V, const in vec3 cn, const in PhysicalMaterial m, inout ReflectedLight r) {
  float d = dot(N, l.direction), k = smoothstep(uLit.x, uLit.y, d), b = exp(-pow((d - uLit.x * .5 - uLit.y * .5) / .2, 2.)); vec3 H = normalize(l.direction + V);
  r.directDiffuse += l.color * RECIPROCAL_PI * m.diffuseColor * (vec3(k) + uBleed * b);
#ifdef HAIR
  vec2 fn = fine(vUvH, .02 * sin(vUvH.y * 5. + vL.y * 6.)); float s = fn.x, sh = (s - .45) * .42; vec3 t = normalize(vT); vec3 t1 = normalize(t + N * (sh * .8 - .02)), t2 = normalize(t + N * (sh + .22));
  float a1 = dot(t1, H), a2 = dot(t2, H), f = smoothstep(-.35, .5, d);
  float q1 = pow(sqrt(max(0., 1. - a1 * a1)), 150.), q2 = pow(sqrt(max(0., 1. - a2 * a2)), 14.);
  r.directSpecular += l.color * RECIPROCAL_PI * uSpec * f * (q1 * vec3(.92, .88, 1.16) * (.10 + 1.0 * s + 1.7 * fn.y) + q2 * vec3(.062, .052, .088) * (.15 + 1.5 * s + 1.6 * fn.y));
#else
  float nl = saturate(d); r.directSpecular += uSpec * nl * l.color * BRDF_GGX(l.direction, V, N, m);
#endif
}
`
// 毛先のさらさらしたゆれ：根もとは動かず、場所だけで決まる（となりの束とずれて、すき間が開かないように）
// 前髪の質感（ユーザーの見本「前髪の質感だけ添付がいい」・2026-12-31）：毛先へ向かって、まゆと肌がすけて見える。色は赤みのない黒、光の帯は細い筋のにじみ
const SHEER = `float sheer(vec3 p, vec2 u, float r) { return smoothstep(.64 + .14 * r, .96, u.y) * smoothstep(.034, .062, p.z) * smoothstep(1.553, 1.532, p.y) * smoothstep(.0745, .0600, abs(p.x)); }`
const SWAY = 'uniform float uTime, uSway; vec3 sway(vec3 p, vec2 u, float r) { float a = u.y * u.y * mix(.0022, .0130, smoothstep(1.46, 1.12, p.y)) * uSway, t = uTime, w = atan(p.x, -p.z - .02); return a * vec3(sin(t * 1.45 + w * 1.6 - u.y * 2.4) + .35 * sin(t * 3.1 + w * 3.), .0, .8 * sin(t * 1.15 + w * 1.9 - u.y * 2.)); }'
export function material(name, src, env, light, silk = 0) {      // silk 1＝帯と色だけ、2＝前髪（毛先がすける）
  const s = STYLE[name]; if (s.kind === 5) { const m = new T.MeshBasicMaterial({ color: '#ffffff', toneMapped: false }); m.name = name; return m }
  const m = new T.MeshStandardMaterial({ name, map: src.map ?? null, normalMap: src.normalMap ?? null, normalScale: src.normalScale?.clone?.() ?? new T.Vector2(1, 1), roughnessMap: src.roughnessMap ?? null, color: src.color?.clone?.() ?? C('#fff'), roughness: src.roughnessMap ? 1 : s.rough ?? .6, metalness: s.kind === 6 ? 1 : 0, side: /Inner|Skirt|Hair/.test(name) ? T.DoubleSide : T.FrontSide, transparent: !!src.transparent, alphaTest: src.alphaTest ?? 0 })
  if (src.transparent) m.depthWrite = src.depthWrite ?? false; m.vertexColors = false
  if (s.kind === 6 || s.kind === 7) { m.envMap = env; m.envMapIntensity = s.kind === 6 ? 1.6 : 1.5 } else { m.envMap = env; m.envMapIntensity = 0 }
  if (s.kind === 7) m.metalness = .35
  const hair = s.kind === 1, U = m.userData.u = { uBleed: { value: new T.Vector3(...(s.bleed ?? [0, 0, 0])) }, uShade: { value: new T.Vector3(...(s.shade ?? [1, 1, 1])) }, uLit: { value: new T.Vector2(...(s.lit ?? [-.1, .4])) }, uRim: { value: s.rim ?? 0 }, uSpec: { value: s.spec ?? 1 }, uGlow: { value: s.glow ?? 0 }, uTint: { value: new T.Vector3(...(s.tint ?? [1, 1, 1])) } }
  if (hair) m.defines = { ...m.defines, HAIR: 1, ...(silk ? { SILK: 1 } : {}), ...(silk === 2 ? { SHEERTIP: 1 } : {}) }; if (silk === 2) { m.transparent = true; m.depthWrite = true } if (s.face) m.defines = { ...m.defines, FACE: 1 }; if (s.body) m.defines = { ...m.defines, BODY: 1 }
  m.onBeforeCompile = (o) => {
    Object.assign(o.uniforms, U, light)
    o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aC; varying vec4 vC; varying float vRnd; varying vec2 vUvH; varying vec3 vP0;\n#ifdef HAIR\nattribute vec3 aT; varying vec3 vT; attribute vec2 aL; varying vec2 vL; varying float vPy;\n' + SWAY + '\n#endif')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef HAIR\ntransformed += sway(position, uv, aL.y);\n#endif')
      .replace('#include <skinnormal_vertex>', '#include <skinnormal_vertex>\nvC = aC; vRnd = aC.b; vUvH = uv; vP0 = position;\n#ifdef HAIR\nvL = aL; vPy = position.y; vec3 tt = aT;\n#ifdef USE_SKINNING\ntt = (skinMatrix * vec4(tt, 0.)).xyz;\n#endif\nvT = normalize(normalMatrix * tt);\n#endif')
    o.fragmentShader = o.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vC; varying float vRnd; varying vec2 vUvH; varying vec3 vP0; uniform vec3 uTint; uniform float uRing, uBlush; float tri(float x) { return abs(fract(x) * 2. - 1.); }')
      .replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + PARS + (s.kind < 3 ? '#undef RE_Direct\n#define RE_Direct RE_Direct_Anime' : ''))
      .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\nreflectedLight.directDiffuse *= uScene; reflectedLight.directSpecular *= uScene; irradiance = irradiance * uScene + uAmb;\nif (uKeyC.g > 0.) { IncidentLight kl; kl.color = uKeyC; kl.direction = normalize((viewMatrix * vec4(uKeyD, 0.)).xyz); kl.visible = true; RE_Direct(kl, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight); }')
      .replace('#include <aomap_fragment>', `
  { float ao = mix(1., vC.r, .85); vec3 V = normalize(vViewPosition); float fr = pow(1. - saturate(abs(dot(normal, V))), 3.2);
#ifdef HAIR
    float ring = 0.; vec2 fn = fine(vUvH, .02 * sin(vUvH.y * 5. + vL.y * 6.)); vec3 hue = mix(vec3(.62, .62, .74), vec3(1.10, 1.00, 1.14), smoothstep(.0, 1., vUvH.y)) * (.76 + .40 * fn.x + .24 * fn.y) * (.72 + .50 * vL.y);
    float edge = smoothstep(0., .05, min(vUvH.x, 1. - vUvH.x)); hue *= mix(.72, 1., edge);
    float tip = smoothstep(.52, 1., vUvH.y) * smoothstep(.035, .070, vP0.z) * smoothstep(1.470, 1.490, vP0.y);      // 前髪の毛先は、赤みのある茶色に透ける
#ifdef SILK
    hue = mix(hue, vec3(dot(hue, vec3(.333))) * vec3(.93, .92, 1.10), .75); hue *= mix(1., 1.35, tip) * (.80 + .40 * smoothstep(.25, .75, fn.x)) * mix(.38, 1., smoothstep(.0, .12, min(vUvH.x, 1. - vUvH.x)));      // 束のさかいに、濃い線
#else
    hue = mix(hue, hue * vec3(3.4, 2.15, 1.95) + vec3(.55, .16, .10), tip * .80);
#endif
    reflectedLight.directDiffuse *= hue; reflectedLight.indirectDiffuse *= hue;
#endif
#ifdef FACE
    { vec2 q = vec2((abs(vP0.x) - .045) / .0185, (vP0.y - 1.4712) / .0115); float bl = exp(-dot(q, q)) * smoothstep(.02, .05, vP0.z); vec2 k = vec2(vP0.x / .0075, (vP0.y - 1.4707) / .006); bl = max(bl, .55 * exp(-dot(k, k)) * smoothstep(.088, .100, vP0.z)); bl = max(bl, .55 * smoothstep(.074, .084, abs(vP0.x))); vec3 rose = mix(vec3(1.), vec3(1.0, .56, .50), min(.95, .54 * uBlush * bl)); reflectedLight.directDiffuse *= rose; reflectedLight.indirectDiffuse *= rose;
      // くちびる（基準の形での場所で塗るので、口が動いてもついてくる）：上は少し濃く、下はふっくら、小さなつや、下の影、口角
      if (vP0.z > .06 && abs(vP0.x) < .022 && vP0.y < 1.461 && vP0.y > 1.426) { float x = vP0.x, u = abs(x) / .0126, d = vP0.y - (1.4465 + .0013 * u * u), inx = 1. - smoothstep(.82, 1.02, u);
        float hu = .0033 * (1. - pow(min(u, 1.), 1.7)) * (1. - .24 * exp(-x * x / .0000050)) + .0003, hl = .0042 * pow(max(0., 1. - u * u * 1.12), .8) + .0002, up = smoothstep(hu, hu * .55, d) * smoothstep(-.0004, .0002, d) * inx, lo = smoothstep(hl, hl * .50, -d) * smoothstep(.0004, -.0002, d) * inx;
        vec3 lip = mix(vec3(1.), vec3(.95, .53, .49), up * .70) * mix(vec3(1.), mix(vec3(.98, .40, .36), vec3(1.0, .60, .54), smoothstep(0., .0036, -d)), lo * .90);
        vec2 s1 = vec2((x + .0012) / .00100, (d + .0022) / .00052), s2 = vec2((x - .0018) / .00085, (d + .00215) / .00046), sh = vec2(x / .0066, (d + .0074) / .0015), co = vec2((abs(x) - .0121) / .0012, (d - .20 * (abs(x) - .0121)) / .00045);
        lip *= mix(vec3(1.), vec3(.90, .74, .71), .75 * exp(-dot(sh, sh))) * mix(vec3(1.), vec3(.34, .18, .18), .62 * exp(-dot(co, co))); reflectedLight.directDiffuse *= lip; reflectedLight.indirectDiffuse *= lip; reflectedLight.directSpecular += vec3(1., .90, .87) * uBlush * .42 * (exp(-dot(s1, s1)) + .8 * exp(-dot(s2, s2))); }
      { float ny = (vP0.y - 1.4782) / .0056, nx = (vP0.x - .0022 - .0008 * ny) / (.00155 * max(.05, 1. - ny * ny)); if (abs(ny) < 1. && vP0.z > .085) reflectedLight.directSpecular += vec3(1., .95, .90) * uBlush * .20 * (1. - smoothstep(.65, 1.15, abs(nx))); }
      { vec2 e = vec2((abs(vP0.x) - .0595) / .0085, (vP0.y - 1.4915) / .0060); vec3 k3 = mix(vec3(1.), vec3(1., .72, .68), .42 * exp(-dot(e, e)) * smoothstep(.02, .05, vP0.z)); reflectedLight.directDiffuse *= k3; reflectedLight.indirectDiffuse *= k3; } }
#endif
#ifdef BODY
    // 鎖骨と、その上下のくぼみ（ユーザー「参考元みたいに首周りの鎖骨などの表現を少し強めて」・2026-12-30）
    if (vP0.y > 1.27 && abs(vP0.x) < .17) { float ax = abs(vP0.x), t = (ax - .048) / .062, d = vP0.y - (1.3215 + .0185 * t + .0016 * sin(t * 6.283)), fr0 = smoothstep(-.024, .002, vP0.z), out0 = 1. - smoothstep(.45, 1.05, t);
      float ln = exp(-pow(d / (.00075 + .0009 * max(0., t)), 2.)) * .58 * (1. - smoothstep(.20, .95, t)), un = exp(-pow((d + .0048) / .0052, 2.)) * .34 * out0, up = exp(-pow((d - .0125) / .0072, 2.)) * .60 * (1. - smoothstep(.20, .90, t)), ho = exp(-pow((d - .0026) / .0027, 2.)) * out0;
      vec3 k = mix(vec3(1.), vec3(.76, .48, .42), ln * fr0) * mix(vec3(1.), vec3(.91, .72, .66), min(1., un + up) * fr0); reflectedLight.directDiffuse *= k; reflectedLight.indirectDiffuse *= k; reflectedLight.directSpecular += vec3(1., .88, .80) * .040 * uBlush * ho * fr0; }
#endif
#ifdef FACE
    if (vP0.y < 1.434 && vP0.z < .060) { float d = abs(vP0.x) - (.0085 + max(0., vP0.y - 1.375) * .36), m = smoothstep(.006, .020, vP0.z) * (1. - smoothstep(1.418, 1.434, vP0.y)); vec3 k = mix(vec3(1.), vec3(.74, .47, .42), exp(-pow(d / .0011, 2.)) * .10 * m) * mix(vec3(1.), vec3(.90, .72, .68), exp(-pow((d - .004) / .0055, 2.)) * .28 * m); reflectedLight.directDiffuse *= k; reflectedLight.indirectDiffuse *= k; }
#endif
    reflectedLight.directDiffuse *= uTint; reflectedLight.indirectDiffuse *= uTint;
    vec3 aoc = ${s.kind === 0 ? 'mix(vec3(.66, .44, .47), vec3(1.), ao)' : 'vec3(ao)'};
    reflectedLight.indirectDiffuse *= uShade * aoc; reflectedLight.directDiffuse *= ${s.kind === 0 ? 'mix(vec3(.42, .22, .24), vec3(1.), ao)' : 'mix(aoc, vec3(1.), .45)'}; reflectedLight.directSpecular *= ao;
#ifdef HAIR
    vec3 gn = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); float face = abs(dot(gn, V)); fr = pow(1. - face, 3.2) * edge; {   // 光の帯（動画の、ギザギザした紫の輪）：頭のまわりの角度で上下のふちをきざむ
      float an = atan(vP0.x, vP0.z + .012), ry = vP0.y - (1.6035 - .26 * max(0., .075 - vP0.z)), lo = .0045 + .0075 * tri(an * 11. + .6 * sin(an * 5.)) + .0040 * tri(an * 27. + 1.3), hi = .0050 + .0030 * tri(an * 17. + .4);
      ring = smoothstep(-lo - .0012, -lo + .0012, ry) * (1. - smoothstep(hi - .0015, hi + .0025, ry)) * (.45 + .55 * smoothstep(.15, .55, fn.x)) * edge * smoothstep(.30, .70, dot(normal, V)) * smoothstep(-.050, .0, vP0.z);
#ifdef SILK
      { float a1 = vn(an * 26.), a2 = vn(an * 75. + 7.), a3 = vn(an * 230. + 3.), l2 = .0026 + .0072 * a1 + .0050 * a2, h2 = .0020 + .0038 * vn(an * 40. + 11.) + .0030 * a2; ring = smoothstep(-l2 - .0055, -l2 + .0030, ry) * (1. - smoothstep(h2 - .0030, h2 + .0050, ry)) * (.18 + .82 * smoothstep(.22, .78, .55 * a3 + .45 * fn.x)) * (.55 + .45 * a1) * smoothstep(.20, .65, dot(normal, V)) * smoothstep(-.050, .0, vP0.z) * 1.25; }
#endif
      } reflectedLight.directSpecular *= mix(.35, 1., edge) * smoothstep(-.25, .45, dot(normal, V)) * mix(.38, 1., smoothstep(1.40, 1.52, vPy));
#endif
    reflectedLight.directSpecular += uRim * fr * vec3(.80, .86, 1.) * (.45 + .55 * saturate(normal.y * .6 + .5)) * ao;
#ifdef HAIR
    #ifdef SILK
    reflectedLight.directSpecular *= .62; reflectedLight.directSpecular += ring * uRing * vec3(.047, .038, .092);
#else
    reflectedLight.directSpecular += ring * uRing * vec3(.046, .036, .072);
#endif
#endif
  }
  ${s.kind === 3 || s.kind === 4 ? 'reflectedLight.directDiffuse = diffuseColor.rgb * uGlow * vec3(1., .985, .99) + reflectedLight.directDiffuse * .35; reflectedLight.indirectDiffuse *= .35; reflectedLight.directSpecular *= 0.;' : ''}
  ${s.kind === 7 ? 'reflectedLight.directDiffuse += diffuseColor.rgb * .35;' : ''}`)
  }
  if (silk === 2) { const f0 = m.onBeforeCompile; m.onBeforeCompile = (o) => { f0(o); o.fragmentShader = o.fragmentShader.replace('float tri(float x)', SHEER + ' float tri(float x)').replace('#include <opaque_fragment>', 'diffuseColor.a *= 1. - .52 * sheer(vP0, vUvH, vL.y) * (.58 + .42 * smoothstep(.0, .13, min(vUvH.x, 1. - vUvH.x))) * (.80 + .40 * fine(vUvH, 0.).x);\n#include <opaque_fragment>') } }
  m.customProgramCacheKey = () => 'v8' + s.kind + 's' + silk + (hair ? 'h' : '') + (s.face ? 'f' : '') + (s.body ? 'b' : ''); return m
}
function chin(g) { if (g.userData.chin) return; g.userData.chin = 1; const P = g.attributes.position, c = g.attributes.aC, N = g.attributes.normal; for (let i = 0; i < P.count; i++) { const f = T.MathUtils.smoothstep(P.getY(i), 1.372, 1.412) * T.MathUtils.smoothstep(P.getZ(i), -.035, .01); c.setX(i, c.getX(i) * (1 - .92 * f)) } c.needsUpdate = true }
export const OUT = { px: 1.35, max: .0011 }
function twin(mesh, m, name) { const o = mesh.isSkinnedMesh ? new T.SkinnedMesh(mesh.geometry, m) : new T.Mesh(mesh.geometry, m); if (mesh.isSkinnedMesh) o.bind(mesh.skeleton, mesh.bindMatrix); o.morphTargetInfluences = mesh.morphTargetInfluences; o.morphTargetDictionary = mesh.morphTargetDictionary; o.name = name; o.userData.line = 1; o.frustumCulled = false; mesh.add(o); return o }
// すける前髪は、先に奥行きだけを描く（重なった束が二重にすけて、まだらになるのを防ぐ）
function depthFirst(mesh, light) {
  const m = new T.MeshBasicMaterial({ side: T.DoubleSide, colorWrite: false, transparent: true, depthWrite: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }); m.onBeforeCompile = (o) => { Object.assign(o.uniforms, light); o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aL;\n' + SWAY).replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed += sway(position, uv, aL.y);') }; m.customProgramCacheKey = () => 'v8depth'; twin(mesh, m, 'depth').renderOrder = 1; mesh.renderOrder = 2
}
function hull(mesh, name, light, sheer = false) {
  const s = STYLE[name]; if (!s.line) return; const m = new T.MeshBasicMaterial({ color: s.line, side: T.BackSide, toneMapped: true }); m.name = 'Line ' + name
  const hair = s.kind === 1; if (hair) m.defines = { HAIR: 1 }
  m.onBeforeCompile = (o) => { Object.assign(o.uniforms, light); o.uniforms.uW = { value: s.w * OUT.max }; o.uniforms.uPx = { value: s.w * OUT.px / 1000 }
    o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aC; uniform float uW, uPx;\n#ifdef HAIR\nattribute vec2 aL;\n' + SWAY + '\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef HAIR\ntransformed += sway(position, uv, aL.y);\n#endif').replace('#include <project_vertex>', 'vec4 mvPosition = vec4(transformed, 1.);\n#ifdef USE_SKINNING\nvec3 on = objectNormal;\n#else\nvec3 on = normal;\n#endif\nmvPosition = modelViewMatrix * mvPosition; vec3 vn = normalize(normalMatrix * on); float ww = min(uW, uPx * -mvPosition.z / projectionMatrix[1][1]) * aC.g; mvPosition.xyz += vn * ww; gl_Position = projectionMatrix * mvPosition;') }
  if (sheer) { const f0 = m.onBeforeCompile; m.onBeforeCompile = (o) => { f0(o); o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPs; varying vec2 vUs;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPs = position; vUs = uv;'); o.fragmentShader = o.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPs; varying vec2 vUs;').replace('#include <map_fragment>', '#include <map_fragment>\nif (vUs.y > .55 && vPs.z > .04 && vPs.y < 1.56 && abs(vPs.x) < .076) discard;') } }
  m.customProgramCacheKey = () => 'v8line' + (hair ? 'h' : '') + (sheer ? 's' : '')
  const o = mesh.isSkinnedMesh ? new T.SkinnedMesh(mesh.geometry, m) : new T.Mesh(mesh.geometry, m); if (mesh.isSkinnedMesh) o.bind(mesh.skeleton, mesh.bindMatrix); o.morphTargetInfluences = mesh.morphTargetInfluences; o.morphTargetDictionary = mesh.morphTargetDictionary; o.name = 'line'; o.userData.line = 1; o.frustumCulled = false; mesh.add(o)
}
// 金具と宝石にうつる部屋（どの描画の仕組みでも使えるように、絵から作る）
let ROOM; function room() {
  if (ROOM) return ROOM; const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256); for (const [k, v] of [[0, '#c9d2ea'], [.45, '#7f8aa8'], [.52, '#4a4a58'], [1, '#5a4a40']]) g.addColorStop(k, v); x.fillStyle = g; x.fillRect(0, 0, 512, 256)
  x.filter = 'blur(5px)'; for (const [k, X, Y, w, h] of [['#fffaf0', 70, 40, 90, 60], ['#ffffff', 250, 60, 26, 70], ['#eef3ff', 380, 50, 70, 50], ['#fff', 470, 30, 30, 90]]) { x.fillStyle = k; x.fillRect(X, Y, w, h); x.fillRect(X, Y, w, h) }
  ROOM = new T.CanvasTexture(c); ROOM.mapping = T.EquirectangularReflectionMapping; ROOM.colorSpace = T.SRGBColorSpace; return ROOM
}
export function applyLook(root, { outline = true, silk = globalThis.MINASE_SILK ?? false } = {}) {
  const env = room(), light = LIGHT()
  const L = []; root.traverse((o) => { if (o.isMesh && !o.userData.line) L.push(o) }); const seen = new Map(), miss = new Set()
  for (const o of L) {
    const mats = [o.material].flat(); if (mats[0].name?.startsWith('MToon') || mats.some((m) => m.isOutline)) { o.material = mats[0]; o.geometry.clearGroups() } const src = [o.material].flat()[0], name = styleName(o, src); if (!name) { miss.add(o.name + '/' + src.name); continue }
    const g = o.geometry, n = g.attributes.position.count; if (!g.attributes.aC) { const c = g.attributes.color, a = new Float32Array(n * 4).fill(1); for (let i = 0; i < n; i++) { if (c) { a[i * 4] = c.getX(i); a[i * 4 + 1] = c.getY(i); a[i * 4 + 2] = c.getZ(i) } else a[i * 4 + 2] = .5 } g.setAttribute('aC', new T.BufferAttribute(a, 4)) } if (!g.attributes.uv) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(n * 2), 2))
    if (STYLE[name].kind === 1) { sleek(g, SMOOTH.hair); strands(g) } if (STYLE[name].round) round(g, STYLE[name].round)
    const sk = silk && STYLE[name].kind === 1 ? (/Fringe/.test(o.name) ? 2 : 1) : 0, key = src.uuid + name + sk; if (!seen.has(key)) seen.set(key, material(name, src, env, light, sk)); if (sk === 2) depthFirst(o, light); o.material = seen.get(key); o.castShadow = !/Eye|Iris|Lash|Brow|Lid|FaceSkin|Mouth|Teeth|Tongue/.test(name); if (name === 'FaceSkin' && /neck/i.test(o.name)) chin(g); // 顔は自分の影を受けない（ほおの影のふちがギザギザになる）。あごの下の影は首に描く
    o.receiveShadow = !/EyeShine/.test(name); if (outline) hull(o, name, light, sk === 2)
  }
  return { env, light, miss: [...miss], materials: [...seen.values()] }
}
