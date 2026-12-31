// DM-023 v2. Metres, Y up. Viewed from the street, left is −X.
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish } from '../highway3d/studio.mjs'

export const CAR = { x: 0, y: 0, z: 0, yaw: 0 }
export const GATE = [0, 0, 11], SIGN = [5.2, 2.6, 12.55]
export const TORII = [12.6, 0, 14.45], ONSEN = [300, 0, 0]

export async function createSet(options = {}) {
  const url = new URL('./out/shrine.glb', import.meta.url)
  const root = finish((await new GLTFLoader().loadAsync(url.href)).scene)
  const get = name => root.getObjectByName(name)
  const open = get('Open'), closed = get('Closed'), onsen = get('Onsen')
  const gateL = get('GateL'), gateR = get('GateR')
  const plates = [get('PlateL'), get('PlateR')]
  const props = Object.fromEntries(get('Props').children.map(o => [o.name, o]))
  get('Props').position.y = 0
  for (const o of [closed, ...plates]) o.position.y += 5
  const yard = get('World').children.filter(o => o !== onsen && o !== get('Props'))
  function pose(s = {}) {
    const mode = s.mode ?? 'Open'
    const amount = Math.max(0, Math.min(1, s.gate ?? (mode === 'Open' ? 1 : 0)))
    yard.forEach(o => { o.visible = mode !== 'Onsen' })
    onsen.visible = mode === 'Onsen'
    open.visible = mode === 'Open'
    closed.visible = mode === 'Closed'
    plates.forEach(o => { o.visible = closed.visible })
    gateL.rotation.y = amount * Math.PI / 2
    gateR.rotation.y = -gateL.rotation.y
    for (const [name, o] of Object.entries(props)) o.visible = s.props?.includes(name) ?? false
    root.updateMatrixWorld(true)
    return s
  }
  pose(options)
  return { root, pose, get, open, closed, gateL, gateR, onsen, props }
}
