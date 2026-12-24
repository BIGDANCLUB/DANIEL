import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
export async function survey(){
  const r=(await new GLTFLoader().loadAsync('/oneway3d/out/oneway.glb')).scene;r.updateMatrixWorld(true);const o={}
  for(const n of r.getObjectByName('World').children){if(!/West|East|Lane|Walk|Service|Direction|NoEntry|OneWay|Power|Subgrade|Markings/.test(n.name))continue;const b=new T.Box3().setFromObject(n);o[n.name]=[b.min.toArray().map(v=>+v.toFixed(1)).join(),b.max.toArray().map(v=>+v.toFixed(1)).join()].join(' .. ')}
  const van=(await new GLTFLoader().loadAsync('/cars3d/out/van.glb')).scene,names=[];van.traverse(x=>{if(/door|window|glass|pane/i.test(x.name+' '+(x.material?.name||'')))names.push(x.name+':'+(x.material?.name||''))});o.van=[...new Set(names)].slice(0,40);o.layout=JSON.stringify(r.getObjectByName('World').userData).slice(0,900)
  return o
}
import { daylight } from '../highway3d/studio.mjs'
export async function views({ list, actors = false, w = 420, h = 568, cols = 5, file = 'views', s = {} }) {
  const { createSet } = await import('./stage.mjs'); const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); const sc = new T.Scene(), l = await daylight(sc, r, 1024); sc.fog = new T.FogExp2(0xd8e2ef, .006)
  const set = await createSet({ actors }); sc.add(set.root); const c = new T.PerspectiveCamera(45, w / h, .02, 320), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d')
  list.forEach(([eye, at, fov, top, extra], i) => { set.pose({ t: i * .7, id: '1', name: '', u: .5, cueU: .5, voice: { who: null, amp: 0, w: {} }, ...s, ...extra }); c.position.fromArray(eye); c.up.set(0, top ? 0 : 1, top ? 1 : 0); c.fov = fov; c.lookAt(...at); c.updateProjectionMatrix(); l.focus(at, 9); r.render(sc, c); x.drawImage(r.domElement, (i % cols) * w, Math.floor(i / cols) * h) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
export async function shots({ list, w = 330, h = 446, cols = 8, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'
  list.forEach(([id, name, who, c = .5], i) => { const m = { amp: .8, w: { aa: .8 } }; st.render({ t: 3 + i * 1.37, id, name, u: .5, cueU: c, mouth: who ? { [who]: m } : {}, queue: name === 'end' ? 1 : 0, wagonWindow: 1 }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
