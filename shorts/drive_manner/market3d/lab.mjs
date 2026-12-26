import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
export async function views({ list, actors = false, w = 330, h = 446, cols = 8, file = 'views' }) {
  const { createSet } = await import('./stage.mjs'), r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); const sc = new T.Scene(), l = await daylight(sc, r, 1024); sc.fog = new T.FogExp2(0xd8e2ef, .004); sc.environmentIntensity = .8
  const set = await createSet({ actors }); sc.add(set.root); const c = new T.PerspectiveCamera(45, w / h, .02, 320), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d')
  list.forEach(([eye, at, fov, s = {}, top], i) => { set.pose({ t: i, id: '1', name: '', u: .5, cueU: .5, mouth: {}, ...s }); c.position.fromArray(eye); c.up.set(0, top ? 0 : 1, top ? -1 : 0); c.fov = fov; c.lookAt(...at); c.updateProjectionMatrix(); l.focus(at, 9); r.render(sc, c); x.drawImage(r.domElement, (i % cols) * w, Math.floor(i / cols) * h) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
