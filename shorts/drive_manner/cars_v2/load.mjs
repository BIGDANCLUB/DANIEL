import { finish, loadModel, contact } from '../highway3d/studio.mjs'
import { applyCarLook } from './paint.mjs'

const names = new Set(['van', 'wagon', 'wagon_empty', 'sedan', 'kei_mint', 'kei_yellow'])

export function chassisShadow(root) {
  const [width, , length] = root.getObjectByName('Car').userData.size_m
  return contact(root, 0, 0, width * 1.8, length * 1.25, 0.008, 0.8)
}

export async function loadCar(name, { color, ...options } = {}) {
  if (!names.has(name)) throw new RangeError('Unknown car ' + name)
  const url = new URL('./out/' + name + '_v2.glb', import.meta.url)
  const root = finish((await loadModel(url.href)).scene)
  const roof = name.startsWith('kei_') ? undefined : color
  await applyCarLook(root, { color, roof, ...options })
  if (options.contact !== 0) chassisShadow(root)
  return root
}
