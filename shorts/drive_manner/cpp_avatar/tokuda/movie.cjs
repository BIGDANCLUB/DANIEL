// Three complete rotations. The body remains at rest, and the camera orbits
// about a single vertical axis for each of the three framings.
const fs = require('node:fs')
const { spawn } = require('node:child_process')
const { once } = require('node:events')
const shots = [
  { span: 1950, y: 956, z: 35, pitch: 3.2, floor: true },
  { span: 1210, y: 605, z: 27, pitch: 1.4 },
  { span: 665, y: 354, z: 14 },
]
module.exports = async function movie(invoke, proof = false) {
  const fps = 30,
    length = 6 * fps
  const dest = '.tmp/turn.mp4'
  const encoder = proof
    ? null
    : spawn(
        'ffmpeg',
        [
          '-hide_banner',
          '-loglevel',
          'error',
          '-y',
          '-f',
          'image2pipe',
          '-framerate',
          String(fps),
          '-vcodec',
          'mjpeg',
          '-threads',
          '1',
          '-i',
          'pipe:0',
          '-an',
          '-c:v',
          'libx264',
          '-crf',
          '15',
          '-preset',
          'fast',
          '-threads',
          '2',
          '-pix_fmt',
          'yuv420p',
          '-movflags',
          '+faststart',
          dest,
        ],
        { stdio: ['pipe', 'ignore', 'inherit'] },
      )
  const done = encoder && once(encoder, 'close')
  try {
    for (const [j, opt] of shots.entries()) {
      for (let i = 0; i < length; i += proof ? 30 : 1) {
        const frame = await invoke('draw', {
          ...opt,
          bg: 0xf7f6f0,
          w: proof ? 270 : 1080,
          h: proof ? 480 : 1920,
          yaw: (360 * i) / length,
          time: 0,
        })
        const buf = Buffer.from(frame.split(',')[1], 'base64')
        if (proof) fs.writeFileSync('.tmp/turn' + j + '_' + i + '.jpg', buf)
        else if (!encoder.stdin.write(buf)) await once(encoder.stdin, 'drain')
        if (!proof && i % 60 === 59) console.log(j * length + i + 1, '/ 540')
      }
    }
  } finally {
    encoder?.stdin.end()
  }
  if (encoder) {
    const [code] = await done
    if (code !== 0) throw Error('FFmpeg exited ' + code)
    fs.renameSync(dest, 'out/turn.mp4')
  }
}
