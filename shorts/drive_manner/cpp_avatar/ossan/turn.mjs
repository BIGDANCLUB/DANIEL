import * as T from 'three'
import { contact } from '../../highway3d/studio.mjs'

export async function turn(scene, stand, render, preview) {
  const bg = document.createElement('canvas')
  bg.width = 540
  bg.height = 960
  const c = bg.getContext('2d')
  const wash = c.createLinearGradient(0, 0, 0, 960)
  wash.addColorStop(0, '#c3d0df')
  wash.addColorStop(0.65, '#f3f6fa')
  wash.addColorStop(1, '#d0dbe3')
  c.fillStyle = wash
  c.fillRect(0, 0, 540, 960)
  const tex = new T.CanvasTexture(bg)
  tex.colorSpace = T.SRGBColorSpace
  scene.background = tex
  contact(scene, 0, 0.035, 1.27, 0.79, 0, 0.23)
  for (const s of [-1, 1]) contact(scene, s * 0.156, 0.04, 0.31, 0.55, 0, 0.66)
  const frames = 6 * 24
  for (const close of [false, true]) {
    stand(close ? -0.25 : -0.3, close ? { smug: 0.91, lookDown: 0.37 } : { lookDown: 0.32 })
    for (let i = 0; i < frames; i++) {
      if (preview && ![0, 18, 36, 72, 126].includes(i)) continue
      const angle = (360 * i) / frames
      const cv = close
        ? render(1080, 1920, 1.594, 0.513, angle, 0, -0.003)
        : render(1080, 1920, 0.895, 1.973, angle, 5, 0.023)
      if (preview)
        await window.save((close ? 'head' : 'body') + i + '.jpg', cv.toDataURL('image/jpeg', 0.955))
      else await window.frame(cv.toDataURL('image/jpeg', 0.975))
    }
  }
}
