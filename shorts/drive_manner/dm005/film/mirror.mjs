// Photograph the same street from each mirror. Map the mirrored picture to the
// rounded glass using its local coordinates, leaving the housing untouched.
import * as T from 'three'
export function reflect(q, scene, r, side) {
  const door = q.van.getObjectByName(side < 0 ? 'Door_R' : 'Door_L')
  let obj
  door.traverse((o) => {
    if (o.material?.name === 'Mirror') obj = o
  })
  const old = obj.material,
    g = obj.geometry,
    uv = g.attributes.uv,
    p = g.attributes.position
  const was = uv?.clone()
  g.computeBoundingBox()
  const b = g.boundingBox
  const a = new T.BufferAttribute(new Float32Array(2 * p.count), 2)
  for (let i = 0; i < p.count; i++)
    a.setXY(i, (b.max.x - p.getX(i)) / (b.max.x - b.min.x), (p.getY(i) - b.min.y) / (b.max.y - b.min.y))
  g.setAttribute('uv', a)
  const cam = new T.PerspectiveCamera(47, 1.57, 0.03, 190)
  cam.position.copy(obj.localToWorld(b.getCenter(new T.Vector3()))).z -= 0.06
  cam.lookAt(cam.position.clone().add(new T.Vector3(0.33 * side, -0.21, -4.5)))
  const buffer = new T.WebGLRenderTarget(512, 326, { type: T.HalfFloatType })
  obj.visible = false
  r.setRenderTarget(buffer)
  r.render(scene, cam)
  r.setRenderTarget(null)
  obj.visible = true
  obj.material = new T.MeshBasicMaterial({ map: buffer.texture, color: 0xe1ebef })
  return () => {
    obj.material.dispose()
    obj.material = old
    buffer.dispose()
    if (was) g.setAttribute('uv', was)
    else g.deleteAttribute('uv')
  }
}
