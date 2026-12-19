// Contact sheets are drawn from the two WebGL frames without retouching.
// All measurements below are in pixels of the original turnaround.
const navy = '#202139',
  gray = '#585973',
  plum = '#923848',
  blue = '#236958',
  paper = '#f8f6f2'
export function sheet(w, h) {
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  const ctx = c.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  const box = (x, y, width, height, color) => {
    ctx.fillStyle = color
    ctx.fillRect(x, y, width, height)
  }
  const text = (x, y, str, size = 24, color = navy, weight = 500, align = 'left') => {
    ctx.textAlign = align
    ctx.textBaseline = 'middle'
    ctx.font = weight + ' ' + size + 'px "Noto Sans CJK JP", sans-serif'
    ctx.fillStyle = color
    ctx.fillText(str, x, y)
  }
  const header = (title, subtitle) => {
    box(0, 0, w, 126, navy)
    box(42, 30, 5, 69, '#d5988a')
    text(68, 45, title, 39, 'white', 700)
    text(69, 91, subtitle, 22, '#e3dfde')
    text(w - 43, 63, '水無瀬   /   V4', 32, '#f5d1bf', 700, 'right')
  }
  const place = (img, x, y, width = img.width, height = img.height) => ctx.drawImage(img, x, y, width, height)
  const jpg = () => c.toDataURL('image/jpeg', 0.96)
  box(0, 0, w, h, paper)
  return { ctx, c, box, text, header, place, jpg }
}

async function reference(src) {
  const im = new Image()
  im.src = src
  await im.decode()
  return im
}
// For the individual pose drawings we measured the crown and chin on
// a 680 px proof. The same uniform transform is used for both versions.
const references = [
  ['三面図   正面', null, 284, 0, 1, 0, {}],
  ['三面図   横顔', null, 760, 0, 1, -90, {}],
  ['正面   049', '049', 354.6, -5.7, 2.86, 0, {}],
  ['斜め   012', '012', 270, -4.5, 2.21, 29, { surprised: 0.9, lookRight: 0.45 }, -7],
  ['横顔   011', '011', 326, -6.6, 2.26, -90, {}],
]
const acting = [
  ['笑う   051', '051', 355, -3.3, 2.89, 0, { happy: 1 }, -4],
  ['おこる   058', '058', 358, -2.3, 3.05, 0, { angry: 1 }, 7],
  ['おどろく   012', '012', 270, -4.5, 2.21, 29, { surprised: 0.9, lookRight: 0.45 }, -7],
  ['泣く   057', '057', 358, -5.4, 3.12, 0, { sad: 1 }, 1],
]
export function expressions(draw) {
  return overlay(draw, acting)
}
export async function overlay(draw, poses = references) {
  const side = 504,
    gap = 10,
    margin = 40,
    top = 192,
    stride = side + 62
  const { ctx, box, text, header, place, jpg } = sheet(
    margin * 2 + side * 4 + 3 * gap,
    top + stride * poses.length + 14,
  )
  header(
    poses === acting ? '表情を原画と比較' : '原画に重ねた顔の位置',
    '頭頂とあごを目安に大きさをそろえ、右端では原画と v4 を半分ずつの濃さで重ねました。',
  )
  const left = (i) => margin + i * (side + gap)
  for (const [i, name] of ['原画', 'v3', 'v4', '原画 ＋ v4'].entries())
    text(left(i) + side / 2, 160, name, 26, i === 2 ? blue : navy, 700, 'center')
  for (const [j, [caption, file, cx, cy, scale, yaw, face, pitch = 0]] of poses.entries()) {
    let img = await reference(file ? '/poses/' + file + '.png' : '/cpp_avatar/ref_turnaround.webp')
    const k = file ? img.width / 680 : 1
    const ref = sheet(side, side)
    ref.box(0, 0, side, side, 'white')
    const y = top + j * stride
    // A square spanning 186 units, with sheet y=92 at its centre.
    const z = side / (186 * scale * k)
    ref.place(img, side / 2 - cx * k * z, side / 2 - (cy + 92 * scale) * k * z, img.width * z, img.height * z)
    place(ref.c, left(0), y)
    for (const [i, key] of ['v3', 'v4'].entries()) {
      const frame = draw(key, { w: side * 2, h: side * 2, span: 186, y: 92, yaw, pitch, face })
      place(frame, left(i + 1), y, side, side)
      if (key === 'v4') {
        place(ref.c, left(3), y)
        ctx.globalAlpha = 0.5
        place(frame, left(3), y, side, side)
        ctx.globalAlpha = 1
      }
    }
    text(left(0) + 8, y + side + 26, caption, 23, gray, 600)
    text(
      left(3) + side - 8,
      y + side + 26,
      '横 ' + Math.abs(yaw) + '°' + (pitch ? '　上下 ' + pitch + '°' : ''),
      23,
      gray,
      600,
      'right',
    )
    box(left(0), y + side + 51, 4 * side + gap * 3, 1, '#d5d1cb')
  }
  return jpg()
}

export const portraits = {
  front: { label: '正面', yaw: 0, span: 200, y: 97, z: 12, distance: 832 },
  angle: { label: '斜め', yaw: -32, span: 204, y: 97, z: 9, distance: 832 },
  side: { label: '横顔', yaw: -90, span: 204, y: 97, z: 0, distance: 832 },
  close: { label: '顔のアップ', yaw: 0, span: 119, y: 119, z: 44, distance: 832 },
}
const moods = [
  ['ふつう', {}],
  ['笑う', { happy: 1 }],
  ['おこる', { angry: 1 }],
  ['おどろく', { surprised: 1 }],
  ['泣く', { sad: 1 }],
]
const versions = ['v3', 'v4']
const title = (light) => (light === 'day' ? '昼の町' : '車内')
function paired(head, sub, columns, w, h, images) {
  const gap = 10,
    left = 108,
    top = 194
  const { header, box, text, place, jpg } = sheet(left + columns.length * (w + gap) + 31, top + 2 * h + 61)
  header(head, sub)
  for (const [i, key] of versions.entries()) {
    const y = top + i * (h + 12),
      color = i === 0 ? gray : blue
    box(36, y, 58, h, color)
    text(65, y + h * 0.5, key, 29, 'white', 700, 'center')
    for (const [j, name] of columns.entries()) {
      const x = left + j * (w + gap)
      if (i === 0) text(x + w * 0.5, top - 33, name, 26, navy, 700, 'center')
      place(images[i][j], x, y, w, h)
    }
  }
  return jpg()
}
export function photographer(draw, background) {
  const w = 536,
    h = 604,
    rows = {}
  function portrait(light, id) {
    const pose = portraits[id]
    const options = { ...pose, w: w * 2, h: h * 2, light, bg: null, take: 'Vowels' }
    const bg = background(options)
    const images = versions.map((key) =>
      moods.map(([, face]) => {
        const frame = draw(key, { ...options, face })
        const { place, c } = sheet(w, h)
        place(bg, 0, 0, w, h)
        place(frame, 0, 0, w, h)
        return c
      }),
    )
    rows[light + '_' + id] = images.map((row) => row[0])
    return paired(
      title(light) + '  /  ' + pose.label,
      '同じカメラと光で撮影。上段は v3、下段は v4 です。',
      moods.map(([name]) => name),
      w,
      h,
      images,
    )
  }
  function overview(ids, caption) {
    const labels = ids.map(([light, id]) => title(light) + '  ・  ' + portraits[id].label)
    return paired(
      caption,
      'ふつうの表情を比較。上段は v3、下段は v4 です。',
      labels,
      w,
      h,
      versions.map((key, i) => ids.map(([light, id]) => rows[light + '_' + id][i])),
    )
  }
  return { portrait, overview }
}
export function vowels(draw) {
  const w = 470,
    h = 478
  const clips = ['あ', 'い', 'う', 'え', 'お']
  const images = versions.map((key) =>
    clips.map((_, i) => {
      const { place, c } = sheet(w, h)
      place(
        draw(key, { w: w * 2, h: h * 2, span: 108, y: 121, z: 42, take: 'Vowels', time: 0.24 + i * 0.5 }),
        0,
        0,
        w,
        h,
      )
      return c
    }),
  )
  return paired('話す口の形', 'Vowels の各母音を同じ時刻で撮影。', clips, w, h, images)
}
export function silhouette(draw) {
  const w = 416,
    h = 874
  const angles = [0, -32, -90, 180]
  const images = versions.map((key) =>
    angles.map((yaw) => {
      const { place, c } = sheet(w, h)
      place(draw(key, { w: 2 * w, h: 2 * h, span: 1056, y: 511, z: 0, yaw, take: 'Vowels' }), 0, 0, w, h)
      return c
    }),
  )
  return paired(
    '全身と髪のシルエット',
    '同じ立ち姿を四方向から撮影。',
    ['正面', '斜め', '横顔', '後ろ'],
    w,
    h,
    images,
  )
}
export function hairAndLight(draw) {
  const w = 472,
    h = 492
  const views = [
    { span: 223, y: 312, yaw: 180 },
    { span: 227, y: 317, yaw: -120 },
    { span: 190, y: 95, light: 'day' },
    { span: 190, y: 95, light: 'reverse' },
  ]
  const images = versions.map((key) =>
    views.map((view) => {
      const { place, c } = sheet(w, h)
      place(draw(key, { w: 2 * w, h: 2 * h, take: 'Vowels', ...view }), 0, 0, w, h)
      return c
    }),
  )
  return paired(
    '髪とほおの影',
    '右の二列はカメラを固定して、太陽の左右だけを入れ替えました。',
    ['毛先  ・  後ろ', '毛先  ・  斜め', '光が右から', '光が左から'],
    w,
    h,
    images,
  )
}

// Keep the focal length fixed. Crop each head out of the original frame
// without scaling, including the sub-pixel silhouette of the far shot.
export function distance(draw) {
  const w = 532,
    h = 620
  const views = [750, 1300, 2300, 4200]
  const images = versions.map((key) =>
    views.map((distance) => {
      const { c, place } = sheet(w, h)
      const frame = draw(key, {
        w: 1080,
        h: 1920,
        span: 0.758 * distance,
        y: 94,
        yaw: -12,
        z: 12,
        distance,
        take: 'Vowels',
      })
      place(frame, (w - frame.width) / 2, (h - frame.height) / 2)
      return c
    }),
  )
  return paired(
    '距離による輪郭の変化',
    '縦の画角を約 42 度に固定。1080 × 1920 の画像から、同じ大きさで切り出しています。',
    views.map((d) => ((d * 1.68) / 1006).toFixed(2) + ' m'),
    w,
    h,
    images,
  )
}
