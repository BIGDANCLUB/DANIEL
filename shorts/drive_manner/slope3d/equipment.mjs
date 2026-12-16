import * as T from 'three'

function materials(root, name, fn) {
  root.traverse((o) => {
    if (o.material?.name === name) fn(o)
  })
}

export function addBrake(van, insert) {
  van.getObjectByName('Car').add(insert)
  const on = insert.getObjectByName('DisplayON'),
    off = insert.getObjectByName('DisplayOFF')
  on.position.y = 0.00412
  const neutral = insert.getObjectByName('Neutral')
  let lamp
  materials(insert, 'Smoked indicator', (o) => {
    lamp = o.material = o.material.clone()
  })
  function set(engaged, showNeutral = false) {
    neutral.visible = showNeutral
    on.visible = !!engaged
    off.visible = !engaged
    lamp.emissiveIntensity = engaged ? 4.5 : 0
  }
  set(false)
  return { insert, on, off, neutral, set }
}

export function addRecorders(kei, insert) {
  const spec = insert.getObjectByName('World').userData
  kei.getObjectByName('Car').add(insert)
  const displays = [],
    lamps = []
  for (const name of ['Recording', 'Hot spot']) materials(insert, name, (o) => displays.push(o))
  materials(insert, 'Record LED', (o) => {
    o.material = o.material.clone()
    o.material.toneMapped = false
    o.material.roughness = 0.54
    lamps.push(o.material)
  })
  function set(recording) {
    for (const o of displays) o.visible = !!recording
    for (const m of lamps) {
      m.emissiveIntensity = recording ? 0.83 : 0
      m.color.setHex(recording ? 0x800004 : 0x210705)
    }
  }
  const cams = {}
  for (const side of ['front', 'rear']) {
    const c = new T.PerspectiveCamera(62, 16 / 9, 0.065, 630)
    c.name = side + 'Eye'
    c.position.fromArray(spec[side + 'Eye'])
    c.rotation.set(side === 'front' ? -0.106 : -0.155, side === 'front' ? Math.PI : 0, 0, 'YXZ')
    insert.add(c)
    cams[side] = c
  }

  let mirror, target
  materials(insert, 'Silver glass', (o) => {
    mirror = o
  })
  // Solid-colour GLB faces have no UV channel. The authored panel starts at bottom left.
  if (!mirror.geometry.attributes.uv) {
    mirror.geometry = mirror.geometry.clone()
    mirror.geometry.setAttribute('uv', new T.Float32BufferAttribute([0, 1, 1, 1, 1, 0, 0, 0], 2))
  }
  const silver = mirror.material
  const reflected = new T.PerspectiveCamera()
  const ctr = new T.Vector3(...spec.mirror),
    q = new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), spec.mirrorYaw)
  function reflect(renderer, scene, eye) {
    // Reflect the actual eye across the mirror and crop its off-axis frustum to the glass.
    // All four bounds lie just beyond the mirror to avoid rendering the housing in the reflection.
    insert.updateWorldMatrix(true, false)
    const p = insert
      .worldToLocal(eye.getWorldPosition(new T.Vector3()))
      .sub(ctr)
      .applyQuaternion(q.clone().invert())
    const dist = -p.z
    if (dist <= 0.001) return false
    if (!target) {
      target = new T.WebGLRenderTarget(1024, 288, { type: T.HalfFloatType, samples: 4 })
      target.texture.repeat.set(-1, -1)
      target.texture.offset.set(1, 1)
    }
    const [w, h] = spec.mirrorSize
    reflected.position.set(p.x, p.y, dist).applyQuaternion(q).add(ctr)
    insert.localToWorld(reflected.position)
    insert.getWorldQuaternion(reflected.quaternion).multiply(q)
    reflected.near = dist + 0.001
    reflected.far = 700
    const s = reflected.near / dist
    reflected.projectionMatrix.makePerspective(
      (-w * 0.5 - p.x) * s,
      (w * 0.5 - p.x) * s,
      (h * 0.5 - p.y) * s,
      (-h * 0.5 - p.y) * s,
      reflected.near,
      reflected.far,
    )
    reflected.projectionMatrixInverse.copy(reflected.projectionMatrix).invert()
    const original = renderer.getRenderTarget()
    mirror.visible = false
    try {
      renderer.setRenderTarget(target)
      renderer.render(scene, reflected)
    } finally {
      renderer.setRenderTarget(original)
      mirror.visible = true
    }
    if (mirror.material === silver)
      mirror.material = new T.MeshBasicMaterial({ map: target.texture, color: 0xe1edf2 })
    return true
  }
  function release() {
    if (mirror.material !== silver) mirror.material.dispose()
    mirror.material = silver
    target?.dispose()
    target = null
  }
  set(true)
  return { insert, ...cams, mirror, reflect, release, set, lamps }
}
