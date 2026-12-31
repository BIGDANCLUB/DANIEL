// Light, air and film: shared sky model, material patch (curvature, cascaded sun shadows, foliage light), and the post chain.
import * as THREE from 'three';

export const CURV = 1 / (2 * 7.4e6);          // earth curvature drop (with standard refraction)
export const curvC = { value: new THREE.Vector2(0, 0) };      // where the drop is zero
const rad = d => d * Math.PI / 180;
const DAWN = globalThis.FILM_LOOK === 'dawn', DUSK = DAWN || globalThis.FILM_LOOK === 'dusk';      // low golden sun over the sea, for single takes (drawn in a run of their own: LOOK=dusk)
export const NIGHT = globalThis.FILM_LOOK === 'night';      // blue hour: the sun is down, the city lights are on
export const [SUN_AZ, SUN_EL] = NIGHT ? [262, 24] : DAWN ? [119, 3.6] : DUSK ? [236, 8.8] : globalThis.FILM_SUN || [222, 24];       // the sun that lit the survey photo (fitted: 222 deg, 21 deg), raised a touch
export const sunDir = new THREE.Vector3(Math.sin(rad(SUN_AZ)) * Math.cos(rad(SUN_EL)), Math.sin(rad(SUN_EL)), -Math.cos(rad(SUN_AZ)) * Math.cos(rad(SUN_EL)));
export const SUN_COLOR = NIGHT ? new THREE.Color(0.52, 0.62, 1.0) : DUSK ? new THREE.Color(1.0, 0.66, 0.34) : new THREE.Color(1.0, 0.85, 0.66);
export const SUN_POWER = NIGHT ? 0.10 : DUSK ? 5.6 : 6.0;

// Clear late-autumn afternoon sky, linear radiance. d must be normalised.
export const SKY_GLSL = `
  const vec3 SUN = vec3(${sunDir.x.toFixed(6)}, ${sunDir.y.toFixed(6)}, ${sunDir.z.toFixed(6)});
  vec3 skyBase(vec3 d) {
    float h = max(d.y, 0.0), mu = dot(d, SUN), t = exp(-h * 5.5), t2 = exp(-h * 18.0);
    vec3 c = mix(vec3(0.070, 0.225, 0.62), vec3(0.36, 0.62, 0.98), t);
    ${DUSK ? 'float w = 0.5 + 0.5 * mu; c = mix(vec3(0.030, 0.20, 0.72), vec3(0.16, 0.50, 0.98), exp(-h * 3.0)); c = mix(c, vec3(1.0, 0.90, 0.58) * 0.95, 0.85 * exp(-h * 11.0)); c = mix(c, vec3(1.45, 0.98, 0.34) * 1.15, clamp(1.1 * pow(w, 30.0) * exp(-h * 1.2), 0.0, 0.95));' : ''}
    c = mix(c, vec3(0.80, 0.83, 0.84), t2 * ${DUSK ? '0.12' : '0.62'});
    ${NIGHT ? `{ float w = 0.5 + 0.5 * dot(normalize(vec3(d.x, 0.0, d.z) + 1e-5), normalize(vec3(SUN.x, 0.0, SUN.z)));
      vec3 n = mix(vec3(0.010, 0.026, 0.085), vec3(0.045, 0.085, 0.20), exp(-h * 3.2)); n = mix(n, vec3(0.13, 0.13, 0.20), 0.75 * exp(-h * 9.0)); n += vec3(0.62, 0.26, 0.10) * pow(w, 5.0) * exp(-h * 10.0) * 0.55 + vec3(0.20, 0.07, 0.16) * pow(w, 3.0) * exp(-h * 4.0) * 0.45; return n; }` : ''}
    float g = max(mu, 0.0);
    c += vec3(1.0, 0.78, 0.50) * (0.16 * pow(g, 4.0) * (0.4 + t) + 0.42 * pow(g, 28.0) + 1.5 * pow(g, 420.0))${DUSK ? ' + vec3(1.0, 0.70, 0.30) * (0.9 * pow(g, 60.0) + 7.0 * pow(g, 1500.0))' : ''};
    return c * 1.05;
  }`;
const NOISE_GLSL = `
  float h21(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
  float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 6; i++) { s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.1; a *= 0.5; } return s; }`;

export function makeSky({ clouds = true, ground = false, sat = 1 } = {}) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { uTime: { value: 0 } },
    vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = viewMatrix * vec4(position, 0.0); gl_Position = projectionMatrix * vec4(p.xyz, 1.0); }',
    fragmentShader: `varying vec3 vD; uniform float uTime; ${SKY_GLSL} ${NOISE_GLSL}
      void main() {
        vec3 d = normalize(vD); vec3 c = skyBase(d);
        ${clouds ? `if (d.y > 0.004) {
          vec2 p = d.xz / (d.y + 0.10);
          // high thin cirrus, combed along the wind
          vec2 q = mat2(0.86, 0.5, -0.5, 0.86) * p; float ci = fbm(q * vec2(0.9, 3.4) + vec2(uTime * 0.004, 7.0)); ci = smoothstep(0.50, 0.86, ci) * smoothstep(0.32, 0.62, fbm(p * 0.55 + 4.0));
          // a low bank of small cumulus towards the horizon
          vec2 r = vec2(atan(d.x, d.z) * 9.0, d.y * 34.0); float cu = fbm(r * vec2(1.0, 1.5) + vec2(uTime * 0.01, 1.0)); cu = smoothstep(0.52, 0.66, cu + 0.10 - abs(d.y - 0.045) * 4.2) * smoothstep(0.004, 0.022, d.y);
          float lit = ${NIGHT ? '0.10' : '0.62 + 0.55 * pow(max(dot(d, SUN), 0.0), 3.0)'};
          c = mix(c, vec3(1.25, 1.18, 1.10) * lit + ${NIGHT ? '0.01' : '0.25'}, ci * ${NIGHT ? '0.35 * ' : ''}${DUSK ? '0.34' : '0.50'});
          c = mix(c, vec3(1.10, 1.03, 0.97) * lit + ${NIGHT ? '0.01' : '0.18'}, cu * ${DUSK ? '0.15' : '0.55'});
        }` : ''}
        ${ground ? 'if (d.y < 0.0) c = mix(c, vec3(' + (NIGHT ? '0.05, 0.045, 0.045' : '0.20, 0.19, 0.17') + '), smoothstep(0.0, -0.08, d.y));' : (NIGHT ? '' : 'c += vec3(40.0, 33.0, 24.0) * smoothstep(0.99996, 0.99999, dot(d, SUN));') + (DUSK && !NIGHT ? '{ vec3 e = normalize(cross(vec3(0.0, 1.0, 0.0), SUN)), n = cross(SUN, e), q = d - SUN; float r = length(q), a = atan(dot(q, n), dot(q, e)); if (dot(d, SUN) > 0.0) c += vec3(1.0, 0.72, 0.34) * 5.0 * exp(-r * 26.0) * (pow(abs(cos(a * 4.0 + 0.3)), 40.0) + 0.6 * pow(abs(cos(a * 4.0 + 1.1)), 70.0)); }' : '')}
        ${sat < 1 ? `c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, ${sat.toFixed(2)});` : ''}
        gl_FragColor = vec4(c, 1.0);
      }` });
  const s = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false; return s;
}

// ---------------------------------------------------------------- sun with three shadow cascades
export const CASC = 3;
export function makeSun(size) {
  const lights = [];
  for (let i = 0; i < CASC; i++) {
    const l = new THREE.DirectionalLight(SUN_COLOR, SUN_POWER); l.castShadow = true; l.shadow.mapSize.set(size, size);
    l.shadow.bias = -0.00012; l.shadow.normalBias = 0; l.shadow.autoUpdate = false; lights.push(l);
  }
  return lights;
}
// Fit the cascades around a focus point. Boxes move and grow in steps, so an outer map is redrawn only when its box changes.
// Every value depends on the frame alone (not on earlier frames), so parallel workers draw identical shadows.
export function fitSun(lights, focus, dist) {
  const f = sunDir, r = new THREE.Vector3(0, 1, 0).cross(f).normalize(), u = f.clone().cross(r), a = focus.dot(r), b = focus.dot(u), d = focus.dot(f);
  const q = v => Math.pow(1.3, Math.ceil(Math.log(v) / Math.log(1.3))), R = [Math.max(70, dist * 0.62), Math.max(260, dist * 2.0), Math.max(1100, dist * 6.0)];
  return lights.map((l, i) => {
    const S = Math.min(q(R[i]) * 1.12, 9000), st = S * 0.2, c = l.shadow.camera, A = Math.round(a / st) * st, B = Math.round(b / st) * st, D = Math.round(d / 200) * 200;
    const key = [S, A, B, D].map(v => v.toFixed(1)).join(), dirty = l.userData.key !== key;
    if (dirty) {
      l.userData.key = key; l.target.position.set(0, 0, 0).addScaledVector(r, A).addScaledVector(u, B).addScaledVector(f, D);
      c.left = c.bottom = -S; c.right = c.top = S; c.near = 10; c.far = S * 3 + 2000; c.updateProjectionMatrix();
      l.position.copy(l.target.position).addScaledVector(f, S * 1.5 + 1000); l.target.updateMatrixWorld(); l.updateMatrixWorld(); shadowInfo.value[i].set(c.far - c.near, 2 * S, 2 * S / l.shadow.mapSize.x, 0);
    }
    return dirty;
  });
}
export const shadowInfo = { value: [0, 1, 2].map(() => new THREE.Vector4()) };
export const jitter = { value: 0 };           // sub-frame index (rotates the noise so that sub-frames average out)
export const detailTex = { value: null };

const SHADOW_GLSL = `
  uniform vec4 uCasc[${CASC}]; uniform float uJit;
  float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
  float cascTap(sampler2D m, vec3 c, vec4 inf, float slope) {
    float a = (ign(gl_FragCoord.xy) + uJit * 0.618034) * 6.2831853, s = 0.0, px = 1.0 / float(textureSize(m, 0).x);
    float rad = max(1.35 * px, 0.07 / inf.y), bias = (0.10 + inf.z * (1.2 + 4.0 * slope)) / inf.x;
    for (int i = 0; i < 3; i++) { float r = rad * sqrt((float(i) + 0.5) / 3.0), t = a + float(i) * 2.3999632;
      s += step(c.z - bias, unpackRGBAToDepth(texture2D(m, c.xy + r * vec2(cos(t), sin(t))))); }
    return s / 3.0;
  }
  bool inC(vec3 c, float e) { return c.x > e && c.x < 1.0 - e && c.y > e && c.y < 1.0 - e && c.z < 1.0; }`;
// replaces three's loop over directional lights: one sun, shadow from the finest cascade that covers the point
const SUN_LIGHT_GLSL = `
  #if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
    DirectionalLight directionalLight = directionalLights[0];
    getDirectionalLightInfo( directionalLight, directLight );
    #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
    if (receiveShadow) {
      float sl = 1.0 - clamp(abs(dot(normalize(vNormal), directLight.direction)), 0.0, 1.0);
      vec3 c0 = vDirectionalShadowCoord[0].xyz / vDirectionalShadowCoord[0].w, c1 = vDirectionalShadowCoord[1].xyz / vDirectionalShadowCoord[1].w, c2 = vDirectionalShadowCoord[2].xyz / vDirectionalShadowCoord[2].w;
      if (inC(c0, 0.004)) sunVis = cascTap(directionalShadowMap[0], c0, uCasc[0], sl);
      else if (inC(c1, 0.004)) sunVis = cascTap(directionalShadowMap[1], c1, uCasc[1], sl);
      else if (inC(c2, 0.004)) sunVis = cascTap(directionalShadowMap[2], c2, uCasc[2], sl);
    }
    #endif
    directLight.color *= sunVis;
    RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
    #ifdef LEAFY
      // light coming through leaves when the sun is behind them
      reflectedLight.directDiffuse += directLight.color * material.diffuseColor * vec3(1.05, 1.0, 0.42) * (0.07 + 0.24 * pow(clamp(dot(-geometryViewDir, directLight.direction) * 0.5 + 0.5, 0.0, 1.0), 3.0)) * RECIPROCAL_PI * 3.0;
    #endif
  #endif`;

let lightsBegin = null;
export function patch(mat, opt = {}) {
  const rects = opt.rects || [];
  if (!lightsBegin) {
    const src = THREE.ShaderChunk.lights_fragment_begin, a = src.indexOf('#if ( NUM_DIR_LIGHTS > 0 )'), b = src.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )');
    if (a < 0 || b < 0) throw new Error('three.js light chunk changed'); lightsBegin = src.slice(0, a) + SUN_LIGHT_GLSL + '\n' + src.slice(b);
  }
  const key = JSON.stringify([rects.length, !!opt.sea, opt.grade || 0, !!opt.leaf, !!opt.detail, opt.uvScale || 0, !!opt.vary, ...(opt.hook ? [opt.hook.key] : [])]);
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uCurv: { value: CURV }, uCurvC: curvC, uRects: { value: rects.length ? rects : [new THREE.Vector4()] }, uCasc: shadowInfo, uJit: jitter, uDetail: detailTex }, opt.hook?.uniforms);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWp;\nuniform float uCurv; uniform vec2 uCurvC;${opt.hook?.vert || ''}`)
      .replace('#include <project_vertex>', `
        vec4 wpC = vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          wpC = instanceMatrix * wpC;
        #endif
        wpC = modelMatrix * wpC; vWp = wpC.xyz; ${opt.hook?.move || ''} wpC.y -= dot(wpC.xz - uCurvC, wpC.xz - uCurvC) * uCurv;
        vec4 mvPosition = viewMatrix * wpC; gl_Position = projectionMatrix * mvPosition;`);
    let pre = '';
    if (rects.length) pre += `for (int i = 0; i < ${rects.length}; i++) { vec4 r = uRects[i]; if (vWp.x > r.x && vWp.x < r.z && vWp.z > r.y && vWp.z < r.w) discard; }\n`;
    if (opt.sea) pre += 'if (vWp.y < -0.8) discard;\n';
    let post = '';
    if (opt.grade) post += `{ vec3 c = diffuseColor.rgb; float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, ${opt.grade.sat.toFixed(3)}); c = pow(max(c, 0.0) / 0.18, vec3(${opt.grade.con.toFixed(3)})) * 0.18 * ${opt.grade.gain.toFixed(3)}; diffuseColor.rgb = clamp(c, 0.0, 0.85); }\n`;
    if (opt.detail) post += `{ vec2 w = vWp.xz; float f = max(length(dFdx(w)), length(dFdy(w)));
        float a = texture2D(uDetail, w / 3.0).r, b = texture2D(uDetail, w.yx / 11.3 + 0.37).r, c = texture2D(uDetail, w / 0.83 + 0.71).r;
        float k = 1.0 + (a - 0.5) * 1.1 * (1.0 - smoothstep(0.04, 0.30, f)) + (b - 0.5) * 0.7 * (1.0 - smoothstep(0.2, 1.2, f)) + (c - 0.5) * 0.7 * (1.0 - smoothstep(0.01, 0.08, f));
        diffuseColor.rgb *= max(k, 0.25); }\n`;
    if (opt.vary) post += `diffuseColor.rgb *= 0.90 + 0.20 * vn(vWp.xz * 0.35 + vWp.y * 0.6);\n`;
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `${opt.leaf ? '#define LEAFY\n' : ''}#include <common>\nvarying vec3 vWp; uniform vec4 uRects[${Math.max(1, rects.length)}]; uniform sampler2D uDetail;\n#include <packing>\n${SHADOW_GLSL}\n${NOISE_GLSL}\n${opt.hook?.frag || ''}`)
      .replace('#include <packing>\n#include <dithering', '#include <dithering')
      .replace('#include <map_fragment>', pre + '#include <map_fragment>\n' + post)
      .replace('#include <lights_fragment_begin>', 'float sunVis = 1.0;\n' + lightsBegin);
    if (opt.hook?.colour) sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + opt.hook.colour);
    // the packing chunk must appear only once
    const first = sh.fragmentShader.indexOf('#include <packing>'); let rest = sh.fragmentShader.slice(first + 18).replace(/#include <packing>/g, ''); sh.fragmentShader = sh.fragmentShader.slice(0, first + 18) + rest;
  };
  mat.customProgramCacheKey = () => key;
  return mat;
}

// ---------------------------------------------------------------- post: sub-frame accumulation, AO, haze, bloom, film
const FSQ = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
export class Film {
  constructor(renderer, w, h) {
    this.r = renderer; this.w = w; this.h = h;
    const rt = (ww, hh, o = {}) => new THREE.WebGLRenderTarget(ww, hh, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
    this.scene = rt(w, h, { depthBuffer: true }); this.scene.depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType);
    this.ao = rt(w >> 1, h >> 1); this.acc = rt(w, h, { type: THREE.FloatType }); this.b = [2, 3, 4, 5].map(k => [rt(w >> k, h >> k), rt(w >> k, h >> k)]);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.quad); this.qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const mk = (u, fs, o = {}) => new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), vertexShader: FSQ, fragmentShader: 'varying vec2 vUv;\n' + fs, depthTest: false, depthWrite: false, ...o });
    const cam = { tDepth: this.scene.depthTexture, uInv: new THREE.Matrix4(), uProj: new THREE.Matrix4(), uNF: new THREE.Vector2() };
    const DEP = `uniform sampler2D tDepth; uniform mat4 uInv, uProj; uniform vec2 uNF;
      float lz(vec2 uv) { float z = texture2D(tDepth, uv).r * 2.0 - 1.0; return 2.0 * uNF.x * uNF.y / (uNF.y + uNF.x - z * (uNF.y - uNF.x)); }
      vec3 vp(vec2 uv, float d) { vec2 n = uv * 2.0 - 1.0; return vec3((n.x + uProj[2][0]) / uProj[0][0], (n.y + uProj[2][1]) / uProj[1][1], -1.0) * d; }`;
    this.mAO = mk({ ...cam, uPx: new THREE.Vector2(1 / w, 1 / h), uJit: 0 }, `${DEP} uniform vec2 uPx; uniform float uJit;
      void main() {
        float d = lz(vUv); if (d > 1500.0) { gl_FragColor = vec4(1.0); return; }
        vec3 p = vp(vUv, d);
        vec3 l = p - vp(vUv - vec2(uPx.x, 0.0), lz(vUv - vec2(uPx.x, 0.0))), r = vp(vUv + vec2(uPx.x, 0.0), lz(vUv + vec2(uPx.x, 0.0))) - p;
        vec3 b = p - vp(vUv - vec2(0.0, uPx.y), lz(vUv - vec2(0.0, uPx.y))), t = vp(vUv + vec2(0.0, uPx.y), lz(vUv + vec2(0.0, uPx.y))) - p;
        vec3 n = normalize(cross(abs(l.z) < abs(r.z) ? l : r, abs(b.z) < abs(t.z) ? b : t));
        float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))) + uJit * 0.618034) * 6.2831853, occ = 0.0, wsum = 0.0;
        float R = clamp(d * 0.022, 1.1, 7.0), pr = R * uProj[1][1] / d * 0.5; pr = min(pr, 0.12);
        for (int i = 0; i < 10; i++) {
          float k = (float(i) + 0.5) / 10.0, th = a + float(i) * 2.3999632; vec2 o = pr * pow(k, 0.75) * vec2(cos(th) * uPx.x / uPx.y, sin(th)); vec2 uv = vUv + o;
          if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) continue;
          vec3 v = vp(uv, lz(uv)) - p; float L = length(v); occ += max(dot(n, v / max(L, 1e-4)) - 0.06, 0.0) * (1.0 - smoothstep(R * 0.6, R * 1.8, L)); wsum += 1.0;
        }
        float ao = 1.0 - 1.55 * occ / max(wsum, 1.0); gl_FragColor = vec4(mix(clamp(ao, 0.12, 1.0), 1.0, smoothstep(900.0, 1500.0, d)));
      }`);
    this.mAdd = mk({ ...cam, tCol: this.scene.texture, tAO: this.ao.texture, uW: 1, uCamPos: new THREE.Vector3(), uView: new THREE.Matrix4(), uHaze: 1, uAOpx: new THREE.Vector2(2 / w, 2 / h) }, `${DEP} ${SKY_GLSL}
      uniform sampler2D tCol, tAO; uniform float uW, uHaze; uniform vec3 uCamPos; uniform mat4 uView; uniform vec2 uAOpx;
      void main() {
        vec3 c = texture2D(tCol, vUv).rgb; float z = texture2D(tDepth, vUv).r;
        if (z < 1.0) {
          float d = lz(vUv), s = 0.0, ws = 0.0;
          for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { vec2 uv = vUv + vec2(i, j) * uAOpx; float w = exp(-abs(lz(uv) - d) / (0.02 * d + 0.05)); s += w * texture2D(tAO, uv).r; ws += w; }
          float ao = ws > 0.0 ? s / ws : 1.0, lum = dot(c, vec3(0.3, 0.6, 0.1));
          c *= mix(ao, 1.0, smoothstep(0.35, 1.6, lum) * 0.55);          // occlusion acts on sky light, less on sunlit faces
          vec3 v = vp(vUv, d), dir = normalize((uView * vec4(v, 0.0)).xyz); float L = length(v);
          // haze: thins out with height; bluish away from the sun, warm towards it
          float hs = 1100.0, y0 = max(uCamPos.y, 0.0), dy = dir.y * L, k = abs(dy) > 1.0 ? (exp(-y0 / hs) - exp(-max(y0 + dy, 0.0) / hs)) * hs / dy : exp(-y0 / hs);
          vec3 tau = vec3(1.3e-5, 2.0e-5, 3.3e-5) * uHaze * L * k; vec3 T = exp(-tau), S = skyBase(normalize(vec3(dir.x, max(dir.y, 0.015), dir.z))) * vec3(0.80, 0.84, 0.88);
          c = c * T + S * (1.0 - T);
        }
        gl_FragColor = vec4(min(c, vec3(60.0)) * uW, uW);
      }`, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true });
    this.mDown = mk({ t: null, uPx: new THREE.Vector2(), uCut: 0 }, `uniform sampler2D t; uniform vec2 uPx; uniform float uCut; void main(){ vec3 s = vec3(0.0);
      for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { vec3 c = texture2D(t, vUv + (vec2(i, j) - 1.5) * uPx).rgb; s += uCut > 0.0 ? min(c, vec3(12.0)) * smoothstep(uCut, uCut * 2.5, max(c.r, max(c.g, c.b))) : c; } gl_FragColor = vec4(s / 16.0, 1.0); }`);
    this.mBlur = mk({ t: null, uD: new THREE.Vector2() }, `uniform sampler2D t; uniform vec2 uD; void main(){ vec3 s = vec3(0.0); float w = 0.0; for (int i = -6; i <= 6; i++) { float k = exp(-float(i * i) / 14.0); s += k * texture2D(t, vUv + uD * float(i)).rgb; w += k; } gl_FragColor = vec4(s / w, 1.0); }`);
    this.mOut = mk({ t: this.acc.texture, b0: null, b1: null, b2: null, b3: null, uExp: 1.0, uPx: new THREE.Vector2(1 / w, 1 / h) }, `uniform sampler2D t, b0, b1, b2, b3; uniform float uExp; uniform vec2 uPx;
      // AgX (Troy Sobotka), polynomial fit by Benjamin Wrensch, with a contrasty print look
      vec3 agx(vec3 v) { const mat3 m = mat3(0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336, 0.0792237451477643, 0.0791661274605434, 0.879142973793104);
        v = m * v; v = clamp(log2(max(v, 1e-10)), -12.47393, 4.026069); v = (v + 12.47393) / 16.5; vec3 x2 = v * v, x4 = x2 * x2;
        return 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + 0.4298 * x2 + 0.1191 * v - 0.00232; }
      vec3 agxEnd(vec3 v) { const mat3 m = mat3(1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241, -0.0990297440797205, -0.0989611768448433, 1.15107367264116); return m * v; }
      void main() {
        vec3 c = texture2D(t, vUv).rgb; c += 0.045 * texture2D(b0, vUv).rgb + 0.04 * texture2D(b1, vUv).rgb + 0.035 * texture2D(b2, vUv).rgb + 0.03 * texture2D(b3, vUv).rgb;
        vec2 q = vUv - 0.5; c *= uExp * (1.0 - 0.30 * dot(q, q) * 1.6);
        c = agx(c); float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = pow(max(c, 0.0), vec3(1.34)) * vec3(1.02, 1.0, 0.985); l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = l + (c - l) * 1.42;
        c = agxEnd(c);                                                       // display-referred (sRGB-encoded)
        float g = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5; gl_FragColor = vec4(clamp(c, 0.0, 1.0) + g / 255.0, 1.0);
      }`);
  }
  pass(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  begin() { this.r.setRenderTarget(this.acc); this.r.setClearColor(0, 0); this.r.clear(true, false, false); }
  add(scene, camera, weight, j, haze = 1) {
    const r = this.r; r.setRenderTarget(this.scene); r.setClearColor(0, 1); r.clear(); r.render(scene, camera);
    for (const m of [this.mAO, this.mAdd]) { const u = m.uniforms; u.uProj.value.copy(camera.projectionMatrix); u.uInv.value.copy(camera.projectionMatrixInverse); u.uNF.value.set(camera.near, camera.far); }
    this.mAO.uniforms.uJit.value = j; this.pass(this.mAO, this.ao);
    const u = this.mAdd.uniforms; u.uW.value = weight; u.uHaze.value = haze; u.uCamPos.value.copy(camera.position); u.uView.value.copy(camera.matrixWorld);
    const ac = r.autoClear; r.autoClear = false; this.pass(this.mAdd, this.acc); r.autoClear = ac;
  }
  end(exposure) {
    let src = this.acc.texture, w = this.w, h = this.h;
    this.b.forEach(([a, b], i) => {
      this.mDown.uniforms.t.value = src; this.mDown.uniforms.uPx.value.set(1 / w, 1 / h); this.mDown.uniforms.uCut.value = i ? 0 : NIGHT ? 0.35 : 1.6; this.pass(this.mDown, a);
      this.mBlur.uniforms.t.value = a.texture; this.mBlur.uniforms.uD.value.set(1 / a.width, 0); this.pass(this.mBlur, b);
      this.mBlur.uniforms.t.value = b.texture; this.mBlur.uniforms.uD.value.set(0, 1 / a.height); this.pass(this.mBlur, a); src = a.texture; w = a.width; h = a.height;
      this.mOut.uniforms['b' + i].value = a.texture;
    });
    this.mOut.uniforms.uExp.value = exposure; this.pass(this.mOut, null);
  }
}
