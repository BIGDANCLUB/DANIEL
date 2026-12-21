import { draw } from './studio.mjs'

export async function picture(src) {
  const img = new Image()
  img.src = src
  await img.decode()
  return img
}
const ink = '#272134',
  berry = '#ad3060'
export function board(w, h, title, caption) {
  const c = document.createElement('canvas')
  c.width = w
  c.height = h + 108
  const ctx = c.getContext('2d')
  ctx.fillStyle = '#f3f1f4'
  ctx.fillRect(0, 0, w, h + 108)
  ctx.fillStyle = berry
  ctx.beginPath()
  ctx.roundRect(30, 27, 9, 54, 5)
  ctx.fill()
  const text = (t, x, y, sz = 24, col = ink, align = 'left') => {
    ctx.font = 'bold ' + sz + 'px "Noto Sans CJK JP",sans-serif'
    ctx.fillStyle = col
    ctx.textAlign = align
    ctx.textBaseline = 'middle'
    ctx.fillText(t, x, y)
  }
  text(title, 58, 52, 37)
  text(caption, w - 33, 55, 24, berry, 'right')
  return { ctx, text, exportJPEG: () => c.toDataURL('image/jpeg', 0.959) }
}
const num = (yaw) => String(yaw).padStart(3, '0')
// Same orthographic projection for all full body views. In the portrait
// drawings the crop changes, so only adjust the camera centre and one
// uniform scale. No warping or tracing the illustration onto the model.
export function framing(type, yaw) {
  const face = {
    0: [568, -15, 0],
    45: [585, -29, -32],
    90: [625, 0, -32],
    135: [601, -1, -9],
    180: [571, -1, 0],
    225: [598, 3, -9],
    270: [624, 0, 10],
    315: [580, 9, -8],
  }
  if (type === 'body') return { yaw, y: 960, span: 1920 }
  const [span, x, z] = face[yaw]
  return { yaw, x, z, span, y: 90 + (span * 880) / 1920 }
}
export async function overlay(type, from, to) {
  const body = type === 'body',
    step = body ? 15 : 45,
    cols = body ? 4 : 2
  const w = body ? 199 : 376,
    h = body ? 354 : 582
  const n = 1 + (to - from) / step
  const cw = w * 3 + 6,
    rh = h + 88
  const b = board(
    (cw + 18) * cols + 18,
    Math.ceil(n / cols) * rh,
    '姫野キララ　' + (body ? '全身' : '顔') + 'の重ね合わせ',
    '原画　／　VRM　／　50% 合成',
  )
  const { ctx, text } = b
  for (let i = 0; i < n; i++) {
    const yaw = from + i * step
    const x = 18 + (i % cols) * (cw + 18),
      y = 108 + Math.floor(i / cols) * rh
    const ref = await picture('/art/galmom3d/spin/' + type + '/' + num(yaw) + '.png')
    const raw = await picture(
      await draw({ w: body ? 540 : 810, h: body ? 960 : 1440, preview: false, ...framing(type, yaw) }),
    )
    ctx.fillStyle = 'white'
    ctx.fillRect(x, y, cw, h + 69)
    text(yaw + '°', x + cw / 2, y + 32, 27, berry, 'center')
    const tile = (img, col) =>
      ctx.drawImage(img, 0, 0, img.width, (h * img.width) / w, x + col * (w + 3), y + 61, w, h)
    tile(ref, 0)
    tile(raw, 1)
    tile(ref, 2)
    ctx.globalAlpha = 0.5
    tile(raw, 2)
    ctx.globalAlpha = 1
    ctx.fillStyle = '#e7e2e8'
    for (const j of [1, 2]) ctx.fillRect(x + (w + 3) * j - 3, y + 61, 3, h)
  }
  return b.exportJPEG()
}

export async function sheet({ title, caption, cols, w, h, cells, joined }) {
  const gap = joined ? 0 : 14,
    margin = 20,
    label = 76
  const { ctx, text, exportJPEG } = board(
    cols * (w + gap) - gap + 2 * margin,
    Math.ceil(cells.length / cols) * (h + label + gap) - gap + margin,
    title,
    caption,
  )
  for (const [i, [name, opt, tag]] of cells.entries()) {
    const x = margin + (i % cols) * (w + gap),
      y = 108 + Math.floor(i / cols) * (h + label + gap)
    ctx.fillStyle = '#fff'
    ctx.fillRect(x, y, w, h + label)
    const k = Math.max(1, Math.min(1.5, 1024 / h))
    const img = await picture(await draw({ ...opt, w: Math.round(w * k), h: Math.round(h * k) }))
    ctx.drawImage(img, x, y, w, h)
    if (tag) {
      text(name, x + 24, y + h + 36, 30)
      text(tag, x + w - 24, y + h + 38, 23, berry, 'right')
    } else {
      text(name, x + w / 2, y + h + 37, 30, ink, 'center')
    }
  }
  return exportJPEG()
}

export async function vehicleSheet(vehicles) {
  const { ctx, text, exportJPEG } = board(
    2840,
    1510,
    '既存車両の比較',
    '右の2台は同じ縮尺　／　画面の下が進行方向',
  )
  async function tile(key, title, x, y, w, h) {
    const img = await picture(await draw({ ...vehicles[key], w, h, bg: 0xfefdfc }))
    ctx.fillStyle = '#fff'
    ctx.fillRect(x, y, w, h + 69)
    ctx.drawImage(img, x, y)
    text(title, x + w / 2, y + h + 33, 28, ink, 'center')
  }
  await tile('front', 'キララのワゴン　正面', 20, 108, 756, 665)
  await tile('side', '運転席側', 792, 108, 904, 665)
  await tile('rear', '後ろ', 20, 858, 756, 665)
  await tile('sticker', 'リアガラスのステッカー', 792, 858, 904, 665)
  await tile('wagon', 'キララのワゴン　全長 3.80 m', 1712, 108, 545, 1415)
  await tile('van', '金森のミニバン　全長 4.98 m', 2273, 108, 547, 1415)
  return exportJPEG()
}

let reel
// Present the unmodified VRM take. The footer sits outside the image.
export async function movieFrame(opt, index, title, progress) {
  if (!reel) {
    reel = document.createElement('canvas')
    reel.width = 1280
    reel.height = 1024
  }
  const ctx = reel.getContext('2d')
  const frame = await draw({ ...opt, canvas: true, w: 1280, h: 960, bg: 0xfffbfa })
  ctx.drawImage(frame, 0, 0)
  ctx.fillStyle = '#272134'
  ctx.fillRect(0, 960, 1280, 64)
  ctx.fillStyle = '#ee91b2'
  ctx.fillRect(0, 960, 1280 * progress, 4)
  ctx.textBaseline = 'middle'
  ctx.textAlign = 'left'
  ctx.font = 'bold 21px "Noto Sans CJK JP", sans-serif'
  ctx.fillStyle = '#ffbdd5'
  ctx.fillText('姫野キララ', 28, 993)
  ctx.fillStyle = '#eee6eb'
  ctx.fillText('0' + index + ' / 07', 206, 993)
  ctx.font = 'bold 26px "Noto Sans CJK JP", sans-serif'
  ctx.fillStyle = '#fff'
  ctx.fillText(title, 343, 993)
  ctx.textAlign = 'right'
  ctx.fillStyle = '#ffbdd5'
  ctx.font = 'bold 22px sans-serif'
  ctx.fillText(opt.clip, 1252, 993)
  return reel.toDataURL('image/jpeg', 0.979)
}
