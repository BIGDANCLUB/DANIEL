import * as T from 'three'

// Material first, then mesh name for drawings that share one palette.
export function roleOf(name, mesh = '') {
  if (/contour|outline|lash|brow|lidline|eyeshine|teeth|mouth|tongue|running stitch/i.test(name))
    return 'line'
  if (/two sided fabric/i.test(name) && /forelock|taper|crown|palms|fingers|clavicles/i.test(mesh))
    return 'line'
  if (/fine lines/i.test(name)) return /sclera/i.test(mesh) ? 'eye' : 'line'
  if (/lens|amber tint|glass/i.test(name)) return 'glass'
  if (/jewel|brass|metal|gold|buckle|silver/i.test(name)) return 'metal'
  if (/iris|sclera|eyewhite|honey amber/i.test(name)) return 'eye'
  if (/taper fade/i.test(name)) return 'crop'
  if (
    /hair|fringe|copper|mahogany|black silk|black satin|milk tea|painted glints|crown highlights|grey temples/i.test(
      name,
    )
  )
    return 'hair'
  if (
    /snakeskin|fabric|calfskin|tailor|twill|knit|jacket|leather|shirt|silk|skirt|boot|trim|belt|uniform|cotton|denim|sleeves|sole|kinran|botan|hishi/i.test(
      name,
    )
  )
    return 'cloth'
  if (/complexion|faceskin|skin and/i.test(name)) return 'face'
  if (/skin|nail|under-chin/i.test(name)) return 'skin'
  return null
}

const pars = `
varying vec3 vPortraitNormal, vPortraitView, vRest;
varying vec2 vStrand;
`
const lighting = `
uniform vec3 keyDir, keyColor, cheek, tint;
uniform vec4 cheeks;
uniform float gain, edge, blush;
uniform vec3 skinBase, skinShadow, sourceBase, sourceShadow;
void portrait(inout vec4 base){
  vec3 n=normalize(vPortraitNormal), v=normalize(vPortraitView);
  if(dot(n,v)<0.)n=-n;
  vec3 l=normalize(mat3(viewMatrix)*keyDir);
  vec3 h=normalize(l+v);
  float k=dot(n,l), nv=max(0.,dot(n,v)), nh=max(0.,dot(n,h));
  float rim=pow(max(0.,1.-nv),3.)*smoothstep(-.25,.66,k);
  float lit=smoothstep(-.64,.24,k);
  vec3 c=base.rgb*tint;
#if defined(FACE) || defined(SKIN)
  // Recolour the two painted tones in linear space. Retain detail below
  // the shadow (ear folds, beard) and above the base (small highlights).
  float range=max(.0001,sourceBase.g-sourceShadow.g);
  float tone=clamp((c.g-sourceShadow.g)/range,0.,1.);
  vec3 old=mix(sourceShadow,sourceBase,tone);
  vec3 paint=mix(skinShadow,skinBase,tone);
  c*=paint/max(old,vec3(.0001));
#ifdef FACE
  vec2 d=vec2(abs(vRest.x)-cheeks.x,vRest.y-cheeks.y)/cheeks.zw;
  float flush=exp(-dot(d,d))*step(0.,vRest.z)*step(.00001,cheeks.x);
  c=mix(c,cheek,blush*flush);
#ifdef JAW
  // The MToon normals are deliberately flat. Read the visible surface
  // for this glancing light so it follows the jaw as the head turns.
  vec3 plane=cross(dFdx(vPortraitView),dFdy(vPortraitView));
  float facing=abs(dot(normalize(plane),v));
  float border=(1.-smoothstep(.09,.32,facing))*smoothstep(.033,.052,abs(vRest.x));
  border*=smoothstep(1.534,1.551,vRest.y)*(1.-smoothstep(1.62,1.66,vRest.y));
  c=mix(c,vec3(1.,.82,.57),.54*border);
#endif
#endif
#elif defined(CROP)
  c*=.98+.04*lit;
#elif defined(HAIR)
  // Filter each frequency as its period approaches two pixels.
  vec3 phase=vec3(1060.,502.,159.)*vStrand.x+vec3(7.,-4.,2.5)*vStrand.y;
  vec3 detail=1.-smoothstep(vec3(1.1),vec3(3.14),fwidth(phase));
  float fibre=sin(phase.x)*detail.x+.57*cos(phase.y)*detail.y;
  float streak=sin(phase.z)*detail.z;
  float zone=nh+.026*fibre+.035*streak;
  float band=smoothstep(.79,.94,zone)*(.55+.33*fibre+.14*streak);
  float silk=1.-smoothstep(.009,.062,abs(zone-.91));
  band+=silk*(.28+.13*fibre);
  c*=mix(vec3(.68,.6,.72),vec3(1.2,1.15,1.1),lit);
  c+=max(0.,band)*(.082+.43*c)*vec3(1.,.48,.16)+rim*(.055+.35*c)*vec3(1.,.54,.26);
#ifdef COPPER
  c.g=min(c.g,.61*min(1.,c.r));
  c.b=min(c.b,.45*c.r);
#endif
#elif defined(SCALES)
  // The daylight key is behind the actor. Reflect a tall light source
  // on the key side, with a weaker return from the opposite side.
  // Project onto the horizontal plane so the strip runs down the
  // jacket. Blend it out where the cloth rolls over the shoulder.
  vec2 side=normalize(vec2(l.x,.18+.46*abs(l.z)));
  vec2 axis=n.xz*inversesqrt(max(.001,dot(n.xz,n.xz)));
  float strip=max(0.,dot(axis,normalize(v.xz+side)));
  vec2 reflected=normalize(vec2(-side.x,side.y+.27));
  float fill=max(0.,dot(axis,normalize(v.xz+reflected)));
  float sheen=pow(strip,46.)+.66*pow(fill,46.);
  float gloss=pow(strip,217.)+.64*pow(fill,217.);
  float ridge=pow(nh,13.);
  float faceOn=1.-smoothstep(.62,.96,abs(n.y));
  vec3 band=sheen*vec3(1.68,.031,.029)+gloss*vec3(1.22,.142,.114);
  c*=.64+.38*lit;
  c+=c.r*(faceOn*band+ridge*vec3(1.3,.092,.075));
  c+=rim*vec3(.22,.015,.009);
#elif defined(CLOTH)
  c*=mix(vec3(.64,.57,.74),vec3(1.15,1.11,1.11),lit);
  c+=pow(nh,34.)*(.025+.16*c)+rim*(.032+.25*c);
#elif defined(METAL)
  vec3 r=reflect(-v,n);
  float sky=smoothstep(-.09,.02,r.y);
  float strip=1.-smoothstep(.012,.095,abs(r.y+.3-.27*r.x));
  c=c*(.38+.6*sky+.29*lit)+vec3(1.,.72,.28)*(.51*strip+.33*pow(nh,12.));
  c+=.86*pow(nh,60.)+vec3(.59,.45,.15)*rim;
#elif defined(GLASS)
  float shine=smoothstep(.91,.99,nh)+.25*pow(1.-nv,2.);
  c+=shine*vec3(.68,.76,.9);
#elif defined(EYE) && !defined(SCLERA)
  c*=.87+.16*lit;
  c+=.06*pow(nh,32.);
#endif
#if !defined(FACE) && !defined(SKIN) && !defined(SCLERA) && !defined(CROP)
  c*=mix(vec3(1.),keyColor,.36*lit);
#endif
  base.rgb=mix(base.rgb,c,gain);
#if !defined(GLASS) && !defined(FACE) && !defined(SKIN) && !defined(SCLERA) && !defined(CROP) && !defined(SCALES)
  base.rgb*=1.-edge*(1.-smoothstep(.0,.18,nv));
#endif
}
`

// 'cheeks' uses bind coordinates in metres [half separation, Y, radius X, radius Y].
// With no sun, light.keyDir.value can be animated directly in world space.
export function applyLook(
  root,
  {
    sun,
    colors = {},
    skinSource = [0xffffff, 0xaaaaaa],
    blush = 0.083,
    roles = {},
    cheeks = [0, 0, 1, 1],
    outline = true,
  } = {},
) {
  const light = {
    keyDir: { value: new T.Vector3(0.71, 1.107, -0.71).normalize() },
    keyColor: { value: new T.Color(0xfff1da) },
    gain: { value: 1 },
    sourceBase: { value: new T.Color(skinSource[0]) },
    sourceShadow: { value: new T.Color(skinSource[1]) },
    skinBase: { value: new T.Color(colors.skinBase ?? skinSource[0]) },
    skinShadow: { value: new T.Color(colors.skinShadow ?? skinSource[1]) },
    blush: { value: T.MathUtils.clamp(blush, 0, 1) },
    cheek: { value: new T.Color(colors.cheek ?? 0xe46247) },
    cheeks: { value: new T.Vector4(...cheeks) },
  }
  const cache = new Map()
  const target = new T.Vector3()
  function shade(src, role, mesh) {
    if (role === 'line' && /smile.*teeth.*tongue/i.test(mesh.name)) return enamel(src, mesh)
    if (!role || role === 'line') return src
    if (!['skin', 'face', 'hair', 'crop', 'metal', 'glass', 'eye', 'cloth'].includes(role))
      throw Error('Unknown material role ' + role)
    const variant =
      role === 'hair' && /copper/i.test(src.name)
        ? 'COPPER'
        : role === 'eye' && /sclera|eyewhite/i.test(mesh.name + src.name)
          ? 'SCLERA'
          : role === 'cloth' && /snakeskin/i.test(src.name)
            ? 'SCALES'
            : role === 'face' && /face.*jaw/i.test(mesh.name)
              ? 'JAW'
              : ''
    const id = src.uuid + role + variant
    if (cache.has(id)) return cache.get(id)
    const m = new T.MeshBasicMaterial({
      name: src.name,
      map: src.map ?? null,
      color: src.color ?? 0xffffff,
      vertexColors: src.vertexColors,
      opacity: src.opacity,
      transparent: src.transparent,
      alphaTest: src.alphaTest,
      side: src.side,
      depthWrite: src.depthWrite,
      toneMapped: false,
    })
    m.defines = { [role.toUpperCase()]: 1 }
    if (variant) m.defines[variant] = 1
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, light, {
        tint: { value: new T.Color(colors[role] ?? 0xffffff) },
        edge: { value: outline ? 0.38 : 0 },
      })
      s.vertexShader =
        pars +
        s.vertexShader.replace('#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )', '#if 1').replace(
          '#include <project_vertex>',
          `#include <project_vertex>
          vPortraitNormal=normalize(transformedNormal);
          vPortraitView=-mvPosition.xyz;
          vRest=position; vStrand=uv;`,
        )
      s.fragmentShader =
        pars +
        lighting +
        s.fragmentShader.replace(
          '#include <color_fragment>',
          '#include <color_fragment>\nportrait(diffuseColor);',
        )
    }
    m.customProgramCacheKey = () => 'portrait3' + role + variant
    if (sun)
      m.onBeforeRender = () => {
        sun.getWorldPosition(light.keyDir.value).sub(sun.target.getWorldPosition(target)).normalize()
        light.keyColor.value.copy(sun.color)
        light.gain.value = Math.min(1, sun.intensity / 2)
      }
    cache.set(id, m)
    return m
  }
  root.traverse((o) => {
    if (!o.isMesh || o.material?.isOutline) return
    const resolve = (m) => shade(m, roles[m.name] ?? roleOf(m.name, o.name), o)
    o.material = Array.isArray(o.material) ? o.material.map(resolve) : resolve(o.material)
  })
  return { light }
}

// At rest, the thin line between the rows is actually the mouth lining.
// Use the separation of the two central incisors to restore the tongue
// colour as the jaw opens. The expression data stays untouched.
function enamel(src, mesh) {
  const g = mesh.geometry
  const lining = 65 * 15 + 57 * 13
  const top = lining + 4 * 77 + 6 * 11 + 1
  const bottom = top + 8 * 77 + 65 * 3
  if (!g.morphTargetsRelative || !g.morphAttributes.position || g.attributes.position.count <= bottom)
    return src
  const gap = (a) => a.getY(top) - a.getY(bottom)
  const rest = gap(g.attributes.position)
  const offsets = g.morphAttributes.position.map(gap)
  const closed = { value: 0 }
  const m = src.clone()
  m.onBeforeRender = () => {
    const d = offsets.reduce((x, v, i) => x + v * mesh.morphTargetInfluences[i], rest)
    closed.value = 1 - T.MathUtils.smoothstep(d, 0.0016, 0.004)
  }
  m.onBeforeCompile = (s) => {
    s.uniforms.closed = closed
    s.vertexShader =
      'uniform float closed;\n' +
      s.vertexShader.replace(
        '#include <color_vertex>',
        `#include <color_vertex>
       if (gl_VertexID < ${lining}) vColor.rgb = mix(vColor.rgb, vec3(.63), closed);`,
      )
  }
  m.customProgramCacheKey = () => 'enamel'
  return m
}
