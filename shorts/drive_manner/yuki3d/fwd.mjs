import { check } from './pierce.mjs'
import * as T from 'three'
import { createSet } from './stage.mjs'
export async function run({ f }) { globalThis.FWD = f; const r = await check({ ns: [10], qs: [.5] }); return { ['f' + f]: r.hits.filter((h) => /Hair|head|Hand/.test(h)).map((h) => h.slice(0, 120)) } }
export async function pillar() { const set = await createSet(), W = set.mina.getObjectByName('World'), h = W.userData.driver_hip, o = {}; set.mina.updateMatrixWorld(true); for (const [k, d] of Object.entries({ x: [-1, 0, 0], xz: [-1, .1, -.5], z: [-.4, .1, -1] })) { const R = new T.Raycaster(W.localToWorld(new T.Vector3(h[0] - .222, h[1] + .70, h[2] - .304)), new T.Vector3(...d).normalize().transformDirection(W.matrixWorld), 0, 1.2); o[k] = R.intersectObject(W, true).filter((q) => !q.object.isSkinnedMesh).slice(0, 3).map((q) => [q.object.name, q.object.material.name, W.worldToLocal(q.point.clone()).sub(new T.Vector3(...h)).toArray().map((v) => +v.toFixed(3))]) } return o }
