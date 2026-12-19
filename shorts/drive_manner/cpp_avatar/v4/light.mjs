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
