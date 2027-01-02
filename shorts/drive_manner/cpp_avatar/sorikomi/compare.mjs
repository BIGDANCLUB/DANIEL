// The drawings are horizontal views. For pitch checks keep the matching yaw
// on the left and change only the camera elevation on the right.
export function facePose(stand, a) {
  const yaw = Math.min(a, 360 - a)
  stand(
    yaw === 0 ? -0.398 : yaw === 45 ? -0.325 : yaw === 90 ? -0.265 : -0.26,
    yaw === 0 ? {} : { smug: 0.9 },
  )
  return yaw === 90 ? 0.003 : 0.01
}

export async function compare(render, stand, pairs) {
  const w = 633,
    h = 780
  const sheet = document.createElement('canvas')
  sheet.width = 4 * w + 36
  sheet.height = h * 2 + 15
  const c = sheet.getContext('2d')
  c.fillStyle = '#fff'
  c.fillRect(0, 0, sheet.width, sheet.height)
  const pair = document.createElement('canvas')
  pair.width = 2 * w + 10
  pair.height = h
  const d = pair.getContext('2d')
  d.fillStyle = '#edf0f4'
  d.fillRect(0, 0, pair.width, pair.height)
  const views = [[0], [45], [90], [180], [270], [135], [45, -30], [135, 48]]
  const board = document.createElement('canvas')
  board.width = pair.width * 2 + 16
  board.height = (h + 46) * 4
  const panel = board.getContext('2d')
  panel.fillStyle = '#e9eef4'
  panel.fillRect(0, 0, board.width, board.height)
  panel.font = 'bold 22px sans-serif'
  panel.fillStyle = '#283244'
  for (const [i, [a, pitch = 0]] of views.entries()) {
    const img = new Image()
    img.src = '/art/sorikomi3d/spin/face/' + String(a).padStart(3, '0') + '.png'
    await img.decode()
    const z = facePose(stand, a)
    const m = render(w * 2, h * 2, 1.634, 0.362, a, pitch, z)
    const dw = (h * 1.46 * 9) / 16
    d.drawImage(img, (w - dw) / 2, -127.5, dw, h * 1.46)
    d.drawImage(m, w + 10, 0, w, h)
    if (pairs) await window.save('pair' + i + '.jpg', pair.toDataURL('image/jpeg', 0.975))
    const x = (i % 2) * (pair.width + 16)
    const y = Math.floor(i / 2) * (h + 46)
    panel.fillText('A   /   ' + a + '°', x + 18, y + 31)
    const elevation = pitch ? '    /    ' + (pitch > 0 ? '+' : '') + pitch + '°' : ''
    panel.fillText('VRM   /   ' + a + '°' + elevation, x + w + 28, y + 31)
    panel.drawImage(pair, x, y + 46)
    if (i < 4) {
      c.drawImage(pair, 0, 0, w, h, i * (w + 12), 0, w, h)
      c.drawImage(pair, w + 10, 0, w, h, i * (w + 12), h + 15, w, h)
    }
  }
  await window.save('angles_face.jpg', board.toDataURL('image/jpeg', 0.965))
  await window.save('gap_v2.jpg', sheet.toDataURL('image/jpeg', 0.97))
}
