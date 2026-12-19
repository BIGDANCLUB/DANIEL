import { sheet } from '../../v4/sheets.mjs'
import { scaleOf, unit, versions } from './studio.mjs'

const navy = '#202139',
  gray = '#585973',
  green = '#236958'
const portraits = {
  front: { label: '正面', yaw: 0, y: 106, z: 16, span: 260 },
  angle: { label: '斜め', yaw: -32, y: 106, z: 18, span: 260 },
  side: { label: '横顔', yaw: -90, y: 106, z: 25, span: 260 },
  close: { label: '顔のアップ', yaw: 0, y: 134, z: 46, span: 124 },
}
const poses = [
  ['まじめ', 'Stand'],
  ['少し笑う', 'Smile'],
  ['きびしい', 'Stern'],
]
const lightName = { day: '昼の町', cabin: '車内' }
const centered = [26, navy, 700, 'center']

export function grid(title, note, columns, rows, w, h, images) {
  const top = 192,
    left = rows === versions ? 105 : 136,
    gap = 12
  const width = left + columns.length * (w + gap) + 24
  const { box, text, place, jpg } = sheet(width, top + rows.length * (h + gap) + 24)
  box(0, 0, width, 126, navy)
  box(38, 30, 5, 68, '#d5988a')
  text(65, 45, title, 39, 'white', 700)
  text(66, 91, note, 22, '#e3dfde')
  text(width - 40, 63, '警察官   /   V2', 32, '#f5d1bf', 700, 'right')
  for (const [j, col] of columns.entries()) {
    const x = left + j * (w + gap)
    text(x + w / 2, 159, col, ...centered)
    for (const [i, label] of rows.entries()) {
      const y = top + i * (h + gap)
      if (!j) {
        box(36, y, left - 48, h, i ? green : gray)
        text((left + 24) / 2, y + h / 2, label, rows === versions ? 28 : 24, 'white', 700, 'center')
      }
      place(images[i][j], x, y, w, h)
    }
  }
  return jpg()
}

export function album(draw, background) {
  const result = {},
    cached = {}
  const portrait = (key, camera, w, h, plate) => {
    const { place, c } = sheet(w, h)
    if (plate) place(plate, 0, 0, w, h)
    const frame = draw(key, { ...camera, w: 2 * w, h: 2 * h, bg: plate ? null : 0xf2f0ea })
    place(frame, 0, 0, w, h)
    return c
  }
  // location() takes Minase drawing coordinates. Preserve metres, lens,
  // yaw and crop with one backdrop shared over both rows and every emotion.
  function plate(cam, w, h) {
    const scale = unit / scaleOf('minase')
    return background({
      ...cam,
      span: cam.span * scale,
      distance: cam.distance * scale,
      y: 94 + (cam.y - 106) * scale,
      w: 2 * w,
      h: 2 * h,
    })
  }
  for (const light of ['day', 'cabin']) {
    for (const [id, camera] of Object.entries(portraits)) {
      const name = light + '_' + id
      result[name] = () => {
        const w = id === 'close' ? 744 : 616,
          h = id === 'close' ? 672 : 692
        const cam = { ...camera, light, distance: 975 }
        const bg = plate(cam, w, h)
        const frames = versions.map((k) => poses.map(([, take]) => portrait(k, { ...cam, take }, w, h, bg)))
        cached[name] = { frames, label: lightName[light] + '  ・  ' + camera.label }
        return grid(
          lightName[light] + '  /  ' + camera.label,
          '上段は v1、下段は v2 です。カメラと光をそろえ、同じ時刻の表情を並べました。',
          poses.map(([s]) => s),
          versions,
          w,
          h,
          frames,
        )
      }
    }
  }
  result.overview = () => {
    const ids = ['day_front', 'day_angle', 'cabin_side', 'cabin_close']
    const col = [0, 1, 0, 2]
    const images = versions.map((k, i) =>
      ids.map((name, j) => {
        const image = cached[name].frames[i][col[j]]
        // Crop the wider close-up to this sheet's panel without stretching.
        const w = 536,
          h = 602,
          scale = Math.max(w / image.width, h / image.height)
        const { c, place } = sheet(w, h)
        place(
          image,
          (w - image.width * scale) / 2,
          (h - image.height * scale) / 2,
          image.width * scale,
          image.height * scale,
        )
        return c
      }),
    )
    return grid(
      '警察官の顔  /  v1 と v2',
      '左から、まじめ・少し笑う・まじめ・きびしい。上段は v1、下段は v2 です。',
      ids.map((name) => cached[name].label),
      versions,
      536,
      602,
      images,
    )
  }
  const study = (title, note, labels, cameras, w, h) =>
    grid(
      title,
      note,
      labels,
      versions,
      w,
      h,
      versions.map((k) => cameras.map((cam) => portrait(k, cam, w, h))),
    )
  result.hair_light = () =>
    study(
      '短髪のつやとほおの影',
      '右の二列はカメラを固定し、光の向きだけを変えました。',
      ['後ろ斜め', 'こめかみ', '右からの光', '左からの光'],
      [
        { yaw: 145, z: -19, span: 147, y: 103 },
        { yaw: -80, span: 132, y: 112, z: 11 },
        { span: 146, y: 128, z: 28 },
        { light: 'reverse', span: 146, y: 128, z: 28 },
      ],
      502,
      532,
    )
  result.vowels = () =>
    study(
      '会話とまばたき',
      '左の五列は同じ母音を重ねた口です。右端は「きびしい」のまばたきです。',
      ['あ', 'い', 'う', 'え', 'お', '目を閉じる'],
      [
        ...['aa', 'ih', 'ou', 'ee', 'oh'].map((k) => ({
          span: 98,
          y: 140,
          z: 50,
          face: { [k]: 1, firm: 0.62 },
          yaw: -18,
        })),
        { span: 98, y: 140, z: 50, take: 'Stern', time: 0.23, yaw: -18 },
      ],
      422,
      394,
    )
  result.body = () =>
    study(
      '全身と演技',
      '制服、制帽、タブレットも含めて、同じカメラで比べました。',
      ['直立', '歩く', 'タブレットを見せる', '手で合図する'],
      [
        {},
        { take: 'Walk', time: 0.94, yaw: -32, z: 205 },
        { take: 'Tablet', time: 1.5, yaw: 12 },
        { take: 'Signal', time: 1.1, yaw: 21 },
      ].map((c) => ({ span: 1346, y: 607, distance: 0, z: 6, ...c })),
      432,
      858,
    )
  // Equal physical framing across characters. Shift the centre vertically
  // for the difference in height, without scaling either person's head.
  function cast(keys, labels) {
    const pair = keys.length === 2
    const w = pair ? 800 : 544,
      h = pair ? 780 : 622
    const rows = ['day', 'cabin'].map((light, i) => {
      const cam = { light, distance: 975, span: pair ? 261 : 265, y: 106, z: 18, yaw: i ? -29 : 0 }
      const bg = plate(cam, w, h)
      return keys.map((k) => {
        const factor = unit / scaleOf(k)
        const y = { v2: 106, minase: 94, kanamori: 97, staff: 101 }[k]
        return portrait(
          k,
          { ...cam, y, span: cam.span * factor, distance: cam.distance * factor, z: cam.z * factor },
          w,
          h,
          bg,
        )
      })
    })
    return grid(
      pair ? '水無瀬と警察官' : '四人の顔と輪郭',
      '上段は昼の町で正面から、下段は車内で斜めから。人物ごとにカメラの高さを合わせました。',
      labels,
      ['昼の町', '車内'],
      w,
      h,
      rows,
    )
  }
  result.minase = () => cast(['minase', 'v2'], ['水無瀬  v4', '警察官  v2'])
  result.cast = () =>
    cast(['minase', 'kanamori', 'staff', 'v2'], ['水無瀬  v4', '金森  v2', '店員  v2', '警察官  v2'])
  return result
}
