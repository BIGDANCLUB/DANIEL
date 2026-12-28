// Static placement used by view f. The supplied exit and verge are unposed GLTFLoader scenes.
import * as T from 'three'

export function placeRoadside(exit, verge) {
  // Use the gap in Boundary between -170 m and -156 m.
  verge.position.set(11.98, 0.028, -162)
  verge.rotation.y = Math.PI / 2
  if (exit.userData.dm017Verge) return
  exit.userData.dm017Verge = true
  exit.getObjectByName('Brush1').position.x += 1.68
  exit.updateMatrixWorld(true)
  const point = new T.Vector3(),
    centroid = new T.Vector3()
  const inverse = exit.matrixWorld.clone().invert()
  // Keep grass and drains. Replace the short run of folded metal and its posts.
  exit.getObjectByName('ExitRail1').traverse((o) => {
    if (!o.isMesh || o.material.name === 'Grass') return
    const g = o.geometry,
      pos = g.attributes.position,
      ix = g.index.array,
      keep = []
    const matrix = inverse.clone().multiply(o.matrixWorld)
    for (let i = 0; i < ix.length; i += 3) {
      centroid.setScalar(0)
      for (let j = 0; j < 3; j++)
        centroid.add(point.fromBufferAttribute(pos, ix[i + j]))
      centroid.multiplyScalar(1 / 3).applyMatrix4(matrix)
      if (Math.abs(centroid.z + 162) > 6) keep.push(ix[i], ix[i + 1], ix[i + 2])
    }
    if (keep.length !== ix.length) {
      o.geometry = g.clone()
      o.geometry.setIndex(keep)
    }
  })
}

export function setPrice(station, regular = 205) {
  if (![175, 205].includes(regular)) throw new RangeError('Expected 175 or 205')
  station.getObjectByName('Price205').visible = regular === 205
  station.getObjectByName('Price175').visible = regular === 175
}
