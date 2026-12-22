// Match the six shots that show a driver speaking to the current silent picture edit.
// Keep cut 11 and all other shots in the hands of exit3d.
import { atFrame, edit, fps } from '../../exit3d/edit.mjs'
import { duration } from './performance.mjs'

export { fps }
const individual = { mob1: 8, mob2: 9, mob3: 10 }
const group = edit.filter((c) => c.id === '12' && /^blink[123]$/.test(c.name))
const faceClips = edit.filter((c) => individual[c.name] === +c.id || group.includes(c))
export const frames = faceClips.flatMap((c) => Array.from({ length: c.frames }, (_, j) => c.frame + j))

// Local seconds are a working fit until there is recorded dialogue.
// Cut 12 revisits a few road frames when the camera changes. The utterance
// continues across that edit. Use a single presentation clock up through
// lip closure (0.98 s), plus a short hold, leaving the glare on screen.
export function faceCue(frame) {
  const clip = faceClips.find((c) => frame >= c.frame && frame < c.frame + c.frames)
  if (!clip) return {}
  const cut = +clip.id
  const first = cut === 12 ? group[0] : clip
  const last = cut === 12 ? group.at(-1) : clip
  const u = (frame - first.frame) / Math.max(1, last.frame + last.frames - first.frame - 1)
  const seconds = (cut === 12 ? 1.1 : duration) * u
  return { reaction: { cut, seconds } }
}
let view
export async function init() {
  const stage = await import('../../exit3d/views.mjs')
  await stage.start({ width: 720, height: 1280, quality: 1024, mobs: true })
  view = stage.active()
  return { count: frames.length, fps }
}

export function frame(n) {
  const index = frames[n],
    { name, t, u } = atFrame(index)
  view.render(name, t, u, faceCue(index))
  const actor = view.set.people['mob' + name.at(-1)]
  const aa = actor.vrm.expressionManager.getValue('aa')
  if (!Number.isFinite(aa)) throw Error('Missing mouth weight')
  const line = faceCue(index).reaction.cut
  const start = n === 0 || faceCue(frames[n - 1]).reaction.cut !== line
  const end = n === frames.length - 1 || faceCue(frames[n + 1]).reaction.cut !== line
  if ((start || end) && aa > 0.001) throw Error('Unclosed mouth at cut boundary')
  if (
    n > 0 &&
    line === 12 &&
    faceCue(frames[n - 1]).reaction.cut === 12 &&
    faceCue(index).reaction.seconds <= faceCue(frames[n - 1]).reaction.seconds
  )
    throw Error('Utterance jumped back on the edit')
  return view.renderer.domElement.toDataURL('image/jpeg', 0.964)
}
