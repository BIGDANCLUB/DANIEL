const { spawn } = require('node:child_process')
const fs = require('node:fs')
const { once } = require('node:events')
const mix = (a, b, x) => a.map((v, i) => v * (1 - x) + b[i] * x)
const ease = (f) => f * f * (3 - 2 * f)
function camera(shots, name, t, u) {
  const opt = { ...shots[name], t }
  if (name === 'Drive' && t > 1.46) return { ...shots.Front, t }
  if (name === 'ExitCar') {
    const f = ease(Math.min(1, Math.max(0, (t - 0.95) / 3.07)))
    opt.look = mix([-0.81, 0.961, 0.16], shots.ExitCar.look, f)
    opt.eye = mix([-2.89, 1.326, -0.977], shots.ExitCar.eye, f)
    opt.fov = 47 + 5 * f
  }
  if (name === 'Point')
    opt.x =
      -153 * Math.sin((Math.PI * Math.min(1, u * 3)) / 2) * Math.sin((Math.PI * Math.min(1, (1 - u) * 3)) / 2)
  if (name === 'FoldArms') {
    // Start wide so the stance and both feet can be checked.
    opt.span = 1910 - 874 * ease(u)
    opt.y = 962 - 376 * ease(u)
    opt.yaw = -22 + 31 * ease(u)
  }
  if (name === 'Rant') opt.yaw = 15 - 28 * ease(u)
  if (name === 'Phone') opt.yaw = 8 + 17 * ease(u)
  return opt
}
module.exports = async function movie(invoke, shots, contact = false) {
  const titles = {
    Drive: '運転する',
    Window: '窓を開けて乗り出す',
    ExitCar: '車を降りる',
    Point: '相手を指さす',
    FoldArms: '腕を組んで仁王立ち',
    Rant: '身ぶりを交えてまくしたてる',
    Phone: 'スマホを見る',
  }
  const file = fs.readFileSync('out/galmom_v1.vrm')
  const { fps, takes } = JSON.parse(file.toString('utf8', 20, 20 + file.readUInt32LE(12))).extras
    .galmomPerformance
  const dest = '.tmp/acting.mp4'
  const encoder =
    !contact &&
    spawn(
      'ffmpeg',
      [
        '-y',
        '-hide_banner',
        '-loglevel',
        'error',
        '-f',
        'image2pipe',
        '-framerate',
        String(fps),
        '-vcodec',
        'mjpeg',
        '-i',
        'pipe:0',
        '-an',
        '-pix_fmt',
        'yuv420p',
        '-c:v',
        'libx264',
        '-threads',
        '3',
        '-preset',
        'fast',
        '-crf',
        '16',
        '-movflags',
        '+faststart',
        dest,
      ],
      { stdio: ['pipe', 'ignore', 'inherit'] },
    )
  const done = encoder && once(encoder, 'close')
  try {
    for (const [n, name] of Object.keys(titles).entries()) {
      const { frames } = takes[name]
      console.log('rendering', name, frames)
      for (let i = 0; i < frames; i++) {
        if (contact && i % Math.floor(frames / 5) !== 0) continue
        const opt = camera(shots, name, i / fps, i / (frames - 1))
        const jpeg = await invoke('movieFrame', opt, n + 1, titles[name], (i + 1) / frames)
        const data = Buffer.from(jpeg.split(',')[1], 'base64')
        if (contact) fs.writeFileSync('.tmp/film-' + n + '-' + String(i).padStart(3, '0') + '.jpg', data)
        else if (!encoder.stdin.write(data)) await once(encoder.stdin, 'drain')
      }
    }
  } finally {
    if (encoder) encoder.stdin.end()
  }
  if (encoder) {
    const [code] = await done
    if (code !== 0) throw Error('Video encoding failed with exit ' + code)
    fs.renameSync(dest, 'out/acting.mp4')
  }
}
