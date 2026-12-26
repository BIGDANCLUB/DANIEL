import * as T from 'three'
export const propNames = ['Bag', 'Phone', 'Receipts', 'Ticket', 'Gum', 'Sprouts', 'Candy']

// Attach the scene to the compact's World node at identity for Drive / TypeSeated.
export function tokudaPlayer(asset) {
  const vrm = asset.userData.vrm
  const data = asset.parser.json.extras?.tokudaPerformance
  if (!vrm || !data) throw Error('Expected tokuda_v1.vrm loaded with VRMLoaderPlugin')
  asset.scene.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false
  })
  const { fps, takes } = data,
    { humanoid, expressionManager: em } = vrm
  vrm.update(0)
  const to = new T.Quaternion()
  const props = Object.fromEntries(propNames.map((key) => [key, asset.scene.getObjectByName(key)]))
  const overrides = new Map()
  function attach(key, bone, offset, rotation) {
    if (!props[key]) throw Error('Unknown prop ' + key)
    if (bone === undefined) overrides.delete(key)
    else overrides.set(key, { bone, offset, rotation })
    if (bone === null) props[key].scale.setScalar(0)
    else updateProps()
  }
  function updateProps() {
    const inv = asset.scene.matrixWorld.clone().invert()
    for (const [key, { bone, offset, rotation }] of overrides) {
      const p = props[key]
      if (!bone) {
        p.scale.setScalar(0)
        continue
      }
      const joint = humanoid.getRawBoneNode(bone)
      if (!joint) throw Error('Unknown humanoid bone ' + bone)
      const sign = bone.startsWith('left') ? 1 : -1
      const arm = bone.endsWith('LowerArm')
      const at = new T.Vector3(...(offset ?? [sign * (arm ? 0.032 : 0.078), -0.021, 0.003]))
      const m = inv.clone().multiply(joint.matrixWorld)
      p.position.copy(at.applyMatrix4(m))
      p.quaternion.setFromRotationMatrix(m)
      if (rotation) p.quaternion.multiply(new T.Quaternion().fromArray(rotation))
      else if (key === 'Bag') p.quaternion.identity()
      p.scale.setScalar(1)
      p.updateMatrixWorld(true)
    }
  }
  function seek(name, seconds, expression = {}) {
    const take = takes[name]
    if (!take || !Number.isFinite(seconds)) throw Error('Check clip name and time')
    const sample = T.MathUtils.clamp(seconds * fps, 0, take.frames)
    const i = Math.floor(sample),
      j = Math.ceil(sample),
      f = sample - i
    for (const p of Object.values(props)) p.scale.setScalar(0)
    humanoid.resetNormalizedPose()
    em.resetValues()
    for (const [key, a] of take.tracks) {
      const width = key === '@hips' || key[0] === ':' ? 3 : key[0] === '$' ? 1 : 4
      const l = a.length === width ? 0 : i * width,
        r = a.length === width ? 0 : j * width
      const value = (k) => T.MathUtils.lerp(a[l + k], a[r + k], f)
      if (key === '@hips') humanoid.getNormalizedBoneNode('hips').position.set(value(0), value(1), value(2))
      else if (key[0] === '$') em.setValue(key.slice(1), value(0))
      else if (key[0] === ':') {
        const p = props[key.slice(1)]
        p.position.set(value(0), value(1), value(2))
        p.scale.setScalar(1)
      } else {
        const b = key[0] === '~' ? props[key.slice(1)] : humanoid.getNormalizedBoneNode(key)
        b.quaternion.fromArray(a, l).slerp(to.fromArray(a, r), f)
      }
    }
    for (const [key, value] of Object.entries(expression)) em.setValue(key, value)
    vrm.update(0)
    asset.scene.updateMatrixWorld(true)
    updateProps()
  }
  return { seek, takes, fps, vrm, props, attach, updateProps }
}
