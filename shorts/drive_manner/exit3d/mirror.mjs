// Sedan insert for #8. Derive the video surface and UVs from the actual right
// mirror. Only this small patch receives the second view. Depth remains enabled.
import * as T from 'three'

export function rightMirror(car) {
  const glass = car.getObjectByName('Greenhouse').children.find((o) => o.material?.name === 'Chrome')
  const g = glass.geometry.clone(),
    p = g.attributes.position
  const uv = new T.BufferAttribute(new Float32Array(p.count * 2), 2)
  const box = new T.Box3(),
    v = new T.Vector3(),
    indices = g.index.array,
    chosen = []
  for (let j = 0; j < indices.length; j += 3) {
    const a = indices[j]
    if (p.getX(a) > -0.84) continue
    for (let i = 0; i < 3; i++) {
      const k = indices[j + i]
      chosen.push(k)
      v.fromBufferAttribute(p, k).applyAxisAngle(T.Object3D.DEFAULT_UP, -0.224)
      uv.setXY(k, v.x, v.y)
      box.expandByPoint(v)
    }
  }
  const size = box.getSize(new T.Vector3())
  for (const k of new Set(chosen))
    uv.setXY(k, (uv.getX(k) - box.min.x) / size.x, (uv.getY(k) - box.min.y) / size.y)
  g.setIndex(chosen)
  g.setAttribute('uv', uv)
  const target = new T.WebGLRenderTarget(576, 288, { type: T.HalfFloatType, samples: 2 })
  const pane = new T.Mesh(
    g,
    new T.MeshBasicMaterial({
      name: 'SedanMirror',
      map: target.texture,
      color: 0xf3f6ff,
      side: T.DoubleSide,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -3,
    }),
  )
  pane.name = 'RearView'
  pane.visible = false
  glass.parent.add(pane)
  const eye = new T.PerspectiveCamera(10.3, size.x / size.y, 0.042, 265)
  function reflect(renderer, scene) {
    const previous = renderer.getRenderTarget()
    const live = renderer.shadowMap.autoUpdate
    try {
      pane.visible = false
      eye.position.copy(car.localToWorld(new T.Vector3(-1.008, 1.026, 0.557)))
      eye.lookAt(car.localToWorld(new T.Vector3(-3.37, 1.024, -16.72)))
      renderer.shadowMap.autoUpdate = false
      if (live) renderer.shadowMap.needsUpdate = true
      renderer.setRenderTarget(target)
      renderer.render(scene, eye)
    } finally {
      renderer.setRenderTarget(previous)
      renderer.shadowMap.autoUpdate = live
    }
    pane.visible = true
  }
  return {
    reflect,
    reset() {
      pane.visible = false
    },
    dispose() {
      target.dispose()
      pane.removeFromParent()
      pane.material.dispose()
      g.dispose()
    },
  }
}
