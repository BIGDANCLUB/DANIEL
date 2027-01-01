import { applyLook } from '../kanamori_v3/look.mjs'

// Source directory, version, eye line, base, shade, cheek and strength.
export const cast = {
  police: ['police', 2, 1.576, 0xfbd2b5, 0xdf905e, 0xff8859, 0.115],
  mob1: ['mobs', 1, 1.587, 0xfbd9c6, 0xe39b74, 0xff865d, 0.09],
  mob2: ['mobs', 1, 1.585, 0xffddcb, 0xeaa17e, 0xff7958, 0.116],
  staff: ['staff', 2, 1.577, 0xfedeca, 0xe99a74, 0xff8662, 0.12],
  priest: ['shrine', 1, 1.587, 0xfbd8c3, 0xe19b73, 0xff896a, 0.082],
  mob3: ['mobs', 1, 1.596, 0xeec09e, 0xc88359, 0xf27c52, 0.1],
  husband: ['husband', 1, 1.577, 0xfddbc5, 0xe29870, 0xff8155, 0.095],
  kowamote: ['kowamote', 1, 1.792, 0xf6c39f, 0xd88a60, 0xf38156, 0.06],
  tokuda: ['tokuda', 1, 1.396, 0xffd9bd, 0xe79a76, 0xff805d, 0.14],
}
export function applyCastLook(name, root, { sun } = {}) {
  const [, , y, skinBase, skinShadow, cheek, blush] = cast[name]
  const roles = {
    'Ink and silver': 'hair',
    'Polarised smoke': 'glass',
    Steel: 'metal',
    'Chestnut perm': 'hair',
    'Tokuda | warm chestnut': 'eye',
    'Tunic folds': 'cloth',
    'Trouser folds': 'cloth',
  }
  if (name === 'mob1') roles['mob1 | Brass and buttons'] = 'line'
  const result = applyLook(root, {
    sun,
    roles,
    skinSource: [skinBase, skinShadow],
    colors: { skinBase, skinShadow, cheek },
    cheeks: [0.043, y - 0.021, 0.018, 0.011],
    blush,
    outline: false,
  })
  // The cafe and commuter MToon materials split their pigment between diffuse and emission.
  // MeshBasicMaterial reads the complete pigment directly from the map.
  const tuned = new Set()
  root.traverse((o) => {
    for (const m of [o.material].flat()) {
      if (m?.defines?.FACE) m.color.setHex(0xffffff)
      if (!m || tuned.has(m)) continue
      tuned.add(m)
      const factor = m.defines?.HAIR
        ? 0.24
        : m.defines?.CLOTH
          ? name === 'mob1' || name === 'staff' || name === 'priest'
            ? 0.39
            : 0.72
          : 1
      if (factor < 1 && name !== 'police') {
        const before = m.onBeforeCompile,
          cache = m.customProgramCacheKey()
        m.onBeforeCompile = (s) => {
          before(s)
          s.fragmentShader = s.fragmentShader.replace(
            'mix(base.rgb,c,gain)',
            'mix(base.rgb,c,gain*' + factor + ')',
          )
        }
        m.customProgramCacheKey = () => cache + factor
      }
    }
  })
  // The fourth (zero-based) swatch of the double-sided vest fabric is
  // reserved for reflective tape. Keep the blue pockets and piping matte.
  if (name === 'police') {
    const seen = new Set()
    root.traverse((o) => {
      for (const m of [o.material].flat()) {
        if (m?.name !== 'Two sided fabric' || seen.has(m)) continue
        seen.add(m)
        const prior = m.onBeforeCompile
        m.onBeforeCompile = (s) => {
          prior(s)
          s.fragmentShader = s.fragmentShader.replace(
            'portrait(diffuseColor);',
            `
       portrait(diffuseColor);
       if(vStrand.y>.5 && vStrand.x>.3334 && vStrand.x<.6666){
          vec3 nn=normalize(vPortraitNormal),vv=normalize(vPortraitView);
          vec3 ll=normalize(mat3(viewMatrix)*keyDir);
          float flash=pow(abs(dot(nn,normalize(vv+.44*ll))),12.);
          float silver=smoothstep(.25,.53,diffuseColor.b);
          diffuseColor.rgb+=gain*(.12+.41*flash)*mix(vec3(.43,.52,.023),vec3(.86,.97,1.),silver);
       }`,
          )
        }
        m.customProgramCacheKey = () => 'patrol_tape'
      }
    })
  }
  return result
}
