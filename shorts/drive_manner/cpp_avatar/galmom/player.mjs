import * as T from 'three'

// For Drive, Window and ExitCar,
// attach the VRM scene to the Car node with no additional offset or scale.
export function galmomPlayer(asset, drive = null) {
  const vrm = asset.userData.vrm
  const data = asset.parser.json.extras?.galmomPerformance
  if (!vrm || !data) throw Error('Expected galmom_v1.vrm loaded with VRMLoaderPlugin')
  // Skinned heads and limbs leave their bind-pose bounds during ExitCar.
  asset.scene.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false
  })
  const { fps, takes } = data
  const { humanoid, expressionManager: em } = vrm
  vrm.update(0) // initialise the look-at applier before sampling expression tracks
  const to = new T.Quaternion()
  function seek(name, seconds, expression = {}) {
    const take = takes[name]
    if (!take || !Number.isFinite(seconds)) throw Error('Check clip name and time')
    const sample = T.MathUtils.clamp(seconds * fps, 0, take.frames)
    const i = Math.floor(sample),
      j = Math.ceil(sample),
      f = sample - i
    let door = 0,
      pane = 0,
      wheel = 0
    humanoid.resetNormalizedPose()
    em.resetValues()
    for (const [key, a] of take.tracks) {
      const width = key === '@hips' ? 3 : key[0] === '$' || key[0] === '@' ? 1 : 4
      const l = a.length === width ? 0 : i * width,
        r = a.length === width ? 0 : j * width
      const value = (k) => T.MathUtils.lerp(a[l + k], a[r + k], f)
      if (key === '@door') door = value(0)
      else if (key === '@window') pane = value(0)
      else if (key === '@wheel') wheel = value(0)
      else if (key === '@hips')
        humanoid.getNormalizedBoneNode('hips').position.set(value(0), value(1), value(2))
      else if (key[0] === '$') em.setValue(key.slice(1), value(0))
      else humanoid.getNormalizedBoneNode(key).quaternion.fromArray(a, l).slerp(to.fromArray(a, r), f)
    }
    for (const [key, value] of Object.entries(expression)) em.setValue(key, value)
    drive?.door(door)
    drive?.window?.(pane)
    drive?.steeringWheel?.(wheel)
    vrm.update(0)
    asset.scene.updateMatrixWorld(true)
    return { door, window: pane, wheel }
  }
  return { seek, takes, fps, vrm }
}
