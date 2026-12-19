import { sheet } from '../../v4/sheets.mjs'

const green = '#1e6655',
  dark = '#193136',
  muted = '#52616d'
const angles = {
  front: { name: '正面', yaw: 0, span: 228, y: 109, z: 17, distance: 980 },
  angle: { name: '斜め', yaw: -33, span: 228, y: 109, z: 12, distance: 980 },
  side: { name: '横顔', yaw: 90, span: 228, y: 109, z: 0, distance: 980 },
  close: { name: '顔のアップ', yaw: 0, span: 134, y: 131, z: 50, distance: 980 },
}
const moods = [
  ['基本の笑顔', {}],
  ['目を閉じて笑う', { happy: 0.8, smilingEyes: 1 }],
  ['こまり笑い', { troubled: 1 }],
  ['申し訳なさそうな顔', { sad: 0.86, lookDown: 0.46 }],
  ['お辞儀の表情', { bow: 1 }],
]
const title = (light) => (light === 'day' ? '昼の町' : '車内')
export function board(w, h, heading, sub) {
  const page = sheet(w, h)
  const { box, text } = page
  box(0, 0, w, 124, dark)
  box(40, 27, 5, 69, '#a9d4b2')
  text(66, 43, heading, 38, 'white', 700)
  text(67, 88, sub, 22, '#e4e9e3')
  text(w - 40, 62, '喫茶 葉あかり   /   店員  v2', 29, '#b7dfc6', 700, 'right')
  return page
}
export function compare(heading, sub, labels, w, h, frame) {
  const left = 106,
    top = 192,
    gap = 10
  const { box, place, text, jpg } = board(
    left + labels.length * (w + gap) + 28,
    top + 2 * h + 50,
    heading,
    sub,
  )
  for (const [i, key] of ['v1', 'v2'].entries()) {
    const y = top + i * (h + 12)
    box(36, y, 58, h, i ? green : muted)
    text(65, y + 0.5 * h, key, 29, 'white', 700, 'center')
    for (const [j, label] of labels.entries()) {
      const x = left + j * (w + gap)
      if (!i) text(x + w * 0.5, top - 33, label, 26, dark, 700, 'center')
      place(frame(key, j), x, y, w, h)
    }
  }
  return jpg()
}
export function photographer(draw, background, unit) {
  const w = 536,
    h = 604,
    proofs = {}
  // Convert the staff drawing coordinates to the units of the v4 camera.
  function plate(options) {
    const k = unit / (1.68 / 1006)
    return background({
      ...options,
      y: 94 + (options.y - 109) * k,
      span: options.span * k,
      distance: options.distance * k,
    })
  }
  function portrait(light, id) {
    const a = angles[id]
    const options = { ...a, light, w: 2 * w, h: 2 * h, bg: null }
    const bg = plate(options)
    return compare(
      title(light) + '  /  ' + a.name,
      '上段は v1、下段は v2 です。同じカメラと光で、同じ表情の値を使っています。',
      moods.map((x) => x[0]),
      w,
      h,
      (key, j) => {
        const { place, c } = sheet(w, h)
        place(bg, 0, 0, w, h)
        place(draw(key, { ...options, face: moods[j][1] }), 0, 0, w, h)
        if (!j) proofs[key + light + id] = c
        return c
      },
    )
  }
  function overview() {
    const tests = [
      ['day', 'front'],
      ['day', 'angle'],
      ['cabin', 'side'],
      ['cabin', 'close'],
    ]
    return compare(
      '店員の笑顔  /  v1 と v2',
      '基本の笑顔を四つの角度と距離で比べます。上段は v1、下段は v2 です。',
      tests.map(([l, id]) => title(l) + '  ・  ' + angles[id].name),
      w,
      h,
      (key, j) => proofs[key + tests[j].join('')],
    )
  }
  function proof(head, sub, views, width, height) {
    return compare(
      head,
      sub,
      views.map((v) => v[0]),
      width,
      height,
      (key, j) => draw(key, { w: width * 2, h: height * 2, ...views[j][1] }),
    )
  }
  function vowels() {
    const views = ['あ', 'い', 'う', 'え', 'お'].map((v, i) => [
      v,
      { span: 112, y: 136, z: 46, take: 'Vowels', time: 0.24 + 0.5 * i },
    ])
    return proof('話すときの口', 'Vowels の同じ時刻を正面から撮影しました。', views, 460, 468)
  }
  function body() {
    const views = [
      ['正面', 0],
      ['斜め', -33],
      ['横顔', 90],
      ['後ろ', 180],
    ].map(([label, yaw]) => [label, { yaw, span: 1286, y: 622, bg: 0xf6f4ed }])
    return proof('立ち姿と髪の形', 'Stand の開始時を四方向から撮影しました。', views, 406, 886)
  }
  function hair_light() {
    return proof(
      '髪のつやとほおの影',
      '右の２列では、光を当てる向きだけを変えました。',
      [
        ['後ろ', { yaw: 180 }],
        ['斜め後ろ', { yaw: -125 }],
        ['右からの光', {}],
        ['左からの光', { light: 'reverse' }],
      ],
      491,
      520,
    )
  }
  function minase_v4() {
    const width = 1080,
      height = 746
    const { place, text, jpg } = board(
      width * 2 + 92,
      height + 232,
      '水無瀬 v4 と店員 v2',
      '二人を同じ床に立たせ、同じカメラと光で撮影しました。身長と顔の大きさはモデルのままです。',
    )
    for (const [i, light] of ['day', 'cabin'].entries()) {
      const x = 40 + i * (width + 12)
      const opts = {
        w: width * 2,
        h: height * 2,
        light,
        bg: null,
        distance: 1.57 / unit,
        span: 0.445 / unit,
        y: 1234 - 1.539 / unit,
        z: 30,
      }
      const pair = [
        { key: 'minase', offset: -0.164, turn: i ? 19 : 0 },
        { key: 'v2', offset: 0.164, turn: i ? -19 : 0 },
      ]
      text(x + width / 2, 159, title(light) + '  ・  水無瀬 v4 と店員 v2', 26, dark, 700, 'center')
      place(plate(opts), x, 192, width, height)
      place(draw(pair, opts), x, 192, width, height)
    }
    return jpg()
  }
  async function reference() {
    // Face reference x=575, y'=13+.214*y. The profile and three-quarter
    // drawings are smaller full-body views, registered at the crown and chin.
    const shots = [
      ['正面', 'face', 575, (108 - 13) / 0.214, 210 / 0.214, 0],
      ['斜め', 'oblique', 400 + 148, 120, 235, -35],
      ['横顔', 'side', 370 + 122, 133, 264, 90],
    ]
    const size = 501,
      gap = 10
    const { place, text, box, jpg } = board(
      3 * (size + gap) + 70,
      3 * (size + 40) + 207,
      '下絵とモデルの顔',
      '左から下絵、v1、v2。頭頂とあごを目安に下絵の大きさを合わせました。',
    )
    for (const [i, label] of ['下絵', '店員 v1', '店員 v2'].entries())
      text(40 + i * (size + gap) + size / 2, 159, label, 26, i === 2 ? green : dark, 700, 'center')
    for (const [j, [label, file, cx, cy, span, yaw]] of shots.entries()) {
      const y = 192 + j * (size + 40)
      const img = new Image()
      img.src = '/cpp_avatar/staff/ref/' + file + '.png'
      await img.decode()
      const ref = sheet(size, size)
      const k = size / span
      ref.box(0, 0, size, size, 'white')
      ref.place(img, size / 2 - cx * k, size / 2 - cy * k, img.width * k, img.height * k)
      place(ref.c, 40, y)
      for (const [i, key] of ['v1', 'v2'].entries())
        place(draw(key, { w: size * 2, h: size * 2, yaw }), 40 + (i + 1) * (size + gap), y, size, size)
      box(40, y + size, 3 * size + 2 * gap, 1, '#dad9d4')
      text(44, y + size + 19, label, 21, muted)
    }
    return jpg()
  }
  return { portrait, overview, reference, vowels, body, hair_light, minase_v4 }
}
