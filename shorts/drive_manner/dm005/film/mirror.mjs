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

// The cars face each other. Look forward from the back seat of the sedan,
// with the driver's reflection in its own rear-view mirror.
export function watchMirror(q, scene, r, bounce, w) {
  const camera = new T.PerspectiveCamera(20, 2.68, 0.016, 30)
  const local = (...xyz) => q.sedan.localToWorld(new T.Vector3(...xyz))
  camera.position.copy(local(-0.12, 1.19, 0.57))
  camera.lookAt(local(-0.464, 1.153, -0.045))
  const buffer = new T.WebGLRenderTarget(w, Math.round(w / 2.68))
  buffer.texture.colorSpace = T.SRGBColorSpace
  const pos = bounce.position.clone(),
    gain = bounce.intensity
  bounce.position.copy(camera.position)
  bounce.intensity = 0.18
  q.kowamote.group.visible = true
  r.setRenderTarget(buffer)
  r.render(scene, camera)
  r.setRenderTarget(null)
  q.kowamote.group.visible = false
  bounce.position.copy(pos)
  bounce.intensity = gain
  r.shadowMap.needsUpdate = true
  const reflected = document.createElement('canvas')
  reflected.width = buffer.width
  reflected.height = buffer.height
  const raw = new Uint8Array(buffer.width * buffer.height * 4)
  r.readRenderTargetPixels(buffer, 0, 0, buffer.width, buffer.height, raw)
  reflected
    .getContext('2d')
    .putImageData(new ImageData(new Uint8ClampedArray(raw.buffer), buffer.width), 0, 0)
  buffer.dispose()
  return (ctx, u) => {
    ctx.save()
    ctx.translate(540, 1070)
    ctx.rotate(-0.035)
    ctx.scale(1 + 0.065 * u, 1 + 0.065 * u)
    ctx.fillStyle = '#171a1e'
    ctx.fillRect(-41, -680, 82, 510)
    const rounded = (w, h, r) => {
      ctx.beginPath()
      ctx.roundRect(-w / 2, -h / 2, w, h, r)
    }
    rounded(940, 396, 75)
    ctx.fill()
    ctx.lineWidth = 9
    ctx.strokeStyle = '#444952'
    ctx.stroke()
    ctx.fillRect(-51, 190, 102, 32)
    rounded(893, 346, 56)
    ctx.clip()
    ctx.scale(-1, -1)
    ctx.drawImage(reflected, -465, -173, 930, 346)
    const gloss = ctx.createLinearGradient(-450, -173, 120, 173)
    for (const [stop, a] of [
      [0, 0.24],
      [0.32, 0.1],
      [0.33, 0.018],
      [0.45, 0.09],
      [0.49, 0.005],
      [1, 0.05],
    ])
      gloss.addColorStop(stop, 'rgba(205,232,255,' + a + ')')
    ctx.fillStyle = gloss
    ctx.fillRect(-450, -173, 900, 346)
    ctx.restore()
  }
}
