// Portrait picture edit. Each cut maps a presentation frame to road time.
// Crossing A's reflection and the reactions are alternate views, never reversals.
import { followers } from './motion.mjs'
export const fps = 24
export const edit = []
let frame = 0
function cut(id, name, frames, from, to = from + frames / fps) {
  if (!(to > from)) throw Error('backwards ' + name)
  edit.push({ id: String(id), name, frame, frames, from, to })
  frame += frames
}
cut(1, 'opening', 31, 0)
cut(1, 'tail', 20, 1.27, 1.99)
cut(2, 'mint', 20, 1.95)
cut(2, 'minase', 26, 2.3, 3.01)
cut(3, 'front', 20, 2.97, 3.65)
cut(3, 'grip', 18, 3.34, 3.87)
cut(3, 'watch', 19, 3.85, 4.52)
cut(4, 'fly', 20, 4.1, 4.85)
cut(4, 'flank', 19, 4.85, 5.67)
cut(5, 'window', 24, 5.622, 6.54)
cut(5, 'minase', 22, 6.27, 7.1)
cut(6, 'brakes', 27, 7.09, 9.12)
cut(6, 'amber', 26, 11.71, 12.85)
cut(7, 'creep', 17, 13.12, 13.68)
cut(7, 'plead', 29, 13.39, 14.67)
cut(8, 'sedanMirror', 16, 13.07, 13.75)
cut(8, 'mob1', 23, 14.15, 15.11)
cut(9, 'compact', 14, 15.19, 15.76)
cut(9, 'mob2', 25, 15.72, 16.81)
cut(10, 'truckBack', 18, 14.24, 15.08)
cut(10, 'mob3', 21, 14.61, 15.53)
cut(11, 'front', 18, 18.52, 19.34)
cut(11, 'leftMirror', 14, 19.33, 19.78)
cut(11, 'creep', 21, 19.67, 20.52)
cut(12, 'blink1', 13, 20.29, 20.86)
cut(12, 'blink2', 13, 20.59, 21.16)
cut(12, 'blink3', 13, 20.85, 21.42)
cut('12b', 'roll', 31, 21.82, 23.75)
cut('12b', 'creep', 22, 23.76, 25.18)
cut(13, 'wheelStop', 16, 25.12, 25.93)
cut(13, 'stop', 18, 25.94, 26.744)
cut(13, 'delay', 12, 26.75, 27.36)
cut(14, 'approach', 22, 27.13, 28.42)
cut(14, 'flashA', 8, 28.393, 28.645)
cut(14, 'mirror', 14, 28.646, 29.076)
cut(15, 'cab', 20, 28.92, 29.82)
cut(15, 'lineStop', 17, 30.64, 31.84)
cut(15, 'panic', 16, 31.49, 32.22)
cut(16, 'minase', 19, 30.05, 30.78)
cut(16, 'warning', 20, 30.29, 31.33)
cut(16, 'hazards', 17, 33.95, 34.77)
// The pulse belongs to the vehicle. Cutting across the queue gives each
// lamp six bright frames at 24 fps. No composite flash crosses another car.
for (const f of followers.slice(1)) cut(17, 'flash' + f.id, 8, f.flash - 0.044, f.flash + 0.289)
cut(17, 'stopped', 14, 35.52, 36.11)
cut(17, 'clear', 18, 35.503, 35.874)
cut(18, 'go', 22, 35.874, 37.88)
cut(18, 'miss', 24, 38.19, 39.58)
cut(19, 'leave', 16, 40.49, 41.38)
cut(19, 'fork', 25, 41.61, 42.98)
cut(20, 'ramp', 16, 42.92, 43.59)
cut(20, 'shock', 32, 43.59, 45.31)
cut(21, 'distance', 21, 84.24, 84.59)
cut(21, 'twelve', 27, 84.64, 84.83)
cut(22, 'mintExit', 19, 75.38, 76.5)
cut(22, 'mintRamp', 16, 77.45, 78.15)
cut(22, 'relief', 13, 78.15, 78.7)
cut(23, 'shop', 21, 88.55, 89.12)
cut(23, 'passShop', 27, 89.124, 89.85)
cut(24, 'later', 21, 91.59, 92.42)
cut(24, 'regret', 30, 92.42, 93.87)
cut(25, 'alone', 53, 94.49, 96.98)
cut(26, 'opening', 19, 0)
export const frames = frame
export function atFrame(i) {
  const e = edit.find((c) => i >= c.frame && i < c.frame + c.frames)
  if (!e) throw RangeError(i)
  const u = (i - e.frame + 0.5) / e.frames
  return { id: e.id, name: e.name, t: e.from + (e.to - e.from) * u, u }
}
