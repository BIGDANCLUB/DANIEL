// Motion review only. The patrol cut jumps in story time, then the two feeds
// replay from the same world poses, without splicing overhead angles into them.
export const fps = 24
const cuts = [
  ['mirror', 0, 1.42],
  ['rear', 1.42, 3.65],
  ['inside', 3.65, 4.39, 0.51],
  ['overtake', 4.39, 6.18],
  ['beside', 6.18, 7.39],
  ['return', 7.39, 8.98],
  ['front', 8.98, 11.38],
  ['space', 11.38, 12.06],
  ['exit', 12.06, 14.29],
  ['around', 14.29, 17.98],
  ['approach', 17.98, 21.51],
  ['window', 21.51, 22.81],
  ['driver', 22.81, 23.18, 0.41],
  ['landmark', 23.18, 23.99, 0.613],
  ['park', 23.99, 24.99, 0.727],
  ['patrol', 25, 27.18],
  ['arrive', 27.18, 30.15],
  ['feet', 30.15, 31.07],
  ['watch', 31.07, 32.35],
  ['rearRecord', 1.61, 4.85, 1.45],
  ['frontRecord', 8.02, 11.44, 1.3],
  ['hold', 32.35, 34.28],
]
let frame = 0
export const edit = cuts.map(([name, from, to, rate = 1]) => {
  const frames = Math.round(((to - from) * fps) / rate)
  const cut = { name, from, to, frame, frames }
  frame += frames
  return cut
})
export const count = frame
export function atFrame(i) {
  const cut = edit.find((v) => i >= v.frame && i < v.frame + v.frames)
  const u = (i - cut.frame) / cut.frames
  return { name: cut.name, u, t: cut.from + (cut.to - cut.from) * u }
}
