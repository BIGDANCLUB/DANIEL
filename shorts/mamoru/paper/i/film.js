/*
 MI-001「冬、布団から出られない日の便利アイテム5選」の場面。紙の部屋は ../a/room.js、人物は ../a/world.js。
 1つの場面＝1つの商品：前半（SW 番の字幕まで）は右よせの画（左に商品ページを合成）、後半は寄りの画（下に商品の紙の小物を合成）。
 いまは手元のポーズ（M・A〜E）で仮に作る。表I・表J（パジャマ）が届いたら差しかえる。
*/
import * as THREE from 'three';
import { buildWorld, ease, polar } from '../a/world.js';

const Q = new URLSearchParams(location.search);
const SCENE = Q.get('scene') || 's01_dakimakura';
const TM = (await (await fetch('./timing.json')).json())[SCENE] || { nf: 45, caps: [] };
const cap = (k) => TM.caps[k][0];
const DUR = TM.nf / 30;

const shots = (list) => (t) => {
  let k = 0; for (let i = 0; i < list.length; i++) if (t >= list[i].from - 1e-6) k = i;
  const s = list[k], to = k + 1 < list.length ? list[k + 1].from : DUR;
  return s.cam(ease((t - s.from) / Math.max(0.01, to - s.from)), t);
};
const V = (tgt, az, pitch, dist, focus) => ({ tgt, pos: polar(tgt, az, pitch, dist), focus: focus || tgt });
const DEG = 180 / Math.PI;
const Z = (x, z, az, pitch, dist, y, span) => ({ ...V([x, y, z], az, pitch, dist, [x, y, z]), fov: 2 * Math.atan(span * 1.15 / 2 / dist) * DEG });
const lerp = (a, b, u) => a + (b - a) * u;
const PUSH = (az, pitch, dist, a, b, pitchB = pitch) => (u) => Z(lerp(a[0], b[0], u), lerp(a[1], b[1], u), az, lerp(pitch, pitchB, u), dist, lerp(a[2], b[2], u), a[3] * Math.pow(b[3] / a[3], u));
const MX = -4.2, MZ = -4.1;      // ベッドの上（頭の板と手前の枠のあいだ）
// ---- コンセプト：自分のベッドの、ふとんの中にいながら使う。水無瀬はふとんに入って起き上がり、腰から下はふとんの中 ----
const BEDX = -5.0, DUVET_Y = 2.15;           // 部屋のベッド（room.js の BED）と、手前のふとんの上のふちの高さ
const SINK = { J2: 0.56, J3: 0.42, J4: 0.42, J5: 0.6, J7: 0.45, J8: 0.56, J9: 0.6 };   // 絵の下から、ふとんにかくす割合
const JH = { J2: 406, J3: 407, J4: 405, J5: 413, J7: 394, J8: 413, J9: 414 };
const LIFT = Object.fromEntries(Object.entries(SINK).map(([k, f]) => [k, DUVET_Y - f * 3.6 * JH[k] / 414]));
const CU_UP = 0.45;                // 腰から上の絵（I）は少し持ち上げ、寄りの画もそのぶん上へ（ふとんは画面の下に少しだけ）
for (let i = 1; i <= 9; i++) LIFT[`I${i}`] = CU_UP;
const duvetPaint = (P) => {
  const { box } = P;
  P.gradient('#ffffff', '#eef0f4', 0); P.felt(0.9);
  P.layer((gg) => { gg.lineWidth = 0.05; for (const x of [-2.2, -0.6, 1.0, 2.6]) { gg.beginPath(); gg.moveTo(x, 0.2); gg.quadraticCurveTo(x + 0.15, 1.0, x - 0.05, 1.8); gg.stroke(); } }, '#dfe3ea', { shadow: 0.2 });
  P.innerShade('#9aa3b4', { alpha: 0.22 });
};
const pillowPaint = (P) => { P.gradient('#ffffff', '#f1eee8', 0); P.felt(0.5); P.innerShade('#c9c0b0', { alpha: 0.25 }); };
const duvetPts = () => {
  const p = [[-3.7, 0], [3.7, 0]];
  for (let i = 0; i <= 28; i++) {
    const x = 3.7 - i * 7.4 / 28, e = Math.min(1, (3.7 - Math.abs(x)) / 0.9);
    p.push([x, 0.9 + (DUVET_Y - 0.9 - 0.35 * Math.min(1, ((x - 0.8) / 2.6) ** 2) + 0.1 * Math.sin(x * 2.3)) * Math.sqrt(Math.max(0, e))]);
  }
  return p;
};
const room = async (o = {}) => {
  const w = await buildWorld({ room: true, tunnel: false, poses: o.poses || [], people: [], lift: LIFT });
  w.H.popup([[-1.5, 1.6], [1.5, 1.6], [1.7, 2.6], [1.3, 3.2], [-1.3, 3.2], [-1.7, 2.6]], pillowPaint, { x: MX, z: MZ - 0.7, yaw: 0 });   // 背中の枕
  w.H.popup(duvetPts(), duvetPaint, { x: BEDX, z: MZ + 0.55, yaw: 0, res: 1.0 });    // かけぶとん（腰から下は、ふとんの中）
  return w;
};
const HW = (span) => span * 1.15 * 9 / 16 / 2;
const RIGHT = (x, z, az, pitch, dist, y, span) => Z(x - 0.5 * HW(span), z, az, pitch, dist, y, span);
const CU = (x, z, y = 3.15, span = 2.45) => Z(x, z, 0, 3, 18, y, span);

/** 商品1つ分：前半は右よせの全身（商品ページ用に左をあける）、SW 番の字幕で寄りの顔（下に小物）、
    MID 番の字幕で、もう一度ひいた画（左に小物）か、別の顔の寄り。MID は items/mi001/mid.json と同じ。 */
const MIDS = await (await fetch('/shorts/mamoru/items/mi001/mid.json')).json();
const item = (full, face, sw, o = {}) => async () => {
  const [mk, midPose, kind] = MIDS[SCENE];
  const w = await room({ poses: [full, face, midPose] });
  const mi = w.minase([MX, MZ], 0); mi.pose = full;
  const tc = cap(sw) - 0.12, tm = cap(mk) - 0.12;
  w.useCamera(shots([
    { from: 0, cam: (u) => RIGHT(MX, MZ, o.az ?? 0.04, 7, 26, 2.9, 4.1 - 0.4 * u) },
    { from: tc, cam: (u) => CU(MX, MZ, 3.05 + CU_UP, 2.7 - 0.2 * u) },
    { from: tm, cam: kind === 'cu' ? (u) => CU(MX, MZ, 3.1 + CU_UP, 2.4 - 0.15 * u) : (u) => RIGHT(MX, MZ, -(o.az ?? 0.04), 7, 26, 2.9, 3.9 - 0.4 * u) },
  ]));
  return { w, start: () => { mi.stand(); }, actors: [mi],
    cues: [[tc, () => { mi.pose = face; mi.swap('cut'); }], [tm, () => { mi.pose = midPose; mi.swap('cut'); }]] };
};

const SC = {
  // 表K（ふとんの中）：ひいた画。表I：顔の寄り
  s01_dakimakura: item('K1', 'I2', 5),              // ふとんにもぐって寒い → ほっこり → 抱き枕をだく（K2）
  s02_pocket: item('K3', 'I3', 4, { az: -0.04 }), // ポッケに手 → おなかでほっ → スマホ（I4）
  s03_arm: item('K4', 'I5', 4),                   // ポッケの中でスマホ → 上を見てうれしい → スタンドを見上げる（K6）
  s04_xr: item('K5', 'I6', 3, { az: -0.04 }),     // 手で持って腕が疲れる → グラスでびっくり → グラスをかけて（K7）
  s05_remote: item('K8', 'I7', 3),                // 枕からリモコンに話しかける → ひとさし指 → ふとんの中でのび（K9）
  // ---- まとめ：部屋の引き → 手をふる水無瀬に寄る ----
  async s06_sum() {
    const w = await room({ poses: ['I9'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'I9';      // ふとんの中から手をふる
    w.useCamera((t) => PUSH(0.06, 8, 26, [-0.8, MZ, 2.8, 10.5], [MX - 0.5 * HW(4.4), MZ, 3.2, 4.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
};

// ---- 第2版（MI-001v2）：1枚絵の「スチル」。st_<ポーズ>_<カメラ>（ポーズが none なら人なし）。合成で寄り・切りかえを作る ----
const STILL_CAM = {
  w: () => Z(MX, MZ, 0, 7, 26, 2.9, 4.0),                 // ふとんの中の全身（K）
  c: () => CU(MX, MZ, 3.05 + CU_UP, 2.6),                // 顔の寄り（I）
  d: () => Z(MX + 0.2, MZ + 0.4, 0, 24, 16, 1.6, 2.3),   // かけぶとんの上（小物・手元を置く）
  r: () => Z(MX + 1.2, MZ - 0.6, 0.05, 6, 26, 4.0, 5.2), // 部屋の壁（エアコンを置く）
};
if (SCENE.startsWith('st_')) {
  const [, pose, cam] = SCENE.split('_');
  SC[SCENE] = async () => {
    const w = await room({ poses: pose === 'none' ? [] : [pose] });
    const actors = [];
    if (pose !== 'none') { const mi = w.minase([MX, MZ], 0); mi.pose = pose; actors.push(mi); }
    w.useCamera(() => STILL_CAM[cam]());
    return { w, start: () => { actors.forEach((m) => m.stand()); }, actors };
  };
}
const sc = await SC[SCENE]();
const { w } = sc;
const H = w.H;
{
  const rays = [], keep = [];
  for (let t = 0; t <= DUR + 1e-6; t += 0.1) {
    const C = w.cam(t).pos;
    for (const a of sc.actors) { for (const y of [0.6, 1.8, 3.2]) rays.push([C, [a.x, y, a.z]]); keep.push([a.x, a.z, 1.2]); }
  }
  w.dress(rays, keep);
}
H.cue(0, () => { H.hinges.forEach((h) => h.reset(1)); sc.start(); });
for (const [t, fn] of (sc.cues || [])) H.cue(t, fn);
H.onStep((t, dt) => {
  sc.step?.(t, dt);
  for (const a of sc.actors) a.update(t, dt);
});
H.start();
window.__markers = () => ({});
window.__sceneNF = TM.nf;
