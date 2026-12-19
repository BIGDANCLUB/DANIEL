import * as T from 'three'

// Optional live inserts for the three mirrors of each cars3d cabin. Use
// fixed, adjustable rear-facing cameras, as in a digital rear-view mirror.
// Crop each texture in the local coordinates of the original curved glass.
export function cabinMirrors({ van, kei }) {
  const rear = new T.PerspectiveCamera()
  const cache = new Map()
  function mount(root, slot) {
    const middle = slot === 'center'
    const s = middle ? 0 : slot === 'right' ? -1 : 1
    const parent = root.getObjectByName(middle ? 'Cockpit' : s < 0 ? 'Door_R' : 'Door_L')
    let glass
    parent.traverse((o) => {
      if (o.material?.name === 'Mirror') glass = o
    })
    if (!glass) throw Error('Missing ' + slot + ' mirror')
    if (cache.has(glass)) return cache.get(glass)
    const geometry = glass.geometry
    const g = geometry.clone()
    const p = g.attributes.position
    const uv = new T.BufferAttribute(new Float32Array(2 * p.count), 2)
    const yaw = middle ? 0.209 : -s * Math.atan(0.205)
    const point = new T.Vector3()
    const a = new T.Box3()
    for (let i = 0; i < p.count; i++) {
      point.fromBufferAttribute(p, i).applyAxisAngle(T.Object3D.DEFAULT_UP, -yaw)
      a.expandByPoint(point)
      uv.setXY(i, point.x, point.y)
    }
    const size = a.getSize(new T.Vector3())
    for (let i = 0; i < p.count; i++)
      uv.setXY(i, 1 - (uv.getX(i) - a.min.x) / size.x, (uv.getY(i) - a.min.y) / size.y)
    g.setAttribute('uv', uv)
    const target = new T.WebGLRenderTarget(middle ? 720 : 384, middle ? 208 : 272, {
      type: T.HalfFloatType,
      samples: 2,
    })
    const material = new T.MeshBasicMaterial({
      name: 'Mirror',
      map: target.texture,
      color: 0xe1ebf4,
      side: T.DoubleSide,
    })
    const entry = {
      glass,
      geometry,
      original: glass.material,
      g,
      material,
      target,
      centre: a.getCenter(new T.Vector3()).applyAxisAngle(T.Object3D.DEFAULT_UP, yaw),
      aim: new T.Vector3(s * 2.29, middle ? 1.22 : 0.93, -6.45),
      aspect: size.x / size.y,
      fov: middle ? 14 : 33,
    }
    cache.set(glass, entry)
    return entry
  }
  function reset() {
    for (const v of cache.values()) {
      v.glass.geometry = v.geometry
      v.glass.material = v.original
    }
  }
  function reflect(renderer, scene, key, slots = ['center']) {
    const root = { van, kei }[key]
    const original = renderer.getRenderTarget()
    const live = renderer.shadowMap.autoUpdate
    const list = slots.map((slot) => mount(root, slot))
    try {
      renderer.shadowMap.autoUpdate = false
      if (live) renderer.shadowMap.needsUpdate = true
      for (const { glass, target, centre, aim, fov, aspect } of list) {
        Object.assign(rear, { fov, aspect, near: 0.052, far: 750 })
        rear.position.copy(glass.localToWorld(centre.clone()))
        rear.lookAt(root.localToWorld(aim.clone()))
        rear.updateProjectionMatrix()
        glass.visible = false
        renderer.setRenderTarget(target)
        renderer.render(scene, rear)
        glass.visible = true
      }
    } finally {
      renderer.setRenderTarget(original)
      renderer.shadowMap.autoUpdate = live
      for (const v of list) v.glass.visible = true
    }
    for (const v of list) {
      v.glass.geometry = v.g
      v.glass.material = v.material
    }
  }
  function dispose() {
    reset()
    for (const v of cache.values()) {
      v.target.dispose()
      v.material.dispose()
      v.g.dispose()
    }
    cache.clear()
  }
  return { reflect, reset, dispose }
}
