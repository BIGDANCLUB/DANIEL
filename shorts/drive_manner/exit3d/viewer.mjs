import { edit, fps, frames, atFrame } from './edit.mjs'
const get = (id) => document.getElementById(id)
const movie = get('movie'),
  bar = get('progress'),
  angles = get('angles')
const names = [
  '',
  '出口の列',
  '水無瀬',
  '左腕の金時計',
  '列の横を通る',
  '右の窓',
  '左合図と制動',
  '助手席越し',
  '銀のセダン',
  '小型車',
  '軽トラ',
  '左ミラー',
  '3人の反応',
  '本線で停車',
  '後続A',
  '大型B',
  'ハザード',
  '次々に点灯',
  '発進',
  '出口を通過',
  '前を向く金森',
  '距離標識',
  '軽は出口へ',
  '煙の看板',
  '予約の時刻',
  '本線の黒',
  '冒頭に戻る',
]
names['12b'] = '列が少し進む'
let index = 0,
  live = false,
  view = null,
  drawId = 0,
  busy = false
const buttons = new Map()
bar.max = frames - 1
for (const [i, cut] of edit.entries()) {
  angles.add(new Option('#' + cut.id + '　' + cut.name, String(i)))
  if (buttons.has(cut.id)) continue
  const b = document.createElement('button')
  const tag = document.createElement('span')
  tag.textContent = '#' + cut.id + '　' + (cut.frame / fps).toFixed(1) + ' s'
  b.append(tag, names[cut.id])
  b.onclick = () => jump(cut.frame)
  buttons.set(cut.id, b)
  get('shots').append(b)
}
function present(f) {
  index = Math.max(0, Math.min(frames - 1, f))
  const { id, name, t } = atFrame(index)
  const n = edit.findIndex((e) => e.frame + e.frames > index)
  bar.value = index
  angles.value = n
  get('still').href = 'out/views/' + name + '.jpg'
  get('now').textContent = '#' + id
  get('scene').textContent = names[id]
  get('timing').textContent =
    (index / fps).toFixed(2) + ' / ' + (frames / fps).toFixed(2) + ' 秒　' + (index + 1) + ' コマ'
  get('where').textContent = '道路の時刻 ' + t.toFixed(2) + ' 秒'
  get('raw').textContent = name + '   /   t = ' + t.toFixed(3)
  const chosen = buttons.get(id)
  if (chosen.getAttribute('aria-current') !== 'true') {
    for (const [key, b] of buttons) b.setAttribute('aria-current', String(key === id))
    const parent = get('shots')
    const vp = parent.getBoundingClientRect(),
      r = chosen.getBoundingClientRect()
    if (r.bottom > vp.bottom) parent.scrollTop += r.bottom - vp.bottom + 3
    else if (r.top < vp.top) parent.scrollTop -= vp.top - r.top + 3
  }
  get('prev').disabled = n === 0
  get('next').disabled = n === edit.length - 1
  if (live && view) {
    cancelAnimationFrame(drawId)
    drawId = requestAnimationFrame(() => {
      const a = atFrame(index)
      const state = view.render(a.name, a.t, a.u)
      get('pos').textContent = 'Z ' + state.van.z.toFixed(1) + ' m'
      get('mint').textContent = 'Z ' + state.kei.z.toFixed(1) + ' m'
    })
  }
}
function jump(f) {
  if (busy) return
  movie.pause()
  present(f)
  movie.currentTime = (index + 0.2) / fps
}
function advance(step) {
  const cut = edit[Number(angles.value) + step]
  if (cut) jump(cut.frame)
}
get('prev').onclick = () => advance(-1)
get('next').onclick = () => advance(1)
angles.onchange = () => jump(edit[Number(angles.value)].frame)
bar.oninput = () => jump(Number(bar.value))
get('back').onclick = () => jump(index - 1)
get('forward').onclick = () => jump(index + 1)
function sync(time) {
  if (live || busy || movie.seeking) return
  const i = Math.floor(time * fps + 1e-5)
  if (index !== i) present(i)
}
movie.ontimeupdate = () => sync(movie.currentTime)
if ('requestVideoFrameCallback' in movie) {
  function playback(now, meta) {
    if (!movie.paused) sync(meta.mediaTime)
    movie.requestVideoFrameCallback(playback)
  }
  movie.requestVideoFrameCallback(playback)
}
async function toggle(on, reset = false) {
  if (busy) return
  movie.pause()
  sync(movie.currentTime)
  busy = true
  get('mobs').disabled = true
  bar.disabled = true
  get('status').textContent = ''
  try {
    if (on && (!view || reset)) {
      get('status').textContent = '道路と車を読み込み中…'
      const [{ studio }, T] = await Promise.all([import('./views.mjs'), import('three')])
      const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
      renderer.setSize(432, 768, false)
      const next = await studio(renderer, { mobs: get('mobs').checked, quality: 1408 })
      if (view) {
        view.renderer.domElement.remove()
        view.renderer.dispose()
        view.renderer.forceContextLoss()
      }
      view = next
      get('screen').append(renderer.domElement)
      get('status').textContent = ''
    }
    live = on
    movie.hidden = live
    get('guide').hidden = !live
    get('videoMode').setAttribute('aria-pressed', String(!live))
    get('liveMode').setAttribute('aria-pressed', String(live))
    if (view) view.renderer.domElement.hidden = !live
    present(index)
  } catch (e) {
    get('status').textContent = '3Dを読み込めません。素材の場所とWebGL 2をご確認ください。'
    if (reset) get('mobs').checked = !get('mobs').checked
    console.error(e)
  } finally {
    busy = false
    get('mobs').disabled = false
    bar.disabled = false
  }
}
get('videoMode').onclick = () => toggle(false)
get('liveMode').onclick = () => toggle(true)
get('mobs').onchange = () => toggle(true, true)
present(0)
