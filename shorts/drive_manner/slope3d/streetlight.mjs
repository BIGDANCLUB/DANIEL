// Static reflection probe for the residential street. The cabin mirror has its own moving eye.
import * as T from 'three'

export function streetReflection(scene, renderer, set, size = 256) {
  const map = new T.WebGLCubeRenderTarget(size, {
    type: T.HalfFloatType,
    generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter,
  })
  const probe = new T.CubeCamera(0.16, 340, map)
  probe.position.set(1.79, 2.25, -8.43)
  const cars = [set.van, set.kei]
  const was = cars.map((o) => o.visible)
  const auto = renderer.shadowMap.autoUpdate
  try {
    for (const car of cars) car.visible = false
    renderer.shadowMap.autoUpdate = false
    renderer.shadowMap.needsUpdate = true
    probe.update(renderer, scene)
  } finally {
    renderer.shadowMap.autoUpdate = auto
    cars.forEach((o, i) => (o.visible = was[i]))
  }
  const gains = { Body: 1.17, Roof: 1.17, Privacy: 0.91, Glass: 1, Windshield: 0.87, Mirror: 1.14 }
  function apply(root, gain) {
    root.traverse((o) => {
      const m = o.material
      if (!m || !Object.hasOwn(gain, m.name)) return
      m.envMap = map.texture
      m.envMapIntensity = gain[m.name]
      m.needsUpdate = true
    })
  }
  apply(set.road, { 'Window panes': 1.28, Nickel: 1.19 })
  for (const car of cars) apply(car, gains)
  return map
}
