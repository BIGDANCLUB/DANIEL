// Compose contact sheets from the full-size WebGL renders. No retouching.
const { chromium } = require('playwright')
const path = require('node:path'),
  fs = require('node:fs')
const folders = {
  car: path.resolve(__dirname, 'out/luxury'),
  man: path.resolve(__dirname, '../cpp_avatar/kowamote/out'),
}
const sheets = [
  [
    'car',
    'overview',
    1816,
    1562,
    '黒い高級セダン',
    '全長 5.21 m　／　全高 1.48 m',
    [
      ['front', '斜め前', 36, 119, 858, 525],
      ['back', '斜め後ろ', 922, 119, 858, 525],
      ['pair', '左が金森のミニバン　　右が高級セダン', 36, 722, 705, 762],
      ['side', '運転席側', 766, 722, 1014, 394],
      ['rear', '後ろ', 766, 1184, 477, 320],
      ['door', '右前ドアを開けたところ', 1266, 1184, 514, 320],
    ],
  ],
  [
    'car',
    'damage',
    1920,
    1336,
    'バンパーの傷とランプ',
    '後ろの傷は 0 から 1 まで連続して変化',
    [
      ['impact', '追突の瞬間', 36, 118, 911, 476],
      ['touch', '真横から見た接触位置', 973, 118, 911, 476],
      ...['0', '50', '100'].map((k, i) => [
        'scuff' + k,
        '傷　' + [0, 0.5, 1][i],
        36 + i * 624,
        663,
        600,
        327,
      ]),
      ...['brake', 'hazard', 'signal'].map((k, i) => [
        k,
        ['ブレーキ', 'ブレーキ ＋ ハザード', '前のハザード'][i],
        36 + i * 624,
        1046,
        600,
        229,
      ]),
    ],
  ],
  [
    'man',
    'compare_kanamori',
    1920,
    1550,
    '金森とこわもての男',
    '足元と縮尺をそろえた比較',
    [
      ['pair', '金森 v2　約180 cm　　　　　こわもての男　約196 cm', 36, 119, 909, 855],
      ['contrast', '肩を落とす金森と腕を組む男', 975, 119, 909, 855],
      ['twoFaces', '笑う金森と目を見せる男', 36, 1047, 909, 437],
      ['car/verge', '柵の外で見下ろす男と見上げる金森', 975, 1047, 909, 437],
    ],
  ],
  [
    'man',
    'expressions',
    1980,
    1168,
    'こわもての男　表情',
    '口を閉じたまま目線とサングラスを動かせます',
    [
      ...['neutral', 'glare', 'eyes', 'blink'].map((n, i) => [
        n,
        ['無表情', 'にらむ', 'サングラスを下げる', 'まばたき'][i],
        36 + i * 481,
        118,
        464,
        446,
      ]),
      ...['aa', 'ih', 'ou', 'ee', 'oh'].map((n, i) => [n, 'あいうえお'[i], 36 + i * 385, 654, 368, 403]),
    ],
  ],
  [
    'man',
    'acting',
    1816,
    1730,
    'こわもての男　動き',
    '右ハンドルのセダンから降りる動きと、柵の外での演技',
    [
      ...['exit0', 'exit1', 'exit2', 'exit3', 'exit4', 'exit5'].map((n, i) => [
        n,
        ['着席', 'ドアを開ける', '右足を外へ', '左足を外へ', '立ち上がる', '降車'][i],
        36 + (i % 3) * 587,
        118 + Math.floor(i / 3) * 473,
        570,
        413,
      ]),
      ['down', '見下ろす', 36, 1064, 435, 586],
      ['fold', '腕を組む', 489, 1064, 435, 586],
      ...['hand1', 'hand2', 'hand3', 'hand4'].map((n, i) => [
        n,
        ['手を上げる', 'ふちに触れる', '少し下げる', '目を見せる'][i],
        943 + (i % 2) * 428,
        1064 + Math.floor(i / 2) * 324,
        409,
        262,
      ]),
    ],
  ],
  [
    'man',
    'turnaround',
    1816,
    1570,
    'こわもての男　全身と顔',
    '黒いスーツと白いシャツ　／　白髪まじりのオールバック',
    [
      ...['body', 'bodySide', 'bodyBack'].map((n, i) => [
        n,
        ['正面', '横', '後ろ'][i],
        36 + i * 432,
        118,
        413,
        841,
      ]),
      ['angle', '斜め', 1332, 118, 448, 389],
      ['profile', '横顔', 1332, 574, 448, 385],
      ['cabin', '運転中', 36, 1033, 704, 471],
      ['hand4', '指で下げる', 761, 1033, 493, 471],
      ['handSide', 'フレームと指先', 1275, 1033, 503, 471],
    ],
  ],
]
async function build() {
  const browser = await chromium.launch({ args: ['--no-sandbox'] })
  try {
    const page = await browser.newPage()
    for (const [folder, name, w, h, header, sub, panels] of sheets) {
      const files = panels.map(([key, ...other]) => {
        const [group, id] = key.includes('/') ? key.split('/') : [folder, key]
        return [
          'data:image/jpeg;base64,' +
            fs.readFileSync(path.join(folders[group], id + '.jpg')).toString('base64'),
          ...other,
        ]
      })
      const data = await page.evaluate(
        async ({ w, h, header, sub, files }) => {
          const sheet = document.createElement('canvas')
          sheet.width = w
          sheet.height = h
          const g = sheet.getContext('2d')
          const fill = (color, x, y, w, h) => {
            g.fillStyle = color
            g.fillRect(x, y, w, h)
          }
          function print(text, x, y, size, weight, color, align) {
            g.fillStyle = color
            g.font = weight + ' ' + size + 'px "Noto Sans CJK JP",sans-serif'
            g.textAlign = align
            g.fillText(text, x, y)
          }
          fill('#f9f8f5', 0, 0, w, h)
          fill('#141e2d', 0, 0, w, 90)
          fill('#8ccfc8', 36, 25, 5, 40)
          print('DM–004', 62, 56, 26, 700, '#9de1d5', 'left')
          print(header, 226, 59, 37, 700, '#ffffff', 'left')
          print(sub, w - 39, 57, 24, 500, '#cad8e3', 'right')
          for (const [src, label, x, y, w, h] of files) {
            const img = new Image()
            img.src = src
            await img.decode()
            const f = Math.min(w / img.width, h / img.height)
            g.imageSmoothingEnabled = true
            g.imageSmoothingQuality = 'high'
            const sw = img.width * f,
              sh = img.height * f
            const color =
              label.includes('ハザード') || label === 'ブレーキ' || (label === '後ろ' && sw < w - 70)
                ? '#d6e2ec'
                : '#e7e6e2'
            fill(color, x, y, w, h)
            g.drawImage(img, x + (w - sw) / 2, y + (h - sh) / 2, sw, sh)
            print(label, x + w / 2, y + h + 34, 24, 500, '#233448', 'center')
          }
          return sheet.toDataURL('image/jpeg', 0.965).split(',')[1]
        },
        { w, h, header, sub, files },
      )
      fs.writeFileSync(path.join(folders[folder], name + '.jpg'), Buffer.from(data, 'base64'))
      console.log(name)
    }
  } finally {
    await browser.close()
  }
}
build().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
