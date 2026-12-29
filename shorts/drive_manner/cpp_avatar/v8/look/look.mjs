// 水無瀬 v8 の見え方（参考動画の画風：青紫の影・赤みのにじむ境目・束ごとの髪のつや・筆で描いたような目・少し本物寄りの布）。
// applyLook(root, { outline }) … GLB / VRM の材質を、名前（SPEC.md）で見分けて入れかえる。骨・表情・影・霧・ライトはそのまま使える。
import * as T from 'three'
const C = (h) => new T.Color(h)
// lit＝明るい側の境目 [始まり, 終わり]、bleed＝境目ににじむ色、shade＝影の色みの倍率、rim＝ふちの光、spec＝つやの強さ
export const STYLE = {
  Skin: { kind: 0, lit: [-.16, .40], bleed: [.26, .05, .04], shade: [.88, .82, 1.10], rim: .08, rough: .62, spec: .16, line: '#a8584f', w: 1 },
  FaceSkin: { kind: 0, lit: [-.30, .30], bleed: [.20, .05, .04], shade: [.88, .83, 1.10], rim: .06, rough: .7, spec: .06, line: '#a8584f', w: .8, round: .5 },
  Nail: { kind: 0, lit: [-.2, .3], bleed: [.1, .02, .02], shade: [.9, .82, .98], rim: .1, rough: .3, spec: .5 },
  MouthIn: { kind: 3, glow: .35 }, Tongue: { kind: 0, lit: [-.4, .5], bleed: [.1, 0, 0], shade: [.9, .8, .9], rim: 0, rough: .35, spec: .5 }, Teeth: { kind: 3, glow: .55 },
  EyeWhite: { kind: 3, glow: .42 }, Iris: { kind: 4, glow: .75 }, EyeShine: { kind: 5 }, Lash: { kind: 3, glow: .5 }, Brow: { kind: 3, glow: .5 }, LidLine: { kind: 3, glow: .5 },
  Hair: { kind: 1, lit: [-.25, .55], bleed: [.02, .01, .05], shade: [.90, .84, 1.0], rim: .20, rough: .5, spec: .85, line: '#0c0a12', w: .9 },
  HairInner: { kind: 1, lit: [-.2, .6], bleed: [0, 0, 0], shade: [.7, .68, 1], rim: .05, rough: .7, spec: .25, line: '#0c0a12', w: .5 },
  Knit: { kind: 2, lit: [-.12, .42], bleed: [.07, 0, .01], shade: [.80, .70, 1.0], rim: .20, rough: .82, spec: .5, line: '#3d0b16', w: .9 },
  Trim: { kind: 2, lit: [-.12, .42], bleed: [0, 0, .02], shade: [.80, .80, 1.1], rim: .20, rough: .75, spec: .6, line: '#0b0f22', w: .8 },
  Skirt: { kind: 2, lit: [-.12, .45], bleed: [0, 0, .02], shade: [.78, .80, 1.12], rim: .22, rough: .7, spec: .6, line: '#0b0f22', w: 1 },
  SkirtInner: { kind: 2, lit: [0, .7], bleed: [0, 0, 0], shade: [.7, .7, 1], rim: 0, rough: .9, spec: .2 },
  Belt: { kind: 2, lit: [-.1, .4], bleed: [0, 0, .01], shade: [.8, .8, 1.1], rim: .15, rough: .42, spec: 1, line: '#0b0f22', w: .8 },
  Leather: { kind: 2, lit: [-.1, .4], bleed: [.02, .01, 0], shade: [.8, .76, 1], rim: .18, rough: .4, spec: 1, line: '#1c0f0a', w: 1 }, Sole: { kind: 2, lit: [-.1, .4], bleed: [0, 0, 0], shade: [.8, .78, 1], rim: .1, rough: .7, spec: .5, line: '#140a07', w: .8 },
  Metal: { kind: 6, rough: .26, line: '#4a3110', w: .6 }, Gem: { kind: 7, rough: .08, line: '#0c1c4a', w: .5 },
}
const OLD = [[/Face$|Ears/, 'FaceSkin'], [/underlayer/, 'HairInner'], [/Hair|Fringe/, 'Hair'], [/Neck|Legs/, 'Skin'], [/knit|High/, 'Knit'], [/piping/, 'Trim'], [/skirt/i, 'Skirt'], [/Buckle/, 'Metal'], [/belt/i, 'Belt'], [/boot/, 'Leather'], [/Sclera/, 'EyeWhite'], [/Iris/, 'Iris'], [/eyelid/, 'Lash'], [/Brow/, 'Brow'], [/Lips/, 'FaceSkin'], [/drops/, 'Gem']]
export const styleName = (mesh, mat) => { const n = (mat.name || '').replace(/[._ ].*$/, ''); if (STYLE[n]) return n; const s = mesh.name + ' ' + (mesh.parent?.name ?? ''); return OLD.find(([r]) => r.test(s.replace(/_/g, ' ')))?.[1] }
// 顔用の光：車の中など、場面の光が届かない所で使う。scene＝場面の光を残す割合、dir＝世界での光の向き、key＝光の色、amb＝影の側の色
export const LIGHT = () => ({ uScene: { value: 1 }, uKeyD: { value: new T.Vector3(-.4, .75, .8) }, uKeyC: { value: new T.Color(0, 0, 0) }, uAmb: { value: new T.Color(0, 0, 0) } })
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
}
// 顔の光は、細かい凹凸をひろわないよう、丸い球の向きに寄せる
function round(g, k) {
  if (g.userData.round) return; g.userData.round = 1; g.computeBoundingBox(); const b = g.boundingBox, c = b.getCenter(new T.Vector3()); c.z = b.min.z * .6 + b.max.z * .4; const P = g.attributes.position, N = g.attributes.normal, p = new T.Vector3(), n = new T.Vector3()
  for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i).sub(c); const f = T.MathUtils.smoothstep(p.z, 0, .05) * T.MathUtils.smoothstep(p.y, -.115, -.05) * k; p.y *= .55; p.normalize(); n.fromBufferAttribute(N, i).multiplyScalar(1 - f).addScaledVector(p, f).normalize(); N.setXYZ(i, n.x, n.y, n.z) } N.needsUpdate = true
}
const PARS = /* glsl */`
uniform vec3 uBleed, uShade; uniform vec2 uLit; uniform float uRim, uSpec, uGlow, uScene; uniform vec3 uKeyD, uKeyC, uAmb;
#ifdef HAIR
varying vec3 vT;
float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }
float strand(float u) { float a = 0., w = .5; for (int i = 0; i < 3; i++) { float x = u * (24. * pow(2.3, float(i))), f = fract(x); f = f * f * (3. - 2. * f); a += w * mix(h1(floor(x)), h1(floor(x) + 1.), f); w *= .55; } return a / .95; }
#endif
void RE_Direct_Anime(const in IncidentLight l, const in vec3 gp, const in vec3 N, const in vec3 V, const in vec3 cn, const in PhysicalMaterial m, inout ReflectedLight r) {
  float d = dot(N, l.direction), k = smoothstep(uLit.x, uLit.y, d), b = exp(-pow((d - uLit.x * .5 - uLit.y * .5) / .2, 2.)); vec3 H = normalize(l.direction + V);
  r.directDiffuse += l.color * RECIPROCAL_PI * m.diffuseColor * (vec3(k) + uBleed * b);
#ifdef HAIR
  float s = strand(vUvH.x * 1.3 + vRnd * 7.), sh = (s - .5) * .34; vec3 t = normalize(vT); vec3 t1 = normalize(t + N * (sh * .8 - .02)), t2 = normalize(t + N * (sh + .22));
  float a1 = dot(t1, H), a2 = dot(t2, H), f = smoothstep(-.35, .5, d);
  float q1 = pow(sqrt(max(0., 1. - a1 * a1)), 90.), q2 = pow(sqrt(max(0., 1. - a2 * a2)), 26.);
  r.directSpecular += l.color * RECIPROCAL_PI * uSpec * f * (q1 * vec3(.66, .64, .86) * (.10 + 1.25 * s * s) + q2 * vec3(.055, .046, .078) * (.5 + s));
#else
  float nl = saturate(d); r.directSpecular += uSpec * nl * l.color * BRDF_GGX(l.direction, V, N, m);
#endif
}
`
export function material(name, src, env, light) {
  const s = STYLE[name]; if (s.kind === 5) { const m = new T.MeshBasicMaterial({ color: '#ffffff', toneMapped: false }); m.name = name; return m }
  const m = new T.MeshStandardMaterial({ name, map: src.map ?? null, normalMap: src.normalMap ?? null, normalScale: src.normalScale?.clone?.() ?? new T.Vector2(1, 1), roughnessMap: src.roughnessMap ?? null, color: src.color?.clone?.() ?? C('#fff'), roughness: src.roughnessMap ? 1 : s.rough ?? .6, metalness: s.kind === 6 ? 1 : 0, side: /Inner|Skirt|Hair/.test(name) ? T.DoubleSide : T.FrontSide, transparent: !!src.transparent, alphaTest: src.alphaTest ?? 0 })
  if (src.transparent) m.depthWrite = src.depthWrite ?? false; m.vertexColors = false
  if (s.kind === 6 || s.kind === 7) { m.envMap = env; m.envMapIntensity = s.kind === 6 ? 1.6 : 1.5 } else { m.envMap = env; m.envMapIntensity = 0 }
  if (s.kind === 7) m.metalness = .35
  const hair = s.kind === 1, U = m.userData.u = { uBleed: { value: new T.Vector3(...(s.bleed ?? [0, 0, 0])) }, uShade: { value: new T.Vector3(...(s.shade ?? [1, 1, 1])) }, uLit: { value: new T.Vector2(...(s.lit ?? [-.1, .4])) }, uRim: { value: s.rim ?? 0 }, uSpec: { value: s.spec ?? 1 }, uGlow: { value: s.glow ?? 0 } }
  if (hair) m.defines = { ...m.defines, HAIR: 1 }
  m.onBeforeCompile = (o) => {
    Object.assign(o.uniforms, U, light)
    o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aC; varying vec4 vC; varying float vRnd; varying vec2 vUvH;\n#ifdef HAIR\nattribute vec3 aT; varying vec3 vT;\n#endif')
      .replace('#include <skinnormal_vertex>', '#include <skinnormal_vertex>\nvC = aC; vRnd = aC.b; vUvH = uv;\n#ifdef HAIR\nvec3 tt = aT;\n#ifdef USE_SKINNING\ntt = (skinMatrix * vec4(tt, 0.)).xyz;\n#endif\nvT = normalize(normalMatrix * tt);\n#endif')
    o.fragmentShader = o.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vC; varying float vRnd; varying vec2 vUvH;')
      .replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + PARS + (s.kind < 3 ? '#undef RE_Direct\n#define RE_Direct RE_Direct_Anime' : ''))
      .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\nreflectedLight.directDiffuse *= uScene; reflectedLight.directSpecular *= uScene; irradiance = irradiance * uScene + uAmb;\nif (uKeyC.g > 0.) { IncidentLight kl; kl.color = uKeyC; kl.direction = normalize((viewMatrix * vec4(uKeyD, 0.)).xyz); kl.visible = true; RE_Direct(kl, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight); }')
      .replace('#include <aomap_fragment>', `
  { float ao = mix(1., vC.r, .85); vec3 V = normalize(vViewPosition); float fr = pow(1. - saturate(abs(dot(normal, V))), 3.2);
#ifdef HAIR
    float st = strand(vUvH.x * 1.3 + vRnd * 7.); vec3 hue = mix(vec3(.74, .72, .80), vec3(1.34, 1.24, 1.24), smoothstep(.0, 1., vUvH.y)) * (.80 + .42 * st) * (.90 + .2 * vRnd);
    float edge = smoothstep(0., .10, min(vUvH.x, 1. - vUvH.x)); hue *= mix(.45, 1., edge);
    reflectedLight.directDiffuse *= hue; reflectedLight.indirectDiffuse *= hue;
#endif
    reflectedLight.indirectDiffuse *= uShade * ao; reflectedLight.directDiffuse *= mix(vec3(ao), vec3(1.), .45); reflectedLight.directSpecular *= ao;
#ifdef HAIR
    reflectedLight.directSpecular *= edge * edge; fr *= edge * edge;
#endif
    reflectedLight.directSpecular += uRim * fr * vec3(.80, .86, 1.) * (.45 + .55 * saturate(normal.y * .6 + .5)) * ao; }
  ${s.kind === 3 || s.kind === 4 ? 'reflectedLight.directDiffuse = diffuseColor.rgb * uGlow * vec3(1., .985, .99) + reflectedLight.directDiffuse * .35; reflectedLight.indirectDiffuse *= .35; reflectedLight.directSpecular *= 0.;' : ''}
  ${s.kind === 7 ? 'reflectedLight.directDiffuse += diffuseColor.rgb * .35;' : ''}`)
  }
  m.customProgramCacheKey = () => 'v8' + s.kind + (hair ? 'h' : ''); return m
}
export const OUT = { px: 1.35, max: .0011 }
function hull(mesh, name) {
  const s = STYLE[name]; if (!s.line) return; const m = new T.MeshBasicMaterial({ color: s.line, side: T.BackSide, toneMapped: true }); m.name = 'Line ' + name
  m.onBeforeCompile = (o) => { o.uniforms.uW = { value: s.w * OUT.max }; o.uniforms.uPx = { value: s.w * OUT.px / 1000 }
    o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aC; uniform float uW, uPx;').replace('#include <project_vertex>', 'vec4 mvPosition = vec4(transformed, 1.);\n#ifdef USE_SKINNING\nvec3 on = objectNormal;\n#else\nvec3 on = normal;\n#endif\nmvPosition = modelViewMatrix * mvPosition; vec3 vn = normalize(normalMatrix * on); float ww = min(uW, uPx * -mvPosition.z / projectionMatrix[1][1]) * aC.g; mvPosition.xyz += vn * ww; gl_Position = projectionMatrix * mvPosition;') }
  m.customProgramCacheKey = () => 'v8line'
  const o = mesh.isSkinnedMesh ? new T.SkinnedMesh(mesh.geometry, m) : new T.Mesh(mesh.geometry, m); if (mesh.isSkinnedMesh) o.bind(mesh.skeleton, mesh.bindMatrix); o.morphTargetInfluences = mesh.morphTargetInfluences; o.morphTargetDictionary = mesh.morphTargetDictionary; o.name = 'line'; o.userData.line = 1; o.frustumCulled = false; mesh.add(o)
}
// 金具と宝石にうつる部屋（どの描画の仕組みでも使えるように、絵から作る）
let ROOM; function room() {
  if (ROOM) return ROOM; const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256); for (const [k, v] of [[0, '#c9d2ea'], [.45, '#7f8aa8'], [.52, '#4a4a58'], [1, '#5a4a40']]) g.addColorStop(k, v); x.fillStyle = g; x.fillRect(0, 0, 512, 256)
  x.filter = 'blur(5px)'; for (const [k, X, Y, w, h] of [['#fffaf0', 70, 40, 90, 60], ['#ffffff', 250, 60, 26, 70], ['#eef3ff', 380, 50, 70, 50], ['#fff', 470, 30, 30, 90]]) { x.fillStyle = k; x.fillRect(X, Y, w, h); x.fillRect(X, Y, w, h) }
  ROOM = new T.CanvasTexture(c); ROOM.mapping = T.EquirectangularReflectionMapping; ROOM.colorSpace = T.SRGBColorSpace; return ROOM
}
export function applyLook(root, { outline = true } = {}) {
  const env = room(), light = LIGHT()
  const L = []; root.traverse((o) => { if (o.isMesh && !o.userData.line) L.push(o) }); const seen = new Map(), miss = new Set()
  for (const o of L) {
    const mats = [o.material].flat(); if (mats[0].name?.startsWith('MToon') || mats.some((m) => m.isOutline)) { o.material = mats[0]; o.geometry.clearGroups() } const src = [o.material].flat()[0], name = styleName(o, src); if (!name) { miss.add(o.name + '/' + src.name); continue }
    const g = o.geometry, n = g.attributes.position.count; if (!g.attributes.aC) { const c = g.attributes.color, a = new Float32Array(n * 4).fill(1); for (let i = 0; i < n; i++) { if (c) { a[i * 4] = c.getX(i); a[i * 4 + 1] = c.getY(i); a[i * 4 + 2] = c.getZ(i) } else a[i * 4 + 2] = .5 } g.setAttribute('aC', new T.BufferAttribute(a, 4)) } if (!g.attributes.uv) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(n * 2), 2))
    if (STYLE[name].kind === 1) strands(g); if (STYLE[name].round) round(g, STYLE[name].round)
    const key = src.uuid + name; if (!seen.has(key)) seen.set(key, material(name, src, env, light)); o.material = seen.get(key); o.castShadow = !/Eye|Iris|Lash|Brow|Lid/.test(name); o.receiveShadow = !/EyeShine/.test(name); if (outline) hull(o, name)
  }
  return { env, light, miss: [...miss], materials: [...seen.values()] }
}
