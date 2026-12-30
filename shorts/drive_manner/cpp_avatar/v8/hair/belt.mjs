// The episode's strap and piping in coordinates relative to the hips.
// Node and probe.cjs resolve Three.js from the same local installation.
import { registerHooks } from 'node:module'
const three = new URL('../../staff/.cache/node_modules/three/build/three.module.js', import.meta.url)
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier === 'three') return { url: three.href, shortCircuit: true }
    return nextResolve(specifier, context)
  }
})
const { belt } = await import('../../../cars3d/pose.js')
const web = belt({ driver_hip: [0, 0, 0] }, false)
const meshes = web.children.map(({geometry}) =>
  [Array.from(geometry.attributes.position.array), Array.from(geometry.index.array)])
console.log(JSON.stringify(meshes))
