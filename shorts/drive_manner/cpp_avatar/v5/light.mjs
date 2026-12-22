// Daylight matches highway3d/studio.mjs. The car portrait simulates the
// window on the other side with a weaker key and more bounced light.
export function illuminate(sun, hemi, light) {
  if (light === 'cabin') {
    sun.color.set(0xfff2dc)
    sun.intensity = 2.53
    sun.position.set(-0.86, 0.42, -0.42)
    hemi.color.set(0xf4ecea)
    hemi.groundColor.set(0xffdfcf)
    hemi.intensity = 0.75
  } else {
    sun.color.set(0xfff1da)
    sun.intensity = 3.27
    sun.position.set(light === 'reverse' ? -0.71 : 0.71, 1.107, -0.71)
    hemi.color.set(0xd8eaff)
    hemi.groundColor.set(0xffdab6)
    hemi.intensity = 0.37
  }
}

// The studio recreates the direction and warmth of the stills at the
// chosen yaw. The VRM and its textures are unmodified in every shot.
export function referenceLight(sun, hemi, id, yaw) {
  const settings = {
    m1: [0xf7ffea, 3.07, 0xceddf7, 0xffbca4, 0.6, 0.89, 0.58, -0.72],
    m3: [0xffe6c9, 2.71, 0xffecdf, 0xffb498, 0.43, 0.93, 0.54, -0.3],
    m4: [0xffedd1, 2.76, 0xbccaff, 0xffdadb, 0.58, -0.84, 0.47, -0.41],
    m5: [0xfff4e6, 3.08, 0xb2dcff, 0xffbd99, 0.48, 0.73, 1.2, -0.32],
    m6: [0xffe0c9, 2.13, 0xffdfdc, 0xffbcac, 0.56, 0.93, 0.48, -0.66],
    night: [0xb3c6ff, 1.53, 0x94b6ff, 0xc28292, 0.69, -0.81, 0.66, 0.34],
    back: [0xffdbc1, 3.62, 0xdbe5ff, 0xffd3bb, 0.46, 0.23, 0.39, -1],
    paper: [0xffeee6, 3.02, 0xf4e8ff, 0xffd9ce, 0.47, 0.79, 0.84, -0.64],
  }
  if (!settings[id]) return illuminate(sun, hemi, id)
  const [key, intensity, sky, ground, fill, x, y, z] = settings[id]
  sun.color.set(key)
  sun.intensity = intensity
  const a = (yaw * Math.PI) / 180
  sun.position.set(x * Math.cos(a) - z * Math.sin(a), y, z * Math.cos(a) + x * Math.sin(a))
  hemi.color.set(sky)
  hemi.groundColor.set(ground)
  hemi.intensity = fill
}
