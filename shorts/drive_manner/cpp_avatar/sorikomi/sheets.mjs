import * as T from 'three'
import { person } from '../../lot3d/cast.mjs'
import { applyLook as kanamoriLook } from '../kanamori_v3/look.mjs'
import { applyLook as minaseLook } from '../v8/look/look.mjs'

function sheet(w, h, cols, rows) {
  const canvas = document.createElement('canvas')
  canvas.width = w * cols
  canvas.height = h * rows
  const c = canvas.getContext('2d')
  c.fillStyle = '#f7f7fa'
  c.fillRect(0, 0, canvas.width, canvas.height)
  return {
    put(i, image, title) {
      const x = w * (i % cols),
        y = h * Math.floor(i / cols)
      c.drawImage(image, x, y, w - 2, h - 2)
      if (!title) return
      c.font = 'bold 17px sans-serif'
      c.fillStyle = '#1d2638'
      c.fillRect(x, y + h - 34, Math.ceil(c.measureText(title).width) + 26, 32)
      c.fillStyle = '#ffffff'
      c.fillText(title, x + 12, y + h - 12)
    },
    save(name) {
      return window.save(name + '.jpg', canvas.toDataURL('image/jpeg', 0.96))
    },
  }
}
export async function expressions(p, stand, render, scene) {
  const vowels = ['aa', 'ih', 'ou', 'ee', 'oh']
  const cases = [
    'rest',
    'smug',
    'laugh',
    'pale',
    'sweat',
    'happy',
    'angry',
    'sad',
    'surprised',
    'relaxed',
    'blink',
    'blinkLeft',
    'blinkRight',
    'lookLeft',
    'lookRight',
    'lookUp',
    'lookDown',
    ...vowels,
  ]
  const moods = ['smug', 'laugh', 'pale', 'sweat']
  const list = cases.map((k) => [k, k === 'rest' ? {} : { [k]: 1 }])
  for (const k of moods) for (const v of vowels) list.push([k + ' + ' + v, { [k]: 1, [v]: 0.85 }])
  const board = sheet(300, 348, 6, Math.ceil(list.length / 3))
  for (const [i, [title, face]] of list.entries()) {
    stand(-0.085, face)
    for (const [j, a] of [0, 36].entries()) {
      scene.background = new T.Color(i % 2 === 0 ? 0xe1e6ed : 0xeef0f4)
      board.put(i * 2 + j, render(360, 418, 1.658, 0.295, a, 0, 0.035), j ? '' : title)
    }
  }
  await board.save('expressions')
}
export async function standing(p, stand, render, scene) {
  const board = sheet(500, 950, 5, 1)
  for (let i = 0; i < 5; i++) {
    scene.background = new T.Color(i % 2 ? 0xe6e9ee : 0xd6dfe8)
    stand(
      0,
      [
        { angry: 0.25, aa: 1 },
        { smug: 1 },
        { angry: 0.77, ih: 0.37 },
        { pale: 1, sweat: 1, oh: 0.51 },
        { sad: 0.86, sweat: 1 },
      ][i],
    )
    if (i === 0) {
      p.head(-0.12, -0.09, -0.05, 0.21)
      p.hand('right', [-0.275, 1.49, 0.33], [-1, -0.74, 0.02], [0.1, 1, 0.27], [0.2, 0.1, -1], 1.23)
      p.hand('left', [0.32, 1.025, 0.18], [1, -0.75, -0.8], [0, -0.92, 0.45], [0.34, 0.2, 1], 1.21)
    }
    if (i === 1) {
      p.head(-0.26, 0.23, 0.08, -0.04)
      p.hand('right', [-0.238, 1.038, 0.065], [-1, 0, -0.6], [0.7, -0.73, 0.1], [0, 0, 1], 0.43)
    }
    if (i === 2) {
      p.head(0.06, 0.25, 0.02, 0.14)
      p.hand('right', [-0.06, 1.438, 0.53], [-1, -0.5, 0.05], [0.61, 0.18, 1], [0, 1, 0], 1.15, true)
    }
    if (i === 3) {
      p.head(0.06, 0.1, 0.025, -0.06)
      p.both((sd, s) =>
        p.hand(
          sd,
          [0.335 * s, 1.013, 0.169],
          [s, -0.57, -0.53],
          [0.1 * s, -1, 0.38],
          [0.4 * s, 0.5, 1],
          0.075,
        ),
      )
    }
    if (i === 4) {
      p.head(0.28, 0, 0.04, 0.16)
      p.both((sd, s) =>
        p.hand(
          sd,
          [0.125 * s, 1.579, 0.132],
          [s, -0.4, 0.82],
          [-0.33 * s, 0.82, -0.3],
          [0.02, 0.43, 0.82],
          0.115,
        ),
      )
    }
    board.put(i, render(700, 1330, 0.91, 1.95, [-18, 21, 27, 7, 19][i], 4, 0.07))
  }
  await board.save('standing')
}
export async function hands(p, stand, render, scene) {
  const board = sheet(620, 540, 2, 2)
  const hand = (bend, point) =>
    p.hand('right', [-0.405, 1.47, 0.305], [-1, -1, -0.4], [0.04, 0.92, 0.4], [1, -0.05, 0.06], bend, point)
  scene.background = new T.Color(0xe0e5eb)
  for (let i = 0; i < 4; i++) {
    stand(0)
    if (i === 3) {
      board.put(i, render(930, 810, 0.076, 0.254, 28, 18, 0.064, 0.16))
      continue
    }
    hand([0.08, 0.94, 1.12][i], i === 2)
    const v = p.b('rightHand').getWorldPosition(new T.Vector3())
    board.put(i, render(930, 810, v.y + (i === 1 ? 0.042 : 0.068), 0.246, [154, 13, -49][i], 15, v.z, v.x))
  }
  await board.save('hands')
}
export async function cast(scene, sun, p, stand, render) {
  const board = sheet(550, 715, 3, 2)
  const minase = await person('../cpp_avatar/out/minase_v8.vrm'),
    kana = await person('../cpp_avatar/kanamori_v3/out/kanamori_v3.vrm')
  const { light } = minaseLook(minase.r)
  light.uScene.value = 0.2
  light.uRing.value = 1.4
  light.uBlush.value = 1.7
  light.uKeyC.value.set(1.62, 1.33, 1.14)
  light.uAmb.value.set(0.74, 0.62, 0.6)
  light.uKeyD.value.set(-0.55, 0.85, 0.9).normalize()
  kanamoriLook(kana.r, {
    sun,
    skinSource: [0xfed1b2, 0xe59361],
    colors: { skinBase: 0xfed1b2, skinShadow: 0xe59361, cheek: 0xff8859 },
    cheeks: [0.047, 1.609, 0.017, 0.01],
    blush: 0.235,
  })
  scene.add(minase.r, kana.r)
  const actors = [minase, p, kana]
  for (const [i, actor] of actors.entries()) {
    for (const a of actors) a.r.visible = a === actor
    actor.place(0, 0, 0)
    if (i === 1) stand(-0.155, { smug: 0.83 })
    const a = [16, -16, -16][i]
    scene.background = new T.Color(0xd6dfe8)
    board.put(i, render(660, 858, [1.51, 1.63, 1.63][i], 0.414, a, 0, 0.046))
    board.put(i + 3, render(660, 858, 0.91, 1.951, 0))
  }
  scene.remove(minase.r, kana.r)
  p.r.visible = true
  await board.save('compare_cast')
}
