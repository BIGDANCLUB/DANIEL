import { loadActor } from './player.mjs'
import { applyLook } from '../v8/look/look.mjs'
import { applyShape } from '../v7hands/shapes.mjs'

export async function miko(name = 'miko_a') {
  if (!['miko_a', 'miko_b'].includes(name)) throw Error('Unknown miko ' + name)
  const person = await loadActor(name, 'v2', applyShape)
  const { light } = applyLook(person.actor, { silk: true })
  light.uScene.value = 0.2
  light.uKeyC.value.set(1.62, 1.33, 1.14)
  light.uAmb.value.set(0.74, 0.62, 0.6)
  light.uRing.value = 1.4
  light.uBlush.value = 1.7
  light.uKeyD.value.set(-0.55, 0.85, 0.9).normalize()
  light.uSway.value = 0.26
  return { ...person, light }
}
