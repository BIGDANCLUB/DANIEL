import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 420), light = await daylight(scene, renderer, quality), sun = light.sun; scene.fog = new T.FogExp2(0xd8e2ef, .005)
  const set = await createSet(), glass = []; scene.add(set.root); set.car.traverse((o) => { if (o.isMesh && o.material.name === 'Windshield') glass.push(o) }); const fill = new T.PointLight(0xfff2e4, 0, 3.2), day = [new T.Color(0xfff1da), new T.Color(0xffc391)], sky = [new T.Color(0xd8e2ef), new T.Color(0xe8a27c)]; scene.add(fill)
  const tint = new T.Mesh(new T.SphereGeometry(300, 32, 20), new T.ShaderMaterial({ side: T.BackSide, transparent: true, depthWrite: false, toneMapped: false, uniforms: { q: { value: 0 } }, vertexShader: 'varying float h; void main(){ h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float q; varying float h; void main(){ gl_FragColor = vec4(mix(vec3(1.,.62,.36), vec3(.36,.38,.66), smoothstep(.02,.55,h)), .86*q); }' })); tint.renderOrder = -5; scene.add(tint)
  function render(s) {
    set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s), q = 0, D = new T.Vector3(); set.cast.hide(v); for (const g of glass) g.visible = !v.glass; if (v.glass) for (const o of set.hood ?? []) o.visible = true
    camera.position.fromArray(v.eye); camera.up.set(0, 1, 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.updateProjectionMatrix(); light.focus(v.at, v.radius)
    D.set(-.55, .95, .75).lerp(new T.Vector3(-.60, .62, 1.0), q).normalize(); sun.position.copy(sun.target.position).addScaledVector(D, 60); sun.color.copy(day[0]).lerp(day[1], q); sun.intensity = 3.1 - .35 * q
    scene.environmentIntensity = .8 - .2 * q; scene.backgroundIntensity = 1.04 - .35 * q; scene.fog.color.copy(sky[0]).lerp(sky[1], q); tint.material.uniforms.q.value = q; tint.visible = q > 0; tint.position.copy(camera.position)
    set.cast.light({ q, dir: D, t: s.t }); fill.intensity = (v.fill ?? .35) * (1 + 1.6 * q); fill.position.copy(camera.position); fill.position.y += .2; renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
