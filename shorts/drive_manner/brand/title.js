const sub = '迷惑運転の“末路”を3Dアニメで'
const W = 2560,
  H = 1440

const sans = '"Noto Sans CJK JP", sans-serif'
function canvas(n = 1) {
  const c = document.createElement('canvas')
  c.width = W * n
  c.height = H * n
  const g = c.getContext('2d', { willReadFrequently: true })
  g.scale(n, n)
  g.lineJoin = 'round'
  return g
}
function gradient(g, y, h, ...colors) {
  const ramp = g.createLinearGradient(0, y, 0, y + h)
  colors.forEach((c, i) => ramp.addColorStop(i / (colors.length - 1), c))
  return ramp
}
function box(g, x, y, w, h, r, fill, stroke, width) {
  g.beginPath()
  g.roundRect(x, y, w, h, r)
  if (fill) {
    g.fillStyle = fill
    g.fill()
  }
  if (stroke) {
    g.lineWidth = width
    g.strokeStyle = stroke
    g.stroke()
  }
}
function polygon(g, pts, c) {
  g.beginPath()
  pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)))
  g.closePath()
  g.fillStyle = c
  g.fill()
}
// Measure the actual printed bounds, including punctuation bearings.
function type(g, label, x, y, w, h, fill, weight = 900, edges = [], lean = 0, font = sans) {
  g.save()
  g.font = weight + ' 160px ' + font
  const m = g.measureText(label)
  const mw = m.actualBoundingBoxLeft + m.actualBoundingBoxRight
  const mh = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent
  if (!mw || !mh) throw Error('描画できない文字があります。')
  g.translate(x, y)
  g.transform(1, 0, -lean, 1, 0, 0)
  const sy = h / mh,
    sx = Math.min(w / mw, sy * 1.23)
  g.scale(sx, sy)
  const dx = -mw / 2 + m.actualBoundingBoxLeft,
    dy = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2
  for (const [color, key, shift = 0] of edges) {
    g.lineWidth = key / sy
    g.strokeStyle = color
    g.strokeText(label, dx, dy + shift / sy)
  }
  g.fillStyle = fill
  g.fillText(label, dx, dy)
  g.restore()
}
function road(g, name) {
  g.save()
  g.translate(985, 719)
  g.transform(1, 0, -0.065, 1, 0, 0)
  g.save()
  g.shadowBlur = 37
  g.shadowOffsetY = 20
  g.shadowColor = '#001127ad'
  box(g, -437, -147, 874, 315, 30, '#031729')
  g.restore()
  box(g, -437, -157, 874, 315, 30, gradient(g, -157, 315, '#137789', '#054965', '#092645'), '#041d37', 6)
  box(g, -423, -143, 846, 287, 20, null, '#e9ffff', 5)
  box(g, -394, 33, 788, 3, 1, '#81cdc9')
  const titleEdge = [['#061f38', 6, 5]]
  if (name === '自業自得ドライブ') {
    type(g, '自業自得', -197, -53, 382, 112, 'white', 900, titleEdge)
    type(g, 'ドライブ', 207, -53, 373, 112, '#72ffe1', 900, titleEdge)
  } else {
    type(g, name, 0, -53, 782, 112, 'white', 900, titleEdge)
  }
  type(g, sub, 0, 86, 676, 47, '#ffffff', 700)
  for (let i = 0; i < 2; i++) {
    const x = 353 + 20 * i
    for (const x0 of [x, x - 748]) {
      polygon(
        g,
        [
          [x0, 69],
          [x0 + 12, 69],
          [x0 + 23, 86],
          [x0 + 12, 103],
          [x0, 103],
          [x0 + 11, 86],
        ],
        i ? '#78ffe0' : '#30c9ba',
      )
    }
  }
  g.restore()
}
function street(g, name, breakAt) {
  const navy = '#081d42'
  const split = Array.from(name)
  const mid = breakAt ?? (split.length <= 4 ? split.length : Math.ceil(split.length / 2))
  const line1 = split.slice(0, mid).join(''),
    line2 = split.slice(mid).join('')
  g.save()
  g.translate(1280, 714)
  const edge = [
    ['#fffcf4', 33, 4],
    ['#fffcf4', 32, -1],
    [navy, 23, 7],
    [navy, 21, 0],
  ]
  g.save()
  g.rotate(-0.031)
  for (const s of [-1, 1]) {
    g.save()
    g.scale(s, 1)
    for (let i = 0; i < 3; i++) {
      const x = 343 + i * 28,
        y = -44
      polygon(
        g,
        [
          [x - 37, y + 59],
          [x - 12, y - 50],
          [x + 8, y - 50],
          [x - 17, y + 59],
        ],
        ['#ffffff', '#ffbb6e', '#ff804c'][i],
      )
    }
    g.restore()
  }
  type(g, line1, -15, line2 ? -109 : -45, 566, line2 ? 111 : 181, 'white', 900, edge, 0.12)
  if (line2)
    type(g, line2, 10, 12, 620, 112, gradient(g, -39, 116, '#ffce87', '#ff9458'), 900, edge, 0.12)
  g.restore()
  g.transform(1, 0, -0.12, 1, 0, 0)
  box(g, -391, 112, 809, 80, 11, navy, '#fff', 5)
  type(g, sub, 13, 151, 725, 49, 'white', 900)
  g.restore()
}

function drama(g, name) {
  const serif = '"Noto Serif CJK JP",serif'
  g.save()
  g.translate(1616, 714)
  g.shadowBlur = 18
  g.shadowOffsetY = 6
  g.shadowColor = '#000c'
  type(g, name, 0, -50, 802, 126, '#fffef5', 900, [], 0, serif)
  g.shadowBlur = 10
  g.shadowOffsetY = 4
  const line = g.createLinearGradient(-403, 0, 403, 0)
  line.addColorStop(0, '#8dfdff00')
  line.addColorStop(0.2, '#8dfdff')
  line.addColorStop(0.8, '#8dfdff')
  line.addColorStop(1, '#8dfdff00')
  box(g, -403, 40, 806, 3, 1, line)
  type(g, sub, 19, 104, 714, 47, '#dafcff', 700)
  g.restore()
}
export async function compose(id, name, breakAt) {
  const bg = new Image()
  bg.src = '/brand/banner_' + id + '/background.png'
  await bg.decode()
  if (bg.width !== W || bg.height !== H) throw Error('背景の寸法が違います。')
  const g = canvas(2)
  if (id === 'a') road(g, name)
  else if (id === 'b') street(g, name, breakAt)
  else drama(g, name)
  const out = canvas()
  out.imageSmoothingQuality = 'high'
  out.drawImage(g.canvas, 0, 0, W, H)
  const pix = out.getImageData(0, 0, W, H).data
  let l = W,
    t = H,
    r = 0,
    b = 0
  for (let i = 3; i < pix.length; i += 4) {
    if (!pix[i]) continue
    const x = (i >> 2) % W,
      y = Math.floor((i >> 2) / W)
    l = Math.min(l, x)
    r = Math.max(r, x)
    t = Math.min(t, y)
    b = Math.max(b, y)
  }
  console.log('Title bounds ' + [l, t, r, b].join(', '))
  if (l < 507 || t < 509 || r >= 2053 || b >= 932 || l > r)
    throw Error('タイトルが安全エリアに収まりません。')
  out.globalCompositeOperation = 'destination-over'
  out.drawImage(bg, 0, 0)
  return out.canvas.toDataURL().split(',')[1]
}
