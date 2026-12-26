import * as T from 'three'
function check(pass, msg) {
  if (!pass) throw Error(msg)
}
export function replay(actor, glb, player) {
  const vrm = player.vrm
  const names = Object.keys(actor.parser.json.extensions.VRMC_vrm.humanoid.humanBones)
  check(names.length === 52, 'Expected 52 bones')
  const bones = names.map((k) => [vrm.humanoid.getRawBoneNode(k), glb.scene.getObjectByName(k)])
  const expressions = Object.keys(vrm.expressionManager.expressionMap)
  const tests = {}
  for (const name of expressions) {
    player.seek('Stand', 0, { [name]: 1 })
    let count = 0
    actor.scene.traverse((o) => {
      if (!o.isSkinnedMesh || !o.morphTargetDictionary) return
      for (const [key, id] of Object.entries(o.morphTargetDictionary)) {
        if (key === name || (name === 'blink' && key.startsWith('blink'))) {
          check(o.morphTargetInfluences[id] > 0.999, 'Failed expression ' + name)
          count++
        }
      }
    })
    check(count, 'Empty expression ' + name)
    tests[name] = count
  }
  let worst,
    propError = 0,
    rotationError = 0,
    translationError = 0,
    weightError = 0
  const morphMeshes = (asset) => {
    const list = []
    asset.scene.traverse((o) => {
      if (o.isSkinnedMesh && o.morphTargetInfluences) list.push(o)
    })
    return list
  }
  const vrmMeshes = morphMeshes(actor),
    glbMeshes = morphMeshes(glb)
  const frames = {}
  const seconds = {}
  const peakAngleDegrees = {}
  check(glb.animations.length === Object.keys(player.takes).length, 'Clip count')
  for (const clip of glb.animations) {
    const take = player.takes[clip.name]
    check(Math.abs(clip.duration - take.frames / player.fps) < 1e-5, 'Clip duration ' + clip.name)
    seconds[clip.name] = +clip.duration.toFixed(3)
    const mixer = new T.AnimationMixer(glb.scene)
    const action = mixer.clipAction(clip)
    action.setLoop(T.LoopOnce, 1)
    action.clampWhenFinished = true
    action.play()
    frames[clip.name] = take.frames + 1
    const previous = bones.map(() => new T.Quaternion())
    let peak = 0
    for (let i = 0; i <= take.frames; i++) {
      const t = i / player.fps
      player.seek(clip.name, t)
      mixer.setTime(t)
      glb.scene.updateMatrixWorld(true)
      for (const [key, obj] of Object.entries(player.props)) {
        const other = glb.scene.getObjectByName(key)
        propError = Math.max(propError, obj.scale.distanceTo(other.scale))
        if (obj.scale.x)
          propError = Math.max(
            propError,
            obj.position.distanceTo(other.position),
            obj.quaternion.clone().normalize().angleTo(other.quaternion.clone().normalize()),
          )
      }
      for (const [number, [a, b]] of bones.entries()) {
        const old = previous[number]
        if (i) peak = Math.max(peak, T.MathUtils.radToDeg(old.angleTo(a.quaternion.clone().normalize())))
        old.copy(a.quaternion).normalize()
        const x = a.quaternion.clone().normalize().angleTo(b.quaternion.clone().normalize())
        if (x > rotationError) worst = [clip.name, i, a.name]
        rotationError = Math.max(rotationError, x)
        translationError = Math.max(translationError, a.position.distanceTo(b.position))
      }
      for (let j = 0; j < glbMeshes.length; j++)
        for (let k = 0; k < glbMeshes[j].morphTargetInfluences.length; k++) {
          weightError = Math.max(
            weightError,
            Math.abs(vrmMeshes[j].morphTargetInfluences[k] - glbMeshes[j].morphTargetInfluences[k]),
          )
        }
    }
    peakAngleDegrees[clip.name] = +peak.toFixed(3)

    mixer.stopAllAction()
  }
  check(
    rotationError < 1e-4 && translationError < 1e-5 && weightError < 1e-4,
    JSON.stringify({ rotationError, translationError, weightError }),
  )
  check(propError < 1e-4, 'Prop deviation ' + propError)
  return {
    worst,
    rig: names.length,
    expressions: tests,
    framesPerFormat: frames,
    peakAngleDegrees,
    seconds,
    rotationError,
    translationError,
    weightError,
    propError,
  }
}
