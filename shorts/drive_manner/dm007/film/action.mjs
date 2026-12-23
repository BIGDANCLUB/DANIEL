import { fade } from '/exit3d/motion.mjs'
const who = { kanamori: 'van', minase: 'kei', mob1: 'mob1', mob2: 'mob2', mob3: 'mob3' }
const vowel = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blank = () => ({ aa: 0, ih: 0, ee: 0, oh: 0, ou: 0 })
const sin = Math.sin
const pulse = (x, c, r) => 1 - fade(Math.abs(x - c), 0.15 * r, r)
export function cast(q, lines, tracks) {
  const { van, kei } = q.people
  const materials = []
  van.actor.traverse((o) => {
    const m = o.material
    if (m?.emissive && /face|nose|cheek|lip|ear|spectacle|jaw|iris/i.test(o.name + ' ' + o.parent.name))
      materials.push([m, m.emissive.clone()])
  })
  function act(c, t, u, sec) {
    const n = c.n
    const faces = {
      van: { ...blank(), angry: 0, happy: 0, surprised: 0, sad: 0, blink: 0, lookUp: 0 },
      kei: { ...blank(), press: 1, notice: 0, worried: 0, closedSmile: 0, blink: 0 },
      mob1: blank(),
      mob2: blank(),
      mob3: blank(),
    }
    const main = lines.find((l) => l.group === n)
    const dt = t - (main?.start ?? c.start)
    const open = {}
    for (const line of lines) {
      if (t < line.start || t >= line.end) continue
      const id = who[line.who],
        data = tracks[line.n],
        p = (t - line.start) * 100
      const f = faces[id]
      let a = 0
      for (const [k, w] of [
        [-2, 0.11],
        [-1, 0.21],
        [0, 0.36],
        [1, 0.21],
        [2, 0.11],
      ]) {
        const [ch, g] = data[Math.floor(p) + k] ?? ['n', 0]
        if (!g) continue
        const key = id.startsWith('mob') ? 'aa' : vowel[ch]
        if (!key) continue
        const amp = w * Math.min(1, g * (id === 'van' ? 1.23 : 1.09)) * fade(line.end - t, 0.015, 0.083)
        f[key] += amp
        a += amp
      }
      if (a < 0.063) {
        Object.assign(f, blank())
        a = 0
      }
      open[id] = a
    }
    const K = faces.van,
      M = faces.kei
    let nod = 0.024 * sin(t * 6) + 0.016 * sin(t * 13),
      lean = 0.018 * sin(t * 4),
      turn = 0.023 * sin(t * 4)
    if (['1', '3', '4', '6', '7'].includes(n)) {
      K.happy = n === '7' ? 1 : 0.84
      K.lookUp = n === '7' ? 0.06 : 0.12
      nod -= 0.055 + 0.044 * sin(dt * 6)
      lean += n === '7' ? 0.105 * sin(dt * 4) : 0.026
      if (n === '7') {
        K.blink = 0.55 * pulse(dt, 0.42, 0.17)
        turn += 0.11 * pulse(dt, 0.5, 0.39)
      }
    } else if (n === '11' || n === '12b') {
      K.angry = 0.98
      K.blink = 0.82 * pulse(dt, 0.11, 0.097)
      nod += 0.065 + 0.081 * sin(dt * 10)
      turn += 0.13 * fade(dt, 0.59, 1.1)
      lean -= 0.047
    } else if (n === '14') {
      const tight = fade(u, 0, 0.24) * (1 - fade(u, 0.57, 0.93))
      K.blink = c.name === 'squint' ? 0.89 * tight : 0.02
      K.surprised = 0.86 * (1 - K.blink)
      K.angry = 0.68 * K.blink
      K.lookUp = 0.55 * (1 - K.blink)
      nod -= 0.16 * pulse(u, 0.31, 0.42)
      turn -= 0.115 * tight
      lean -= 0.108 * tight
    } else if (['15', '17', '18', '20', '21'].includes(n)) {
      K.surprised = 0.99
      K.lookUp = n === '15' ? 0.28 : 0
      turn += n === '15' ? 0.12 * sin(4 * u) : 0.021 * sin(t * 14)
      nod += n === '17' ? 0.095 * sin(8 * u) : -0.045 - 0.055 * pulse(dt, 0.64, 0.39)
      lean += n === '20' ? -0.08 : 0.058 * sin(t * 9)
      if (c.name === 'despair') {
        K.surprised = 1 - 0.48 * u
        K.sad = 0.67 * u
      }
    } else if (['23', '24', '25'].includes(n)) {
      K.sad = 0.99
      K.blink = 0.76 * pulse(dt, 1.61, 0.14)
      lean -= 0.088 + 0.023 * sin(t * 21)
      nod += 0.061 + 0.036 * sin(dt * 4) + 0.014 * sin(t * 22)
    }
    if (n === '2') {
      M.worried = 0.41
      M.blink = pulse(dt, 1.26, 0.103)
    } else if (n === '5') {
      // 怒って見えないよう、まゆを寄せずに目を丸くする
      M.surprised = 0.34
      M.worried = 0.3
      M.blink = pulse(dt, 1.32, 0.09)
    } else if (n === '16') {
      M.worried = 0.93
    } else if (n === '22') {
      M.smile = 0.84
      M.smilingEyes = 0.32 * fade(u, 0.29, 0.85)
      M.blink = 0.94 * pulse(u, 0.58, 0.18)
    }
    const together = n === '12',
      solo = ['8', '9', '10'].includes(n)
    let reaction
    if (together || solo) {
      reaction = { cut: +n, seconds: together ? 0.17 + 0.82 * dt : 0.12 + u * 0.97 }
      for (const id of ['mob1', 'mob2', 'mob3']) {
        if (together || Number(id.at(-1)) + 7 === +n)
          Object.assign(faces[id], {
            haa: together ? 1 : 0.64 + 0.36 * fade(u, 0.01, 0.21),
            angry: 0,
            blink: 0,
          })
      }
    }
    const s = q.pose(sec, { faces, reaction })
    const head = van.bone('head')
    head.rotation.y += turn
    head.rotation.x += nod
    head.rotation.z += lean
    const h = kei.bone('head')
    h.rotation.x += 0.017 * sin(6 * t) + (n === '22' ? 0.061 * pulse(u, 0.56, 0.4) : n === '5' ? -0.044 : 0)
    h.rotation.z += 0.018 * sin(t * 3) + (n === '2' ? -0.054 : n === '22' ? 0.068 : n === '5' ? 0.043 : 0)
    // Keep a small downward turn at the corners while Minase voices her concern.
    kei.actor.traverse((o) => {
      const d = o.morphTargetDictionary
      if (!d || d.aa === undefined) return
      for (const key of ['notice', 'surprised', 'sad', 'angry', 'happy', 'worried', 'smile', 'smilingEyes'])
        if (key in d) o.morphTargetInfluences[d[key]] = 0
      if ('press' in d) {
        const a = open.kei || 0,
          m = o.morphTargetInfluences
        if (n === '22') {
          m[d.press] = 0
          m[d.closedSmile] = 0.9 * (1 - a)
        } else if (['2', '5', '16'].includes(n)) {
          m[d.press] = 1 - a
          m[d.notice] = (n === '16' ? 0.3 : n === '5' ? 0.1 : 0.2) * a
        }
      }
    })
    // Kanamori's resting mesh is a toothy grin. Keep motion proportional
    // to the voice, tilt the mouth corners down on the later lines.
    const upset = ['11', '12b', '14', '15', '17', '18', '20', '21', '23', '24', '25'].includes(n)
    const down = ['23', '24', '25'].includes(n)
    const angry = ['11', '12b'].includes(n)
    van.actor.traverse((o) => {
      const d = o.morphTargetDictionary
      if (d && c.name === 'squint') {
        for (const key of ['blinkLeft', 'blinkRight']) if (key in d) o.morphTargetInfluences[d[key]] = K.blink
        if ('angry' in d && !('aa' in d) && ('blinkLeft' in d || 'blinkRight' in d))
          o.morphTargetInfluences[d.angry] = 0
      }
      if (!d || d.aa === undefined) return
      const a = open.van || 0,
        m = o.morphTargetInfluences
      if (upset) {
        const part = angry ? 0.54 : down ? 0.36 : 0.29
        for (const k of Object.values(vowel)) m[d[k]] = K[k] * part
        m[d.relaxed] = m[d.happy] = 0
        m[d.surprised] = a * (angry ? 0.15 : down ? 0.17 : 0.39)
        m[d.angry] = a * (angry ? 0.31 : down ? 0.03 : 0.14)
        m[d.sad] = 1 - a * (angry ? 1 : down ? 0.56 : 0.82)
      } else {
        for (const k of Object.values(vowel)) m[d[k]] = K[k] * 0.66
        m[d.happy] = 0.34 * a
      }
    })
    const glare = c.name === 'squint' ? 1 - fade(u, 0.045, 0.23) : 0
    for (const [m, base] of materials) m.emissive.copy(base).addScalar(0.29 * glare)
    q.root.updateMatrixWorld(true)
    return { s, open, glare }
  }
  return act
}
