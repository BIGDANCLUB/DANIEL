import { applyLook as portrait } from '../kanamori_v3/look.mjs'

export function applyLook(root, { sun, ...options } = {}) {
  return portrait(root, {
    sun,
    skinSource: [0xffceaa, 0xce8662],
    colors: { skinBase: 0xffceaa, skinShadow: 0xce8662, cheek: 0xff835c },
    cheeks: [.051, 1.639, .014, .009],
    blush: .095,
    ...options,
  })
}
