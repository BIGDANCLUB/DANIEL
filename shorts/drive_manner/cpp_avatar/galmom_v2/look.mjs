import { applyLook as portrait } from '../kanamori_v3/look.mjs'

export function applyLook(actor, { sun } = {}) {
  return portrait(actor, {
    sun,
    skinSource: [0xffc392, 0xd77e54],
    colors: { cheek: 0xff774d, hair: 0xfff9f1 },
    cheeks: [0.044, 1.352, 0.017, 0.008],
    blush: 0.13,
    roles: { Kinran: 'line', 'Botan and butterflies': 'line', Hishi: 'line' },
  })
}
