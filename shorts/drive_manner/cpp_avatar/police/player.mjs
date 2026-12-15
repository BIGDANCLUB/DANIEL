// Deterministic playback of the C++ samples embedded in the VRM.
import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

export function tabletProp(map = null) {
  const g = new T.Group()
  const frame = new T.Mesh(
    new RoundedBoxGeometry(0.256, 0.154, 0.014, 3, 0.006),
    new T.MeshStandardMaterial({ color: 0x242532, metalness: 0.37, roughness: 0.37 }),
  )
  const screen = new T.Mesh(
    new T.PlaneGeometry(0.228, 0.128),
    new T.MeshBasicMaterial({ color: map ? 0xffffff : 0x365872, map, toneMapped: false }),
  )
  screen.name = 'Display'
  screen.position.z = 0.0073
  const lens = new T.Mesh(new T.CircleGeometry(0.002, 16), new T.MeshBasicMaterial({ color: 0x09090c }))
  lens.position.set(0, 0.071, 0.0073)
  g.add(frame, screen, lens)
  return g
}

export function policePlayer(gltf, map = null) {
  const vrm = gltf.userData.vrm
  const data = gltf.parser.json.extras?.policePerformance
  if (!vrm || !data) throw Error('Load police_v1.vrm with VRMLoaderPlugin')
  const { humanoid, expressionManager: em } = vrm
  const tablet = tabletProp(map)
  const mount = gltf.scene.getObjectByName('TabletMount')
  mount.add(tablet)
  tablet.visible = false
  const q = new T.Quaternion()
  const tracks = {}
  for (const [key, take] of Object.entries(data.takes)) {
    tracks[key] = take.tracks.map(([name, a]) => {
      const expr = name[0] === '$',
        move = name[0] === '@'
      const node = expr
        ? null
        : name === '@tablet'
          ? mount
          : humanoid.getNormalizedBoneNode(move ? 'hips' : name)
      if (!expr && !node) throw Error(name + ' missing')
      return { name, node, expr, move, a }
    })
  }
  function release() {
    humanoid.resetNormalizedPose()
    em.resetValues()
    tablet.visible = false
    vrm.update(0)
    vrm.scene.updateMatrixWorld(true)
  }
  function seek(key, seconds, expressions = {}) {
    const take = data.takes[key]
    if (!take || !Number.isFinite(seconds)) throw Error('Check take and seconds')
    const k = T.MathUtils.clamp(seconds * data.fps, 0, take.frames),
      i = Math.floor(k),
      j = Math.ceil(k),
      f = k - i
    em.resetValues()
    humanoid.resetNormalizedPose()
    tablet.visible = key === 'Tablet'
    for (const { name, node, expr, move, a } of tracks[key]) {
      if (expr) em.setValue(name.slice(1), a.length === 1 ? a[0] : a[i] * (1 - f) + a[j] * f)
      else if (move) {
        const l = a.length === 3 ? 0 : 3 * i,
          m = a.length === 3 ? 0 : 3 * j
        node.position.set(...[0, 1, 2].map((n) => a[l + n] * (1 - f) + a[m + n] * f))
      } else
        node.quaternion
          .fromArray(a, a.length === 4 ? 0 : 4 * i)
          .slerp(q.fromArray(a, a.length === 4 ? 0 : 4 * j), f)
    }
    for (const [name, value] of Object.entries(expressions)) em.setValue(name, value)
    vrm.update(0)
    vrm.scene.updateMatrixWorld(true)
  }
  return { takes: data.takes, fps: data.fps, seek, release, tablet }
}
