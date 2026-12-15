// Local variant for the second stretch of road. Keep the white line at X=3.5.
// The folded beam has joints at four metre intervals, including Z=4, 8 and 12.
export function shoulder(high) {
  const rail = high.getObjectByName('Rail')
  const taper = rail.clone()
  rail.parent.add(taper)
  taper.name = 'Taper'
  taper.traverse((o) => {
    if (!o.isMesh) return
    o.geometry = o.geometry.clone()
    const p = o.geometry.attributes.position
    for (let i = 0; i < p.count; i++) {
      const z = p.getZ(i)
      const k = Math.max(0, Math.min(1, (z + 4) / 8, (12 - z) / 4))
      p.setX(i, p.getX(i) - 0.45 * k)
    }
    o.geometry.computeVertexNormals()
    o.geometry.computeBoundingSphere()
  })
  return (narrow) => {
    rail.visible = !narrow
    taper.visible = narrow
    return narrow ? taper : rail
  }
}
