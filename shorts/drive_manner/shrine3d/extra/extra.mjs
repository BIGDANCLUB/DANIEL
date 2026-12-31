import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish } from '../../highway3d/studio.mjs'

export async function createExtra() {
  const url = new URL('./out/extra.glb', import.meta.url)
  const root = finish((await new GLTFLoader().loadAsync(url.href)).scene)
  const get = name => root.getObjectByName(name)
  return { root, get }
}
