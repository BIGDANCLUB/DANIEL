import { vehicle } from '/highway3d/traffic.mjs'

// Place queues by bumper distance, including the 11.45 m truck.
// The stage pose updates these same flow objects and rolls their wheels.
export async function queues(q) {
  const colors = [0x967060, 0xdbdbda, 0x304357, 0x417476, 0xb04539, 0xb6bdc4, 0x71637b]
  for (let i = 0; i < 22; i++) {
    const car = await vehicle(['wagon_far', 'compact_far', 'delivery_far', 'sedan_far'][i % 4], colors[i % 7])
    q.root.add(car)
    q.flows.push({ lane: 'opposing', origin: 0, car })
  }
  const lane = (key) => q.flows.filter((f) => f.lane === key).sort((a, b) => a.origin - b.origin)
  function pack(cars, start, sign, gap) {
    let end = start
    for (const [i, f] of cars.entries()) {
      const length = f.car.getObjectByName('World').userData.size[2]
      f.origin = end + sign * (gap + 0.34 * Math.sin(2.31 * i) + length / 2)
      end = f.origin + (sign * length) / 2
    }
  }
  pack(lane('ahead'), 3.04 + 2.051, 1, 1.74)
  pack(lane('following').reverse(), -17.69 - 2.41, -1, 1.88)
  const passing = lane('passing')
  pack(
    passing.filter((f) => f.origin >= 0),
    0,
    1,
    1.65,
  )
  pack(passing.filter((f) => f.origin < 0).reverse(), 0, -1, 1.66)
  // The far side of the median has two oncoming lanes.
  const oncoming = q.flows.filter((f) => f.lane === 'opposing')
  for (const side of [0, 1])
    pack(
      oncoming.filter((_, i) => i % 2 === side),
      -53 + 3 * side,
      1,
      2.65,
    )
}
