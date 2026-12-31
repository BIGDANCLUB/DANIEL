// DM-023「臨時駐車場に 停めっぱなしの男」の舞台：神社（shrine3d）と黒いミニバン。1〜4＝元日、5＝温泉街、6〜7＝1月3日の夕方、8〜24＝1月6日、25〜27＝その夕方。
import * as T from 'three'
import { createSet as shrine } from '../shrine3d/stage.mjs'
import { hero } from '../oneway3d/stage.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
import { contact } from '../highway3d/studio.mjs'
export const dusk = (n) => n === 6 || n === 7 ? .8 : n >= 25 ? 1 : 0
export async function createSet({ actors = true } = {}) {
  const [st, v] = await Promise.all([shrine(), hero('../cars3d/out/van.glb', 'van')]), root = st.root, van = v.root; root.add(van); contact(van, 0, 0, 2.3, 4.9, .006, .8)
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, st.props) : null, birds = [1, 2, 3].map((i) => { const o = st.get('Sparrow' + i); return [o, o.position.clone(), o.rotation.clone()] })
  function pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, open = n <= 4 || n === 6 || n === 7, gate = n === 25 ? .92 + .08 * smooth(k, 0, .5) : n > 25 ? 1 : 0
    st.pose({ mode: n === 5 ? 'Onsen' : open ? 'Open' : 'Closed', ...(open ? {} : { gate }), props: [] }); van.visible = n !== 5; v.apply({ x: 0, z: 0, yaw: 0, distance: 0, turn: [0, 0], steering: 0, brake: false, signal: 'off', phase: s.t })
    // 19：どなり声で、スズメが飛び立つ
    birds.forEach(([o, p, r], i) => { const q = n === 19 ? Math.max(0, k - .84 - .04 * i) : n > 19 ? 9 : 0; o.position.copy(p); o.rotation.copy(r); o.visible = q < 1.3 && n !== 5; if (q) { o.position.add(new T.Vector3((-1.2 - .5 * i) * q, 2.3 * q + .12 * Math.abs(Math.sin(q * 30)), 1.1 * q)); o.rotation.z += .5 * Math.sin(q * 40) } })
    cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, st, van, rig: v, cast, pose }
}
