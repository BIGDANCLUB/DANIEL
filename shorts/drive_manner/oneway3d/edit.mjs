// Each cut maps its local preview frames to the reusable full-length cue sheet.
// The review compresses the drive and the wait, keeping each spatial action intact.
export const fps = 24
const cuts = [
  ['avenue', 20, 0.08, 1.14],
  ['noEntry', 16, 1.25, 2.37],
  ['enter', 58, 2.49, 7.87],
  ['approach', 28, 7.93, 9.44],
  ['noses', 24, 9.44, 10.98],
  ['window', 52, 10.98, 14.31],
  ['fromWindow', 17, 14.31, 15.27],
  ['folded', 31, 16.74, 18.21],
  ['glance', 15, 18.21, 18.99],
  ['hazard', 36, 19, 22.16],
  ['monitor', 32, 22.16, 26.92],
  ['traffic', 31, 27.2, 30.98],
  ['glasses', 42, 31.21, 33.9],
  ['red', 19, 36.85, 37.21],
  ['clearRoad', 33, 37.21, 39.1],
  ['out', 87, 39.1, 47.92],
  ['depart', 32, 48.49, 52.65],
  ['exit', 36, 52.65, 55.43],
]
let frame = 0
export const edit = cuts.map(([name, frames, inTime, outTime]) => {
  const shot = { name, frame, frames, inTime, outTime }
  frame += frames
  return shot
})
export const count = frame
export function atFrame(i) {
  const cut = edit.findLast((o) => i >= o.frame)
  const u = (i - cut.frame) / cut.frames
  return { name: cut.name, t: cut.inTime + (cut.outTime - cut.inTime) * u, u }
}
