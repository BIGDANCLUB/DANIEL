// Composite the untouched WebGL frames over one shared plate per camera.
// All samples use the same controls on each version, including eye direction.
import { sheet } from '../../v4/sheets.mjs'
import { faces } from './faces.mjs'
import { location } from './location.mjs'

const navy = '#202139',
  old = '#595a71',
  current = '#21685b',
  ruby = '#943249'
const versions = ['v1', 'v2']
const views = {
  front: { label: '正面', span: 247, y: 119, z: 8, yaw: 0 },
  angle: { label: '斜め', span: 247, y: 119, z: 7, yaw: -34 },
  side: { label: '横顔', span: 247, y: 119, z: 2, yaw: -90 },
  close: { label: '顔のアップ', span: 131, y: 141, z: 57, yaw: 0 },
}
const mode = (light) => (light === 'day' ? '昼の町' : '車内')
export function board(w, h, title, note, tag = '金森   /   V2') {
  const page = sheet(w, h)
  page.box(0, 0, w, 126, navy)
  page.box(42, 28, 6, 71, '#e0a182')
  page.text(70, 44, title, 38, 'white', 700)
  page.text(71, 91, note, 22, '#e5dfde')
  page.text(w - 40, 64, tag, 31, '#f5d1bf', 700, 'right')
  return page
}
function pairs(title, subtitle, items, cols, w, h, photo) {
  const gap = 10,
    x0 = 100,
    stride = 2 * h + 102
  const page = board(
    x0 + (w + gap) * cols + 26,
    146 + Math.ceil(items.length / cols) * stride,
    title,
    subtitle,
  )
  const { text, place, box } = page
  for (const [i, item] of items.entries()) {
    const x = x0 + (i % cols) * (w + gap),
      top = 199 + Math.floor(i / cols) * stride
    text(x + w / 2, top - 33, item[0], 24, navy, 700, 'center')
    for (const [j, key] of versions.entries()) {
      const y = top + j * (h + gap)
      if (i % cols === 0) {
        box(33, y, 56, h, j ? current : old)
        text(61, y + h / 2, key, 25, 'white', 700, 'center')
      }
      place(photo(item, key), x, y, w, h)
    }
  }
  return page.jpg()
}
const shared = '同じカメラと光で撮影。各組の上が v1、下が v2 です。'
function portraits(draw) {
  const w = 450,
    h = 480
  let renderBackground
  const plates = new Map(),
    shots = new Map()
  async function prepare(light, view) {
    const id = light + '_' + view
    if (plates.has(id)) return
    renderBackground ??= await location()
    const opts = { ...views[view], w: w * 2, h: h * 2, light, distance: 920, bg: null }
    plates.set(id, { opts, backdrop: renderBackground(opts) })
  }
  function shot(key, light, view, i) {
    const id = light + '_' + view
    const name = id + '_' + key + '_' + i
    if (shots.has(name)) return shots.get(name)
    const { opts, backdrop } = plates.get(id)
    const frame = sheet(w, h)
    frame.place(backdrop, 0, 0, w, h)
    frame.place(draw(key, { ...opts, face: faces[i][1] }), 0, 0, w, h)
    if (i === 0 || (view === 'close' && i < 6)) shots.set(name, frame.c)
    return frame.c
  }
  const pages = {}
  for (const light of ['day', 'cabin']) {
    for (const [name, v] of Object.entries(views)) {
      pages[light + '_' + name] = async () => {
        await prepare(light, name)
        return pairs(
          mode(light) + '  /  ' + v.label,
          shared + '　左右は本人から見た方向です。',
          faces,
          5,
          w,
          h,
          (item, key) => shot(key, light, name, faces.indexOf(item)),
        )
      }
    }
    pages[light + '_angles'] = async () => {
      const items = Object.entries(views).map(([name, v]) => [v.label, name])
      for (const [, name] of items) await prepare(light, name)
      return pairs(mode(light) + 'の金森', shared, items, 4, w, h, ([, name], key) =>
        shot(key, light, name, 0),
      )
    }
  }
  pages.overview = async () => {
    const items = [
      ['day', 'front'],
      ['day', 'angle'],
      ['cabin', 'side'],
      ['cabin', 'close'],
    ].map(([light, name]) => [mode(light) + '  ・  ' + views[name].label, light, name])
    for (const [, light, name] of items) await prepare(light, name)
    return pairs(
      '金森の顔  /  v1 と v2',
      '基本のにやにやを比較。' + shared,
      items,
      4,
      w,
      h,
      ([, light, name], key) => shot(key, light, name, 0),
    )
  }
  pages.expressions = async () => {
    await prepare('day', 'close')
    return pairs('金森の表情  /  昼の町', shared, faces.slice(0, 6), 6, w, h, (item, key) =>
      shot(key, 'day', 'close', faces.indexOf(item)),
    )
  }
  return pages
}

async function reference(draw) {
  const rows = [
    ['正面', 'front', [520, 0, 208, 225], { span: 225, y: 112, z: 0 }],
    ['斜め', 'angle', [449, 0, 226, 240], { span: 225, y: 112, z: 4, yaw: -40, pitch: -5 }],
    ['横顔', 'side', [294, 0, 298, 320], { span: 225, y: 112, z: 0, yaw: -90, pitch: -4 }],
    ['見下し笑い', 'face', null, { face: faces[6][1] }],
    ['おどろき', 'surprise', null, { face: faces[2][1] }],
    ['しょんぼり', 'sad', null, { face: faces[3][1] }],
  ]
  const size = 494,
    pad = 12,
    stride = size + pad
  const { ctx, box, text, place, jpg } = board(
    3 * stride + 264,
    224 + stride * rows.length,
    '金森の下絵とモデル',
    '原画の顔を切り出し、表情と輪郭を見比べました。斜めと横は絵に合わせたおおよその角度です。',
  )
  for (const [j, label] of ['下絵', 'v1', 'v2'].entries())
    text(222 + j * stride + size / 2, 163, label, 26, j === 2 ? current : navy, 700, 'center')
  for (const [i, [label, file, crop, opts]] of rows.entries()) {
    const y = 194 + i * stride
    text(39, y + size * 0.5, label, 24, ruby, 700)
    const img = new Image()
    img.src = '/art/kanamori3d/' + file + '.png'
    await img.decode()
    const [l, t, w, h] = crop ?? [0, 0, img.width, img.height]
    box(222, y, size, size, 'white')
    ctx.drawImage(img, l, t, w, h, 222 + (size * (1 - w / h)) / 2, y, (size * w) / h, size)
    for (const [j, key] of versions.entries()) {
      const frame = draw(key, { w: size * 2, h: size * 2, span: 106, y: 136, z: 60, ...opts })
      place(frame, 222 + (j + 1) * stride, y, size, size)
    }
  }
  return jpg()
}

async function style(lineup, all) {
  const names = all ? ['minase', 'v2', 'staff', 'police'] : ['minase', 'v2']
  const labels = ['水無瀬  v4', '金森  v2', '店員  v2', '警察官  v2']
  const cell = all ? 680 : 764,
    w = cell * names.length,
    h = all ? 770 : 742
  const rows = all ? [0] : [0, -30]
  const { text, place, jpg } = board(
    w + 72,
    230 + rows.length * (h + 12),
    all ? '4人の顔と衣装' : '水無瀬と金森',
    '昼の光で同時に撮影。足元の高さと縮尺をそろえました。',
    '画風の比較',
  )
  for (const [i] of names.entries())
    text(36 + (i + 0.5) * cell, 165, labels[i], 25, i === 1 ? ruby : navy, 700, 'center')
  for (const [i, yaw] of rows.entries())
    place(await lineup(names, yaw, w * 1.5, h * 1.5), 36, 200 + (h + 12) * i, w, h)
  return jpg()
}
export function comparisons(draw, lineup, cast) {
  if (cast) return { cast: () => style(lineup, true) }
  return {
    minase: () => style(lineup, false),
    reference: () => reference(draw),
    hair_light: () => {
      const items = [
        ['後ろ', { yaw: 180 }],
        ['後ろ斜め', { yaw: 126 }],
        ['右からの光', {}],
        ['左からの光', { light: 'reverse' }],
      ]
      return pairs(
        '髪のつやとほおの影',
        '右の2列は、カメラを固定して太陽の左右を入れ替えました。',
        items,
        4,
        480,
        510,
        ([, opts], key) => draw(key, { w: 960, h: 1020, span: 230, y: 112, bg: 0xeeeae6, ...opts }),
      )
    },
    ...portraits(draw),
  }
}
