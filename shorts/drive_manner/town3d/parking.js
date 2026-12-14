// Pass GLTFLoader's town.scene and the URL of the folder containing layout.json.
import * as T from 'three'

export function parking(root, layout, base = './out/') {
  const { meter, cue16 } = layout.coinParking
  const screen = root.getObjectByName(meter.display.node)
  if (screen?.material?.name !== meter.display.material)
    throw Error('Missing LCD')
  const parts = new Map(
    layout.bays.map(({ id, lock }) => {
      const leaf = root.getObjectByName(lock.flap)
      if (!leaf) throw Error('Missing ' + lock.flap)
      return [id, { leaf, lock }]
    })
  )
  function lift(id, fraction) {
    const { leaf, lock } = parts.get(id)
    leaf.rotation.x = T.MathUtils.lerp(
      lock.down,
      lock.up,
      T.MathUtils.clamp(fraction, 0, 1)
    )
  }
  function cue(seconds) {
    for (const { bay, start, duration } of cue16)
      lift(bay, T.MathUtils.smootherstep(seconds, start, start + duration))
  }
  const loader = new T.TextureLoader()
  const cache = new Map([
    [meter.display.default, Promise.resolve(screen.material.map)],
  ])
  function load(key) {
    key = String(key)
    const state = meter.display.states[key]
    if (!state?.file) throw Error('Unknown parking display ' + key)
    if (!cache.has(key))
      cache.set(
        key,
        loader.loadAsync(base + state.file).then((t) => {
          t.flipY = false
          t.colorSpace = T.SRGBColorSpace
          t.anisotropy = 4
          return t
        })
      )
    return cache.get(key)
  }
  let requested
  async function display(key) {
    requested = key
    const t = await load(key)
    if (key === requested) {
      screen.material.map = t
      screen.material.emissiveMap = t
    }
  }
  function preload() {
    return Promise.all(Object.keys(meter.display.states).map(load))
  }
  return { lift, cue, display, preload }
}
