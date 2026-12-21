import * as T from 'three'
import { ease } from '/aori3d/motion.mjs'

// Small flares mounted at the actual projector positions. They stay behind
// occluding geometry in the mirror, the rear feed and the overhead shot.
export function headlamps(wagon) {
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const ctx = c.getContext('2d'),
    g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  for (const [r, a] of [
    [0, 1],
    [0.12, 0.92],
    [0.22, 0.45],
    [0.5, 0.14],
    [1, 0],
  ])
    g.addColorStop(r, 'rgba(215,240,255,' + a + ')')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 128, 128)
  const map = new T.CanvasTexture(c)
  const lights = new T.Group()
  for (const side of [-1, 1]) {
    for (const [w, h, opacity] of [
      [1.06, 0.9, 0.97],
      [1.74, 0.14, 0.66],
    ]) {
      const light = new T.Sprite(
        new T.SpriteMaterial({
          map,
          opacity,
          blending: T.AdditiveBlending,
          transparent: true,
          depthWrite: false,
          toneMapped: false,
        }),
      )
      light.position.set(side * 0.54, 0.813, 1.907)
      light.scale.set(w, h, 1)
      light.renderOrder = 4
      lights.add(light)
    }
  }
  wagon.suspended.add(lights)
  return (s) => {
    lights.visible = s.wagon.highBeam
  }
}

// The husband's right rear pane is separate from the front driver's glass.
// Advance its top along the curved body, keeping the lower edge in the sill.
export function rearPane(wagon) {
  const pane = wagon.root.getObjectByName('Pane_-1_1')
  const mesh = pane.getObjectByProperty('isMesh', true)
  mesh.geometry = mesh.geometry.clone()
  const position = mesh.geometry.attributes.position,
    initial = position.clone()
  mesh.material = mesh.material.clone()
  const edge = new T.Mesh(
    new T.CylinderGeometry(0.002, 0.002, 0.637, 10),
    new T.MeshStandardMaterial({ color: 0xc1e5ee, metalness: 0.36, roughness: 0.25 }),
  )
  edge.rotation.x = Math.PI / 2
  pane.add(edge)
  function pose(n, u) {
    const open =
      n === 'lower'
        ? ease(u, 0.03, 0.89)
        : n === 'shut'
          ? 1 - ease(u, 0.06, 0.86)
          : +(n === 'plead' || n === 'snap')
    const drop = 0.164 * open
    for (let i = 0; i < position.count; i++) {
      const y = initial.getY(i)
      const dy = Math.max(0, (y - 1.1) / 0.573) * drop
      position.setXYZ(i, initial.getX(i) - dy * (0.1 + 0.08 * (y - 1.55)), y - dy, initial.getZ(i))
    }
    position.needsUpdate = true
    edge.visible = open > 0.015
    edge.position.set(-0.746 - drop * 0.113, 1.671 - drop, -0.639)
    return drop
  }
  return { pane, pose }
}
