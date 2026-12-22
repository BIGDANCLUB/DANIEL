// Render a complete orbit. Frame 180 is the first frame of the next loop.
// Send PNGs through a pipe so a build never has to store the raw sequence.
const fs = require('node:fs')
const { spawn, execFileSync } = require('node:child_process')
const { once } = require('node:events')
const assert = require('node:assert/strict')

module.exports = async function ({ invoke, tmp, out, save }) {
  const fps = 30,
    frames = 6 * fps
  const info = {}
  for (const name of ['turntable', 'turntable_face']) {
    const file = tmp + name + '.mp4'
    const child = spawn(
      'ffmpeg',
      [
        '-nostdin',
        '-y',
        '-loglevel',
        'error',
        '-f',
        'image2pipe',
        '-framerate',
        String(fps),
        '-threads',
        '1',
        '-vcodec',
        'png',
        '-i',
        'pipe:0',
        '-an',
        '-c:v',
        'libx264',
        '-threads',
        '2',
        '-crf',
        '15',
        '-preset',
        'medium',
        '-pix_fmt',
        'yuv420p',
        '-vf',
        'scale=out_color_matrix=bt709:out_range=tv',
        '-colorspace',
        'bt709',
        '-color_trc',
        'bt709',
        '-color_primaries',
        'bt709',
        '-movflags',
        '+faststart',
        file,
      ],
      { stdio: ['pipe', 'ignore', 'inherit'] },
    )
    const finished = once(child, 'close')
    let problem
    child.stdin.on('error', (e) => {
      problem = e
    })
    try {
      for (let i = 0; i < frames; i++) {
        if (problem) throw problem
        const frame = await invoke('movieFrame', name === 'turntable_face', (360 * i) / frames)
        const png = Buffer.from(frame.split(',').pop(), 'base64')
        if (png.length < 16000) throw Error('Empty image from WebGL')
        if (!child.stdin.write(png)) await once(child.stdin, 'drain')
        if ((i + 1) % 30 === 0) console.log(name, i + 1, '/', frames)
      }
    } finally {
      child.stdin.end()
    }
    const [code] = await finished
    if (code !== 0 || problem) throw problem || Error('ffmpeg exited with status ' + code)
    const meta = JSON.parse(
      execFileSync('ffprobe', [
        '-v',
        'error',
        '-select_streams',
        'v:0',
        '-show_entries',
        'stream=codec_name,width,height,pix_fmt,avg_frame_rate,nb_frames,duration',
        '-of',
        'json',
        file,
      ]),
    ).streams[0]
    assert.deepEqual(
      [meta.width, meta.height, Number(meta.nb_frames), Number(meta.duration), meta.avg_frame_rate],
      [1080, 1920, 180, 6, '30/1'],
    )
    info[name] = { ...meta, bytes: fs.statSync(file).size }
    fs.renameSync(file, out + name + '.mp4')
  }
  save('turntables', info)
}
