// Inspect the action in the delivered edit on both clocks, including inserts.
const fs = require('node:fs')
const assert = require('node:assert/strict')
const read = (path) => JSON.parse(fs.readFileSync(path))
async function audit() {
  const { sample, timing, followers, line } = await import('../../exit3d/motion.mjs')
  const shots = read('shots.json'),
    cards = read('captions.json'),
    lines = read('timing.json')
  const events = read('.work/sound.json').events
  const at = (t) => shots.find((c) => t >= c.start && t < c.end)
  const road = (c, t) => c.src[0] + ((t - c.start) / (c.end - c.start)) * (c.src[1] - c.src[0])
  const horn = events.filter((e) => e[1] === 'horn')
  assert.equal(horn.length, 1)
  const ht = horn[0][0],
    cab = at(ht)
  assert.equal(cab.name, 'cab')
  for (const t of [ht, ht + 0.138]) {
    const s = sample(road(cab, t))
    assert.equal(at(t).name, 'cab')
    assert(s.A.brake && s.B.brake && s.B.v > 0 && s.B.v > s.A.v)
  }
  const report = { hornSec: ht, hornDurationSec: 0.138 }
  for (const fps of [15, 30]) {
    const bright = Object.fromEntries(followers.map((f) => [f.id, []]))
    let stop = 0,
      hazard = 0,
      brake = 0,
      travel = 0,
      movingRight = 0
    const shut = { 8: 0, 9: 0, 10: 0 }
    const frames = Math.round(shots.at(-1).end * fps)
    for (let i = 0; i < frames; i++) {
      const t = i / fps,
        c = at(t),
        r = road(c, t),
        s = sample(r)
      assert.equal(s.van.x, 1.75)
      assert(s.van.v >= 0 && s.van.yaw === 0)
      if (c.n !== '26')
        assert(
          s.van.z >= travel - 250 - 1e-4 ||
            ['8', '9', '10', '12', '22'].includes(c.n) ||
            s.van.v === 0 ||
            c.name === 'sedanMirror',
        )
      travel = s.van.travel
      if (c.name === 'stop') {
        assert(s.van.v === 0 && s.van.brake)
        assert(line.every((x) => s[x.id].x > s.van.x))
        assert(followers.every((f) => s[f.id].z < s.van.z))
        if (Object.keys(s).some((id) => id.startsWith('pass') && Math.abs(s[id].z - s.van.z) < 12))
          movingRight++
        stop++
      }
      if (c.name === 'approach' && s.A.brake && s.A.v > 0) brake++
      if (
        c.name === 'warning' &&
        s.C.brake &&
        s.C.signal === 'both' &&
        Math.floor(s.C.phase / 0.36) % 2 === 0
      )
        hazard++
      if (c.name === 'go') assert(s.van.signal === 'off')
      if (c.name === 'fork') assert(s.van.v > 0 && s.leader.x > s.van.x)
      if (['8', '9', '10'].includes(c.n) && t >= lines.find((l) => l.n === c.n).end) shut[c.n]++
      const id = c.name.startsWith('flash') ? c.name.at(-1) : c.name === 'mirror' ? 'A' : null
      if (id && s[id].high > 0.05) {
        assert(s[id].brake && s[id].v > 0)
        bright[id].push(i)
      }
    }
    assert(stop > 0 && brake > 0 && hazard > 0 && movingRight > 0)
    assert(Object.values(shut).every((n) => n > 0))
    assert.equal(cards.filter((c) => c.n === '12').length, 1)
    for (const indexes of Object.values(bright)) {
      assert(indexes.length > 0 && indexes.at(-1) - indexes[0] + 1 === indexes.length)
      assert(indexes.length / fps <= 0.48)
    }
    assert(timing.indicatorOff < timing.launch)
    report[fps] = {
      frames,
      stoppedOverheadFrames: stop,
      passingRightFrames: movingRight,
      brakingBeforeFlashFrames: brake,
      minaseHazardFrames: hazard,
      closedReactionFrames: shut,
      headlightsInFrontOrMirror: bright,
    }
  }
  fs.writeFileSync('action_checks.json', JSON.stringify(report, null, 2) + '\n')
}
audit().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
