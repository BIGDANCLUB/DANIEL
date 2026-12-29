import * as T from 'three'
import { applyLook, OUT } from './look.mjs'
import { stage, finish } from './studio.mjs'
export async function balls({ max = .0011 }) { OUT.max = max
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(900, 300); r.shadowMap.enabled = true; const s = new T.Scene(); stage(s); const G = new T.Group(); ['Skin', 'Hair', 'Metal'].forEach((n, i) => { const g = new T.SphereGeometry(.1, 48, 32), m = new T.Mesh(g, new T.MeshStandardMaterial({ name: n, color: ['#ffe4d6', '#1c1a26', '#d8a850'][i] })); m.position.set((i - 1) * .25, 1.5, 0); G.add(m) }); s.add(G); applyLook(G, r)
  const c = new T.PerspectiveCamera(22, 3, .05, 20); c.position.set(0, 1.5, 1.1); c.lookAt(0, 1.5, 0); r.render(s, c); const b = await finish(r.domElement, 900, 300).convertToBlob({ type: 'image/jpeg' }); return { balls: await new Promise((k) => { const f = new FileReader(); f.onload = () => k(f.result); f.readAsDataURL(b) }) }
}
