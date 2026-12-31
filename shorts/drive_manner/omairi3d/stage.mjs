// DM-023「臨時駐車場に 停めっぱなしの男」の舞台：神社（shrine3d）と黒いミニバン。1〜5＝元日、6＝温泉街、7〜8＝1月3日の夕方、9〜28＝1月6日（23の trip は駅のホーム）。
import * as T from 'three'
import { createSet as shrine } from '../shrine3d/stage.mjs'
import { hero } from '../oneway3d/stage.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
import { createExtra } from '../shrine3d/extra/extra.mjs'
import { contact } from '../highway3d/studio.mjs'
export const STN = [-3.75, 0, 13.6]
export const dusk = (n) => n === 7 || n === 8 ? .8 : 0
export async function createSet({ actors = true } = {}) {
  const [st, X, v] = await Promise.all([shrine(), createExtra(), hero('../cars3d/out/van.glb', 'van')]), root = st.root, van = v.root; { const get0 = X.get, none = {}; X.get = (k) => get0(k) ?? (none[k] ??= (console.log('まだない', k), X.root.add(none[k] = new T.Group()), none[k])) } root.add(van, X.root); X.get('StationSign').position.set(...STN); X.get('StationSign').rotation.y = .12; contact(van, 0, 0, 2.3, 4.9, .006, .8)
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, st.props, X) : null, birds = [1, 2, 3].map((i) => { const o = st.get('Sparrow' + i); return [o, o.position.clone(), o.rotation.clone()] })
  function pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, trip = s.name === 'trip', spa = n === 6, open = n <= 5 || n === 7 || n === 8
    st.pose({ mode: spa || trip ? 'Onsen' : open ? 'Open' : 'Closed', ...(open || spa || trip ? {} : { gate: 0 }), props: [] }); van.visible = !spa && !trip; v.apply({ x: 0, z: 0, yaw: 0, distance: 0, turn: [0, 0], steering: 0, brake: false, signal: 'off', phase: s.t }); if (trip) st.onsen.visible = false
    X.get('Offering').visible = X.get('StationSign').visible = !spa && !trip; X.get('Lock').visible = !open && !spa && !trip; X.get('Trip').visible = trip
    { const w = n === 1 ? 1 - smooth(k, .55, 1.3) : 0, q = .10 * Math.sin(k * 9) * w; X.get('Rope').rotation.z = q; X.get('Bell').visible = s.name !== 'pray'; X.get('Bell').rotation.z = 1.4 * q }
    birds.forEach(([o, p, r]) => { o.position.copy(p); o.rotation.copy(r); o.visible = !spa && !trip })
    cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, st, van, rig: v, cast, pose }
}
