import * as T from 'three'
import { plan } from '../../omairi3d/gait.mjs'
import { mouths, kFace } from '../../litter3d/cast.mjs'
import { load } from '../../sa3d/look.mjs'
import { walk as fittedWalk } from './walk.mjs'

function expect(ok, tag) {
  if (!ok) throw Error(tag)
}
export async function motion(p) {
  const ref = await load('../cpp_avatar/kanamori_v3/out/kanamori_v3.vrm')
  const list = mouths(p.r),
    names = (o) => o.map((m) => m.name)
  console.log('mouths', JSON.stringify(names(list)), JSON.stringify(names(mouths(ref.scene))))
  expect(
    list.length > 0 && JSON.stringify(names(list)) === JSON.stringify(names(mouths(ref.scene))),
    'mouth list',
  )
  const vowels = ['aa', 'ih', 'ou', 'ee', 'oh']
  const weights = {}
  for (const name of ['smug', 'laugh', 'pale', 'sweat']) {
    for (const k of vowels) {
      p.face({ [name]: 1 }, { amp: 1, w: { [k]: 1 } }, 1)
      for (const m of list) {
        const w = m.morphTargetInfluences
        expect(w[m.morphTargetDictionary[k]] > 0.99, k + ' missing')
        expect(w.every(Number.isFinite), 'bad weights')
      }
      weights[name + '+' + k] = true
    }
  }
  let events = 0
  for (const k of vowels)
    for (const mood of ['smile', 'angry', 'stunned', 'scream', 'crazy', 'awkward', 'smug', 'tired']) {
      kFace(p.em, list, mood, { amp: 0.75, w: { [k]: 0.8 } }, 0.42)
      expect(
        list.every((m) => m.morphTargetInfluences[m.morphTargetDictionary[k]] > 0.4),
        mood,
      )
      events++
    }
  p.place(0, 0, 0, 0)
  const walk = fittedWalk(p.r, p.b)
  const v = new T.Vector3()
  const gait = {}
  for (const dir of [1, -1]) {
    let n = 0,
      dz = 0,
      dy = 0,
      frame = 0
    const base = {}
    p.place(0, 0, 0, 0)
    p.both((sd) => {
      base[sd] = p.b(sd + 'Foot').getWorldPosition(new T.Vector3())
    })
    for (let i = 0; i <= 180; i++) {
      const P = plan(i / 60, 0, 2 * dir, 1.1, 0.4)
      p.place(0, P.d, 0, 0)
      walk.step(P)
      p.both((sd, s) => {
        p.hand(sd, [s * 0.345, 1, 0.109], [s, -1, -0.5], [0, -1, 0.2], [0.08 * s, 0.2, 1], 0.5)
        const f = P.feet[sd]
        if (f.on || -dir * (f.z - P.d) > 0.16 || !P.moving) return
        p.b(sd + 'Foot').getWorldPosition(v)
        dz = Math.max(dz, Math.abs(v.z - f.z - base[sd].z))
        dy = Math.max(dy, Math.abs(v.y - base[sd].y))
        n++
      })
      p.head(-0.1, 0.25 * Math.sin(i / 50), 0)
      p.r.updateMatrixWorld(true)
      p.r.traverse((o) => {
        if (o.isBone) expect(o.matrixWorld.elements.every(Number.isFinite), o.name)
      })
      frame++
    }
    gait[dir] = {
      frames: frame,
      planted: n,
      maxZmm: +(dz * 1000).toFixed(3),
      maxYmm: +(dy * 1000).toFixed(3),
    }
  }
  for (const d of Object.values(gait)) expect(d.planted && d.maxZmm < 0.1 && d.maxYmm < 0.1, 'foot slip')
  const report = { mouths: names(list), kFace: events, combos: Object.keys(weights), gait }
  console.log(JSON.stringify(report))
  await window.save('motion.json', report)
}
