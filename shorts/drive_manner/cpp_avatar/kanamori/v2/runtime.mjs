import * as T from 'three'

// Probe a patch clear of hair, smile lines and glasses on each cheek.
function probe(draw, key) {
  const ctx = document.createElement('canvas').getContext('2d', { willReadFrequently: true })
  ctx.canvas.width = ctx.canvas.height = 880
  function sample(light) {
    ctx.drawImage(draw(key, { w: 880, h: 880, y: 110, span: 220, light }), 0, 0)
    return [-1, 1].map((s) => {
      const a = ctx.getImageData(440 + 4 * s * 39 - 6, 4 * 166 - 6, 12, 12).data
      let sum = 0
      for (let i = 1; i < a.length; i += 4) sum += a[i]
      return Math.round(sum / 144)
    })
  }
  return { day: sample('day'), reverse: sample('reverse') }
}
export async function runtimeChecks({ models, poses, open, draw, pose, renderer }) {
  const result = {}
  for (const k of ['v1', 'v2', 'raw2', 'glb2']) {
    result[k] = await open(k)
    result[k].cheekGreen = probe(draw, k)
    result[k].triangles = renderer.info.render.triangles
    result[k].calls = renderer.info.render.calls
  }
  for (const key of ['v1', 'v2', 'glb2', 'raw2']) {
    for (const name of result.v1.expressions) {
      pose(key, { face: { [name]: 1 } })
      let count = 0
      models[key].root.traverse((o) => {
        if (!o.morphTargetDictionary) return
        for (const [target, i] of Object.entries(o.morphTargetDictionary)) {
          if (name !== target && !(name === 'blink' && target.startsWith('blink'))) continue
          const a = o.geometry.morphAttributes.position[i].array
          if (o.morphTargetInfluences[i] > 0.99 && a.some((x) => Math.abs(x) > 0.00001)) count++
        }
      })
      if (!count) throw Error('Inactive ' + key + ' / ' + name)
    }
    result[key].testedExpressions = result.v1.expressions.length
  }
  const a = models.v1,
    b = models.v2
  const joints = Object.keys(poses.stand.bones).concat(['CurbChain', 'LeftVent', 'RightVent'])
  const pairs = joints.map((n) => [a.root.getObjectByName(n), b.root.getObjectByName(n)])
  const match = () => {
    for (const m of [a, b]) {
      m.root.updateMatrixWorld(true)
      m.root.traverse((o) => {
        if (
          !o.matrixWorld.elements.every(Number.isFinite) ||
          o.morphTargetInfluences?.some((v) => !Number.isFinite(v))
        )
          throw Error('Invalid transform ' + o.name)
      })
    }
    for (const [v1, v2] of pairs)
      if (!v1.matrixWorld.equals(v2.matrixWorld)) throw Error('Movement differs on ' + v1.name)
  }
  result.poses = Object.keys(poses)
  for (const posture of result.poses) {
    for (const key of ['v1', 'v2']) pose(key, { posture })
    match()
  }
  for (const key of ['v1', 'v2']) pose(key, { posture: 'stand' })
  result.springRadians = {}
  result.motionFrames = 240
  for (let i = 0; i < result.motionFrames; i++) {
    for (const { vrm } of [a, b]) {
      const t = i / 60
      vrm.humanoid.getNormalizedBoneNode('head').rotation.y = 0.42 * Math.sin(5 * t)
      vrm.humanoid.getNormalizedBoneNode('hips').rotation.y = 0.18 * Math.cos(6.7 * t)
      vrm.humanoid.getNormalizedBoneNode('upperChest').rotation.x = 0.21 * Math.sin(5.3 * t)
      vrm.expressionManager.setValue('aa', Math.abs(Math.sin(7 * t)))
      vrm.expressionManager.setValue('blink', Math.pow(Math.sin(4 * t), 20))
      vrm.update(1 / 60)
    }
    match()
    for (const [, bone] of pairs.slice(-3)) {
      const angle = bone.quaternion.angleTo(new T.Quaternion())
      result.springRadians[bone.name] = Math.max(result.springRadians[bone.name] ?? 0, angle)
    }
  }
  return result
}
export async function benchmark({ open, draw, renderer }, count, warmup) {
  for (const key of ['v1', 'v2']) await open(key)
  const tests = {},
    w = 1080,
    h = 1920
  const gl = renderer.getContext(),
    debug = gl.getExtension('WEBGL_debug_renderer_info')
  for (const light of ['day', 'cabin']) {
    const batch = { v1: [], v2: [] }
    const opts = {
      w,
      h,
      span: 429,
      y: 169,
      z: 23,
      distance: 825,
      yaw: light === 'day' ? 8 : -27,
      light,
      posture: 'stand',
    }
    for (let i = -warmup; i < count; i++) {
      const vowel = ['aa', 'ih', 'ou', 'ee', 'oh'][Math.floor(Math.max(i, 0) / 12) % 5]
      opts.face = {
        [vowel]: Math.sin((Math.PI * (Math.max(i, 0) % 12)) / 12),
        lookLeft: 0.4 * Math.sin(i / 15),
      }
      for (const key of i % 2 ? ['v1', 'v2'] : ['v2', 'v1']) {
        const start = performance.now()
        const data = draw(key, opts).toDataURL('image/jpeg', 0.975)
        const elapsed = performance.now() - start
        if (data.length < 2000) throw Error('Empty JPEG')
        if (i >= 0) batch[key].push(+elapsed.toFixed(2))
      }
    }
    tests[light] = batch
  }
  return {
    w,
    h,
    gpu: gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER),
    three: T.REVISION,
    format: 'Pose + WebGL + JPEG 0.975 toDataURL',
    count,
    warmupPerVersion: warmup,
    tests,
  }
}
