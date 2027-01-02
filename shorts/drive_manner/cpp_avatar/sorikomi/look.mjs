import { applyLook as portrait } from '../kanamori_v3/look.mjs'

// VRM carries a standalone forehead shade. With the studio shader the same
// expression can shade the animated lids as well, without tinting the eyeballs.
export function applyLook(root, { sun, ...options } = {}) {
  const api = portrait(root, {
    sun,
    skinSource: [0xffceaa, 0xce8662],
    colors: { skinBase: 0xffceaa, skinShadow: 0xce8662, cheek: 0xff835c },
    cheeks: [0.051, 1.639, 0.014, 0.009],
    blush: 0.095,
    ...options,
  })
  let shade
  const materials = new Set()
  root.traverse((o) => {
    if (!o.isMesh) return
    if (/Dread/.test(o.name)) shade = o
    for (const m of [o.material].flat()) if (m.defines?.FACE || m.defines?.CROP) materials.add(m)
  })
  if (!shade || !materials.size) return api
  const weight = shade.morphTargetDictionary.pale
  shade.visible = false
  const pale = { value: 0 }
  for (const m of materials) {
    const compile = m.onBeforeCompile,
      update = m.onBeforeRender,
      key = m.customProgramCacheKey()
    m.onBeforeRender = function (...args) {
      update?.apply(this, args)
      pale.value = shade.morphTargetInfluences[weight]
    }
    m.onBeforeCompile = function (shader, renderer) {
      compile.call(this, shader, renderer)
      shader.uniforms.fear = pale
      shader.fragmentShader =
        'uniform float fear;\n' +
        shader.fragmentShader.replace(
          'base.rgb=mix(base.rgb,c,gain);',
          `base.rgb=mix(base.rgb,c,gain);
         float edgeBlue=smoothstep(1.635,1.677,vRest.y+.003*cos(vRest.x*72.));
         edgeBlue*=1.-smoothstep(1.699,1.724,vRest.y+3.*vRest.x*vRest.x);
         edgeBlue*=1.-smoothstep(.032,.063,abs(vRest.x));
         edgeBlue*=smoothstep(.055,.069,vRest.z);
         #ifdef CROP
           edgeBlue*=smoothstep(.40,.88,base.r);
         #endif
         float streak=.97+.03*sin(vRest.x*1170.);
         vec3 shock=vec3(.205,.231,.435)*streak*clamp(base.r,.49,1.);
         base.rgb=mix(base.rgb,shock,edgeBlue*fear*.94);`,
        )
    }
    m.customProgramCacheKey = () => key + '-fear'
  }
  return api
}
