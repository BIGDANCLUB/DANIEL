// DM-023. All positions are metres in the Y-up World node.
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish } from '../highway3d/studio.mjs'

export const CAR = { x: 0, y: 0, z: 0, yaw: 0 }
export const SIGN = [-5.2, 2.6, 12.55], GATE = [6, 0, -19], ONSEN = [300, 0, 0]

export async function createSet(options = {}) {
  const url = new URL('./out/field.glb', import.meta.url)
  const root = finish((await new GLTFLoader().loadAsync(url.href)).scene)
  const get = name => root.getObjectByName(name)
  const lot = get('Lot'), plowed = get('Plowed'), path = get('Path'), strip = get('ExitRows')
  const onsen = get('Onsen'), tractor = get('Tractor')
  const props = Object.fromEntries((get('Props')?.children ?? []).map(o => [o.name, o]))
  get('Props').position.y = 0
  plowed.position.y = path.position.y = 0
  const outside = get('World').children.filter(o => ![onsen, get('Props'), tractor].includes(o))
  function pose(s = {}) {
    const spa = s.mode === 'Onsen'
    const dug = s.mode === 'Path' || !!s.path
    const tilled = dug || s.mode === 'Plowed' || !!s.plowed
    outside.forEach(o => { o.visible = !spa })
    lot.visible = !spa && !tilled
    plowed.visible = !spa && tilled
    strip.visible = !dug
    path.visible = !spa && dug
    if (onsen) onsen.visible = spa
    if (tractor) tractor.visible = !spa && !!s.tractor
    for (const [name, o] of Object.entries(props)) o.visible = s.props?.includes(name) ?? false
    root.updateMatrixWorld(true)
    return s
  }
  pose(options)
  return { root, pose, get, lot, plowed, path, onsen, tractor, props }
}
