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
    text(w - 43, 63, '水無瀬   /   V5', 32, '#f5d1bf', 700, 'right')
  }
  const place = (img, x, y, width = img.width, height = img.height) => ctx.drawImage(img, x, y, width, height)
  const jpg = () => c.toDataURL('image/jpeg', 0.96)
  box(0, 0, w, h, paper)
  return { ctx, c, box, text, header, place, jpg }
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
const versions = ['v4', 'v5']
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
      '同じカメラと光で撮影。上段は v4、下段は v5 です。',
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
      'ふつうの表情を比較。上段は v4、下段は v5 です。',
      labels,
      w,
      h,
      versions.map((key, i) => ids.map(([light, id]) => rows[light + '_' + id][i])),
    )
  }
  return { portrait, overview, rounds: () => rounds(draw, background) }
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
  return paired('あいうえお', '11 本の動きのうち Vowels を同じ時刻で再生しました。', clips, w, h, images)
}
export function castSheet(img) {
  const { header, box, place, jpg, text, ctx } = sheet(2480, 1754)
  header('同じ光、同じ縮尺での全身', '昼の町の照明。4 人とも各モデルの身長と床の位置をそのまま使いました。')
  box(40, 153, 2400, 1500, '#f4f4f7')
  for (let n = 0; n < 4; n++) {
    const x = 340 + n * 600
    ctx.fillStyle = '#23244014'
    ctx.beginPath()
    ctx.ellipse(x, 1601, 194, 24, 0, 0, Math.PI * 2)
    ctx.fill()
    text(
      x,
      1692,
      ['金森   /   v2', '水無瀬   /   v5', 'キララ   /   v1', '警察官   /   v2'][n],
      30,
      n === 1 ? blue : navy,
      700,
      'center',
    )
  }
  place(img, 40, 153, 2400, 1500)
  return jpg()
}
async function reference(src) {
  const im = new Image()
  im.src = src
  await im.decode()
  return im
}
const drawings = [
  ['微笑み', 'smile'],
  ['歯を見せた笑顔', 'grin'],
  ['目を閉じた笑顔', 'closedSmile'],
  ['口を開けた笑顔', 'openSmile'],
  ['おどろき', 'surprised'],
  ['困り顔', 'worried'],
  ['怒り顔', 'angry'],
  ['悲鳴', 'scream'],
]
export async function expressions(draw) {
  const w = 478,
    h = 573,
    top = 201
  const { ctx, header, text, place, jpg, box } = sheet(106 + 4 * w, top + 4 * h + 160)
  const ref = await reference('/art/minase3d/spin_v5/expressions.png')
  header(
    '水無瀬の表情   /   8 種',
    '各組の上が表情の見本、下が v5。モデルは同じ角度、同じ光で表情を一つずつ使っています。',
  )
  for (const [i, [label, name]] of drawings.entries()) {
    const col = i % 4,
      row = Math.floor(i / 4),
      x = 38 + (w + 10) * col,
      y = top + (2 * h + 76) * row
    text(x + 12, y - 34, i + 1 + '    ' + label, 25, navy, 700)
    text(x + w - 19, y - 34, name, 23, blue, 500, 'right')
    const crop = row ? 1102 : 180
    ctx.drawImage(ref, 45 + 536 * col, crop, 521, 625, x, y, w, h)
    box(x, y + h, w, 4, paper)
    place(
      draw('v5', {
        w: w * 2,
        h: h * 2,
        take: 'Vowels',
        face: { [name]: 1 },
        span: 180,
        y: 91,
        light: 'paper',
      }),
      x,
      y + h + 4,
      w,
      h,
    )
  }
  return jpg()
}
export async function overlay(draw, kind, start = 0) {
  const head = kind === 'face',
    step = head ? 45 : 15,
    w = head ? 386 : 285,
    h = Math.round((w * 16) / 9)
  const gap = 6,
    margin = 28,
    chunk = head ? 4 : 6,
    block = (w + gap) * 3 + 16,
    top = 195
  const { ctx, header, place, jpg, text, box } = sheet(
    block * 2 + 2 * margin - 16,
    top + chunk * (h + 54) + 25,
  )
  header(
    (head ? '顔と髪' : '全身') + '   /   ' + start + '° 〜 ' + (start + (2 * chunk - 1) * step) + '°',
    '見本と v5 を同じ角度で撮影。右は 50% ずつ重ねた画像です。髪は編まずに下ろしています。',
  )
  for (let b = 0; b < 2; b++) {
    for (const [j, n] of ['見本', 'v5', '重ね合わせ'].entries())
      text(margin + b * block + j * (w + gap) + w / 2, 160, n, 24, j === 1 ? blue : navy, 700, 'center')
  }
  const offsets = [-1.6, -6.8, -4.6, -8.9, 0, 8.9, 4.6, 6.8, -1.6]
  for (let k = 0; k < 2 * chunk; k++) {
    const yaw = start + step * k,
      x = margin + (k % 2) * block,
      y = top + Math.floor(k / 2) * (h + 54)
    const code = String(yaw).padStart(3, '0')
    const ref = await reference('/art/minase3d/spin_v5/' + kind + '/' + code + '.png')
    // Fixed vertical scale from crown to soles (or crown to chin).
    // Only the horizontal framing moves to follow the reference camera.
    const focus = head
      ? { span: 267, y: 110, shiftX: offsets[k] + ((offsets[k + 1] - offsets[k]) * start) / 45 }
      : { span: 1079, y: 511, z: 3.1 }
    const model = draw('v5', {
      w: w * 2,
      h: h * 2,
      ...focus,
      yaw,
      take: 'Vowels',
      light: 'paper',
      face: { smile: 1 },
    })
    place(ref, x, y, w, h)
    place(model, x + w + gap, y, w, h)
    const ox = x + 2 * (w + gap)
    place(ref, ox, y, w, h)
    ctx.globalAlpha = 0.5
    place(model, ox, y, w, h)
    ctx.globalAlpha = 1
    text(x + 1, y + h + 26, yaw + '°', 23, navy, 700)
    box(x + 82, y + h + 25, 3 * (w + gap) - 98, 1, '#dcd8d0')
  }
  return jpg()
}

// Source window (left, top, width) and a lens in model-sheet coordinates.
// Angles are estimates, not tracking data. Roll is around the optical axis.
const stills = [
  [
    'm3_20',
    '読書中の微笑み',
    [0, 0, 536],
    {
      yaw: 23,
      roll: 18,
      pitch: 9,
      span: 164,
      y: 104,
      z: 17,
      shiftX: -5,
      face: { smile: 0.95, relaxed: 0.68, lookRight: 0.65 },
    },
  ],
  [
    'm6_17',
    '屋台の灯り',
    [112, 36, 448],
    { yaw: 4, roll: 5, pitch: 3, span: 225, y: 103, z: 14, face: { smile: 1, lookRight: 0.19 } },
  ],
  [
    'm1_13',
    '花火を見上げる',
    [0, 0, 496],
    {
      yaw: 76,
      roll: -31,
      pitch: -5,
      span: 168,
      y: 88,
      z: 3,
      shiftX: 14,
      shiftY: -5,
      face: { openSmile: 0.87, lookUp: 0.86, lookLeft: 0.87 },
    },
  ],
  [
    'm4_01',
    '横を向いた顔',
    [240, 38, 312],
    {
      yaw: -50,
      roll: 2,
      pitch: 3,
      span: 245,
      y: 106,
      z: 3,
      shiftX: -4,
      face: { smile: 0.53, relaxed: 0.84, lookLeft: 0.66 },
    },
  ],
  ['m5_17', '後ろ髪と毛先', [96, 199, 448], { yaw: 182, span: 741, y: 327, shiftX: -36, face: {} }],
  ['m2_01', '立ち姿と頭身', [4, 64, 632], { yaw: 0, span: 856, y: 403, face: { smile: 1 } }],
]
export async function stillPair(draw, number, w = 512) {
  const [id, label, [sx, sy, sw], camera] = stills[number]
  const image = await reference('/art/minase_ref/frames/' + id + '.jpg')
  const h = (w * 9) / 8
  const pair = sheet(w * 2 + 6, h)
  const src = [image, sx, sy, sw, (sw * 9) / 8]
  const { ctx } = pair
  ctx.drawImage(...src, 0, 0, w, h)
  // Out-of-focus colours from the same still behind the rendered model.
  ctx.save()
  ctx.beginPath()
  ctx.rect(w + 6, 0, w, h)
  ctx.clip()
  ctx.filter = 'blur(' + w * 0.079 + 'px)'
  ctx.drawImage(image, w + 6 - w * 0.23, -0.23 * h, w * 1.46, h * 1.46)
  ctx.restore()
  const frame = draw('v5', { ...camera, w: 2 * w, h: 2 * h, light: id.slice(0, 2), bg: null, take: 'Vowels' })
  pair.place(frame, w + 6, 0, w, h)
  return { id, label, pair: pair.c, h }
}
export async function video(draw) {
  const w = 528,
    h = (w * 9) / 8
  const { header, text, place, jpg } = sheet(4 * w + 130, 201 + 3 * (h + 76) - 27)
  header(
    '動画の水無瀬と 3D モデル',
    '各組の左は動画の静止画、右は v5。顔の向きと光を合わせ、衣装は赤いニットと紺のスカートに統一しました。',
  )
  for (let i = 0; i < stills.length; i++) {
    const x = 40 + (i % 2) * (2 * w + 43),
      y = 201 + Math.floor(i / 2) * (h + 76)
    const { id, label, pair } = await stillPair(draw, i, w)
    text(x, y - 35, id + '   /   ' + label, 26, navy, 700)
    text(x + w + 6, y - 35, 'v5', 26, blue, 700)
    place(pair, x, y)
  }
  return jpg()
}

export async function filmSheet(results) {
  const w = 360,
    h = 640,
    step = w + 10
  const { header, place, text, jpg, box } = sheet(70 + step * 8, 2 * (h + 120) + 170)
  header(
    'DM-003 と DM-006   /   運転席での確認',
    '本編のカメラ、光、動き、字幕を使い、読み込み時に水無瀬だけを v5 に差し替えています。数字は 30 fps のコマ番号です。',
  )
  for (const [i, { id, frame, caption, file }] of results.entries()) {
    const col = i % 8,
      x = 40 + col * step,
      y = 241 + Math.floor(i / 8) * (h + 120)
    if (!col) {
      box(x, y - 81, 5, 28, plum)
      text(x + 19, y - 69, id, 30, navy, 700)
    }
    text(x, y - 26, caption, 24, navy, 700)
    text(x + w - 22, y - 26, '#' + frame, 22, blue, 600, 'right')
    place(await reference('/cpp_avatar/out/v5/' + file), x, y, w, h)
  }
  return jpg()
}

// Keep the mouth in the same image plane in all three views. The profile
// of the old model is included to check how much of the opening remains.
export function articulation(draw) {
  const w = 418,
    h = 355,
    pitch = w + 9,
    dy = h + 58,
    x0 = 40,
    y0 = 200
  const { header, place, text, jpg } = sheet(71 + pitch * 5, y0 + 5 * dy - 17)
  header(
    '口の形と目線   /   横顔での開き',
    '上の 2 段は v5 の口の形、3 段目は v4 の横顔。下の 2 段では目線とまばたきを確認できます。',
  )
  const vowels = ['aa', 'ih', 'ou', 'ee', 'oh']
  const looks = ['lookRight', 'lookUp', '', 'lookDown', 'lookLeft']
  const blink = [0, 0.25, 0.5, 0.75, 1]
  for (let row = 0; row < 5; row++)
    for (let col = 0; col < 5; col++) {
      const x = x0 + pitch * col,
        y = y0 + dy * row,
        profile = row === 1 || row === 2,
        eye = row >= 3
      const name = row === 3 ? looks[col] : row === 4 ? 'blink' : vowels[col]
      const key = row === 2 ? 'v4' : 'v5'
      const label =
        row === 4
          ? 'まばたき   ' + Math.round(blink[col] * 100) + '%'
          : row === 3
            ? name || '正面'
            : (profile ? '横  ・  ' : '正面  ・  ') + 'あいうえお'[col] + '  /  ' + name
      text(x + 5, y - 27, key, 24, key === 'v4' ? gray : blue, 700)
      text(x + 65, y - 27, label, 24, navy, 500)
      const face = name ? { [name]: row === 4 ? blink[col] : 1 } : {}
      place(
        draw(key, {
          w: w * 2,
          h: h * 2,
          span: eye ? 89 : 86,
          y: eye ? 105 : 132,
          z: profile ? 35 : 40,
          yaw: profile ? 90 : 0,
          take: 'Vowels',
          light: 'paper',
          face,
        }),
        x,
        y,
        w,
        h,
      )
    }
  return jpg()
}

// A single page for review. Keep film frames unmodified, cropping only
// the repeated title area, and use the same pixel scale within each pair.
export async function highlights(draw) {
  const { header, text, place, ctx, jpg } = sheet(2400, 2420)
  const asset = (name) => reference('/cpp_avatar/out/v5/' + name + '.jpg')
  const caption = (x, y, t, tone = navy) => text(x, y, t, 27, tone, 700)
  header(
    '水無瀬の顔と髪   /   見本とモデルの比較',
    '顔の光と色は m3 と m6、体の形は回転見本を参考にしました。後ろ髪は結ばずに下ろしています。',
  )
  for (const i of [0, 1]) {
    const x = 40 + 1172 * i,
      w = 568
    const { pair, id, label } = await stillPair(draw, i, w)
    caption(x, 165, id + '   /   ' + label)
    caption(x + w + 7, 165, 'v5', blue)
    place(pair, x, 200)
  }
  const rows = [
    ['昼の町  ・  正面', 'day', 0],
    ['車内  ・  斜め', 'cabin', 1],
    ['横顔  ・  「あ」', null, 0],
  ]
  for (const [i, [label, lighting, n]] of rows.entries()) {
    const x = 40 + 780 * i,
      y = 921,
      w = 374,
      h = 422
    const printed = lighting ? await asset('compare_' + lighting + '_angles') : null
    for (const [j, key] of versions.entries()) {
      const left = x + 382 * j
      caption(left, 886, label + '   /   ' + key, j === 0 ? gray : blue)
      if (printed) ctx.drawImage(printed, 108 + n * 546, 194 + j * 616, 536, 604, left, y, w, h)
      else
        place(
          draw(key, {
            w: 2 * w,
            h: h * 2,
            yaw: 90,
            z: 23,
            y: 116,
            span: 137,
            face: { aa: 1 },
            light: 'paper',
            take: 'Vowels',
          }),
          left,
          y,
          w,
          h,
        )
    }
  }
  for (const [i, [label, name]] of drawings.entries()) {
    const x = 40 + 291 * i
    text(x + 141, 1392, label, 25, navy, 700, 'center')
    place(
      draw('v5', {
        w: 846,
        h: 960,
        yaw: 0,
        y: 93,
        span: 177,
        face: { [name]: 1 },
        light: 'paper',
        take: 'Vowels',
      }),
      x,
      1425,
      282,
      320,
    )
  }
  const y = 1830,
    w = 306,
    h = 544
  const ref = await reference('/art/minase3d/spin_v5/body/000.png')
  const body = (yaw) =>
    draw('v5', {
      yaw,
      take: 'Vowels',
      span: 1079,
      y: 511,
      z: 3.1,
      w: 918,
      h: 1632,
      light: 'paper',
      face: { smile: 1 },
    })
  for (const [i, label] of ['全身の見本', 'v5', '重ね合わせ', '後ろ姿'].entries()) {
    const x = 40 + 314 * i
    text(x + w / 2, y - 34, label, 27, i === 1 || i === 3 ? blue : navy, 700, 'center')
    if (i === 0 || i === 2) place(ref, x, y, w, h)
    if (i === 2) ctx.globalAlpha = 0.5
    if (i) place(body(i === 3 ? 180 : 0), x, y, w, h)
    ctx.globalAlpha = 1
  }
  const clips = [
    ['003_0566', '通報'],
    ['006_0420', '悲鳴'],
    ['006_0495', 'ベルト'],
  ]
  for (const [i, [file, name]] of clips.entries()) {
    const x = 1316 + 351 * i
    const shot = await asset('films/DM-' + file)
    text(x + 171, y - 34, 'DM-' + file.slice(0, 3) + '   /   ' + name, 26, navy, 700, 'center')
    ctx.drawImage(shot, 80, 458, 920, 1462, x, y, 342, h)
  }
  return jpg()
}

// Maintain a fixed projection while moving from a quarter to a full profile.
export function eyes(draw) {
  const views = [15, 30, 45, 55, 60, 67, 75, 90]
  const w = 600,
    h = 338,
    dx = w + 8,
    dy = 2 * h + 84
  const { header, place, jpg, box, text } = sheet(102 + 4 * dx, 222 + 2 * dy - 42)
  header(
    '斜めから横顔まで   /   奥の目',
    '各組の上が v4、下が v5。目線は正面に固定し、同じカメラを回して撮影しました。',
  )
  for (const [i, yaw] of views.entries()) {
    const x = 87 + (i % 4) * dx,
      y = 199 + Math.floor(i / 4) * dy
    text(x + w / 2, y - 34, yaw + '°', 26, navy, 700, 'center')
    for (const [j, k] of versions.entries()) {
      const top = y + j * (h + 8)
      if (i % 4 === 0) {
        box(23, top, 54, h, j ? blue : gray)
        text(50, top + h / 2, k, 25, 'white', 700, 'center')
      }
      place(
        draw(k, { yaw, w: w * 2, h: h * 2, span: 61, y: 108, z: 32, take: 'Vowels', light: 'paper' }),
        x,
        top,
        w,
        h,
      )
    }
  }
  return jpg()
}

export function blends(draw) {
  const w = 337,
    h = 212,
    dx = w + 6,
    dy = h + 8
  const { header, place, text, jpg } = sheet(215 + dx * 7, 235 + dy * 6)
  header(
    '口を開く途中の形',
    '左から右へ段階的に表情の強さを変えています。いちばん下は「お」から「い」に移る途中です。',
  )
  const moods = [
    ['歯を見せる', 'grin', 0],
    ['笑顔', 'openSmile', 0],
    ['笑顔・横', 'openSmile', 90],
    ['悲鳴', 'scream', 0],
    ['あ', 'aa', 0],
    ['お → い', 'ih', -57],
  ]
  for (const [i, wgt] of [0, 0.15, 0.3, 0.45, 0.6, 0.85, 1].entries()) {
    const x = 177 + i * dx
    text(x + w / 2, 165, Math.round(100 * wgt) + '%', 24, navy, 700, 'center')
    for (const [j, [label, k, yaw]] of moods.entries()) {
      const y = 200 + j * dy
      const face = k === 'ih' ? { ih: wgt, oh: 1 - wgt } : { [k]: wgt }
      if (i === 0) text(25, y + h / 2, label, 23, blue, 600)
      place(
        draw('v5', {
          w: w * 2,
          h: h * 2,
          light: 'day',
          span: 47,
          y: 142,
          z: yaw === 90 ? 43 : 55,
          yaw,
          face,
        }),
        x,
        y,
        w,
        h,
      )
    }
  }
  return jpg()
}

export function movements(draw) {
  const w = 500,
    h = 684,
    dx = w + 10,
    dy = h + 70
  const { header, place, text, jpg } = sheet(70 + dx * 4, 170 + dy * 3)
  header('立ち姿と 11 の動き', 'v3 のプレーヤーで v5 を再生しました。動きの名前の右はコマ番号です。')
  const samples = [
    ['Vowels', 0, 0, '立ち姿'],
    ['Drive', 36, 61],
    ['Notice', 23, -22],
    ['Waiting', 31, 9],
    ['StepBack', 21, -36],
    ['CallStaff', 29, 22],
    ['Itadakimasu', 25, -27],
    ['Turn', 39, 0],
    ['RaiseHand', 32, -12],
    ['Walk', 9, 29],
    ['WalkToCafe', 59, -33],
    ['Vowels', 7, 0],
  ]
  for (const [i, [take, frame, yaw, name]] of samples.entries()) {
    const x = 40 + (i % 4) * dx,
      y = 192 + Math.floor(i / 4) * dy
    const seated = take === 'Itadakimasu' || take === 'Drive',
      vowels = take === 'Vowels' && !name
    text(x + 5, y - 31, name || take, 26, navy, 700)
    if (!name) text(x + w - 16, y - 31, '#' + frame, 23, blue, 600, 'right')
    const focus = vowels
      ? { span: 226, y: 104 }
      : {
          follow: true,
          span: seated ? 922 : take === 'RaiseHand' ? 1180 : 1100,
          offsetY: seated ? -63 : take === 'RaiseHand' ? 26 : 69,
          offsetZ: seated ? 113 : 0,
        }
    const canvas = draw('v5', { w: w * 2, h: h * 2, yaw, take, time: frame / 30, light: 'paper', ...focus })
    place(canvas, x, y, w, h)
  }
  return jpg()
}

// Pixel-aligned crops from the two film renderers. The last crop is above
// the shoulder where the belt runs past the backrest, clear of the actor.
export async function beltSheet(originals) {
  const current = ['DM-003_0566', 'DM-006_0495'].map((name) => '/cpp_avatar/out/v5/films/' + name + '.jpg')
  const w = 640,
    h = 712
  const pairs = []
  for (const files of [originals, current]) {
    const [phone, lock] = await Promise.all(files.map(reference))
    function crop(image, x, y, width) {
      const { ctx, c } = sheet(w, h)
      ctx.drawImage(image, x, y, width, (width * h) / w, 0, 0, w, h)
      return c
    }
    pairs.push([crop(phone, 77, 962, 848), crop(lock, 84, 954, 864), crop(phone, 104, 1142, 237)])
  }
  return paired(
    'シートベルトと髪   /   同じコマでの比較',
    '通報中とドアをロックしたときの肩まわり。右端は通報中の、左上から伸びるベルトを拡大しています。',
    ['DM-003   通報中   #566', 'DM-006   ドアをロック   #495', 'DM-003   肩より上の帯   #566'],
    w,
    h,
    pairs,
  )
}

// The original pictures are placed once. Every version in a row uses
// the same projection, light and background, including the film stills.
async function rounds(draw, background) {
  const w = 496,
    h = 558,
    step = w + 10,
    dy = h + 16,
    top = 207,
    left = 186
  const { ctx, header, text, box, place, jpg } = sheet(left + 5 * step + 24, top + 8 * dy + 23)
  header(
    '水無瀬   /   顔と髪の変化',
    '右の4列は各段で同じカメラと光を使いました。v4 にない表情は、既存の表情と口の動きで近づけています。',
  )
  const columns = ['動画・見本', 'v4', 'v5   1 回目', 'v5   2 回目', 'v5   3 回目']
  for (const [i, label] of columns.entries()) {
    const x = left + i * step
    text(x + w / 2, 165, label, 29, i === 4 ? blue : navy, 700, 'center')
    box(x, top - 7, w, 4, i === 4 ? blue : '#d8d4ce')
  }
  const drawings = await reference('/art/minase3d/spin_v5/expressions.png')
  const rows = [
    ['正面', 1, { delight: 0.76, lookRight: 0.19 }],
    ['斜め', 0, { delight: 0.61, relaxed: 0.57, lookRight: 0.65 }],
    ['横顔', 2, { aa: 0.95, delight: 0.76, lookUp: 0.86, lookLeft: 0.87 }],
    ['後ろ', 4, {}],
    ['笑顔', 'grin', { delight: 0.91, ih: 0.94 }],
    ['悲鳴', 'scream', { surprised: 1, sad: 0.85 }],
    ['昼の町', 'day', {}],
    ['車内', 'cabin', {}],
  ]
  for (const [i, [label, id, oldFace]] of rows.entries()) {
    const y = top + dy * i
    const options = { w: w * 2, h: h * 2, take: 'Vowels', bg: null }
    let src,
      name,
      plate,
      refWidth = w
    if (typeof id === 'number') {
      const [code, , crop, lens] = stills[id]
      name = code
      const image = await reference('/art/minase_ref/frames/' + code + '.jpg')
      const [sx, sy, sw] = id === 4 ? [166, 201, 304] : crop
      src = [image, sx, sy, sw, (sw * h) / w]
      Object.assign(options, lens, { light: code.slice(0, 2) })
      if (id === 4) Object.assign(options, { span: 476, y: 222, shiftX: -6 })
      const bg = sheet(w, h)
      bg.ctx.filter = 'blur(' + w * 0.079 + 'px)'
      bg.place(image, -w * 0.23, -h * 0.23, w * 1.46, h * 1.46)
      plate = bg.c
    } else if (id === 'grin' || id === 'scream') {
      name = id
      src = [drawings, 45 + 536 * (i === 4 ? 1 : 3), i === 4 ? 180 : 1102, 521, 625]
      refWidth = Math.round((h * 521) / 625)
      Object.assign(options, { span: 180, y: 91, light: 'paper', face: { [id]: 1 }, bg: 0xffffff })
    } else {
      name = id === 'day' ? '正面  0°' : '斜め  315°'
      const code = id === 'day' ? '000' : '315'
      const ref = await reference('/art/minase3d/spin_v5/face/' + code + '.png')
      // Retain the white margins when the source is narrower than the cell.
      const span = 204,
        height = 97,
        sh = (ref.height * span) / 267,
        sw = (sh * w) / h
      src = [ref, (ref.width - sw) / 2, ((height + 23.5 - span / 2) * ref.height) / 267, sw, sh]
      Object.assign(options, { yaw: id === 'day' ? 0 : -45, span, y: height, z: 8, light: id, distance: 832 })
      plate = background(options)
    }
    box(30, y + 3, 40, 4, i >= 6 ? blue : plum)
    text(29, y + 36, String(i + 1).padStart(2, '0'), 22, i >= 6 ? blue : plum, 700)
    text(27, y + 85, label, 31, navy, 700)
    text(28, y + 126, name, 21, gray)
    box(left, y, w, h, '#fff')
    ctx.drawImage(...src, left + (w - refWidth) / 2, y, refWidth, h)
    for (const [j, key] of ['v4', 'v5_r1', 'v5_r2', 'v5'].entries()) {
      const x = left + (j + 1) * step
      if (plate) place(plate, x, y, w, h)
      place(draw(key, { ...options, face: j === 0 ? oldFace : options.face }), x, y, w, h)
    }
  }
  return jpg()
}

export function lights(draw) {
  const w = 332,
    h = 402,
    left = 151,
    top = 198
  const { header, text, place, box, jpg } = sheet(left + 8 * (w + 8) + 22, top + 4 * (h + 11) + 20)
  header(
    '黒髪のつやと肌の色   /   4 通りの光',
    '昼と車内は光を固定。夜と逆光はカメラから見た光の向きをそろえています。',
  )
  const rows = [
    ['昼の町', 'day', 0xe8f0f0],
    ['車内', 'cabin', 0xa69994],
    ['夜', 'night', 0x24334b],
    ['逆光', 'back', 0xffefe2],
  ]
  for (const [r, [name, light, bg]] of rows.entries()) {
    const y = top + r * (h + 11)
    box(34, y, 4, h, r % 2 ? gray : blue)
    text(86, y + h / 2, name, 25, navy, 700, 'center')
    for (let i = 0; i < 8; i++) {
      const x = left + i * (w + 8),
        yaw = i * 45
      if (!r) text(x + w / 2, y - 36, yaw + '°', 25, navy, 700, 'center')
      const frame = draw('v5', { w: 2 * w, h: 2 * h, yaw, span: 203, y: 98, take: 'Vowels', light, bg })
      place(frame, x, y, w, h)
    }
  }
  return jpg()
}
