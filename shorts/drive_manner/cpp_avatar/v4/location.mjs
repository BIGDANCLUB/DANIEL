// Render the actual DM-003 slope and kei once for each portrait camera.
// Hold the out-of-focus scenery fixed for both avatars and all five poses.
import * as T from 'three'
import { daylight, finish, loadModel } from '/highway3d/studio.mjs'
const vec = (...p) => new T.Vector3(...p)
export async function location() {
  const street = new T.Scene()
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const [{ scene: road }, { scene: car }, sun] = await Promise.all([
    loadModel('../slope3d/out/slope.glb'),
    loadModel('../cars3d/out/kei_mint.glb'),
    daylight(street, r, 1024),
  ])
  street.add(finish(road), finish(car))
  const { grade, blend } = road.getObjectByName('World').userData
  const ground = grade * (13 - 0.5 * blend)
  car.position.set(1.75, ground, -13)
  car.rotation.x = Math.atan(grade)
  r.toneMappingExposure = 1.21
  street.fog.density = 0.005
  // The crop begins just in front of the head, inside the window glass.
  return function backdrop({ light, yaw = 0, w, h, span, distance, pitch = 0, y }) {
    const cabin = light === 'cabin',
      rad = Math.PI / 180
    car.visible = cabin
    const center = cabin ? car.localToWorld(vec(-0.338, 1.255, 0.045)) : vec(-4.96, ground + 1.71, -13)
    center.y += ((94 - y) * 1.68) / 1006
    const dir = vec(
      -Math.sin(yaw * rad) * Math.cos(pitch * rad),
      Math.sin(pitch * rad),
      Math.cos(yaw * rad) * Math.cos(pitch * rad),
    )
    const d = (distance * 1.68) / 1006
    const cam = new T.PerspectiveCamera(
      (2 * Math.atan(span / (2 * distance))) / rad,
      w / h,
      cabin ? d - 0.16 : 0.014,
      190,
    )
    cam.position.copy(center).addScaledVector(dir, d)
    cam.lookAt(center)
    sun.focus(center.toArray(), cabin ? 4 : 14)
    r.setSize(w, h, false)
    r.render(street, cam)
    const plate = document.createElement('canvas')
    plate.width = w
    plate.height = h
    const ctx = plate.getContext('2d')
    const blur = (cabin ? 0.006 : 0.009) * w
    // Overscan the plate by the blur radius to avoid transparent borders.
    ctx.filter = 'blur(' + blur + 'px)'
    const p = 3 * blur
    ctx.drawImage(r.domElement, -p, -p, w + 2 * p, h + 2 * p)
    return plate
  }
}
