// あおる男（cpp_avatar/sorikomi）の読み込み先
import { applyLook } from '../cpp_avatar/sorikomi/look.mjs'
import { sorikomi } from '../cpp_avatar/sorikomi/driver.mjs'
export const MAN = { file: 'sorikomi/out/sorikomi_v1.vrm', look: (r, sun) => applyLook(r, { sun }), seat: sorikomi, belt: (_, B, K) => K }
